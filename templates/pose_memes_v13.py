#!/usr/bin/env python3
"""Memy v13 (tydzień 2026-12-28) – pozy ElevenLabs + birefnet, pełny gradient (zasada v10).
  pon – „100% zdalna”: turkus + tory, tablica odjazdów u góry, postać z biletem po lewej,
        kartka z ogłoszeniem po prawej (podkreślenie markerem), podpis na dole
  czw – „patch notes 2027”: fuksja/śliwka + konfetti, podpis u góry, szeroka karta patch notes,
        postać z dyskietką na dole na środku, pigułka z życzeniami
  pt  – „nowy pomysł na grę”: limonka + plusy, podpis w lewej kolumnie, okno folderu po prawej u góry
        (ramka + strzałka), postać z kartonem niedokończonych projektów po prawej
Użycie: python3 pose_memes_v13.py <pon|czw|pt> <oryginal.png> <alpha.png> <out.png>
"""
import os, sys, math, random
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pose_memes import quad_of, pill
from pose_memes_v6 import put_on_surface
from pose_memes_v9 import text_block, card, marker_underline
from pose_memes_v11 import gradient, place, hand_arrow, fit_lines
from meme_v4 import pop, tw
W, H = 1080, 1350


def center(d, w, y, txt, f, fill):
    d.text(((w - tw(d, txt, f)) // 2, y), txt, font=f, fill=fill)


def arrow_r(d, x, y, L, col, w=8):
    d.line((x, y, x + L, y), fill=col, width=w)
    d.line([(x + L - 16, y - 16), (x + L, y), (x + L - 16, y + 16)], fill=col, width=w)


def surface(orig, alpha, size, draw, thr=238, inset=0.0, wthr=215, box=None, q=None):
    q = q or quad_of(orig, thr=thr, box=box)
    c = Image.new("RGBA", size, (255, 255, 255, 255))
    draw(ImageDraw.Draw(c), *size)
    return put_on_surface(Image.open(alpha).convert("RGBA"), orig, q, c, inset=inset, thr=wthr)


def pon(orig, alpha, out):
    img = gradient((168, 240, 230), (70, 196, 200), (16, 112, 138), glow=(-40, 480, 640, 1200), glow_a=110)
    d = ImageDraw.Draw(img)
    for x in range(-40, W, 74):  # tory pod postacią
        d.polygon([(x + 22, 1062), (x + 50, 1062), (x + 40, 1146), (x + 4, 1146)], fill=(12, 84, 104, 150))
    for y in (1076, 1126):
        d.rectangle((0, y, W, y + 9), fill=(226, 246, 246, 220))
    # tablica odjazdów
    bx = (60, 56, 1020, 424)
    card(img, bx, (20, 26, 34, 255), r=22)
    d = ImageDraw.Draw(img)
    AM = (255, 190, 60)
    d.text((96, 74), "ODJAZDY", font=pop(40, "Bold"), fill=(255, 255, 255))
    t = "kierunek: Twoja praca zdalna"; f = pop(28, "Medium")
    d.text((984 - tw(d, t, f), 84), t, font=f, fill=(150, 165, 180))
    rows = [("PON", "6:12", "BIURO", AM), ("WT", "6:12", "BIURO", AM), ("ŚR", "6:12", "BIURO", AM),
            ("CZW", "--:--", "DOM (nareszcie zdalnie)", (112, 238, 142))]
    y = 144
    for a, b, c, col in rows:
        d.rounded_rectangle((84, y, 996, y + 60), radius=8, fill=(34, 42, 54))
        f = pop(36, "Bold")
        d.text((106, y + 3), a, font=f, fill=col); d.text((262, y + 3), b, font=f, fill=col); d.text((430, y + 3), c, font=f, fill=col)
        y += 67

    def tick(c, w, h):
        c.rectangle((0, 0, w, h), fill=(255, 250, 232))
        c.rectangle((0, 0, w, 78), fill=(214, 60, 50))
        center(c, w, 14, "BILET MIESIĘCZNY", pop(40, "Bold"), (255, 255, 255))
        f = pop(74, "Bold"); a, b = "DOM", "BIURO"
        tot = tw(c, a, f) + tw(c, b, f) + 130; x = (w - tot) // 2
        c.text((x, 98), a, font=f, fill=(24, 40, 54)); x += tw(c, a, f) + 25
        arrow_r(c, x, 154, 80, (214, 60, 50), 11)
        c.text((x + 105, 98), b, font=f, fill=(24, 40, 54))
        center(c, w, 218, "ważny 3 dni w tygodniu", pop(38, "SemiBold"), (90, 100, 110))
    fig = surface(orig, alpha, (700, 300), tick, thr=222, wthr=214)
    place(img, fig, 700, 330, 1136, shadow=(0, 50, 60, 130))
    # ogłoszenie
    bx = (650, 500, 1030, 850)
    card(img, bx, (255, 255, 255, 255), r=24)
    d = ImageDraw.Draw(img)
    d.text((682, 526), "Ogłoszenie", font=pop(26, "SemiBold"), fill=(120, 135, 145))
    d.text((682, 564), "Praca 100%", font=pop(50, "Bold"), fill=(18, 40, 54))
    d.text((682, 624), "zdalna*", font=pop(50, "Bold"), fill=(18, 40, 54))
    d.line((682, 716, 998, 716), fill=(215, 224, 228), width=2)
    f = pop(31, "SemiBold")
    d.text((682, 734), "* z wyjątkiem dni", font=f, fill=(200, 45, 40))
    d.text((682, 776), "w biurze", font=f, fill=(200, 45, 40))
    marker_underline(d, 682, 682 + tw(d, "w biurze", f), 822, (255, 170, 40), 7)
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(band).rectangle((0, 1168, W, H), fill=(8, 62, 80, 235))
    img.alpha_composite(band)
    text_block(img, "Kiedy praca zdalna wymaga biletu miesięcznego", 60, 1180, 960, (255, 255, 255), 50, lines=2, align="center")
    d = ImageDraw.Draw(img); f = pop(26, "SemiBold")
    d.text(((W - tw(d, "workplays.it", f)) // 2, 1302), "workplays.it", font=f, fill=(112, 238, 142))
    img.convert("RGB").save(out)


def czw(orig, alpha, out):
    img = gradient((232, 62, 140), (146, 26, 122), (56, 10, 72), glow=(220, 640, 880, 1300), glow_a=80)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rnd = random.Random(27)
    for _ in range(90):  # konfetti
        s = rnd.randint(10, 22)
        p = Image.new("RGBA", (s * 2, s * 2), (0, 0, 0, 0))
        ImageDraw.Draw(p).rectangle((s // 2, s * 3 // 4, s * 3 // 2, s * 5 // 4),
                                    fill=rnd.choice([(255, 220, 90), (120, 240, 230), (255, 255, 255), (255, 150, 90)]) + (215,))
        p = p.rotate(rnd.randint(0, 180), resample=Image.BICUBIC)
        lay.alpha_composite(p, (rnd.randint(0, W - 50), rnd.randint(0, H - 60)))
    # bez konfetti pod podpisem
    lay.paste((0, 0, 0, 0), (0, 0, W, 320))
    img.alpha_composite(lay)
    text_block(img, "Gamedevowiec nie ma postanowień. Ma patch notes.", 60, 40, 960, (255, 255, 255), 58, lines=3)
    bx = (60, 276, 1020, 640)
    card(img, bx, (255, 248, 236, 255), r=26)
    d = ImageDraw.Draw(img)
    d.text((96, 296), "Rok 2027 – wersja 1.0", font=pop(42, "Bold"), fill=(80, 14, 80))
    rows = [("NOWE", (24, 140, 90), "Widełki widać od razu w ogłoszeniu"),
            ("FIX", (30, 100, 200), "Rekruter odpisuje też po rozmowie"),
            ("BUG", (214, 50, 60), "Do marca wpisujesz w datach 2026")]
    y = 380
    for tag, col, txt in rows:
        d.rounded_rectangle((96, y, 226, y + 52), radius=10, fill=col)
        f = pop(28, "Bold"); d.text((96 + (130 - tw(d, tag, f)) // 2, y + 5), tag, font=f, fill=(255, 255, 255))
        f = fit_lines(d, [txt], 740, 37, "SemiBold")
        d.text((250, y - 1), txt, font=f, fill=(44, 24, 54))
        y += 78

    def lab(c, w, h):
        c.rectangle((0, 0, w, h), fill=(255, 252, 240))
        for yy in (290,):
            c.line((24, yy, w - 24, yy), fill=(180, 200, 225), width=3)
        c.text((34, 72), "ROK 2027", font=fit_lines(c, ["ROK 2027"], w - 70, 92), fill=(150, 20, 110))
        c.text((34, 172), "final_FINAL_v2", font=fit_lines(c, ["final_FINAL_v2"], w - 70, 60, "SemiBold"), fill=(40, 60, 110))
        c.text((34, 300), "nie wyjmuj w trakcie", font=fit_lines(c, ["nie wyjmuj w trakcie"], w - 90, 40, "Medium"), fill=(90, 90, 120))
    fig = surface(orig, alpha, (520, 380), lab)
    place(img, fig, 610, 500, 1296, shadow=(30, 0, 40, 160))
    pill(img, (694, 700), "Dobrego 2027!", (255, 220, 90), (90, 14, 80), 34, angle=-5)
    d = ImageDraw.Draw(img); f = pop(28, "SemiBold")
    d.text((W - 60 - tw(d, "workplays.it", f), 1284), "workplays.it", font=f, fill=(255, 220, 90))
    img.convert("RGB").save(out)


def pt(orig, alpha, out):
    img = gradient((232, 248, 150), (170, 214, 82), (74, 138, 62), glow=(380, 520, 1060, 1280), glow_a=100)
    d = ImageDraw.Draw(img)
    for r, y in enumerate(range(30, H, 90)):
        for x in range(30 + (45 if r % 2 else 0), W, 90):
            if x < 560 and 50 < y < 440:
                continue  # czysto pod podpisem
            d.line((x - 8, y, x + 8, y), fill=(255, 255, 255, 110), width=4); d.line((x, y - 8, x, y + 8), fill=(255, 255, 255, 110), width=4)

    DK = (24, 58, 30)

    def lab(c, w, h):
        c.rectangle((0, 0, w, h), fill=(255, 255, 250))
        c.rectangle((10, 10, w - 10, h - 10), outline=(200, 60, 40), width=5)
        for t, y, s in [("PROJEKTY", 44, 66), ("NIEDOKOŃCZONE", 134, 66), ("2019–2026", 236, 60)]:
            f = fit_lines(c, [t], w - 90, s); center(c, w, y, t, f, (200, 60, 40) if y > 200 else (40, 40, 50))
    fig = surface(orig, alpha, (460, 350), lab, wthr=200, q=[(1446, 1096), (1681, 1080), (1688, 1244), (1455, 1269)])
    place(img, fig, 805, 700, 1306, shadow=(20, 50, 10, 130))
    # podpis – lewa kolumna
    y = text_block(img, "1 stycznia. Mam nowy pomysł na grę!", 60, 70, 470, DK, 68, lines=5)
    # okno folderu
    bx = (570, 70, 1030, 470)
    card(img, bx, (255, 255, 255, 255), r=20)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((570, 70, 1030, 126), radius=20, fill=DK); d.rectangle((570, 100, 1030, 126), fill=DK)
    d.text((594, 78), "Moje gry", font=pop(28, "Bold"), fill=(232, 248, 150))
    rows = [("Platformówka", 80), ("Roguelike", 45), ("Małe MMO", 3), ("NOWA GRA", 0)]
    y = 144
    for i, (n, p) in enumerate(rows):
        new = i == 3
        d.text((596, y), n, font=pop(29, "Bold" if new else "SemiBold"), fill=(200, 60, 40) if new else (40, 50, 40))
        t = f"{p}%"; f = pop(29, "Bold"); d.text((1002 - tw(d, t, f), y), t, font=f, fill=(200, 60, 40) if new else (40, 50, 40))
        d.rounded_rectangle((596, y + 46, 1002, y + 58), radius=6, fill=(224, 230, 218))
        if p:
            d.rounded_rectangle((596, y + 46, 596 + max(14, int(406 * p / 100)), y + 58), radius=6, fill=(96, 176, 70))
        y += 79
    d.rounded_rectangle((582, 376, 1018, 450), radius=12, outline=(200, 60, 40), width=5)
    hand_arrow(d, (512, 566), (566, 418), (200, 60, 40), 9, bend=-34)
    pill(img, (60, 1262), "workplays.it", DK, (232, 248, 150), 26)
    img.convert("RGB").save(out)


if __name__ == "__main__":
    {"pon": pon, "czw": czw, "pt": pt}[sys.argv[1]](*sys.argv[2:5])
    print("ok", sys.argv[4])
