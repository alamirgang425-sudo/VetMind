-- VetMind: Termiz pilot sample data (every row marked "demo": true; seed users carry app_metadata.seed = 'vetmind-demo')
begin;

insert into auth.users (id, instance_id, aud, role, is_anonymous, created_at, updated_at, raw_app_meta_data, raw_user_meta_data)
select ('5eed0000-0000-4000-8000-00000000000' || n)::uuid, '00000000-0000-0000-0000-000000000000', 'authenticated', 'authenticated', true, now(), now(),
       '{"provider":"anonymous","providers":["anonymous"],"seed":"vetmind-demo"}'::jsonb, '{}'::jsonb
from unnest(array['1','2','3','4','5','6','7','8','9']) as n
on conflict (id) do nothing;

-- Vets (1-3)
insert into public.vets (id, data) values
('5eed0000-0000-4000-8000-000000000001', jsonb_build_object('name','Sardor Rahimov (namuna)','phone','','region','Surxondaryo','district','Termiz','online',true,'demo',true,'updatedAt',(extract(epoch from now())*1000)::bigint)),
('5eed0000-0000-4000-8000-000000000002', jsonb_build_object('name','Dilnoza Tursunova (namuna)','phone','','region','Surxondaryo','district','Termiz','online',true,'demo',true,'updatedAt',(extract(epoch from now())*1000)::bigint)),
('5eed0000-0000-4000-8000-000000000003', jsonb_build_object('name','Jamshid Normatov (namuna)','phone','','region','Surxondaryo','district','Termiz','online',false,'demo',true,'updatedAt',(extract(epoch from now())*1000)::bigint))
on conflict (id) do update set data = excluded.data;

-- Pharmacies (4-6): stock = { drugId: { q: quantity, p: price in so'm } }
insert into public.pharmacies (id, data) values
('5eed0000-0000-4000-8000-000000000004', jsonb_build_object('name','Agrovet dorixonasi (namuna)','phone','','region','Surxondaryo','district','Termiz','address','Termiz tumani markazi','demo',true,'updatedAt',(extract(epoch from now())*1000)::bigint,
  'stock','{"ivm":{"q":12,"p":38000},"alb":{"q":8,"p":65000},"otc":{"q":15,"p":72000},"pst":{"q":20,"p":9000},"enr":{"q":6,"p":85000},"mel":{"q":4,"p":95000},"ad3":{"q":10,"p":42000},"tet":{"q":7,"p":48000},"cal":{"q":9,"p":36000},"glu":{"q":12,"p":22000},"iod":{"q":14,"p":12000},"omk":{"q":30,"p":185000},"kep":{"q":25,"p":95000},"tuz":{"q":18,"p":45000},"prm":{"q":11,"p":38000},"uhl":{"q":20,"p":120000}}'::jsonb)),
('5eed0000-0000-4000-8000-000000000005', jsonb_build_object('name','Surxon Vet Farm (namuna)','phone','','region','Surxondaryo','district','Termiz','address','Uchqizil yo‘li','demo',true,'updatedAt',(extract(epoch from now())*1000)::bigint,
  'stock','{"otc":{"q":6,"p":68000},"pst":{"q":10,"p":8500},"tyl":{"q":5,"p":78000},"flu":{"q":3,"p":110000},"dex":{"q":8,"p":32000},"oxy":{"q":10,"p":18000},"b12":{"q":6,"p":88000},"nov":{"q":12,"p":15000},"syn":{"q":9,"p":18000},"ivm":{"q":4,"p":36000},"shr":{"q":20,"p":150000},"szb":{"q":4,"p":420000},"usm":{"q":15,"p":140000}}'::jsonb)),
('5eed0000-0000-4000-8000-000000000006', jsonb_build_object('name','Chorva Dori Markazi (namuna)','phone','','region','Surxondaryo','district','Termiz','address','Sherobod yo‘li bo‘yida','demo',true,'updatedAt',(extract(epoch from now())*1000)::bigint,
  'stock','{"ivm":{"q":9,"p":37000},"alb":{"q":3,"p":62000},"otc":{"q":11,"p":70000},"enr":{"q":7,"p":82000},"mel":{"q":5,"p":92000},"flu":{"q":6,"p":105000},"ad3":{"q":14,"p":40000},"cal":{"q":2,"p":35000},"iod":{"q":20,"p":11000},"omk":{"q":40,"p":180000},"kep":{"q":35,"p":92000},"tuz":{"q":10,"p":43000},"ush":{"q":8,"p":135000}}'::jsonb))
on conflict (id) do update set data = excluded.data;

-- Market listings by sample farmers (7-9). Verified certificates are issued in a vet's name, as the database requires.
do $$
declare
  now_ms bigint := (extract(epoch from now())*1000)::bigint;
  checks jsonb := '["Birka raqami hujjat bilan mos","Emlash qaydlari mavjud","Yuqumli kasallik belgilari yo‘q","Umumiy holati va semizligi yaxshi","Tishlari yoshiga mos"]';
begin
  perform set_config('request.jwt.claims', '{"sub":"5eed0000-0000-4000-8000-000000000001","role":"authenticated"}', true);
  insert into public.listings (id, data) values ('5eed0000-0000-4000-8000-000000000101', jsonb_build_object(
    'photos','[]'::jsonb,'sellerId','5eed0000-0000-4000-8000-000000000007','sellerName','Bahodir Karimov (namuna)','phone','','region','Surxondaryo','district','Termiz',
    'species','sigir','breed','Holshteyn','ageMonths',38,'weight',520,'count',1,'price',18500000,
    'desc','Kuniga 18–20 litr sut beradi, ikki marta tuqqan. Emlashlar o‘z vaqtida qilingan.',
    'passport',jsonb_build_object('tag','TRM-0412','vaccinations',3,'events',6),
    'verify',jsonb_build_object('status','verified','at',now_ms-86400000,'vetId','5eed0000-0000-4000-8000-000000000001','vetName','Sardor Rahimov (namuna)','checks',checks,'weight',520,'note','Sog‘lom, emlash qaydlari to‘liq.','fee',25000),
    'status','active','demo',true,'createdAt',now_ms-2*86400000))
  on conflict (id) do nothing;

  perform set_config('request.jwt.claims', '{"sub":"5eed0000-0000-4000-8000-000000000002","role":"authenticated"}', true);
  insert into public.listings (id, data) values ('5eed0000-0000-4000-8000-000000000102', jsonb_build_object(
    'photos','[]'::jsonb,'sellerId','5eed0000-0000-4000-8000-000000000008','sellerName','Ulug‘bek Xolmatov (namuna)','phone','','region','Surxondaryo','district','Termiz',
    'species','sigir','breed','Simmental buqacha','ageMonths',8,'weight',210,'count',1,'price',9500000,
    'desc','Go‘shtga boqish uchun yaxshi buqacha, ishtahasi zo‘r.',
    'passport',jsonb_build_object('tag','TRM-0587','vaccinations',2,'events',3),
    'verify',jsonb_build_object('status','verified','at',now_ms-3*3600000,'vetId','5eed0000-0000-4000-8000-000000000002','vetName','Dilnoza Tursunova (namuna)','checks',checks,'weight',212,'note','Holati yaxshi, vazni yoshiga mos.','fee',25000),
    'status','active','demo',true,'createdAt',now_ms-26*3600000))
  on conflict (id) do nothing;

  perform set_config('request.jwt.claims', '', true);
  insert into public.listings (id, data) values
  ('5eed0000-0000-4000-8000-000000000103', jsonb_build_object(
    'photos','[]'::jsonb,'sellerId','5eed0000-0000-4000-8000-000000000009','sellerName','Nodir Eshmurodov (namuna)','phone','','region','Surxondaryo','district','Termiz',
    'species','qoy','breed','Hisori','ageMonths',14,'weight',62,'count',5,'price',12000000,
    'desc','5 bosh Hisori qo‘y, birga sotiladi.','passport',null,
    'verify',jsonb_build_object('status','none'),'status','active','demo',true,'createdAt',now_ms-5*3600000)),
  ('5eed0000-0000-4000-8000-000000000104', jsonb_build_object(
    'photos','[]'::jsonb,'sellerId','5eed0000-0000-4000-8000-000000000007','sellerName','Bahodir Karimov (namuna)','phone','','region','Surxondaryo','district','Termiz',
    'species','echki','breed','Mahalliy zot','ageMonths',20,'weight',38,'count',3,'price',4200000,
    'desc','Sog‘in echkilar, kuniga 1,5–2 litr sut.','passport',null,
    'verify',jsonb_build_object('status','none'),'status','active','demo',true,'createdAt',now_ms-50*60000))
  on conflict (id) do nothing;
end $$;

commit;

select (select count(*) from public.vets where data->>'demo'='true') vets,
       (select count(*) from public.pharmacies where data->>'demo'='true') pharmacies,
       (select count(*) from public.listings where data->>'demo'='true') listings,
       (select count(*) from public.listings where data->>'demo'='true' and data->'verify'->>'status'='verified') verified;
