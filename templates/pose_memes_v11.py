#!/usr/bin/env python3
"""Memy v11 (tydzień 2026-12-21, świąteczne) – pozy z ElevenLabs (gemini-3-pro-image) wycięte birefnet,
na pełnym gradiencie (zasada v10). Trzy różne układy i palety:
  wt  – lodowy błękit + śnieg: postać z tabliczką „list do Mikołaja” po lewej, karta „Lista Mikołaja”
        (grzeczni / niegrzeczni, przekreślenie) po prawej, podpis u góry do lewej
  czw – żurawina + złote konfetti: podpis wyśrodkowany u góry, postać z prezentem i etykietą,
        okrągła naklejka „47 dni” (podkreślenie markerem na etykiecie)
  pt  – piernik/karmel + wzór swetra: dymek „Ciocia” u góry, postać ze swetrem po prawej,
        odręczna strzałka i dopisek po lewej
Użycie: python3 pose_memes_v11.py <wt|czw|pt> <oryginal.png> <alpha.png> <out.png>
"""
import os, sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pose_memes import quad_of, pill
from pose_memes_v6 import put_on_surface
from pose_memes_v9 import text_block, card, marker_underline
from meme_v4 import pop, tw, wrap
W, H = 1080, 1350


def gradient(c1, c2, c3, glow=(40, 300, 780, 1150), glow_a=70):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = np.clip((xx / W) * 0.45 + (yy / H) * 0.75, 0, 1)
    a = np.zeros((H, W, 3), np.float32)
    for i in range(3):
        a[..., i] = np.where(t < .5, c1[i] + (c2[i] - c1[i]) * (t / .5), c2[i] + (c3[i] - c2[i]) * ((t - .5) / .5))
    img = Image.fromarray(a.astype("uint8")).convert("RGBA")
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse(glow, fill=(255, 255, 255, glow_a))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
    return img


def place(img, fig, target_h, cx, bottom, shadow=(30, 10, 60, 120)):
    fig = fig.crop(fig.getbbox())
    s = target_h / fig.height
    fig = fig.resize((round(fig.width * s), round(fig.height * s)), Image.LANCZOS)
    x, y = int(cx - fig.width / 2), int(bottom - fig.height)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((x + fig.width * .2, bottom - 26, x + fig.width * .8, bottom + 26), fill=shadow)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    img.alpha_composite(fig, (x, y))
    return (x, y, s)


def snowflake(d, cx, cy, r, col, w=3):
    for k in range(6):
        a = k * math.pi / 3
        x1, y1 = cx + r * math.cos(a), cy + r * math.sin(a)
        d.line((cx, cy, x1, y1), fill=col, width=w)
        for f in (0.55,):
            bx, by = cx + r * f * math.cos(a), cy + r * f * math.sin(a)
            for s in (-1, 1):
                b = a + s * math.pi / 4
                d.line((bx, by, bx + r * .3 * math.cos(b), by + r * .3 * math.sin(b)), fill=col, width=w)


def hand_arrow(d, p0, p1, col, width=8, bend=60):
    """Odręczna strzałka po łuku (kwadratowa Béziera) z grotem."""
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1
    c = (mx - dy / L * bend, my + dx / L * bend)
    pts = []
    for i in range(31):
        t = i / 30
        pts.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]))
    d.line(pts, fill=col, width=width, joint="curve")
    ex, ey = pts[-1]; px, py = pts[-4]
    ang = math.atan2(ey - py, ex - px)
    for s in (-1, 1):
        a = ang + math.pi + s * 0.5
        d.line((ex, ey, ex + 34 * math.cos(a), ey + 34 * math.sin(a)), fill=col, width=width)


def fit_lines(d, lines, maxw, start, weight="Bold", mn=14):
    size = start
    while size > mn and max(tw(d, l, pop(size, weight)) for l in lines) > maxw:
        size -= 1
    return pop(size, weight)


# ------------------------------------------------------------------ WT: lodowy błękit, list do Mikołaja
def wt(orig, alpha, out):
    img = gradient((228, 242, 252), (170, 210, 240), (92, 140, 205), glow=(-60, 380, 640, 1300), glow_a=90)
    d = ImageDraw.Draw(img)
    rnd = random.Random(7)
    for _ in range(90):  # śnieg
        x, y, r = rnd.randint(0, W), rnd.randint(0, H), rnd.choice([3, 4, 5, 7])
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 150))
    for (x, y, r) in [(930, 110, 46), (1010, 300, 26), (90, 1240, 34)]:
        snowflake(d, x, y, r, (255, 255, 255, 190), 4)
    # tabliczka: życzenie
    q = quad_of(orig, thr=238)
    sw, sh_ = 600, 380
    sign = Image.new("RGBA", (sw, sh_), (255, 255, 255, 255)); sd = ImageDraw.Draw(sign)
    l1, l2, l3 = "Drogi Mikołaju,", "chcę tylko", "WIDEŁKI W OFERCIE"
    f1 = pop(50, "SemiBold"); f3 = fit_lines(sd, [l3], sw - 60, 80)
    sd.text(((sw - tw(sd, l1, f1)) // 2, 40), l1, font=f1, fill=(70, 80, 110))
    sd.text(((sw - tw(sd, l2, f1)) // 2, 110), l2, font=f1, fill=(70, 80, 110))
    sd.text(((sw - tw(sd, l3, f3)) // 2, 200), l3, font=f3, fill=(200, 30, 45))
    marker_underline(sd, (sw - tw(sd, l3, f3)) // 2, (sw + tw(sd, l3, f3)) // 2, 200 + f3.size + 26, (200, 30, 45), 9)
    fig = put_on_surface(Image.open(alpha).convert("RGBA"), orig, q, sign, inset=0.0)
    place(img, fig, 820, 410, 1250, shadow=(20, 50, 100, 110))
    # podpis u góry, do lewej
    text_block(img, "Mój list do Mikołaja w tym roku:", 60, 60, 700, (18, 40, 84), 64, lines=2)
    # karta „Lista Mikołaja”
    bx = (672, 800, 1045, 1262)
    card(img, bx, (255, 255, 255, 250), r=30)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((bx[0], bx[1], bx[2], bx[1] + 84), radius=30, fill=(200, 30, 45))
    d.rectangle((bx[0], bx[1] + 50, bx[2], bx[1] + 84), fill=(200, 30, 45))
    ht = "LISTA MIKOŁAJA"; fh = pop(32, "Bold")
    d.text(((bx[0] + bx[2] - tw(d, ht, fh)) // 2, bx[1] + 22), ht, font=fh, fill=(255, 255, 255))
    x0 = bx[0] + 30; y = bx[1] + 112
    d.text((x0, y), "Grzeczni", font=pop(28, "Bold"), fill=(30, 130, 70)); y += 46
    for ln in ["Oferta z widełkami", "Odpowiedź po rozmowie"]:
        d.ellipse((x0, y + 10, x0 + 16, y + 26), fill=(30, 130, 70))
        d.text((x0 + 28, y), ln, font=pop(24, "Medium"), fill=(30, 30, 50)); y += 42
    y += 22
    d.text((x0, y), "Niegrzeczni", font=pop(28, "Bold"), fill=(200, 30, 45)); y += 46
    bad = ["„Wynagrodzenie", "adekwatne do", "umiejętności”"]
    fb = pop(24, "Medium")
    for ln in bad:
        d.text((x0 + 28, y), ln, font=fb, fill=(120, 120, 135))
        d.line((x0 + 22, y + 19, x0 + 34 + tw(d, ln, fb), y + 15), fill=(200, 30, 45), width=5)  # przekreślenie
        y += 40
    d.ellipse((x0, y - 3 * 40 + 10, x0 + 16, y - 3 * 40 + 26), fill=(200, 30, 45))
    pill(img, (40, 1262), "workplays.it", (18, 40, 84), (230, 242, 252), 26)
    img.convert("RGB").save(out)


# ------------------------------------------------------------------ CZW: żurawina, prezent od rekrutera
def czw(orig, alpha, out):
    img = gradient((150, 22, 48), (112, 14, 40), (58, 8, 30), glow=(160, 420, 920, 1260), glow_a=80)
    d = ImageDraw.Draw(img)
    rnd = random.Random(11)
    for _ in range(140):  # złote konfetti
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        c = rnd.choice([(255, 200, 90, 170), (255, 225, 150, 140), (255, 255, 255, 90)])
        if rnd.random() < .5:
            d.ellipse((x, y, x + 7, y + 7), fill=c)
        else:
            a = rnd.uniform(0, math.pi); L = 9
            d.line((x, y, x + L * math.cos(a), y + L * math.sin(a)), fill=c, width=4)
    # etykieta prezentu
    q = quad_of(orig, thr=225)
    sw, sh_ = 460, 260
    tag = Image.new("RGBA", (sw, sh_), (255, 255, 255, 255)); td = ImageDraw.Draw(tag)
    td.text((40, 26), "Od: Rekruter", font=pop(40, "SemiBold"), fill=(110, 90, 100))
    l2, l3 = "Wrócimy do Ciebie", "po Nowym Roku"
    f2 = fit_lines(td, [l2, l3], sw - 70, 54)
    td.text((40, 92), l2, font=f2, fill=(30, 20, 30))
    td.text((40, 92 + f2.size + 12), l3, font=f2, fill=(180, 20, 40))
    marker_underline(td, 36, 46 + tw(td, l3, f2), 92 + 2 * f2.size + 30, (220, 40, 50), 8)
    fig = put_on_surface(Image.open(alpha).convert("RGBA"), orig, q, tag, inset=0.04, thr=220)
    geo = place(img, fig, 900, 640, 1300, shadow=(30, 0, 10, 140))
    # podpis wyśrodkowany u góry
    text_block(img, "Kiedy przed świętami rekruter w końcu odpisuje", 60, 56, 960, (255, 240, 225), 62, lines=2, align="center")
    # naklejka „po 47 dniach”
    S = 260
    st = Image.new("RGBA", (S, S), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.ellipse((0, 0, S - 1, S - 1), fill=(255, 200, 70))
    sd.ellipse((14, 14, S - 15, S - 15), outline=(120, 20, 40), width=4)
    for txt, fnt, yy in [("CZAS", pop(24, "Bold"), 52), ("47 DNI", pop(58, "Bold"), 88), ("OCZEKIWANIA", pop(22, "Bold"), 166)]:
        sd.text(((S - tw(sd, txt, fnt)) // 2, yy), txt, font=fnt, fill=(110, 16, 36))
    img.alpha_composite(st.rotate(-12, expand=True, resample=Image.BICUBIC), (800, 300))
    # „lupa”: powiększenie etykiety (nowa forma zaznaczenia)
    fig0 = Image.open(alpha); bb = fig0.getbbox(); x, y, s = geo
    tq = [(x + (px - bb[0]) * s, y + (py - bb[1]) * s) for px, py in q]
    tcx = sum(p[0] for p in tq) / 4; tcy = sum(p[1] for p in tq) / 4
    zb = (50, 330, 520, 610)
    d = ImageDraw.Draw(img)
    for cy_ in (zb[3] - 40, zb[3] - 120):
        pass
    for k in range(0, 40):  # przerywane łączniki
        t0, t1 = k / 40 * 0.82, (k + 0.5) / 40 * 0.82
        for (ax, ay) in [(zb[0] + 60, zb[3]), (zb[2] - 40, zb[3])]:
            d.line((ax + (tcx - ax) * t0, ay + (tcy - ay) * t0, ax + (tcx - ax) * t1, ay + (tcy - ay) * t1), fill=(255, 225, 160), width=4)
    card(img, zb, (255, 252, 246, 255), r=24)
    d = ImageDraw.Draw(img)
    d.text((zb[0] + 34, zb[1] + 30), "Od: Rekruter", font=pop(36, "SemiBold"), fill=(120, 95, 105))
    fz = fit_lines(d, ["Wrócimy do Ciebie", "po Nowym Roku"], zb[2] - zb[0] - 68, 56)
    d.text((zb[0] + 34, zb[1] + 100), "Wrócimy do Ciebie", font=fz, fill=(30, 20, 30))
    d.text((zb[0] + 34, zb[1] + 104 + int(fz.size * 1.2)), "po Nowym Roku", font=fz, fill=(180, 20, 40))
    yy = zb[1] + 104 + int(fz.size * 2.2) + 24
    marker_underline(d, zb[0] + 30, zb[0] + 44 + tw(d, "po Nowym Roku", fz), yy, (220, 40, 50), 9)
    ImageDraw.Draw(img).text((W - 60 - tw(d, "workplays.it", pop(28, "SemiBold")), 1290), "workplays.it", font=pop(28, "SemiBold"), fill=(255, 210, 120))
    img.convert("RGB").save(out)


# ------------------------------------------------------------------ PT: piernik/karmel, sweter i ciocia
def pt(orig, alpha, out):
    img = gradient((246, 214, 170), (214, 150, 92), (140, 78, 42), glow=(380, 400, 1100, 1300), glow_a=80)
    d = ImageDraw.Draw(img)
    # wzór swetra: pas zygzaków + krzyżyki
    for y in range(40, H, 90):
        for x in range(30 + (45 if (y // 90) % 2 else 0), W, 90):
            d.line((x - 7, y - 7, x + 7, y + 7), fill=(255, 255, 255, 42), width=3)
            d.line((x - 7, y + 7, x + 7, y - 7), fill=(255, 255, 255, 42), width=3)
    zz = [(x, 1180 + (0 if (x // 30) % 2 else 22)) for x in range(0, W + 30, 30)]
    d.line(zz, fill=(255, 245, 230, 120), width=6)
    # napis na panelu swetra
    q = quad_of(orig, thr=225)
    sw, sh_ = 420, 300
    pan = Image.new("RGBA", (sw, sh_), (250, 248, 244, 255)); pd = ImageDraw.Draw(pan)
    a1, a2 = "#OPEN", "TOWORK"
    fa = fit_lines(pd, [a1, a2], sw - 50, 120)
    pd.text(((sw - tw(pd, a1, fa)) // 2, 30), a1, font=fa, fill=(176, 26, 40))
    pd.text(((sw - tw(pd, a2, fa)) // 2, 30 + int(fa.size * 1.05)), a2, font=fa, fill=(26, 110, 60))
    fig = put_on_surface(Image.open(alpha).convert("RGBA"), orig, q, pan, inset=0.04, thr=200)
    place(img, fig, 800, 690, 1290, shadow=(70, 30, 10, 130))
    # dymek „Ciocia” u góry
    bx = (50, 60, 1030, 330)
    card(img, bx, (255, 255, 255, 255), r=36)
    d = ImageDraw.Draw(img)
    d.polygon([(260, bx[3] - 2), (330, bx[3] - 2), (250, bx[3] + 60)], fill=(255, 255, 255))
    d.ellipse((bx[0] + 34, bx[1] + 34, bx[0] + 110, bx[1] + 110), fill=(176, 26, 40))
    d.text((bx[0] + 72 - tw(d, "C", pop(40, "Bold")) // 2, bx[1] + 44), "C", font=pop(40, "Bold"), fill=(255, 255, 255))
    d.text((bx[0] + 130, bx[1] + 40), "Ciocia, przy świątecznym stole", font=pop(30, "Bold"), fill=(60, 40, 30))
    y = bx[1] + 130
    for ln in wrap(d, "To kiedy w końcu znajdziesz jakąś prawdziwą pracę?", pop(44, "Bold"), bx[2] - bx[0] - 70):
        d.text((bx[0] + 36, y), ln, font=pop(44, "Bold"), fill=(30, 20, 20)); y += 58
    # dopisek + strzałka po lewej
    note = ["Ja, przygotowany", "na tegoroczne", "pytanie"]
    fn = pop(38, "Bold"); y = 470
    nb = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(nb).rounded_rectangle((36, y - 22, 60 + max(tw(d, l, fn) for l in note) + 26, y + 50 * len(note) + 14), radius=24, fill=(255, 240, 222, 215))
    img.alpha_composite(nb); d = ImageDraw.Draw(img)
    for ln in note:
        d.text((60, y), ln, font=fn, fill=(70, 30, 10)); y += 50
    hand_arrow(d, (170, y + 30), (500, y + 330), (176, 26, 40), width=9, bend=90)
    pill(img, (60, 1262), "workplays.it", (176, 26, 40), (255, 240, 225), 26)
    img.convert("RGB").save(out)


if __name__ == "__main__":
    {"wt": wt, "czw": czw, "pt": pt}[sys.argv[1]](*sys.argv[2:5])
    print("ok", sys.argv[4])
