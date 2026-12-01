-- VetMind (VETORA): persistent database with row-level security.
-- Each table keeps its document in `data` (jsonb) plus the key columns that access rules need.
-- Key columns are filled from `data` by a trigger, and owner columns can never be changed after insert.

-- ---------- Tables ----------
create table public.profiles   (id uuid primary key references auth.users on delete cascade, data jsonb not null default '{}', updated_at timestamptz not null default now());
create table public.vets       (id uuid primary key references auth.users on delete cascade, data jsonb not null default '{}', updated_at timestamptz not null default now());
create table public.pharmacies (id uuid primary key references auth.users on delete cascade, data jsonb not null default '{}', updated_at timestamptz not null default now());
create table public.leads      (id uuid primary key references auth.users on delete cascade, data jsonb not null default '{}', updated_at timestamptz not null default now());
create table public.admins     (user_id uuid primary key references auth.users on delete cascade);

create table public.animals (
  id uuid primary key, owner_id uuid not null references auth.users on delete cascade,
  data jsonb not null default '{}', created_at timestamptz not null default now(), updated_at timestamptz not null default now());
create table public.requests (
  id uuid primary key, farmer_id uuid references auth.users on delete set null, vet_id uuid references auth.users on delete set null,
  status text, region text, district text,
  data jsonb not null default '{}', created_at timestamptz not null default now(), updated_at timestamptz not null default now());
create table public.orders (
  id uuid primary key, farmer_id uuid references auth.users on delete set null, pharmacy_id uuid references auth.users on delete set null, status text,
  data jsonb not null default '{}', created_at timestamptz not null default now(), updated_at timestamptz not null default now());
create table public.listings (
  id uuid primary key, seller_id uuid references auth.users on delete set null, status text, region text, district text,
  data jsonb not null default '{}', created_at timestamptz not null default now(), updated_at timestamptz not null default now());
create table public.offers (
  id uuid primary key, listing_id uuid references public.listings on delete cascade,
  seller_id uuid references auth.users on delete set null, buyer_id uuid references auth.users on delete set null, status text,
  data jsonb not null default '{}', created_at timestamptz not null default now(), updated_at timestamptz not null default now());

create index on public.animals (owner_id);
create index on public.requests (farmer_id); create index on public.requests (vet_id); create index on public.requests (created_at desc);
create index on public.requests (region, district, status);
create index on public.orders (farmer_id); create index on public.orders (pharmacy_id); create index on public.orders (created_at desc);
create index on public.listings (seller_id); create index on public.listings (status, created_at desc);
create index on public.offers (listing_id); create index on public.offers (seller_id); create index on public.offers (buyer_id);

-- ---------- Role helpers ----------
create or replace function public.is_vet() returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.vets where id = (select auth.uid()))
$$;
create or replace function public.is_admin() returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.admins where user_id = (select auth.uid()))
$$;

-- ---------- Key sync + integrity trigger ----------
create or replace function public.sync_doc_keys() returns trigger
language plpgsql set search_path = '' as $$
declare
  ts bigint;
  uid uuid := auth.uid();
begin
  new.updated_at := now();

  if tg_table_name in ('animals','requests','orders','listings','offers') and tg_op = 'INSERT' then
    ts := nullif(new.data->>'createdAt', '')::bigint;
    new.created_at := coalesce(to_timestamp(ts / 1000.0), now());
  end if;

  if tg_table_name = 'requests' then
    new.farmer_id := nullif(new.data->>'farmerId', '')::uuid;
    new.vet_id    := nullif(new.data->>'vetId', '')::uuid;
    new.status := new.data->>'status'; new.region := new.data->>'region'; new.district := new.data->>'district';
    if tg_op = 'UPDATE' and new.farmer_id is distinct from old.farmer_id then raise exception 'farmerId is immutable' using errcode = '42501'; end if;

  elsif tg_table_name = 'orders' then
    new.farmer_id   := nullif(new.data->>'farmerId', '')::uuid;
    new.pharmacy_id := nullif(new.data->>'pharmacyId', '')::uuid;
    new.status := new.data->>'status';
    if tg_op = 'UPDATE' and (new.farmer_id is distinct from old.farmer_id or new.pharmacy_id is distinct from old.pharmacy_id) then
      raise exception 'order parties are immutable' using errcode = '42501'; end if;

  elsif tg_table_name = 'listings' then
    new.seller_id := nullif(new.data->>'sellerId', '')::uuid;
    new.status := new.data->>'status'; new.region := new.data->>'region'; new.district := new.data->>'district';
    if tg_op = 'UPDATE' and new.seller_id is distinct from old.seller_id then raise exception 'sellerId is immutable' using errcode = '42501'; end if;
    -- Only a vet (not the seller) may issue or reject a VETORA Verified certificate, and only in their own name.
    if (new.data->'verify'->>'status') in ('verified','rejected')
       and (tg_op = 'INSERT' or (new.data->'verify') is distinct from (old.data->'verify')) then
      if not public.is_vet() or uid = new.seller_id or nullif(new.data->'verify'->>'vetId', '')::uuid is distinct from uid then
        raise exception 'only a vet can verify a listing' using errcode = '42501';
      end if;
    end if;

  elsif tg_table_name = 'offers' then
    new.listing_id := nullif(new.data->>'listingId', '')::uuid;
    new.buyer_id   := nullif(new.data->>'buyerId', '')::uuid;
    new.seller_id  := (select l.seller_id from public.listings l where l.id = new.listing_id); -- taken from the listing, not from the client
    new.status := new.data->>'status';
    if tg_op = 'UPDATE' and (new.buyer_id is distinct from old.buyer_id or new.listing_id is distinct from old.listing_id) then
      raise exception 'offer parties are immutable' using errcode = '42501'; end if;

  elsif tg_table_name = 'leads' then
    -- Applicants can only (re)submit; approving or rejecting is for admins.
    if not public.is_admin() then new.data := jsonb_set(new.data, '{status}', '"new"'); end if;
  end if;

  return new;
end $$;

do $$ declare t text; begin
  foreach t in array array['profiles','vets','pharmacies','leads','animals','requests','orders','listings','offers'] loop
    execute format('create trigger sync_doc_keys before insert or update on public.%I for each row execute function public.sync_doc_keys()', t);
  end loop;
end $$;

-- ---------- Shallow JSON merge used by the app's update() (runs with the caller's rights, so RLS applies) ----------
create or replace function public.doc_merge(p_table text, p_id uuid, p_patch jsonb) returns void
language plpgsql security invoker set search_path = '' as $$
declare n int;
begin
  if p_table not in ('profiles','vets','pharmacies','leads','animals','requests','orders','listings','offers') then
    raise exception 'unknown table' using errcode = '22023'; end if;
  if jsonb_typeof(p_patch) <> 'object' then raise exception 'patch must be an object' using errcode = '22023'; end if;
  execute format('update public.%I set data = data || $1 where id = $2', p_table) using p_patch, p_id;
  get diagnostics n = row_count;
  if n = 0 then raise exception 'not found or not permitted' using errcode = '42501'; end if;
end $$;

-- ---------- Row-level security ----------
alter table public.profiles   enable row level security;
alter table public.vets       enable row level security;
alter table public.pharmacies enable row level security;
alter table public.leads      enable row level security;
alter table public.admins     enable row level security; -- no policies: managed only from the dashboard / SQL
alter table public.animals    enable row level security;
alter table public.requests   enable row level security;
alter table public.orders     enable row level security;
alter table public.listings   enable row level security;
alter table public.offers     enable row level security;

-- Private per user
create policy own_profile on public.profiles for all to authenticated
  using (id = (select auth.uid())) with check (id = (select auth.uid()));
create policy own_animals on public.animals for all to authenticated
  using (owner_id = (select auth.uid())) with check (owner_id = (select auth.uid()));

-- Public directories, each writes only their own row
create policy vets_read   on public.vets for select to authenticated using (true);
create policy vets_insert on public.vets for insert to authenticated with check (id = (select auth.uid()));
create policy vets_update on public.vets for update to authenticated using (id = (select auth.uid())) with check (id = (select auth.uid()));
create policy vets_delete on public.vets for delete to authenticated using (id = (select auth.uid()));
create policy ph_read   on public.pharmacies for select to authenticated using (true);
create policy ph_insert on public.pharmacies for insert to authenticated with check (id = (select auth.uid()));
create policy ph_update on public.pharmacies for update to authenticated using (id = (select auth.uid())) with check (id = (select auth.uid()));
create policy ph_delete on public.pharmacies for delete to authenticated using (id = (select auth.uid()));

-- Finance applications: the applicant and admins
create policy leads_read   on public.leads for select to authenticated using (id = (select auth.uid()) or (select public.is_admin()));
create policy leads_insert on public.leads for insert to authenticated with check (id = (select auth.uid()));
create policy leads_update on public.leads for update to authenticated
  using (id = (select auth.uid()) or (select public.is_admin())) with check (id = (select auth.uid()) or (select public.is_admin()));

-- Vet requests: the farmer, the assigned vet, and vets for open requests
create policy req_read on public.requests for select to authenticated
  using (farmer_id = (select auth.uid()) or vet_id = (select auth.uid()) or (select public.is_vet()));
create policy req_insert on public.requests for insert to authenticated
  with check (farmer_id = (select auth.uid()) and status = 'new');
create policy req_update on public.requests for update to authenticated
  using (farmer_id = (select auth.uid()) or vet_id = (select auth.uid()) or ((select public.is_vet()) and status = 'new'))
  with check (farmer_id = (select auth.uid()) or ((select public.is_vet()) and vet_id = (select auth.uid())));
create policy req_delete on public.requests for delete to authenticated
  using (farmer_id = (select auth.uid()) and status = 'new');

-- Orders: the farmer and the pharmacy
create policy ord_read on public.orders for select to authenticated
  using (farmer_id = (select auth.uid()) or pharmacy_id = (select auth.uid()));
create policy ord_insert on public.orders for insert to authenticated
  with check (farmer_id = (select auth.uid()) and status = 'reserved');
create policy ord_update on public.orders for update to authenticated
  using (farmer_id = (select auth.uid()) or pharmacy_id = (select auth.uid()))
  with check (farmer_id = (select auth.uid()) or pharmacy_id = (select auth.uid()));

-- Livestock market
create policy lst_read on public.listings for select to authenticated
  using (status in ('active','sold') or seller_id = (select auth.uid()) or (select public.is_admin()));
create policy lst_insert on public.listings for insert to authenticated
  with check (seller_id = (select auth.uid()) and status = 'active');
create policy lst_update on public.listings for update to authenticated
  using (seller_id = (select auth.uid()) or ((select public.is_vet()) and status = 'active') or (select public.is_admin()))
  with check (seller_id = (select auth.uid()) or (select public.is_vet()) or (select public.is_admin()));
create policy off_read on public.offers for select to authenticated
  using (buyer_id = (select auth.uid()) or seller_id = (select auth.uid()));
create policy off_insert on public.offers for insert to authenticated
  with check (buyer_id = (select auth.uid()) and status = 'pending' and seller_id is distinct from (select auth.uid()));
create policy off_update on public.offers for update to authenticated
  using (buyer_id = (select auth.uid()) or seller_id = (select auth.uid()))
  with check (buyer_id = (select auth.uid()) or seller_id = (select auth.uid()));

-- ---------- Aggregates without personal data ----------
create or replace function public.platform_stats() returns jsonb
language sql stable security definer set search_path = '' as $$
  with r as (select data from public.requests),
  o as (select data from public.orders where coalesce(data->>'status','') <> 'cancelled'),
  it as (select (i->>'qty')::numeric * (i->>'price')::numeric as amt, i->>'drugId' as did
         from o, jsonb_array_elements(coalesce(o.data->'items','[]'::jsonb)) i),
  l as (select data, status from public.listings)
  select jsonb_build_object(
    'total',  (select count(*) from r),
    'done',   (select count(*) from r where data->>'status' = 'done'),
    'accMin', (select round(avg(((data->>'acceptedAt')::numeric - (data->>'createdAt')::numeric) / 60000)) from r where data ? 'acceptedAt'),
    'arrMin', (select round(avg(((data->>'arrivedAt')::numeric - (data->>'createdAt')::numeric) / 60000)) from r where data ? 'arrivedAt' and data ? 'acceptedAt'),
    'vets',       (select count(*) from public.vets),
    'vetsOnline', (select count(*) from public.vets where coalesce(data->>'online','true') <> 'false'),
    'pharmacies', (select count(*) from public.pharmacies),
    'gmv',    (select coalesce(sum((data->>'total')::numeric), 0) from o),
    'ordRev', (select coalesce(sum(amt * case when did in ('omk','kep','shr','tuz','prm','szb') then 0.04 else 0.10 end), 0) from it),
    'activeListings', (select count(*) from l where status = 'active'),
    'verified',       (select count(*) from l where data->'verify'->>'status' = 'verified'),
    'tradeGmv',       (select coalesce(sum((data->>'soldPrice')::numeric), 0) from l where status = 'sold'),
    'creditSum',      case when public.is_admin() then (select coalesce(sum((data->>'amount')::numeric), 0) from public.leads where data->>'type' = 'credit') end,
    'insuranceCount', case when public.is_admin() then (select count(*) from public.leads where data->>'type' = 'insurance') end,
    'byLevel',   (select coalesce(jsonb_object_agg(lv, c), '{}'::jsonb) from (select data->>'level' lv, count(*) c from r where data->>'level' is not null group by 1) x),
    'symptoms',  (select coalesce(jsonb_agg(jsonb_build_array(s, c)), '[]'::jsonb) from (select s, count(*) c from r, jsonb_array_elements_text(coalesce(r.data->'symptoms','[]'::jsonb)) s group by s order by c desc limit 5) x),
    'districts', (select coalesce(jsonb_agg(jsonb_build_array(d, c)), '[]'::jsonb) from (select data->>'district' d, count(*) c from r group by 1 order by c desc limit 5) x)
  )
$$;

create or replace function public.outbreak_signals()
returns table (region text, district text, symptom text, farmers int, contagious int, cnt int)
language sql stable security definer set search_path = '' as $$
  select r.region, r.district, s,
         count(distinct r.farmer_id)::int,
         (count(*) filter (where r.data->'ai'->>'contagious' = 'true'))::int,
         count(*)::int
  from public.requests r, jsonb_array_elements_text(coalesce(r.data->'symptoms','[]'::jsonb)) s
  where r.created_at >= now() - interval '72 hours'
  group by r.region, r.district, s
  having count(distinct r.farmer_id) >= 3 or count(*) filter (where r.data->'ai'->>'contagious' = 'true') >= 2
  order by count(*) desc
  limit 50
$$;

revoke execute on function public.is_vet(), public.is_admin(), public.doc_merge(text, uuid, jsonb), public.platform_stats(), public.outbreak_signals() from public, anon;
grant  execute on function public.is_vet(), public.is_admin(), public.doc_merge(text, uuid, jsonb), public.platform_stats(), public.outbreak_signals() to authenticated;

-- ---------- Realtime (respects RLS) ----------
alter publication supabase_realtime add table
  public.profiles, public.vets, public.pharmacies, public.leads, public.animals,
  public.requests, public.orders, public.listings, public.offers;
