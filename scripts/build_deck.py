from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
import sys

def C(h): return RGBColor.from_string(h)
FOREST = C("0D241D"); DEEP = C("143A2E"); EMER = C("1F6F54"); MINT = C("9FD3BC")
GOLD = C("C9A24B"); GOLDL = C("E6CF95"); CREAM = C("F7F3EA"); PAPER = C("FFFFFF")
INK = C("13221C"); MUTED = C("5B6B64"); LINE = C("E3DCCB"); RED = C("B5523B")
HEAD = "Georgia"; BODY = "Arial"

prs = Presentation()
prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
BL = prs.slide_layouts[6]
N = [0]

def bg(s, color):
    f = s.background.fill; f.solid(); f.fore_color.rgb = color

def box(s, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE, lw=1):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None: sh.fill.background()
    else: sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None: sh.line.fill.background()
    else: sh.line.color.rgb = line; sh.line.width = Pt(lw)
    sh.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE: sh.adjustments[0] = 0.08
    return sh

def txt(s, x, y, w, h, text, size=14, color=INK, bold=False, font=BODY, align=PP_ALIGN.LEFT,
        anchor=MSO_ANCHOR.TOP, spacing=1.12, italic=False):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = text if isinstance(text, list) else [text]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.line_spacing = spacing
        runs = ln if isinstance(ln, list) else [(ln, {})]
        for r in runs:
            if isinstance(r, str): r = (r, {})
            run = p.add_run(); run.text = r[0]; o = r[1]
            run.font.size = Pt(o.get("size", size)); run.font.bold = o.get("bold", bold)
            run.font.italic = italic
            run.font.color.rgb = o.get("color", color); run.font.name = o.get("font", font)
    return tb

def new(dark=False):
    s = prs.slides.add_slide(BL); N[0] += 1
    bg(s, FOREST if dark else CREAM)
    return s

def header(s, kicker, title, dark=False):
    txt(s, 0.75, 0.55, 9, 0.3, kicker.upper(), 11, GOLD, True)
    txt(s, 0.75, 0.88, 11.8, 0.9, title, 28, CREAM if dark else INK, False, HEAD)
    # footer
    txt(s, 0.75, 7.0, 4, 0.25, "VETORA", 9, GOLD, True)
    txt(s, 11.6, 7.0, 1, 0.25, f"{N[0]:02d}", 9, MINT if dark else MUTED, False, BODY, PP_ALIGN.RIGHT)

def card(s, x, y, w, h, fill=PAPER, line=LINE):
    return box(s, x, y, w, h, fill, line, MSO_SHAPE.ROUNDED_RECTANGLE, 0.75)

def num_badge(s, x, y, n, fill=FOREST, color=GOLDL, d=0.46):
    b = box(s, x, y, d, d, fill, None, MSO_SHAPE.OVAL)
    txt(s, x, y, d, d, n, 12, color, True, BODY, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)

def bullets(s, x, y, w, items, size=13, color=INK, mark=GOLD, gap=0.42):
    for i, it in enumerate(items):
        box(s, x, y + i*gap + 0.08, 0.09, 0.09, mark, None, MSO_SHAPE.OVAL)
        txt(s, x + 0.25, y + i*gap, w - 0.25, gap, it, size, color)

s = new(True)
box(s, 8.2, 0, 5.133, 7.5, DEEP)
for i, r in enumerate([3.6, 2.7, 1.8]):
    box(s, 10.75 - r/2, 3.75 - r/2, r, r, None, GOLD if i == 0 else EMER, MSO_SHAPE.OVAL, 1)
box(s, 10.75 - 0.55, 3.75 - 0.55, 1.1, 1.1, GOLD, None, MSO_SHAPE.OVAL)
txt(s, 10.2, 3.2, 1.1, 1.1, "V", 40, FOREST, False, HEAD, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
for (x, y) in [(9.0, 1.4), (12.3, 2.1), (8.9, 5.9), (12.4, 6.2), (11.9, 1.0)]:
    box(s, x, y, 0.12, 0.12, MINT, None, MSO_SHAPE.OVAL)
txt(s, 0.85, 0.8, 7, 0.3, "AGROTECH · MARKETPLACE · FINTECH", 11, GOLD, True)
txt(s, 0.85, 2.0, 7.2, 1.3, "VETORA", 72, CREAM, False, HEAD)
box(s, 0.9, 3.35, 0.9, 0.05, GOLD)
txt(s, 0.85, 3.65, 7.0, 1.4, "Chorva salomatligidan savdo va moliyagacha — O‘zbekiston chorvachiligining raqamli infratuzilmasi.", 18, CREAM, spacing=1.25)
txt(s, 0.85, 5.6, 7, 0.3, "Investorlar uchun taqdimot · 2-versiya · Dekabr 2026", 12, MINT)
txt(s, 0.85, 5.95, 7, 0.3, "[Muallif / jamoa nomi]", 12, GOLDL)

# ---------- 2. PROBLEM ----------
s = new()
header(s, "Muammo", "Chorvador milliardlab so‘m yo‘qotadi — tizim yo‘q")
stats = [("≈12 mln", "bosh qoramol", "2025 qishlov rejasi 14,5 mln; ro‘yxat 2,1 mln kam topdi"),
         ("≈23 mln", "bosh qo‘y va echki", "Respublika bo‘yicha, 2025-yil"),
         ("290,7 mlrd", "so‘m — veterinariya xizmatlari", "2025 yil 10 oyida, +19 % o‘sish")]
for i, (a, b, c) in enumerate(stats):
    x = 0.75 + i*4.0
    card(s, x, 2.0, 3.75, 2.05)
    txt(s, x+0.3, 2.2, 3.3, 0.8, a, 36, EMER, False, HEAD)
    txt(s, x+0.3, 2.95, 3.3, 0.4, b, 14, INK, True)
    txt(s, x+0.3, 3.35, 3.3, 0.6, c, 11, MUTED)
pains = [("Veterinar topilmaydi", "Tanish-bilish orqali qo‘ng‘iroq; kelish vaqti noma’lum — soatlar yo‘qoladi."),
         ("Dori qidirish — sarson", "Retseptdagi dori uchun tumandagi dorixonalarni birma-bir aylanish."),
         ("Hayvon tarixi yo‘q", "Emlash, urug‘lantirish, davolash qog‘ozda yoki umuman yozilmaydi."),
         ("Moliyaviy himoya yo‘q", "Sug‘urta va kredit olish uchun chorva haqida ishonchli ma’lumot yo‘q.")]
for i, (a, b) in enumerate(pains):
    x = 0.75 + (i % 2)*6.0; y = 4.4 + (i // 2)*1.15
    box(s, x, y+0.05, 0.06, 0.8, RED)
    txt(s, x+0.25, y, 5.5, 0.35, a, 15, INK, True)
    txt(s, x+0.25, y+0.38, 5.5, 0.6, b, 12, MUTED)
txt(s, 0.75, 6.72, 11.8, 0.25, "Manbalar: vetgov.uz (2025), qishloq xo‘jaligi ro‘yxati (trend.az), Statistika agentligi (zamin.uz). Raqamlar siat.stat.uz bo‘yicha yangilab turilishi kerak.", 9, MUTED, italic=True)


s = new(True)
header(s, "Bozor imkoniyati", "Pul savdo va moliyada — vet esa kirish eshigi", True)
flows = [("Chorva savdosi", 35.4, "≈ 35 trln", "qoramol 12 mln × 15 % × 12 mln + qo‘y-echki 23 mln × 30 % × 2 mln so‘m"),
         ("Ozuqa va kiritmalar", 10, "≈ 10 trln", "jamoa farazi: sotib olinadigan ozuqa, qo‘shimchalar, genetika"),
         ("Kredit va sug‘urta", 4, "≈ 4 trln", "jamoa farazi: chorvaga kredit va polislar"),
         ("Vet xizmat va dori", 1.15, "≈ 1,2 trln", "xizmatlar 0,35 trln (statistika, 2025) + dori (faraz)")]
mx = 35.4
for i, (a, v, lab, note) in enumerate(flows):
    y = 2.05 + i*1.1
    txt(s, 0.75, y, 3.0, 0.4, a, 15, CREAM, True)
    txt(s, 0.75, y+0.38, 3.0, 0.6, note, 9.5, MINT)
    w = max(0.12, 6.4 * v / mx)
    box(s, 3.95, y+0.05, 6.4, 0.42, DEEP)
    box(s, 3.95, y+0.05, w, 0.42, GOLD if i == 0 else (EMER if i < 3 else MINT))
    txt(s, 10.55, y, 2.1, 0.5, lab, 20, GOLDL if i == 0 else CREAM, False, HEAD)
card(s, 0.75, 6.05, 11.85, 0.7, DEEP, None)
txt(s, 1.05, 6.1, 11.3, 0.6, [[("Xulosa: ", {"bold": True, "color": GOLD}), ("raqobatchilar eng kichik oqim — vet xizmati uchun kurashadi. VETORA undan bepul kirish eshigi sifatida foydalanib, 30 barobar katta savdo va moliya oqimlarini oladi.", {"color": CREAM})]], 12.5, CREAM, anchor=MSO_ANCHOR.MIDDLE)

s = new()
header(s, "Strategiya", "VETORA maxovigi: sog‘liq → ishonch → savdo → moliya")
nodes = [("1 · Sog‘liq", "Bepul vet chaqiruvi, AI triaj, raqamli pasport — fermer kiradi", 0.75, 1.95, FOREST),
         ("2 · Ishonch", "VETORA Verified: vet tasdiqlagan hayvon — ma’lumot aktivga aylanadi", 4.05, 1.95, EMER),
         ("4 · Moliya", "Verified hayvon — garov: kredit, arzon sug‘urta, muddatli to‘lov", 0.75, 4.35, GOLD),
         ("3 · Savdo", "Chorva bozori, dori va ozuqa — har bitimdan komissiya", 4.05, 4.35, DEEP)]
for t_, d_, x, y, col in nodes:
    card(s, x, y, 3.05, 2.1, col, None)
    dark = col != GOLD
    txt(s, x+0.25, y+0.2, 2.6, 0.45, t_, 18, GOLD if dark else FOREST, False, HEAD)
    txt(s, x+0.25, y+0.75, 2.6, 1.3, d_, 12, CREAM if dark else FOREST, spacing=1.2)
for (x, y, a) in [(3.82, 2.8, "→"), (5.4, 4.07, "↓"), (3.82, 5.2, "←"), (1.95, 4.07, "↑")]:
    txt(s, x, y, 0.3, 0.3, a, 18, GOLD, True, BODY, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
txt(s, 7.6, 1.95, 5, 0.4, "Nega bu analoglardan kuchli", 13, GOLD, True)
pts = [("Smart Fermer", "bepul xizmat beradi, lekin savdo va moliya qilmaydi"),
       ("Animall", "savdo qiladi, lekin sog‘liq ma’lumotisiz — ishonch yo‘q"),
       ("Verdant", "vet chaqiradi, lekin keyingi tranzaksiyani olmaydi"),
       ("Banklar", "chorvaga kredit berishga qo‘rqadi — garovni tekshira olmaydi")]
for i, (a, b) in enumerate(pts):
    y = 2.45 + i*0.78
    txt(s, 7.6, y, 5, 0.3, a, 13, INK, True)
    txt(s, 7.6, y+0.3, 5, 0.45, b, 12, MUTED)
card(s, 7.6, 5.65, 5.0, 0.85, FOREST, None)
txt(s, 7.85, 5.7, 4.6, 0.75, "VETORA zanjirni yopadi: har bir aylanish ma’lumotni boyitadi, ma’lumot esa keyingi bitimni arzonlashtiradi.", 12, CREAM, anchor=MSO_ANCHOR.MIDDLE, spacing=1.2)

s = new()
header(s, "Mahsulot", "Oltita modul — bitta ilova, bitta hayvon pasporti")
mods = [("VetNow", "Bepul kirish eshigi", "15 daqiqada vet, AI triaj, kuzatuv, video maslahat. Fermer uchun 0 so‘m."),
        ("VETORA Verified", "Ishonch qatlami", "Vet fermada tekshiradi: birka, emlash, sog‘liq, vazn → raqamli sertifikat."),
        ("Chorva bozori", "Eng katta oqim", "Verified e’lonlar, xavfsiz to‘lov (escrow), mol tashish. Bitimdan 2,5 %."),
        ("VetPharm", "Retsept → dorixona", "E-retsept dorixona qoldig‘iga ulanadi: bron, to‘lov, yetkazish. 10 %."),
        ("AgroMarket", "Ozuqa va genetika", "Ozuqa, qo‘shimcha, naslli urug‘ — ulgurji narxda. 4 % komissiya."),
        ("VetFin", "Moliya", "Hamkor bank va sug‘urta orqali: kredit, polis, muddatli to‘lov.")]
for i, (a, b, c) in enumerate(mods):
    x = 0.75 + (i % 3)*4.0; y = 2.0 + (i // 3)*2.35
    dark = i in (1, 2)
    card(s, x, y, 3.75, 2.1, FOREST if dark else PAPER, None if dark else LINE)
    txt(s, x+0.3, y+0.25, 3.2, 0.45, a, 21, GOLD if dark else EMER, False, HEAD)
    txt(s, x+0.3, y+0.75, 3.2, 0.35, b, 13, CREAM if dark else INK, True)
    txt(s, x+0.3, y+1.15, 3.2, 0.9, c, 11, MINT if dark else MUTED)
txt(s, 0.75, 6.72, 11.8, 0.25, "To‘q kartalar — hech bir analogda yo‘q bo‘lgan ishonch + savdo qatlami. MVP’da ishlaydi.", 10, MUTED, italic=True)

# ---------- 5. HOW IT WORKS ----------
s = new()
header(s, "Mijoz yo‘li", "Arizadan to‘lovgacha — bitta oqim, besh qadam")
steps = [("Ariza", "Ovozli xabar yoki 3 bosish: hayvon, alomat, rasm, GPS"),
         ("AI triaj", "Shoshilinchlik darajasi va xavfsiz birinchi qadamlar"),
         ("Veterinar", "Eng yaqin bo‘sh vet qabul qiladi; real vaqtda kuzatuv"),
         ("Retsept", "Elektron retsept → qoldig‘i bor dorixonalar narxi bilan"),
         ("To‘lov", "Click / Payme / Uzum; dori yetkazib beriladi")]
for i, (a, b) in enumerate(steps):
    x = 0.75 + i*2.45
    if i < 4: box(s, x+0.7, 2.53, 2.45, 0.03, GOLD)
    num_badge(s, x+0.25, 2.3, f"{i+1:02d}", FOREST if i != 4 else GOLD, GOLDL if i != 4 else FOREST, 0.5)
    txt(s, x+0.0, 3.05, 2.25, 0.4, a, 17, INK, True)
    txt(s, x+0.0, 3.5, 2.2, 1.0, b, 12, MUTED)
card(s, 0.75, 4.9, 11.85, 1.55, FOREST, None)
kp = [("15–30 daq", "veterinar yetib kelish maqsadi"), ("0 so‘m", "fermer uchun ro‘yxatdan o‘tish"),
      ("Offline", "sekin internet va SMS rejimi"), ("O‘zbekcha ovoz", "savodxonlik to‘sig‘i yo‘q")]
for i, (a, b) in enumerate(kp):
    x = 1.1 + i*2.9
    txt(s, x, 5.15, 2.7, 0.55, a, 24, GOLD, False, HEAD)
    txt(s, x, 5.75, 2.7, 0.5, b, 12, MINT)


# ---------- 6. AI ----------
s = new(True)
header(s, "Kuchli funksiya · AI", "O‘zbek tilidagi AI-veterinar yordamchisi", True)
card(s, 0.75, 2.0, 5.6, 4.45, DEEP, None)
txt(s, 1.1, 2.25, 5, 0.4, "Qanday ishlaydi", 13, GOLD, True)
bullets(s, 1.1, 2.75, 5.0, ["Fermer o‘zbekcha gapiradi — AI matnga aylantiradi",
                            "Hayvon rasmi/videosi bo‘yicha alomatlarni tahlil qiladi",
                            "3 daraja: shoshilinch · bugun ichida · kuzatish",
                            "Vet kelguncha xavfsiz birinchi yordam ko‘rsatmasi",
                            "Vet uchun tayyor anamnez — ko‘rik 2 barobar tez",
                            "Tashxis va dori buyurish — faqat veterinarda"], 13, CREAM, GOLD, 0.58)
for i, (a, b) in enumerate([("Retention", "Bepul AI har kuni ishlatiladi — fermer ilovada qoladi"),
                            ("Konversiya", "“Shoshilinch” triaj pullik chaqiruv yoki videoga o‘tadi"),
                            ("Data moat", "Har bir holat — raqobatchi takrorlay olmaydigan ma’lumot")]):
    y = 2.0 + i*1.52
    box(s, 6.75, y, 0.06, 1.25, GOLD)
    txt(s, 7.05, y, 5.5, 0.45, a, 20, GOLDL, False, HEAD)
    txt(s, 7.05, y+0.5, 5.5, 0.7, b, 13, MINT)


s = new()
header(s, "Kuchli funksiya", "Verified + bozor: 1 sigir = 25 ta dori buyurtmasi")
card(s, 0.75, 2.0, 5.85, 4.45, FOREST, None)
txt(s, 1.1, 2.25, 5, 0.45, "VETORA Verified", 22, GOLD, False, HEAD)
steps = ["Sotuvchi ilovada tekshiruv so‘raydi", "Tumandagi vet fermaga keladi (30–60 daqiqa)",
         "Birka, emlash, sog‘liq belgilari, vazn tekshiriladi", "Raqamli sertifikat e’longa va pasportga yoziladi"]
for i, st in enumerate(steps):
    y = 2.9 + i*0.62
    num_badge(s, 1.1, y, str(i+1), GOLD, FOREST, 0.38)
    txt(s, 1.65, y+0.02, 4.7, 0.4, st, 12.5, CREAM)
box(s, 1.1, 5.45, 5.15, 0.01, EMER)
txt(s, 1.1, 5.6, 5.2, 0.7, [[("25 000 so‘m", {"bold": True, "color": GOLDL, "size": 16}), ("  har tekshiruv · 60 % vetga, 40 % platformaga", {"color": MINT})]], 12, CREAM)
txt(s, 7.0, 2.0, 5.6, 0.45, "Chorva bozori", 22, EMER, False, HEAD)
rows = [("E’lon", "bepul; Verified e’lon tepada"), ("Xavfsiz to‘lov", "pul hayvon topshirilguncha ushlanadi"),
        ("Komissiya", "2,5 % bitim summasidan"), ("Qo‘shimcha", "mol tashish, ko‘tarish, so‘yish xizmati")]
for i, (a, b) in enumerate(rows):
    y = 2.6 + i*0.62
    txt(s, 7.0, y, 1.9, 0.4, a, 13, INK, True)
    txt(s, 8.9, y, 3.7, 0.5, b, 12.5, MUTED)
card(s, 7.0, 5.15, 5.6, 1.3, GOLD, None)
txt(s, 7.3, 5.25, 5.1, 0.5, "12 mln so‘mlik sigir × 2,5 % = 300 000 so‘m", 15, FOREST, True)
txt(s, 7.3, 5.75, 5.1, 0.6, "Bu ≈ 25 ta dori buyurtmasi komissiyasiga teng. Verified hayvon tezroq va qimmatroq sotiladi — sotuvchi tekshiruv uchun o‘zi to‘laydi.", 11.5, FOREST)

# ---------- 7. MARKETPLACE ----------
s = new()
header(s, "Kuchli funksiya · VetPharm", "VetPharm: retsept → qoldiq → to‘lov → yetkazib berish")
card(s, 0.75, 2.0, 6.2, 4.45)
txt(s, 1.05, 2.2, 5.6, 0.4, "Retsept bo‘yicha mavjudlik", 13, MUTED, True)
rows = [("Ivermektin 1 %, 50 ml", "Agro-Vet dorixona · 1,2 km", "42 000", EMER, "Bor"),
        ("Oksitetratsiklin 20 %", "Shifo-Vet · 3,8 km", "58 000", GOLD, "Kam"),
        ("Vitamin AD3E, 100 ml", "Chorva Dori · 5,1 km", "35 000", EMER, "Bor"),
        ("Meloksikam 2 %", "—", "—", RED, "Yo‘q")]
for i, (a, b, p, col, st) in enumerate(rows):
    y = 2.75 + i*0.82
    box(s, 1.05, y+0.72, 5.6, 0.01, LINE)
    txt(s, 1.05, y, 3.6, 0.35, a, 13, INK, True)
    txt(s, 1.05, y+0.36, 3.6, 0.3, b, 11, MUTED)
    txt(s, 4.3, y+0.1, 1.2, 0.35, p, 13, INK, False, BODY, PP_ALIGN.RIGHT)
    pill = box(s, 5.65, y+0.1, 0.95, 0.32, col, None, MSO_SHAPE.ROUNDED_RECTANGLE)
    txt(s, 5.65, y+0.1, 0.95, 0.32, st, 10, PAPER, True, BODY, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
txt(s, 1.05, 6.05, 5.6, 0.3, "Ekran namunasi · narxlar shartli", 9, MUTED, italic=True)
txt(s, 7.4, 2.0, 5.2, 0.4, "Nega bu daromad dvigateli", 13, GOLD, True)
for i, (a, b) in enumerate([("10 %", "har bir dori buyurtmasidan komissiya (GMV)"),
                            ("3×", "dorixona uchun aniq, oldindan to‘langan talab"),
                            ("Kuryer", "dori yetkazib berish — qo‘shimcha to‘lov"),
                            ("Reklama", "ishlab chiqaruvchilar uchun “tavsiya etilgan” joy")]):
    y = 2.5 + i*1.0
    txt(s, 7.4, y, 1.9, 0.6, a, 26, EMER, False, HEAD)
    txt(s, 9.4, y+0.08, 3.2, 0.8, b, 13, INK)


s = new(True)
header(s, "Moliya qatlami", "Verified hayvon — garov: VetFin", True)
fin = [("Kredit", "Hamkor bank chorva sotib olish, ozuqa va ferma uchun kredit beradi. Verified pasport va monitoring — garovni tekshirish muammosini yechadi.", "Originatsiya: 2 % kredit summasidan"),
       ("Sug‘urta", "Emlangan, tekshirilgan hayvon — past risk. Fermer 20 % arzon polis oladi, sug‘urtachi ishonchli ma’lumot oladi.", "Agent komissiyasi: 15 % mukofotdan"),
       ("Muddatli to‘lov", "Dori va ozuqa hozir, to‘lov sut yoki mol puli tushganda. Kombinat to‘lovidan avtomatik ushlanadi.", "Marja: 3–5 % + hamkor bank ulushi")]
for i, (a, b, c) in enumerate(fin):
    x = 0.75 + i*4.0
    card(s, x, 2.0, 3.75, 3.9, DEEP, None)
    txt(s, x+0.3, 2.25, 3.2, 0.5, a, 20, GOLD, False, HEAD)
    txt(s, x+0.3, 2.9, 3.2, 2.0, b, 12.5, CREAM, spacing=1.3)
    box(s, x+0.3, 4.95, 3.15, 0.01, EMER)
    txt(s, x+0.3, 5.1, 3.2, 0.6, c, 12, MINT, True)
txt(s, 0.75, 6.25, 11.8, 0.5, "VETORA o‘zi kredit bermaydi va sug‘urta qilmaydi: litsenziyali bank va sug‘urta kompaniyalarining agenti sifatida ishlaydi — balans riski yo‘q.", 12, MINT, italic=True)

s = new()
header(s, "Katta mijozlar", "Davlat, kombinatlar va farma — B2G va B2B2C")
cards = [("Davlat", ["Smart Fermer bilan integratsiya: identifikatsiya va subsidiya — davlatda, tijorat — VETORA’da",
                      "Davlat dasturi bo‘yicha xonadonlarga beriladigan chorvani monitoring qilish",
                      "Epizootik xarita va emlash kampaniyalari"], "Har bosh uchun yillik to‘lov / shartnoma"),
         ("Sut va go‘sht kombinatlari", ["Yetkazib beruvchi fermerlar podasi uchun yillik sog‘liq paketi",
                      "Sut sifati va xom ashyo barqarorligi",
                      "To‘lovni fermer o‘rniga kombinat qiladi (Airvet modeli)"], "Yillik B2B2C shartnoma"),
         ("Farma va ozuqa", ["Hudud va mavsum bo‘yicha talab tahlili",
                      "Vetlar orqali yangi preparatlarni tanishtirish",
                      "AgroMarket’da tavsiya etilgan joy"], "Obuna + reklama")]
for i, (a, items, c) in enumerate(cards):
    x = 0.75 + i*4.0
    card(s, x, 2.0, 3.75, 4.45)
    txt(s, x+0.3, 2.2, 3.2, 0.7, a, 17, EMER, False, HEAD)
    bullets(s, x+0.3, 3.0, 3.2, items, 11.5, INK, GOLD, 0.78)
    box(s, x+0.3, 5.5, 3.15, 0.01, LINE)
    txt(s, x+0.3, 5.65, 3.2, 0.5, c, 12, EMER, True)

s = new()
header(s, "Biznes model", "10 ta daromad oqimi — 3-yilda 98 mlrd so‘m")
hdr = ["Oqim", "Stavka", "3-yil hajmi", "Daromad", "Ulush"]
data = [("Dori marketpleysi (VetPharm)", "10 %", "GMV 180 mlrd", "18,0", "18 %"),
        ("Chorva bozori + e’lonlar", "2,5 %", "GMV 320 mlrd", "10,0", "10 %"),
        ("AgroMarket (ozuqa, genetika)", "4 %", "GMV 250 mlrd", "10,0", "10 %"),
        ("VETORA Verified", "10 000 so‘m ulush", "600 ming tekshiruv", "6,0", "6 %"),
        ("VetFin: kredit + sug‘urta", "2 % / 15 %", "300 + 60 mlrd", "15,0", "15 %"),
        ("Obunalar (Vet, Dorixona, HerdOS)", "oylik", "3 000 vet, 1 200 dorixona", "17,0", "17 %"),
        ("Davlat monitoringi (B2G)", "bosh boshiga", "400 ming bosh", "8,0", "8 %"),
        ("Kombinatlar (B2B2C)", "yillik paket", "40 shartnoma", "6,0", "6 %"),
        ("Farma tahlil va reklama", "obuna", "—", "5,0", "5 %"),
        ("Video maslahat va chaqiruv", "20–25 %", "—", "3,0", "3 %")]
cw = [4.1, 2.0, 2.65, 1.55, 1.55]; x0 = 0.75; y0 = 1.8; rh = 0.41
box(s, x0, y0, sum(cw), 0.45, FOREST)
xx = x0
for k, h_ in enumerate(hdr):
    txt(s, xx+0.15, y0, cw[k]-0.25, 0.45, h_ + (", mlrd" if k == 3 else ""), 11, GOLDL, True, BODY, PP_ALIGN.RIGHT if k >= 3 else PP_ALIGN.LEFT, MSO_ANCHOR.MIDDLE); xx += cw[k]
for r, row in enumerate(data):
    y = y0 + 0.45 + r*rh
    box(s, x0, y, sum(cw), rh, PAPER if r % 2 == 0 else CREAM, None)
    xx = x0
    for k, v in enumerate(row):
        txt(s, xx+0.15, y, cw[k]-0.25, rh, v, 11.5, EMER if k == 4 else INK, k in (0, 3, 4), BODY, PP_ALIGN.RIGHT if k >= 3 else PP_ALIGN.LEFT, MSO_ANCHOR.MIDDLE); xx += cw[k]
y = y0 + 0.45 + len(data)*rh
box(s, x0, y, sum(cw), 0.45, GOLD, None)
txt(s, x0+0.15, y, 6, 0.45, "Jami · GMV ≈ 1 trln so‘m (≈ $84 mln)", 12, FOREST, True, BODY, PP_ALIGN.LEFT, MSO_ANCHOR.MIDDLE)
txt(s, x0+cw[0]+cw[1]+cw[2]+0.15, y, cw[3]-0.25, 0.45, "98,0", 12, FOREST, True, BODY, PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE)
txt(s, x0+sum(cw[:4])+0.15, y, cw[4]-0.25, 0.45, "100 %", 12, FOREST, True, BODY, PP_ALIGN.RIGHT, MSO_ANCHOR.MIDDLE)

s = new()
header(s, "Unit-ekonomika", "Bitta fermer platformaga yiliga 0,5–1,6 mln so‘m olib keladi")
card(s, 0.75, 2.0, 6.0, 4.45)
txt(s, 1.05, 2.2, 5.4, 0.4, "Faol fermer (10 bosh qoramol), yillik", 13, MUTED, True)
ue = [("Dori: 1,2 mln GMV × 10 %", "120 000"), ("Ozuqa: 8 mln GMV × 4 %", "320 000"),
      ("Savdo: 2 bosh × 12 mln × 2,5 %", "600 000"), ("Sug‘urta: 3,6 mln mukofot × 15 %", "540 000"),
      ("Verified: 2 tekshiruv × 10 000", "20 000")]
for i, (a, b) in enumerate(ue):
    y = 2.7 + i*0.5
    txt(s, 1.05, y, 4.0, 0.4, a, 12.5, INK)
    txt(s, 4.9, y, 1.55, 0.4, b, 12.5, INK, True, BODY, PP_ALIGN.RIGHT)
    box(s, 1.05, y+0.43, 5.4, 0.01, LINE)
txt(s, 1.05, 5.3, 3.5, 0.45, "Jami (to‘liq faol)", 14, EMER, True)
txt(s, 4.2, 5.25, 2.25, 0.5, "≈ 1,6 mln", 20, EMER, False, HEAD, PP_ALIGN.RIGHT)
txt(s, 1.05, 5.8, 5.4, 0.5, "O‘rtacha fermer (30 % faollik) ≈ 480 000 so‘m / yil", 12, MUTED)
kp = [("≈ 100 000 so‘m", "fermer jalb qilish narxi (CAC) — vet-agentlar orqali"),
      ("≈ 860 000 so‘m", "LTV: 3 yil × 60 % marja × 480 000"),
      ("≈ 8,6×", "LTV / CAC — o‘rtacha fermer bo‘yicha"),
      ("+3,5 mln so‘m / oy", "vet uchun qo‘shimcha daromad: chaqiruv + tekshiruv")]
for i, (a, b) in enumerate(kp):
    y = 2.0 + i*1.13
    card(s, 7.1, y, 5.5, 1.0, FOREST if i == 2 else PAPER, None if i == 2 else LINE)
    dk = i == 2
    txt(s, 7.4, y+0.1, 5, 0.45, a, 19, GOLD if dk else EMER, False, HEAD)
    txt(s, 7.4, y+0.55, 5, 0.4, b, 11.5, MINT if dk else MUTED)
txt(s, 0.75, 6.65, 11.8, 0.3, "Faraz va maqsadli ko‘rsatkichlar; pilot (Oltinsoy) natijalari bo‘yicha qayta hisoblanadi.", 9.5, MUTED, italic=True)

s = new()
header(s, "Moliyaviy prognoz", "3 yilda 98 mlrd so‘m daromad va 1 trln so‘m aylanma")
from pptx.enum.chart import XL_LEGEND_POSITION
cd = CategoryChartData(); cd.categories = ["1-yil", "2-yil", "3-yil"]
cd.add_series("Tranzaksiyalar (dori, bozor, ozuqa, Verified)", (0.75, 8.65, 44.0))
cd.add_series("Obunalar", (0.37, 3.95, 17.0))
cd.add_series("Moliya, B2G, B2B2C, boshqa", (0.1, 5.05, 37.0))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED, Inches(0.75), Inches(1.9), Inches(6.8), Inches(4.6), cd)
ch = gf.chart; ch.has_legend = True; ch.legend.include_in_layout = False
ch.legend.position = XL_LEGEND_POSITION.BOTTOM
ch.legend.font.size = Pt(10); ch.legend.font.color.rgb = MUTED
ch.plots[0].gap_width = 70
for ser, col in zip(ch.series, [EMER, GOLD, FOREST]):
    ser.format.fill.solid(); ser.format.fill.fore_color.rgb = col
va = ch.value_axis; va.has_major_gridlines = True
va.major_gridlines.format.line.color.rgb = LINE; va.format.line.fill.background()
va.tick_labels.font.size = Pt(10); va.tick_labels.font.color.rgb = MUTED
ch.category_axis.tick_labels.font.size = Pt(12); ch.category_axis.format.line.color.rgb = LINE
txt(s, 0.75, 6.55, 6.8, 0.3, "mlrd so‘m · 1 USD ≈ 11 900 so‘m", 10, MUTED, italic=True)
kp = [("1-yil", "1,2 mlrd so‘m", "≈ $100 ming", "Oltinsoy → Surxondaryo · 8 ming fermer"),
      ("2-yil", "17,7 mlrd so‘m", "≈ $1,5 mln", "4 viloyat · bozor va moliya ishga tushadi"),
      ("3-yil", "98 mlrd so‘m", "≈ $8,2 mln", "14 hudud · GMV ≈ 1 trln so‘m")]
for i, (a, b, c, d) in enumerate(kp):
    y = 1.95 + i*1.5
    card(s, 7.95, y, 4.65, 1.3, FOREST if i == 2 else PAPER, None if i == 2 else LINE)
    dk = i == 2
    txt(s, 8.25, y+0.15, 1.2, 0.3, a, 11, GOLD, True)
    txt(s, 8.25, y+0.42, 2.6, 0.45, b, 20, CREAM if dk else INK, False, HEAD)
    txt(s, 10.9, y+0.47, 1.5, 0.4, c, 13, GOLDL if dk else EMER, True, BODY, PP_ALIGN.RIGHT)
    txt(s, 8.25, y+0.9, 4.2, 0.3, d, 10.5, MINT if dk else MUTED)
txt(s, 7.95, 6.45, 4.65, 0.4, "Oldingi versiyada 3-yil: 61,5 mlrd. O‘sish — savdo va moliya qatlamidan.", 9.5, MUTED, italic=True)

# ---------- 12. MOAT / COMPETITION ----------
s = new()
header(s, "Raqobat tahlili", "Analoglar: kim nimani qiladi — va bo‘sh joy qayerda")
cols = ["", "Smart Fermer\nUZ · davlat", "VetMobile\nKZ · davlat", "Verdant Impact\nHindiston", "Animall\nHindiston", "VETORA"]
feat = ["Veterinar chaqiruvi", "Retsept ↔ dorixona qoldig‘i va bron", "AI maslahat / triaj",
        "Raqamli hayvon pasporti", "Vet tasdiqlagan savdo (Verified)", "Kredit / sug‘urta / subsidiya", "Chorva savdosi (bozor)"]
m = [["E", "—", "●", "◐", "●"], ["—", "—", "—", "—", "●"], ["E", "—", "—", "—", "●"],
     ["E", "●", "—", "—", "●"], ["—", "—", "—", "—", "●"], ["E", "—", "—", "—", "●"], ["—", "—", "—", "●", "●"]]
cw = [3.6, 1.65, 1.65, 1.65, 1.65, 1.65]; y0 = 1.85; rh = 0.5
xx = 0.75
for k, h_ in enumerate(cols):
    if k == 5: box(s, xx, y0, cw[k], 0.7 + len(feat)*rh, FOREST, None)
    txt(s, xx+0.05, y0, cw[k]-0.1, 0.7, h_.split("\n"), 11, GOLD if k == 5 else INK, True, BODY, PP_ALIGN.CENTER if k else PP_ALIGN.LEFT, MSO_ANCHOR.MIDDLE)
    xx += cw[k]
SYM = {"●": ("●", EMER, 14), "◐": ("qisman", EMER, 10), "—": ("—", LINE, 12), "E": ("e’lon", GOLD, 10), "R": ("reja", GOLD, 10)}
for r, f in enumerate(feat):
    y = y0 + 0.7 + r*rh
    box(s, 0.75, y, sum(cw[:5]), 0.01, LINE)
    txt(s, 0.85, y, cw[0], rh, f, 12.5, INK, False, BODY, PP_ALIGN.LEFT, MSO_ANCHOR.MIDDLE)
    xx = 0.75 + cw[0]
    for k in range(5):
        sy, col, sz = SYM[m[r][k]]
        if k == 4 and sy == "●": col = GOLD
        txt(s, xx, y, cw[k+1], rh, sy, sz, col, True, BODY, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
        xx += cw[k+1]
txt(s, 0.75, 6.1, 11.8, 0.3, "● bor   qisman — cheklangan   e’lon — avgust 2026 da taqdim etilgan, ishga tushgani tasdiqlanmagan   — topilmadi", 10, MUTED)
txt(s, 0.75, 6.42, 11.8, 0.6, [[("Pozitsiya: ", {"bold": True, "color": EMER}), ("davlat platformasi bilan raqobatlashmaymiz — uning ustiga tijorat qatlami quramiz: dorixona marketpleysi, xususiy vetlar va moliya. Identifikatsiya va subsidiyalar — integratsiya.", {})]], 12.5, INK)


s = new(True)
header(s, "Bozorga chiqish", "Vet-agentlar tarmog‘i — eng arzon va ishonchli kanal", True)
ph = [("0–6 oy", "Pilot", "Oltinsoy tumani", ["20 vet, 10 dorixona, 300 fermer", "Verified va bozor sinovi"]),
      ("6–12 oy", "Viloyat", "Surxondaryo", ["150 vet-agent, 8 000 fermer", "Bank va sug‘urta pilot"]),
      ("2-yil", "Klaster", "4 chorvachilik viloyati", ["Kombinatlar bilan B2B2C", "AgroMarket ishga tushadi"]),
      ("3-yil", "Respublika", "14 hudud · Markaziy Osiyo", ["B2G monitoring shartnomalari", "Qozog‘iston, Qirg‘iziston"])]
for i, (t_, a, b, items) in enumerate(ph):
    x = 0.75 + i*3.0
    box(s, x, 2.45, 2.8, 0.04, GOLD if i == 0 else EMER)
    box(s, x, 2.32, 0.3, 0.3, GOLD if i == 0 else EMER, None, MSO_SHAPE.OVAL)
    txt(s, x, 1.9, 2.8, 0.3, t_, 11, GOLD, True)
    txt(s, x, 2.85, 2.8, 0.45, a, 22, CREAM, False, HEAD)
    txt(s, x, 3.35, 2.8, 0.35, b, 12, GOLDL, True)
    bullets(s, x, 3.85, 2.75, items, 11.5, MINT, GOLD, 0.6)
card(s, 0.75, 5.3, 11.85, 1.2, DEEP, None)
txt(s, 1.05, 5.42, 11.3, 0.35, "Vet-agent modeli", 13, GOLD, True)
txt(s, 1.05, 5.78, 11.3, 0.7, "Veterinar fermerni ro‘yxatdan o‘tkazadi, tekshiruv qiladi va sug‘urta, ozuqa, savdo bitimlaridan ulush oladi. Vetning daromadi platforma bilan birga o‘sadi — u bizning savdo jamoamizga aylanadi.", 12, CREAM, spacing=1.25)

s = new()
header(s, "Hozirgi holat va yo‘l xaritasi", "MVP ishlaydi — keyingi 12 oy")
card(s, 0.75, 2.0, 4.1, 4.45, FOREST, None)
txt(s, 1.05, 2.2, 3.6, 0.4, "MVP’da ishlaydi", 14, GOLD, True)
bullets(s, 1.05, 2.7, 3.6, ["Vet chaqiruvi va holat kuzatuvi", "AI triaj (rasm bilan)", "E-retsept → dorixona bron",
                            "Hayvon pasporti va eslatmalar", "Chorva bozori + Verified", "Sug‘urta hisob-kitobi, kredit arizasi",
                            "Real vaqtli ko‘rsatkichlar"], 11.5, CREAM, GOLD, 0.52)
rm = [("1–3 oy", "Ishlab chiqarish infratuzilmasi", "Supabase, SMS-kirish, Click/Payme, escrow to‘lov"),
      ("3–6 oy", "Chop etish va kanallar", "Play Market, App Store, SMS-ariza, Smart Fermer integratsiyasi"),
      ("6–9 oy", "Pilot", "Oltinsoy: vet-agentlar, Verified, chorva bozori"),
      ("9–12 oy", "Moliya va kengayish", "Bank va sug‘urta pilot, AgroMarket, Surxondaryo")]
for i, (t_, a, b) in enumerate(rm):
    y = 2.0 + i*1.13
    txt(s, 5.25, y+0.05, 1.3, 0.35, t_, 13, EMER, True)
    box(s, 6.6, y+0.12, 0.16, 0.16, GOLD, None, MSO_SHAPE.OVAL)
    if i < 3: box(s, 6.67, y+0.3, 0.02, 0.95, LINE)
    txt(s, 7.0, y, 5.6, 0.35, a, 15, INK, True)
    txt(s, 7.0, y+0.38, 5.6, 0.6, b, 12, MUTED)

s = new(True)
header(s, "Investitsiya so‘rovi", "Ikki bosqichli moliyalashtirish", True)
card(s, 0.75, 2.0, 5.6, 4.45, DEEP, None)
txt(s, 1.1, 2.25, 5, 0.35, "1-BOSQICH · GRANT", 12, GOLD, True)
txt(s, 1.1, 2.65, 5, 0.7, "50 mln so‘m", 40, CREAM, False, HEAD)
for i, (a, b, w) in enumerate([("Uskunalar", "34,2 mln · 69 %", 0.69), ("Dasturiy ta’minot (12 oy)", "15,3 mln · 31 %", 0.31)]):
    y = 3.75 + i*0.95
    txt(s, 1.1, y, 3, 0.3, a, 12, CREAM)
    txt(s, 3.6, y, 2.4, 0.3, b, 12, GOLDL, True, BODY, PP_ALIGN.RIGHT)
    box(s, 1.1, y+0.4, 4.9, 0.12, FOREST)
    box(s, 1.1, y+0.4, 4.9*w, 0.12, GOLD)
txt(s, 1.1, 5.7, 4.9, 0.6, "Natija: do‘konlarda chop etilgan ilova va Oltinsoy pilot.", 12, MINT)
card(s, 6.75, 2.0, 5.85, 4.45, GOLD, None)
txt(s, 7.1, 2.25, 5, 0.35, "2-BOSQICH · SEED (pilotdan so‘ng)", 12, FOREST, True)
txt(s, 7.1, 2.65, 5, 0.7, "$500 000", 40, FOREST, False, HEAD)
for i, (a, b) in enumerate([("Mahsulot, AI va to‘lov infratuzilmasi", "35 %"), ("Vet-agent tarmog‘i va marketing", "30 %"),
                            ("Moliya hamkorliklari va litsenziyalar", "15 %"), ("Operatsion zaxira (18 oy)", "20 %")]):
    y = 3.7 + i*0.55
    txt(s, 7.1, y, 4.2, 0.35, a, 13, FOREST)
    txt(s, 11.2, y, 1.1, 0.35, b, 13, FOREST, True, BODY, PP_ALIGN.RIGHT)
    box(s, 7.1, y+0.45, 5.2, 0.01, C("A8873A"))
txt(s, 7.1, 5.95, 5.2, 0.4, "Maqsad: 18 oyda 4 viloyat, oylik daromad 1,5 mlrd so‘m.", 12, FOREST, True)

# ---------- 16. CLOSING ----------
s = new(True)
box(s, 0, 0, 13.333, 0.08, GOLD)
txt(s, 0.85, 1.5, 11, 0.4, "VETORA", 14, GOLD, True)
txt(s, 0.85, 2.1, 11.5, 2.0, "Har bir hayvon — sog‘lom.\nHar bir fermer — daromadli.", 46, CREAM, False, HEAD, spacing=1.1)
box(s, 0.9, 4.25, 0.9, 0.05, GOLD)
txt(s, 0.85, 4.6, 11, 0.5, "E’tiboringiz uchun rahmat. Pilotga hamkor va investorlarni taklif qilamiz.", 16, MINT)
for i, (a, b) in enumerate([("Jamoa / muallif", "[Ism-sharif]"), ("Telefon", "[+998 __ ___ __ __]"), ("Elektron pochta", "[email]")]):
    x = 0.85 + i*4.0
    txt(s, x, 5.7, 3.6, 0.3, a.upper(), 10, GOLD, True)
    txt(s, x, 6.0, 3.6, 0.4, b, 15, CREAM)

out = sys.argv[1]
prs.save(out); print("saved", out, N[0])
