# VetMind (VETORA)

O‘zbekiston chorvachiligi uchun raqamli platforma: chorvador, veterinar va veterinariya dorixonasini bitta ilovada bog‘laydi. Asosiy zanjir: **sog‘liq → ishonch → savdo → moliya**.

## Tarkib

`index.html` — butun MVP bitta faylda (mobil veb-ilova: HTML, CSS va JavaScript).

## MVP imkoniyatlari

- **Chorvador:** ariza (alomatlar, ovoz, rasm), AI triaj, holat kuzatuvi, e-retsept bo‘yicha dorini dorixonadan band qilish, do‘kon (ozuqa, naslli urug‘, retseptsiz dorilar — savat va bron), raqamli hayvon pasporti va eslatmalar, chorva bozori, sug‘urta va kredit arizasi.
- **Veterinar:** tumandagi arizalarni qabul qilish, holatni yangilash, elektron retsept, VETORA Verified tekshiruvi (sertifikat).
- **Dorixona / ta’minotchi:** dori, ozuqa va genetika qoldig‘i va narxi, retsept va do‘kon buyurtmalari.
- **Epizootik ogohlantirish:** bir tumanda 72 soatda 3+ xo‘jalikdan bir xil alomat kelsa, chorvador va veterinarlarga signal.
- **Boshqaruv (egaga):** kredit va sug‘urta arizalarini ma’qullash yoki rad etish, e’lonlar moderatsiyasi.
- **Bildirishnoma belgilari:** yangi arizalar, takliflar va buyurtmalar soni menyuda.
- **Ko‘rsatkichlar:** arizalar, javob vaqti, dori, ozuqa va chorva savdosi aylanmasi, platforma daromadi (dori 10 %, ozuqa 4 %, savdo 2,5 %).

## Ishga tushirish

`index.html` Claude artefakti sifatida yozilgan: umumiy ma’lumotlar bazasi, AI triaj va ovozli kiritish shu muhitda ishlaydi. Oddiy brauzerda ochilsa, ilova **namuna rejimida** ishlaydi — barcha bo‘limlarni sinash mumkin, ma’lumotlar faqat shu oynada saqlanadi.

## Keyingi bosqich

Doimiy backend (masalan, Supabase), SMS orqali kirish, Click/Payme va xavfsiz to‘lov (escrow), Play Market va App Store’da chop etish, Smart Fermer bilan integratsiya.
