#!/usr/bin/env python3
"""Memy v7 (tydzień 2026-11-30) – BEZ wycinania postaci.

Wygenerowana poza zostaje na swoim oryginalnym jasnoszarym tle. Tło całego mema ma ten sam
szary kolor (próbkowany z krawędzi obrazka), a kolor i wzór wchodzą gradientem od góry
(i delikatnie od dołu), więc nigdzie nie ma linii cięcia. Obrazek postaci jest dopełniany
kolorem tła i wtapiany miękką maską – krawędzie maski leżą w samym tle, nie na postaci.

Użycie: python3 pose_memes_v7.py <pon|czw|pt> <src.png> <out.png>
"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pose_memes import quad_of, pill, footer
from pose_memes_v6 import cut_light_bg, put_on_surface, bubble, caption
from meme_v4 import pop, mono, tw

W, H = 1080, 1350


def bg_color(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(int)
    edge = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
    return tuple(int(v) for v in np.median(edge, axis=0))


def overlay_band(img, color, top_h, fade_h, pattern=None, bottom=None):
    """Kolorowy pas od góry (pełny do top_h, potem zanika przez fade_h) + opcjonalnie od dołu."""
    band = Image.new("RGBA", (W, H), color + (255,))
    if pattern:
        pl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pattern(pl)
        band.alpha_composite(pl)
    m = np.zeros((H, W), np.float32)
    for y in range(H):
        if y <= top_h:
            v = 1.0
        elif y <= top_h + fade_h:
            t = (y - top_h) / fade_h
            v = 1 - (t * t * (3 - 2 * t))
        else:
            v = 0.0
        if bottom:
            bh, bmax = bottom
            if y >= H - bh:
                t = (y - (H - bh)) / bh
                v = max(v, bmax * (t * t * (3 - 2 * t)))
        m[y, :] = v
    band.putalpha(Image.fromarray((m * 255).astype("uint8")))
    img.alpha_composite(band)


def photo(fig_rgba, src, target_h, cx, bottom_y, pad=260, feather=170):
    """Skaluje cały obrazek (z tłem), dopełnia go kolorem tła i zwraca warstwę z miękką maską."""
    bgc = bg_color(src)
    bbox = cut_light_bg(src).getbbox()
    s = target_h / (bbox[3] - bbox[1])
    fw, fh = fig_rgba.size
    big = Image.new("RGBA", (fw + 2 * pad, fh + 2 * pad), bgc + (255,))
    big.alpha_composite(fig_rgba.convert("RGBA"), (pad, pad))
    big = big.resize((round(big.width * s), round(big.height * s)), Image.LANCZOS)
    # pozycja: środek postaci w cx, stopy w bottom_y
    fx = (pad + (bbox[0] + bbox[2]) / 2) * s
    fy = (pad + bbox[3]) * s
    x0, y0 = int(cx - fx), int(bottom_y - fy)
    m = Image.new("L", big.size, 0)
    f = int(feather)
    ImageDraw.Draw(m).rectangle((f, f, big.width - f, big.height - f), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(f / 2.2))
    big.putalpha(m)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lay.alpha_composite(big, (max(x0, 0), max(y0, 0)), (max(-x0, 0), max(-y0, 0)))
    return lay


def base(src):
    return Image.new("RGBA", (W, H), bg_color(src) + (255,))


# ------------------------------------------------------------------ PON: koral u góry, rozmowa w dymkach
def pon(src, out):
    img = base(src)
    def stripes(b):
        d = ImageDraw.Draw(b)
        for i in range(-H, W + H, 90):
            d.polygon([(i, 0), (i + 40, 0), (i + 40 - H, H), (i - H, H)], fill=(255, 255, 255, 30))
    overlay_band(img, (240, 104, 80), 300, 420, stripes, bottom=(260, 0.55))
    fig = Image.open(src).convert("RGBA")
    img.alpha_composite(photo(fig, src, 820, 780, 1290))
    capy = caption(img, "Kiedy na rozmowie pytają o Twoją największą wadę", (255, 255, 255), start=66)
    y = capy + 40
    y = bubble(img, 40, y, 560, "REKRUTERKA", "Jaka jest Pana największa wada?", (255, 255, 255, 255), (40, 24, 52), "left", 36, (226, 80, 60)) + 50
    y = bubble(img, 90, y, 520, "JA", "Chyba to, że za bardzo crunchuję.", (40, 24, 52, 255), (255, 255, 255), "right", 36, (112, 238, 142)) + 50
    y2 = bubble(img, 40, y, 560, "REKRUTERKA", "Super! Kiedy może Pan zacząć?", (255, 255, 255, 255), (40, 24, 52), "left", 36, (226, 80, 60))
    ImageDraw.Draw(img).ellipse((24, y + 50, 600, y2 + 8), outline=(228, 48, 48), width=7)
    pill(img, (40, y2 + 70), "RED FLAG", (228, 48, 48), (255, 255, 255), 30, -4)
    footer(img, (40, 24, 52), (255, 196, 61))
    img.convert("RGB").save(out)


# ------------------------------------------------------------------ CZW: niebieski blueprint u góry
def czw(src, out):
    img = base(src)
    def grid(b):
        d = ImageDraw.Draw(b)
        for x in range(0, W, 30):
            d.line((x, 0, x, H), fill=(255, 255, 255, 46 if x % 150 == 0 else 16), width=2 if x % 150 == 0 else 1)
        for y in range(0, H, 30):
            d.line((0, y, W, y), fill=(255, 255, 255, 46 if y % 150 == 0 else 16), width=2 if y % 150 == 0 else 1)
    overlay_band(img, (22, 86, 168), 330, 380, grid, bottom=(240, 0.6))
    q = quad_of(src)
    xs = [p[0] for p in q]; ys = [p[1] for p in q]
    pw, ph = max(xs) - min(xs), max(ys) - min(ys)
    sw = 600; sh = int(sw * ph / max(pw, 1))
    pap = Image.new("RGBA", (sw, sh), (255, 255, 255, 255)); pd = ImageDraw.Draw(pap)
    k = sw / 600
    L = int(70 * k)
    y = int(40 * k)
    pd.text((L, y), "Unity", font=pop(int(80 * k), "Bold"), fill=(20, 30, 60)); y += int(92 * k)
    pd.text((L, y), "Developer", font=pop(int(60 * k), "Bold"), fill=(20, 30, 60)); y += int(100 * k)
    pd.text((L, y), "WYMAGANIA:", font=mono(int(36 * k), True), fill=(90, 100, 130)); y += int(66 * k)
    y0 = y
    for ln in ["3 lata", "w Unreal", "Engine 5"]:
        pd.text((L + int(60 * k), y), ln, font=pop(int(58 * k), "Bold"), fill=(200, 30, 30)); y += int(74 * k)
    pd.ellipse((L + int(30 * k), y0 - int(18 * k), sw - int(30 * k), y + int(14 * k)), outline=(228, 48, 48), width=max(5, int(8 * k)))
    fig = put_on_surface(Image.open(src).convert("RGBA"), src, q, pap, inset=0.0)
    img.alpha_composite(photo(fig, src, 960, 560, 1300))
    d = ImageDraw.Draw(img)
    d.text((40, 32), "// OFERTA_PRACY.uasset", font=mono(26, True), fill=(160, 210, 255))
    capy = caption(img, "Kiedy oferta na Unity Developera wymaga 3 lat w Unrealu", (255, 255, 255), y=86, start=60)
    pill(img, (36, capy + 40), "Unity ≠ Unreal", (255, 196, 61), (12, 46, 108), 30, 5)
    footer(img, (12, 46, 108), (255, 255, 255))
    img.convert("RGB").save(out)


# ------------------------------------------------------------------ PT: zieleń u góry, dymki
def pt(src, out):
    img = base(src)
    def bubbles(b):
        d = ImageDraw.Draw(b); rnd = random.Random(11)
        for _ in range(26):
            x, y = rnd.randint(-40, W), rnd.randint(-20, 700)
            s = rnd.randint(60, 110)
            d.rounded_rectangle((x, y, x + s, y + s * 0.62), radius=18, outline=(255, 255, 255, 60), width=5)
            d.polygon([(x + 14, y + s * 0.62), (x + 34, y + s * 0.62), (x + 12, y + s * 0.62 + 20)], fill=(255, 255, 255, 60))
    overlay_band(img, (28, 150, 100), 300, 420, bubbles, bottom=(240, 0.5))
    q = quad_of(src)
    xs = [p[0] for p in q]; ys = [p[1] for p in q]
    pw, ph = max(xs) - min(xs), max(ys) - min(ys)
    sw = 500; sh = int(sw * ph / max(pw, 1))
    scr = Image.new("RGBA", (sw, sh), (246, 247, 251, 255)); d = ImageDraw.Draw(scr)
    k = sw / 500
    d.rectangle((0, 0, sw, int(120 * k)), fill=(255, 255, 255))
    d.ellipse((int(24 * k), int(28 * k), int(88 * k), int(92 * k)), fill=(112, 238, 142))
    d.text((int(42 * k), int(38 * k)), "R", font=pop(int(40 * k), "Bold"), fill=(14, 70, 50))
    d.text((int(104 * k), int(40 * k)), "Rekruterka", font=pop(int(36 * k), "Bold"), fill=(20, 24, 40))
    yb = int(170 * k)
    msg = ["Hi! Let's continue", "in English, okay?"]
    bh = int((40 + 58 * len(msg)) * k)
    d.rounded_rectangle((int(24 * k), yb, sw - int(40 * k), yb + bh), radius=int(30 * k), fill=(255, 255, 255), outline=(220, 224, 234), width=2)
    for i, ln in enumerate(msg):
        d.text((int(50 * k), yb + int((20 + 58 * i) * k)), ln, font=pop(int(40 * k), "Bold"), fill=(20, 24, 40))
    d.ellipse((int(10 * k), yb - int(14 * k), sw - int(24 * k), yb + bh + int(14 * k)), outline=(228, 48, 48), width=max(4, int(6 * k)))
    d.text((int(30 * k), yb + bh + int(30 * k)), "pisze…", font=pop(int(30 * k), "Medium"), fill=(140, 146, 165))
    fig = put_on_surface(Image.open(src).convert("RGBA"), src, q, scr, inset=0.0)
    img.alpha_composite(photo(fig, src, 880, 560, 1300))
    capy = caption(img, "Kiedy w CV jest „angielski: biegły”, a rekruterka odpisuje:", (255, 255, 255), start=60)
    pill(img, (40, capy + 40), "CV: angielski – biegły", (14, 70, 50), (210, 250, 228), 28, -5)
    pill(img, (740, capy + 120), "Google Translate?", (255, 255, 255), (14, 70, 50), 26, 6)
    footer(img, (14, 70, 50), (236, 255, 170))
    img.convert("RGB").save(out)


if __name__ == "__main__":
    {"pon": pon, "czw": czw, "pt": pt}[sys.argv[1]](sys.argv[2], sys.argv[3])
    print("ok", sys.argv[3])
