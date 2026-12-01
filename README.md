# VetMind (VETORA)

O‘zbekiston chorvachiligi uchun raqamli platforma: chorvador, veterinar va veterinariya dorixonasini bitta ilovada bog‘laydi. Asosiy zanjir: **sog‘liq → ishonch → savdo → moliya**.

## Tarkib

| Papka | Nima bor |
|---|---|
| `mvp/` | Ishlaydigan MVP — bitta HTML fayl (mobil veb-ilova) |
| `raqobat-tahlili/` | Analoglar bilan solishtiruv sahifasi |
| `taqdimot/` | Investorlar uchun taqdimot (PPTX va PDF, 2-versiya) |
| `scripts/build_deck.py` | Taqdimotni qayta yig‘uvchi skript (`python-pptx`) |

## MVP imkoniyatlari

- **Chorvador:** ariza (alomatlar, ovoz, rasm), AI triaj, holat kuzatuvi, e-retsept bo‘yicha dorini dorixonadan band qilish, raqamli hayvon pasporti va eslatmalar, chorva bozori, sug‘urta va kredit arizasi.
- **Veterinar:** tumandagi arizalarni qabul qilish, holatni yangilash, elektron retsept, VETORA Verified tekshiruvi (sertifikat).
- **Dorixona:** dori qoldig‘i va narxi, band qilingan buyurtmalar.
- **Ko‘rsatkichlar:** arizalar, javob vaqti, dori va chorva savdosi aylanmasi, platforma daromadi.

## Ishga tushirish

`mvp/index.html` Claude artefakti sifatida yozilgan: umumiy ma’lumotlar bazasi, AI triaj va ovozli kiritish shu muhitda ishlaydi. Oddiy brauzerda ochilsa, ilova **namuna rejimida** ishlaydi — barcha bo‘limlarni sinash mumkin, ma’lumotlar faqat shu oynada saqlanadi.

Taqdimotni qayta yig‘ish:

```bash
pip install python-pptx
python scripts/build_deck.py taqdimot/VETORA_investor_taqdimot_v2.pptx
```

## Keyingi bosqich

Doimiy backend (masalan, Supabase), SMS orqali kirish, Click/Payme va xavfsiz to‘lov (escrow), Play Market va App Store’da chop etish, Smart Fermer bilan integratsiya.

> Taqdimotdagi moliyaviy prognoz va bozor hajmlari — jamoa farazlari; pilot natijalari bo‘yicha qayta hisoblanadi.
