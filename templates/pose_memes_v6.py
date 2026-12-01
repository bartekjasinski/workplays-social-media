#!/usr/bin/env python3
"""Memy v6 (tydzień 2026-11-30): nowe pozy maskotki z ElevenLabs (gemini-3-pro-image na bazie assets/),
każdy mem z innym układem, tłem i kolorystyką.

  pon – koral → śliwka, ukośne pasy, dymki czatu z rozmowy po lewej, postać z kubkiem kawy po prawej
  czw – „blueprint”: niebieska siatka jak w edytorze, ogłoszenie naklejone na kartkę trzymaną przez postać
  pt  – mięta → limonka, wzór dymków, wiadomość po angielsku naklejona na ekran telefonu

Użycie: python3 pose_memes_v6.py <pon|czw|pt> <src.png> <out.png>
"""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pose_tools import cutout, put_on_card
from pose_memes import quad_of, pill, place, footer
from meme_v4 import pop, mono, tw, wrap, fit, vgrad

W, H = 1080, 1350


def cut_light_bg(path):
    """Wycina postać z jasnoszarego tła: usuwa jasne, nienasycone piksele połączone z krawędzią
    (tło + cień podłogi), potem lekko zjada krawędź, żeby nie zostawała szara obwódka."""
    import numpy as np
    from scipy import ndimage
    im = Image.open(path).convert("RGB"); a = np.asarray(im).astype(int)
    mx, mn = a.max(2), a.min(2)
    sat = (mx - mn) / np.maximum(mx, 1)
    cand = (sat < 0.08) & (mx > 140)
    lab, n = ndimage.label(cand)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    bg = ndimage.binary_dilation(bg, iterations=2)
    alpha = Image.fromarray(((~bg) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.0))
    out = im.convert("RGBA"); out.putalpha(alpha)
    return out


def put_on_surface(fig, orig_path, quad, content, inset=0.0, thr=205):
    """Nakleja treść na kartkę/ekran tylko tam, gdzie w oryginale była biała powierzchnia
    – palce i dłonie zostają na wierzchu."""
    import numpy as np
    from scipy import ndimage
    from pose_tools import _coeffs
    cx = sum(p[0] for p in quad) / 4; cy = sum(p[1] for p in quad) / 4
    q = [(p[0] + (cx - p[0]) * inset, p[1] + (cy - p[1]) * inset) for p in quad]
    Wc, Hc = content.size
    warp = content.transform(fig.size, Image.PERSPECTIVE, _coeffs(q, [(0, 0), (Wc, 0), (Wc, Hc), (0, Hc)]), Image.BICUBIC)
    a = np.asarray(Image.open(orig_path).convert("RGB")).astype(int)
    mx, mn = a.max(2), a.min(2)
    white = (mn > thr) & ((mx - mn) < 30)
    poly = Image.new("L", fig.size, 0); ImageDraw.Draw(poly).polygon([tuple(p) for p in quad], fill=255)
    m = white & (np.asarray(poly) > 0)
    lab, n = ndimage.label(m)
    if n:
        sizes = ndimage.sum(m, lab, range(1, n + 1)); m = lab == (int(np.argmax(sizes)) + 1)
    m = ndimage.binary_fill_holes(m) & ~ndimage.binary_dilation(~white & (np.asarray(poly) > 0) & ~ndimage.binary_fill_holes(m) , iterations=0) if False else m
    mask = Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.8))
    wa = np.asarray(warp.split()[3]).astype(float) * (np.asarray(mask).astype(float) / 255)
    warp.putalpha(Image.fromarray(wa.astype("uint8")))
    out = fig.copy(); out.alpha_composite(warp)
    return out


def caption(img, text, color, y=60, start=64, mw=960, x=None, align="center"):
    d = ImageDraw.Draw(img)
    s = text.upper()
    f = fit(d, s, mw, start, 40, 4, lambda z: pop(z, "Bold"))
    for ln in wrap(d, s, f, mw):
        xx = (W - tw(d, ln, f)) // 2 if align == "center" else x
        d.text((xx, y), ln, font=f, fill=color)
        y += int(f.size * 1.16)
    return y


def bubble(img, x, y, w, who, text, bg, fg, tail="left", size=36, hl=None):
    d0 = ImageDraw.Draw(img)
    f1, f2 = pop(24, "Bold"), pop(size, "Medium")
    lines = wrap(d0, text, f2, w - 60)
    h = 40 + 34 + len(lines) * int(size * 1.3) + 26
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle((x + 6, y + 12, x + w + 6, y + h + 12), radius=36, fill=(0, 0, 0, 60))
    lay = lay.filter(ImageFilter.GaussianBlur(10))
    img.alpha_composite(lay)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x, y, x + w, y + h), radius=36, fill=bg)
    tx = x + 24 if tail == "left" else x + w - 54
    d.polygon([(tx, y + h - 2), (tx + 30, y + h - 2), (tx + (0 if tail == "left" else 30), y + h + 28)], fill=bg)
    d.text((x + 30, y + 26), who, font=f1, fill=fg if hl is None else hl)
    yy = y + 64
    for ln in lines:
        d.text((x + 30, yy), ln, font=f2, fill=fg)
        yy += int(size * 1.3)
    return y + h


# ------------------------------------------------------------------ PON: koral → śliwka, ukośne pasy, czat
def pon(src, out):
    img = vgrad(W, H, (255, 240, 226), (255, 205, 190))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for i in range(-H, W + H, 90):
        ld.polygon([(i, 0), (i + 40, 0), (i + 40 - H, H), (i - H, H)], fill=(240, 110, 80, 26))
    img = Image.alpha_composite(img, lay)
    capy = caption(img, "Kiedy na rozmowie pytają o Twoją największą wadę", (92, 36, 84), start=66)
    fig = cut_light_bg(src)
    img = place(img, fig, 820, 770, 30)
    y = capy + 40
    y = bubble(img, 40, y, 560, "REKRUTERKA", "Jaka jest Pana największa wada?", (255, 255, 255, 255), (40, 24, 52), "left", 36, (226, 80, 60)) + 50
    y = bubble(img, 90, y, 520, "JA", "Chyba to, że za bardzo crunchuję.", (40, 24, 52, 255), (255, 255, 255), "right", 36, (112, 238, 142)) + 50
    y2 = bubble(img, 40, y, 560, "REKRUTERKA", "Super! Kiedy może Pan zacząć?", (255, 255, 255, 255), (40, 24, 52), "left", 36, (226, 80, 60))
    d = ImageDraw.Draw(img)
    d.ellipse((24, y + 50, 600, y2 + 8), outline=(228, 48, 48), width=7)
    pill(img, (40, y2 + 70), "🚩 red flag", (255, 196, 61), (40, 24, 52), 30, -4) if False else pill(img, (40, y2 + 70), "RED FLAG", (228, 48, 48), (255, 255, 255), 30, -4)
    footer(img, (40, 24, 52), (255, 196, 61))
    img.convert("RGB").save(out)


# ------------------------------------------------------------------ CZW: blueprint
def czw(src, out):
    img = vgrad(W, H, (236, 244, 255), (206, 224, 252))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for x in range(0, W, 30):
        ld.line((x, 0, x, H), fill=(30, 90, 180, 60 if x % 150 == 0 else 24), width=2 if x % 150 == 0 else 1)
    for y in range(0, H, 30):
        ld.line((0, y, W, y), fill=(30, 90, 180, 60 if y % 150 == 0 else 24), width=2 if y % 150 == 0 else 1)
    img = Image.alpha_composite(img, lay)
    d = ImageDraw.Draw(img)
    d.text((40, 32), "// OFERTA_PRACY.uasset", font=mono(26, True), fill=(30, 90, 180))
    capy = caption(img, "Kiedy oferta na Unity Developera wymaga 3 lat w Unrealu", (12, 46, 108), y=86, start=60)
    q = quad_of(src)
    # treść kartki
    xs = [p[0] for p in q]; ys = [p[1] for p in q]
    pw, ph = max(xs) - min(xs), max(ys) - min(ys)
    sw = 600; sh = int(sw * ph / max(pw, 1))
    pap = Image.new("RGBA", (sw, sh), (255, 255, 255, 255)); pd = ImageDraw.Draw(pap)
    k = sw / 600
    L = int(70 * k)  # lewy margines – lewa dłoń zasłania brzeg kartki
    y = int(40 * k)
    pd.text((L, y), "Unity", font=pop(int(80 * k), "Bold"), fill=(20, 30, 60)); y += int(92 * k)
    pd.text((L, y), "Developer", font=pop(int(60 * k), "Bold"), fill=(20, 30, 60)); y += int(100 * k)
    pd.text((L, y), "WYMAGANIA:", font=mono(int(36 * k), True), fill=(90, 100, 130)); y += int(66 * k)
    y0 = y
    for ln in ["3 lata", "w Unreal", "Engine 5"]:
        pd.text((L + int(60 * k), y), ln, font=pop(int(58 * k), "Bold"), fill=(200, 30, 30)); y += int(74 * k)
    pd.ellipse((L + int(30 * k), y0 - int(18 * k), sw - int(30 * k), y + int(14 * k)), outline=(228, 48, 48), width=max(5, int(8 * k)))
    fig = put_on_surface(cut_light_bg(src), src, q, pap, inset=0.0)
    img = place(img, fig, 980, 560, 40)
    pill(img, (40, capy + 40), "Silnik: ¯\\_(ツ)_/¯", (255, 196, 61), (12, 46, 108), 28, 5) if False else pill(img, (36, capy + 40), "Unity ≠ Unreal", (255, 196, 61), (12, 46, 108), 30, 5)
    footer(img, (12, 46, 108), (255, 255, 255))
    img.convert("RGB").save(out)


# ------------------------------------------------------------------ PT: mięta → limonka, wzór dymków, telefon
def pt(src, out):
    img = vgrad(W, H, (210, 250, 228), (236, 255, 170))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    rnd = random.Random(11)
    for _ in range(22):
        x, y = rnd.randint(-40, W), rnd.randint(240, H)
        s = rnd.randint(60, 110)
        ld.rounded_rectangle((x, y, x + s, y + s * 0.62), radius=18, outline=(20, 120, 80, 45), width=5)
        ld.polygon([(x + 14, y + s * 0.62), (x + 34, y + s * 0.62), (x + 12, y + s * 0.62 + 20)], fill=(20, 120, 80, 45))
    img = Image.alpha_composite(img, lay)
    capy = caption(img, "Kiedy w CV jest „angielski: biegły”, a rekruterka odpisuje:", (14, 70, 50), start=60)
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
    cut = src.replace('.png', '_cut.png')  # gotowy wycinek (tło + cień podłogi usunięte), jeśli istnieje
    base = cut_light_bg(src)
    fig = put_on_surface(base, src, q, scr, inset=0.0)
    img = place(img, fig, 900, 560, 40)
    pill(img, (40, capy + 60), "CV: angielski – biegły", (14, 70, 50), (210, 250, 228), 28, -5)
    pill(img, (720, capy + 150), "Google Translate?", (255, 255, 255), (14, 70, 50), 26, 6)
    footer(img, (14, 70, 50), (236, 255, 170))
    img.convert("RGB").save(out)


if __name__ == "__main__":
    {"pon": pon, "czw": czw, "pt": pt}[sys.argv[1]](sys.argv[2], sys.argv[3])
    print("ok", sys.argv[3])
