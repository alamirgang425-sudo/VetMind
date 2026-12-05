-- VetMind launch: vet verification, Telegram sign-in links and Telegram notifications.

-- ---------- 1. Vet verification ----------
-- Only an admin (or the service role) can set a vet's verification fields; a vet's own writes keep the old values.
create or replace function public.vet_guard() returns trigger
language plpgsql set search_path = '' as $$
begin
  if auth.uid() is null or public.is_admin() then return new; end if;
  new.data := new.data - 'verified' - 'verifiedAt' - 'verifiedBy' - 'rejected' - 'rejectNote';
  if tg_op = 'UPDATE' then
    new.data := new.data || jsonb_strip_nulls(jsonb_build_object(
      'verified', old.data->'verified', 'verifiedAt', old.data->'verifiedAt', 'verifiedBy', old.data->'verifiedBy',
      'rejected', old.data->'rejected', 'rejectNote', old.data->'rejectNote'));
    -- A rejected vet who corrects the licence number goes back to the review queue.
    if (old.data->>'rejected') = 'true' and (new.data->>'license') is distinct from (old.data->>'license') then
      new.data := new.data - 'rejected' - 'rejectNote';
    end if;
  end if;
  return new;
end $$;
drop trigger if exists vet_guard on public.vets;
create trigger vet_guard before insert or update on public.vets for each row execute function public.vet_guard();

-- A vet can read open requests, accept them and certify listings only once verified.
create or replace function public.is_vet() returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.vets where id = (select auth.uid()) and data->>'verified' = 'true')
$$;

drop policy if exists vets_admin_update on public.vets;
create policy vets_admin_update on public.vets for update to authenticated
  using ((select public.is_admin())) with check ((select public.is_admin()));

-- Sample vets stay usable.
update public.vets set data = data || '{"verified":true}'::jsonb where data->>'demo' = 'true';

-- ---------- 2. Telegram sign-in ----------
create table if not exists public.tg_links (
  user_id uuid primary key references auth.users on delete cascade,
  tg_id bigint unique not null,
  chat_id bigint not null,
  username text,
  first_name text,
  notify boolean not null default true,
  created_at timestamptz not null default now());
alter table public.tg_links enable row level security;
drop policy if exists tg_own_read on public.tg_links;
create policy tg_own_read on public.tg_links for select to authenticated using (user_id = (select auth.uid()));
drop policy if exists tg_own_update on public.tg_links;
create policy tg_own_update on public.tg_links for update to authenticated using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));
drop policy if exists tg_own_delete on public.tg_links;
create policy tg_own_delete on public.tg_links for delete to authenticated using (user_id = (select auth.uid()));
revoke insert, update on public.tg_links from anon, authenticated;
grant select, delete on public.tg_links to authenticated;
grant update (notify) on public.tg_links to authenticated;

-- One-time sign-in codes; only the Edge Function (service role) reads or writes them.
create table if not exists public.tg_logins (
  nonce text primary key,
  anon_user uuid,
  user_id uuid,
  status text not null default 'pending',
  created_at timestamptz not null default now());
alter table public.tg_logins enable row level security;
revoke all on public.tg_logins from anon, authenticated;

-- ---------- 3. Notifications (database -> Edge Function -> Telegram) ----------
create extension if not exists pg_net with schema extensions;
create schema if not exists private;
revoke all on schema private from public, anon, authenticated;
-- Server-only settings (notify URL and shared secrets). RLS on with no policies: only the service role and
-- security-definer functions can read it.
create table if not exists public.app_settings (key text primary key, value text not null);
alter table public.app_settings enable row level security;
revoke all on public.app_settings from anon, authenticated;

create or replace function private.notify_hook() returns trigger
language plpgsql security definer set search_path = '' as $$
declare u text; s text; o text; n text;
begin
  select value into u from public.app_settings where key = 'notify_url';
  select value into s from public.app_settings where key = 'notify_secret';
  if u is null or s is null then return null; end if;
  if tg_table_name = 'vets' then n := new.data->>'verified'; else n := new.data->>'status'; end if;
  if tg_op = 'UPDATE' then
    if tg_table_name = 'vets' then o := old.data->>'verified'; else o := old.data->>'status'; end if;
  end if;
  perform net.http_post(
    url := u,
    body := jsonb_build_object('table', tg_table_name, 'op', tg_op, 'id', new.id, 'old', o, 'new', n),
    headers := jsonb_build_object('Content-Type', 'application/json', 'x-vm-secret', s),
    timeout_milliseconds := 5000);
  return null;
end $$;

drop trigger if exists notify_req_ins on public.requests;
create trigger notify_req_ins after insert on public.requests for each row execute function private.notify_hook();
drop trigger if exists notify_req_upd on public.requests;
create trigger notify_req_upd after update on public.requests for each row
  when (old.status is distinct from new.status) execute function private.notify_hook();
drop trigger if exists notify_ord_ins on public.orders;
create trigger notify_ord_ins after insert on public.orders for each row execute function private.notify_hook();
drop trigger if exists notify_ord_upd on public.orders;
create trigger notify_ord_upd after update on public.orders for each row
  when (old.status is distinct from new.status) execute function private.notify_hook();
drop trigger if exists notify_vet_ins on public.vets;
create trigger notify_vet_ins after insert on public.vets for each row execute function private.notify_hook();
drop trigger if exists notify_vet_upd on public.vets;
create trigger notify_vet_upd after update on public.vets for each row
  when ((old.data->>'verified') is distinct from (new.data->>'verified') or (old.data->>'rejected') is distinct from (new.data->>'rejected'))
  execute function private.notify_hook();
-- app_settings rows (notify_url, notify_secret, webhook_secret) are inserted separately so the secrets never land in git.
