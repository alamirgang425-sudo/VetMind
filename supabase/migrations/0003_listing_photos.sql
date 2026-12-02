-- Photos for livestock listings: a public-read Storage bucket.
-- Anyone can view a photo by its URL; a signed-in user can upload or delete only inside their own folder (<user id>/...).
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('listing-photos', 'listing-photos', true, 2097152, array['image/jpeg', 'image/png', 'image/webp'])
on conflict (id) do nothing;

create policy "listing photos: upload to own folder" on storage.objects
  for insert to authenticated
  with check (bucket_id = 'listing-photos' and (storage.foldername(name))[1] = (select auth.uid())::text);

create policy "listing photos: delete own" on storage.objects
  for delete to authenticated
  using (bucket_id = 'listing-photos' and (storage.foldername(name))[1] = (select auth.uid())::text);

-- At most 4 photos per listing, each a plain URL string.
create or replace function public.check_listing_photos() returns trigger
language plpgsql set search_path = '' as $$
begin
  if new.data ? 'photos' then
    if jsonb_typeof(new.data->'photos') <> 'array' or jsonb_array_length(new.data->'photos') > 4 then
      raise exception 'photos must be an array of at most 4 items' using errcode = '22023';
    end if;
    if exists (select 1 from jsonb_array_elements(new.data->'photos') p
               where jsonb_typeof(p) <> 'string' or length(p #>> '{}') > 2048) then
      raise exception 'each photo must be a URL string' using errcode = '22023';
    end if;
  end if;
  return new;
end $$;

create trigger check_listing_photos before insert or update on public.listings
  for each row execute function public.check_listing_photos();
