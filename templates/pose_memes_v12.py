#!/usr/bin/env python3
"""Grafiki świąteczne v12 (22.12.2026) – łagodny, ciepły humor z życia gamedevu (uwaga Bartka 22.12:
bez żartów, po których komuś szukającemu pracy byłoby przykro). Pozy ElevenLabs + birefnet, pełny gradient (v10).
  wt  – „Mikołaj daje mi grę”: sosnowa zieleń + złote gwiazdki, podpis u góry, okładka gry na pudełku,
        naklejka „DLC: widełki w zestawie”
  czw – „gram przy wigilijnym stole”: nocne niebo + pierwsza gwiazdka, postać po lewej, karta questu
        w stylu UI gry po prawej (powiększenie ekranu konsoli), podpis na dole
  pt  – „myślę, jak robi się gry”: kremowy papier milimetrowy, podpis u góry do lewej, panel „Inspektora”
        z siatką choinki i licznikiem trójkątów, odręczna strzałka do tabletu
Użycie: python3 pose_memes_v12.py <wt|czw|pt> <oryginal.png> <alpha.png> <out.png>
"""
import os, sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pose_memes import quad_of, pill
from pose_memes_v6 import put_on_surface
from pose_memes_v9 import text_block, card, marker_underline
from pose_memes_v11 import gradient, place, hand_arrow, fit_lines
from meme_v4 import pop, tw, wrap
W, H = 1080, 1350


def star(d, cx, cy, r, col, inner=0.45, n=5, rot=-math.pi / 2):
    pts = []
    for i in range(2 * n):
        rr = r if i % 2 == 0 else r * inner
        a = rot + i * math.pi / n
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=col)


def tree_wire(d, box, col, w=2):
    """Siatka (wireframe) choinki: trzy piętra trójkątów + pień."""
    x0, y0, x1, y1 = box
    cx = (x0 + x1) / 2
    hgt = y1 - y0
    tiers = [(0.00, 0.40, 0.32), (0.22, 0.66, 0.42), (0.44, 0.90, 0.50)]
    for top, bot, half in tiers:
        ty, by = y0 + hgt * top, y0 + hgt * bot
        hw = (x1 - x0) * half
        L, R, T = (cx - hw, by), (cx + hw, by), (cx, ty)
        d.polygon([T, L, R], outline=col)
        d.line([T, L, R, T], fill=col, width=w)
        n = 4
        for k in range(1, n):  # podział na trójkąty
            px = L[0] + (R[0] - L[0]) * k / n
            d.line([T, (px, by)], fill=col, width=1)
        for k in (1, 2):
            yy = ty + (by - ty) * k / 3
            ww = hw * k / 3
            d.line([(cx - ww, yy), (cx + ww, yy)], fill=col, width=1)
    d.rectangle((cx - (x1 - x0) * .06, y0 + hgt * .90, cx + (x1 - x0) * .06, y1), outline=col, width=w)


def to_fig(geo, alpha, q):
    """Przelicza punkty z oryginału na współrzędne grafiki po place()."""
    bb = Image.open(alpha).getbbox(); x, y, s = geo
    return [(x + (px - bb[0]) * s, y + (py - bb[1]) * s) for px, py in q]


def dashed(d, a, b, col, w=4, n=26, frac=0.85):
    for k in range(n):
        t0, t1 = k / n * frac, (k + 0.5) / n * frac
        d.line((a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0,
                a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1), fill=col, width=w)


# ------------------------------------------------------------------ WT: Mikołaj daje mi grę
def wt(orig, alpha, out):
    img = gradient((26, 92, 64), (16, 64, 46), (8, 36, 28), glow=(120, 380, 960, 1260), glow_a=70)
    d = ImageDraw.Draw(img)
    rnd = random.Random(5)
    for _ in range(46):
        x, y, r = rnd.randint(0, W), rnd.randint(250, H), rnd.choice([5, 7, 9, 12])
        star(d, x, y, r, (255, 214, 110, rnd.choice([90, 130, 170])))
    # okładka gry
    q = quad_of(orig, thr=238)
    cw, ch = 400, 560
    cov = Image.new("RGBA", (cw, ch), (255, 255, 255, 255))
    ca = np.zeros((ch, cw, 3), np.uint8)
    for yy in range(ch):
        t = yy / ch
        ca[yy, :] = (int(40 + 120 * t), int(30 + 40 * t), int(120 - 40 * t))
    cov.paste(Image.fromarray(ca), (0, 0)); cd = ImageDraw.Draw(cov)
    cd.rectangle((0, 0, cw, 52), fill=(255, 255, 255)); cd.text((18, 10), "GAME", font=pop(28, "Bold"), fill=(30, 30, 50))
    for i in range(16):
        sx, sy = (i * 97) % cw, 80 + (i * 53) % 260
        star(cd, sx, sy, 6, (255, 255, 255, 160))
    t1, t2 = "DREAM", "PROJECT"
    ft = fit_lines(cd, [t2], cw - 50, 86)
    cd.text(((cw - tw(cd, t1, ft)) // 2, 150), t1, font=ft, fill=(255, 214, 110))
    cd.text(((cw - tw(cd, t2, ft)) // 2, 150 + int(ft.size * 1.05)), t2, font=ft, fill=(255, 255, 255))
    sub = "Edycja 2027"; fs_ = pop(34, "SemiBold")
    cd.text(((cw - tw(cd, sub, fs_)) // 2, 360), sub, font=fs_, fill=(220, 220, 255))
    cd.rounded_rectangle((cw // 2 - 120, 440, cw // 2 + 120, 500), radius=30, fill=(112, 238, 142))
    gx = "Gramy dalej!"; fg = pop(28, "Bold")
    cd.text(((cw - tw(cd, gx, fg)) // 2, 452), gx, font=fg, fill=(10, 50, 30))
    fig = put_on_surface(Image.open(alpha).convert("RGBA"), orig, q, cov, inset=0.0, thr=225)
    place(img, fig, 900, 520, 1300, shadow=(0, 20, 10, 140))
    text_block(img, "Kiedy Mikołaj czyta Twój list naprawdę uważnie", 60, 60, 960, (255, 246, 220), 62, lines=2, align="center")
    # naklejka DLC
    S = 250
    st = Image.new("RGBA", (S, S), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.ellipse((0, 0, S - 1, S - 1), fill=(255, 214, 110)); sd.ellipse((12, 12, S - 13, S - 13), outline=(120, 40, 20), width=4)
    for txt, fnt, yy in [("DLC:", pop(30, "Bold"), 58), ("WIDEŁKI", pop(40, "Bold"), 96), ("W ZESTAWIE", pop(24, "Bold"), 152)]:
        sd.text(((S - tw(sd, txt, fnt)) // 2, yy), txt, font=fnt, fill=(110, 30, 20))
    img.alpha_composite(st.rotate(10, expand=True, resample=Image.BICUBIC), (800, 420))
    ImageDraw.Draw(img).text((60, 1290), "workplays.it", font=pop(28, "SemiBold"), fill=(255, 214, 110))
    img.convert("RGB").save(out)


# ------------------------------------------------------------------ CZW: daily quest przy wigilijnym stole
def czw(orig, alpha, out):
    img = gradient((44, 38, 104), (26, 24, 70), (12, 12, 36), glow=(-100, 420, 640, 1320), glow_a=60)
    d = ImageDraw.Draw(img)
    rnd = random.Random(3)
    for _ in range(120):
        x, y = rnd.randint(0, W), rnd.randint(0, 1000)
        r = rnd.choice([1, 2, 2, 3])
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, rnd.choice([90, 140, 200])))
    # pierwsza gwiazdka z poświatą
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((860, 40, 1040, 220), fill=(255, 220, 120, 120))
    img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(img); star(d, 950, 130, 46, (255, 226, 140)); star(d, 950, 130, 20, (255, 250, 230))
    # ekran konsoli: mini quest
    q = quad_of(orig, thr=238)
    sw, sh_ = 420, 240
    scr = Image.new("RGBA", (sw, sh_), (20, 22, 48, 255)); sd = ImageDraw.Draw(scr)
    sd.text((20, 14), "QUEST: WIGILIA", font=pop(34, "Bold"), fill=(255, 214, 110))
    sd.text((20, 74), "12 potraw  7/12", font=pop(30, "SemiBold"), fill=(255, 255, 255))
    sd.rounded_rectangle((20, 130, sw - 20, 160), radius=14, fill=(60, 60, 100))
    sd.rounded_rectangle((20, 130, 20 + (sw - 40) * 7 // 12, 160), radius=14, fill=(112, 238, 142))
    sd.text((20, 180), "+500 XP", font=pop(30, "Bold"), fill=(112, 238, 142))
    fig = put_on_surface(Image.open(alpha).convert("RGBA"), orig, q, scr, inset=0.02, thr=225)
    geo = place(img, fig, 900, 330, 1160, shadow=(0, 0, 20, 150))
    tq = to_fig(geo, alpha, q); tcx = sum(p[0] for p in tq) / 4; tcy = sum(p[1] for p in tq) / 4
    # karta questu (UI gry)
    bx = (600, 300, 1045, 900)
    d = ImageDraw.Draw(img)
    dashed(d, (bx[0], bx[1] + 330), (tcx, tcy), (255, 214, 110), 4)
    card(img, bx, (24, 26, 60, 245), r=22, outline=(255, 214, 110), width=4)
    d = ImageDraw.Draw(img)
    d.text((bx[0] + 30, bx[1] + 26), "DAILY QUEST", font=pop(24, "Bold"), fill=(150, 150, 200))
    d.text((bx[0] + 30, bx[1] + 58), "Wigilia", font=pop(52, "Bold"), fill=(255, 214, 110))
    items = [("Podziel opłatek", "3/3", True), ("Zjedz 12 potraw", "7/12", False),
             ("Znajdź łuskę karpia", "1/1", True), ("Przetrwaj makowiec", "0/1", False)]
    y = bx[1] + 150
    for txt, cnt, done in items:
        bxx = (bx[0] + 30, y + 6, bx[0] + 64, y + 40)
        d.rounded_rectangle(bxx, radius=8, outline=(255, 214, 110), width=3, fill=(112, 238, 142) if done else None)
        if done:
            d.line([(bxx[0] + 7, y + 23), (bxx[0] + 15, y + 32), (bxx[0] + 28, y + 14)], fill=(14, 50, 30), width=5)
        d.text((bx[0] + 80, y + 2), txt, font=pop(27, "SemiBold"), fill=(255, 255, 255) if not done else (180, 190, 220))
        d.text((bx[2] - 30 - tw(d, cnt, pop(26, "Bold")), y + 4), cnt, font=pop(26, "Bold"), fill=(112, 238, 142) if done else (255, 214, 110))
        y += 70
    y += 20
    d.line((bx[0] + 30, y, bx[2] - 30, y), fill=(80, 80, 130), width=2); y += 26
    d.text((bx[0] + 30, y), "Nagroda", font=pop(24, "Bold"), fill=(150, 150, 200)); y += 40
    d.text((bx[0] + 30, y), "+500 XP i dokładka", font=pop(32, "Bold"), fill=(112, 238, 142))
    # podpis na dole
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(band).rectangle((0, 1170, W, H), fill=(10, 10, 30, 170))
    img.alpha_composite(band)
    text_block(img, "Ja przy wigilijnym stole robię daily questy", 60, 1190, 960, (255, 246, 220), 54, lines=2, align="center")
    ImageDraw.Draw(img).text((W - 60 - tw(d, "workplays.it", pop(26, "SemiBold")), 1305), "workplays.it", font=pop(26, "SemiBold"), fill=(255, 214, 110))
    img.convert("RGB").save(out)


# ------------------------------------------------------------------ PT: gamedevowiec przy choince
def pt(orig, alpha, out):
    img = gradient((252, 246, 232), (244, 234, 214), (226, 212, 186), glow=(0, 300, 800, 1300), glow_a=60)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 30):
        d.line((x, 0, x, H), fill=(120, 160, 200, 50 if x % 150 else 90), width=1)
    for y in range(0, H, 30):
        d.line((0, y, W, y), fill=(120, 160, 200, 50 if y % 150 else 90), width=1)
    # tablet: siatka choinki
    q = quad_of(orig, thr=238)
    sw, sh_ = 360, 260
    tab = Image.new("RGBA", (sw, sh_), (24, 30, 44, 255)); td = ImageDraw.Draw(tab)
    tree_wire(td, (100, 20, 260, 240), (112, 238, 142), 3)
    fig = put_on_surface(Image.open(alpha).convert("RGBA"), orig, q, tab, inset=0.03, thr=225)
    geo = place(img, fig, 860, 400, 1290, shadow=(90, 60, 20, 120))
    tq = to_fig(geo, alpha, q); tcx = max(p[0] for p in tq); tcy = sum(p[1] for p in tq) / 4
    # podpis u góry do lewej
    yb = text_block(img, "Gamedevowiec patrzy na choinkę:", 60, 56, 960, (40, 30, 20), 58, lines=2)
    d = ImageDraw.Draw(img)
    quote = "„Ładna. Ale ma za dużo polygonów.”"
    fq = fit_lines(d, [quote], 960, 46, "SemiBold")
    d.text((60, yb + 8), quote, font=fq, fill=(176, 26, 40))
    # panel Inspektora
    bx = (700, 330, 1045, 940)
    card(img, bx, (36, 40, 54, 250), r=16)
    d = ImageDraw.Draw(img)
    d.rectangle((bx[0], bx[1] + 16, bx[2], bx[1] + 60), fill=(52, 58, 76))
    d.text((bx[0] + 20, bx[1] + 20), "Inspektor", font=pop(24, "Bold"), fill=(210, 215, 230))
    d.text((bx[0] + 20, bx[1] + 78), "Choinka_final_v7.fbx", font=pop(22, "SemiBold"), fill=(112, 238, 142))
    tree_wire(d, (bx[0] + 70, bx[1] + 120, bx[2] - 70, bx[1] + 340), (112, 238, 142), 2)
    rows = [("Trójkąty", "1 250 000"), ("Bombki", "48 (każda 4K)"), ("Światełka", "real-time"), ("FPS", "12")]
    y = bx[1] + 360
    for k, v in rows:
        d.text((bx[0] + 20, y), k, font=pop(22, "Medium"), fill=(160, 170, 190))
        fv = pop(22, "Bold")
        d.text((bx[2] - 20 - tw(d, v, fv), y), v, font=fv, fill=(255, 120, 100) if k in ("Trójkąty", "FPS") else (230, 235, 245))
        y += 40
    # ramka-zaznaczenie wiersza z trójkątami
    d.rounded_rectangle((bx[0] + 10, bx[1] + 352, bx[2] - 10, bx[1] + 394), radius=8, outline=(255, 200, 70), width=3)
    pill(img, (bx[0] + 20, bx[3] - 60), "do optymalizacji", (176, 26, 40), (255, 240, 225), 20)
    d = ImageDraw.Draw(img)
    tl = min(tq, key=lambda p: p[1])
    dashed(d, (bx[0] + 60, bx[3]), ((tq[0][0] + tq[1][0]) / 2, (tq[0][1] + tq[1][1]) / 2), (176, 26, 40), 4, frac=0.9)
    pill(img, (60, 1262), "workplays.it", (40, 30, 20), (252, 246, 232), 26)
    img.convert("RGB").save(out)


if __name__ == "__main__":
    {"wt": wt, "czw": czw, "pt": pt}[sys.argv[1]](*sys.argv[2:5])
    print("ok", sys.argv[4])
