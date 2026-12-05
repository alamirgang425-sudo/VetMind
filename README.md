# VetMind

O‘zbekiston chorvachiligi uchun raqamli platforma: chorvador, veterinar va veterinariya dorixonasini bitta ilovada bog‘laydi. Asosiy zanjir: **sog‘liq → ishonch → savdo → moliya**.

## Tarkib

`index.html` — butun MVP bitta faylda (mobil veb-ilova: HTML, CSS va JavaScript). `manifest.webmanifest` va `icon-*.png` — telefonga o‘rnatish (PWA) uchun.

`api/triage.js` — AI triaj uchun server funksiyasi (OpenAI kaliti faqat shu yerda, maxfiy o‘zgaruvchidan o‘qiladi).

## MVP imkoniyatlari

- **Chorvador:** ariza (alomatlar, ovoz, rasm), AI triaj, holat kuzatuvi, e-retsept bo‘yicha dorini dorixonadan band qilish, do‘kon (ozuqa, naslli urug‘, retseptsiz dorilar — savat va bron), raqamli hayvon pasporti va eslatmalar, chorva bozori (e’lonlarga 4 tagacha rasm, telefonda siqiladi), sug‘urta va kredit arizasi.
- **Veterinar:** tumandagi arizalarni qabul qilish, holatni yangilash, elektron retsept, VetMind Verified tekshiruvi (sertifikat).
- **Dorixona / ta’minotchi:** dori, ozuqa va genetika qoldig‘i va narxi, retsept va do‘kon buyurtmalari.
- **Epizootik ogohlantirish:** bir tumanda 72 soatda 3+ xo‘jalikdan bir xil alomat kelsa, chorvador va veterinarlarga signal.
- **Boshqaruv (egaga):** kredit va sug‘urta arizalarini ma’qullash yoki rad etish, e’lonlar moderatsiyasi.
- **Bildirishnoma belgilari:** yangi arizalar, takliflar va buyurtmalar soni menyuda.
- **Ko‘rsatkichlar:** arizalar, javob vaqti, dori, ozuqa va chorva savdosi aylanmasi, platforma daromadi (dori 10 %, ozuqa 4 %, savdo 2,5 %).

## Ishga tushirish (launch) qismi

- **Telegram orqali kirish.** Hisob Telegram akkauntga bog‘lanadi: telefon almashsa yoki brauzer tozalansa ham profil va arizalar saqlanadi. Oldin anonim kiritilgan ma’lumotlar yo‘qolmaydi.
- **Telegram xabarnomalar.** Veterinarga — tumanidagi yangi ariza; chorvadorga — qabul qilindi, yo‘lda, yetib keldi, dori tayyor; dorixonaga — yangi bron; adminga — yangi veterinar.
- **Veterinarni tekshirish.** Veterinar diplom/litsenziya raqamini kiritadi, admin “Admin” bo‘limida tasdiqlaydi. Tasdiqlanmagan veterinar arizalarni ko‘rmaydi va retsept yoza olmaydi (bazada majburiy).
- **Huquqiy sahifalar:** `privacy.html`, `terms.html`.
- Server qismi: `supabase/functions/telegram` (Edge Function, `verify_jwt=false`), `supabase/migrations/0004_launch.sql`. Bot tokeni Supabase’da `TG_BOT_TOKEN` maxfiy o‘zgaruvchisida, boshqa maxfiy kalitlar `app_settings` jadvalida (faqat server o‘qiydi).

## Ilova tuzilishi

- **Bosh sahifa** har bir rol uchun (chorvador, veterinar, dorixona): salomlashuv, asosiy tugma, faol arizalar holati, epizootik ogohlantirish va barcha bo‘limlarga o‘tish tugmalari.
- Har bir bo‘lim o‘z manzilida ochiladi (`#home`, `#new`, `#myreq`, `#market`, `#herd`, `#shop`, `#fin`, `#stats`…), telefonning “orqaga” tugmasi bo‘limlar orasida ishlaydi.
- `sw.js` — service worker: ilova darhol ochiladi, internet uzilsa oxirgi nusxa ko‘rsatiladi; `/api` va ma’lumotlar bazasi keshlanmaydi.

## Jonli demo

`demo/index.html` — taqdimot uchun alohida demo: chorvador arizasi → AI triaj → veterinar va e-retsept → dorixonada band qilish → epizootik monitoring. Internetsiz ishlaydi, AI javobi demo rejimida. Bosh sahifadan (`/demo` yoki `#bosh`) barcha bo‘limlarga tugma orqali o‘tiladi, har bir ekranda orqaga qaytish tugmasi bor. Har bir sahifa o‘z manzili bilan ham ochiladi: `#ariza`, `#ai`, `#veterinar`, `#dorixona`, `#monitoring`. Boshqaruv: → keyingi qadam, H bosh sahifa, R qayta boshlash.

## Telefonda ilova sifatida

Sayt telefon ekraniga moslashgan va PWA sifatida o‘rnatiladi: brauzerda saytni oching → menyu → **Bosh ekranga qo‘shish** (Android: *Ilovani o‘rnatish*). Shundan so‘ng VetMind o‘z belgisi bilan, brauzer panelisiz, alohida ilova kabi ochiladi.

## Ishga tushirish

`index.html` Claude artefakti sifatida yozilgan: umumiy ma’lumotlar bazasi, AI triaj va ovozli kiritish shu muhitda ishlaydi. Oddiy brauzerda ochilsa, ilova **namuna rejimida** ishlaydi — barcha bo‘limlarni sinash mumkin, ma’lumotlar faqat shu oynada saqlanadi.

## OpenAI API kalitini ulash

Kalit **hech qachon** `index.html`, boshqa kod fayli yoki GitHub’ga yozilmaydi. U faqat serverda, `OPENAI_API_KEY` maxfiy o‘zgaruvchisida turadi. Brauzer AI so‘rovini saytning o‘z `api/triage.js` funksiyasiga yuboradi, kalitni esa faqat shu funksiya ko‘radi.

**Vercel’da (tavsiya etiladi):**

1. vercel.com → *Add New… → Project* → `VetMind` repozitoriysini import qiling → *Deploy*.
2. *Project → Settings → Environment Variables* → nomi `OPENAI_API_KEY`, qiymati — kalitingiz, *Sensitive* belgisini yoqing, *Production* va *Preview* muhitlarini tanlang → *Save*.
3. Ixtiyoriy: `OPENAI_MODEL` (standart `gpt-4o-mini`).
4. *Deployments* → oxirgi deploy → *Redeploy*. O‘zgaruvchilar faqat yangi deploydan keyin ishlaydi.

Terminal orqali ham bo‘ladi — kalit buyruq ichida yozilmaydi, uni CLI o‘zi so‘raydi:

```bash
vercel env add OPENAI_API_KEY production
```

**Kompyuterda sinash:** `.env.example` faylini `.env.local` nomi bilan nusxalang, kalitni shu faylga yozing (u `.gitignore`da, GitHub’ga tushmaydi) va `vercel dev` bilan ishga tushiring.

**Xavfsizlik:**

- OpenAI kabinetida (*Settings → Limits*) oylik xarajat chegarasini qo‘ying.
- Funksiya faqat shu saytning o‘z sahifalaridan kelgan so‘rovlarni qabul qiladi, matn va rasm hajmini cheklaydi, kalitni logga yozmaydi.
- Kalit tasodifan oshkor bo‘lsa, OpenAI kabinetida darhol o‘chirib, yangisini yarating.

Claude artefakti ichida AI triaj Claude orqali ishlaydi va kalit talab qilmaydi.

## Supabase: doimiy baza

Sxema va xavfsizlik qoidalari `supabase/migrations/0001_init.sql` faylida. Har bir foydalanuvchi faqat o‘ziga ruxsat etilgan ma’lumotni ko‘radi va o‘zgartiradi — bu bazaning o‘zida (row-level security) tekshiriladi.

1. Supabase’da yangi loyiha oching va *SQL Editor*da `0001_init.sql` ni bajaring (yoki `supabase db push`).
2. *Authentication → Sign In / Providers* → **Allow anonymous sign-ins** ni yoqing. Har bir qurilma avtomatik akkaunt oladi; keyin uni telefon raqami bilan bog‘lash mumkin.
3. *Project Settings → API*dan **Project URL** va **Publishable key**ni oling.
4. Vercel → *Settings → Environment Variables*: `SUPABASE_URL` va `SUPABASE_PUBLISHABLE_KEY` → *Redeploy*.
5. `0002_admin_invites.sql` ni ham bajaring. Admin bo‘lish: SQL Editor’da bir martalik kod yarating
   (bazaga faqat xeshi yoziladi, kod 24 soat amal qiladi):

```sql
insert into private.admin_invites (code_hash, expires_at)
values (encode(extensions.digest('VM-…sizning-uzun-kodingiz…', 'sha256'), 'hex'), now() + interval '24 hours');
```

   So‘ng saytda *Ko‘rsatkichlar* → **Admin bo‘lish** kartasiga shu kodni kiriting.

Publishable kalit ochiq bo‘lishi uchun mo‘ljallangan — ma’lumotlarni RLS himoya qiladi. `service_role` / secret kalitni hech qachon saytga yoki GitHub’ga qo‘ymang.

Ilova o‘zi qaysi bazaga ulanishini tanlaydi: Claude ichida — Claude bazasi, Supabase sozlangan saytda — Supabase, aks holda namuna rejimi.

## Keyingi bosqich

Telefon raqami orqali kirish (SMS), Click/Payme va xavfsiz to‘lov (escrow), Play Market va App Store’da chop etish, Smart Fermer bilan integratsiya.
