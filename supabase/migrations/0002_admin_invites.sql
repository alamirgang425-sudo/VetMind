-- One-time admin invite codes. Only a SHA-256 hash of each code is stored, in a schema the API cannot reach.
create schema if not exists private;
revoke all on schema private from public, anon, authenticated;

create table if not exists private.admin_invites (
  code_hash  text primary key,
  expires_at timestamptz not null,
  used_by    uuid,
  used_at    timestamptz
);

create or replace function public.claim_admin(p_code text) returns boolean
language plpgsql security definer set search_path = '' as $$
declare
  uid uuid := auth.uid();
  h   text := encode(extensions.digest(coalesce(p_code, ''), 'sha256'), 'hex');
begin
  if uid is null or length(coalesce(p_code, '')) < 16 then return false; end if;
  update private.admin_invites set used_by = uid, used_at = now()
   where code_hash = h and used_by is null and expires_at > now();
  if not found then return false; end if;
  insert into public.admins (user_id) values (uid) on conflict do nothing;
  return true;
end $$;

revoke execute on function public.claim_admin(text) from public, anon;
grant  execute on function public.claim_admin(text) to authenticated;
