-- Removes the Termiz pilot sample data added by demo_termiz.sql.
-- Deleting the seed users cascades to their vets, pharmacies and listing rows.
begin;
delete from public.listings where data->>'demo' = 'true';
delete from auth.users where raw_app_meta_data->>'seed' = 'vetmind-demo';
commit;
