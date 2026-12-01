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
    img = vgrad(W, H, (255, 138, 101), (92, 36, 84))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for i in range(-H, W + H, 90):
        ld.polygon([(i, 0), (i + 40, 0), (i + 40 - H, H), (i - H, H)], fill=(255, 255, 255, 18))
    img = Image.alpha_composite(img, lay)
    capy = caption(img, "Kiedy na rozmowie pytają o Twoją największą wadę", (255, 255, 255), start=66)
    fig = cutout(src)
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
    img = vgrad(W, H, (22, 86, 168), (12, 46, 108))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for x in range(0, W, 30):
        ld.line((x, 0, x, H), fill=(255, 255, 255, 40 if x % 150 == 0 else 14), width=2 if x % 150 == 0 else 1)
    for y in range(0, H, 30):
        ld.line((0, y, W, y), fill=(255, 255, 255, 40 if y % 150 == 0 else 14), width=2 if y % 150 == 0 else 1)
    img = Image.alpha_composite(img, lay)
    d = ImageDraw.Draw(img)
    d.text((40, 32), "// OFERTA_PRACY.uasset", font=mono(26, True), fill=(140, 200, 255))
    capy = caption(img, "Kiedy oferta na Unity Developera wymaga 3 lat w Unrealu", (255, 255, 255), y=86, start=60)
    q = quad_of(src)
    # treść kartki
    xs = [p[0] for p in q]; ys = [p[1] for p in q]
    pw, ph = max(xs) - min(xs), max(ys) - min(ys)
    sw = 600; sh = int(sw * ph / max(pw, 1))
    pap = Image.new("RGBA", (sw, sh), (255, 255, 255, 255)); pd = ImageDraw.Draw(pap)
    k = sw / 600
    y = int(28 * k)
    pd.text((int(30 * k), y), "Unity", font=pop(int(84 * k), "Bold"), fill=(20, 30, 60)); y += int(96 * k)
    pd.text((int(30 * k), y), "Developer", font=pop(int(68 * k), "Bold"), fill=(20, 30, 60)); y += int(110 * k)
    pd.text((int(30 * k), y), "WYMAGANIA:", font=mono(int(40 * k), True), fill=(90, 100, 130)); y += int(70 * k)
    for ln in ["3 lata", "w Unreal", "Engine 5"]:
        pd.text((int(30 * k), y), ln, font=pop(int(70 * k), "Bold"), fill=(200, 30, 30)); y += int(80 * k)
    pd.ellipse((int(6 * k), y - int(262 * k), sw - int(20 * k), y + int(16 * k)), outline=(228, 48, 48), width=max(5, int(8 * k)))
    fig = put_on_card(cutout(src), q, pap, inset=0.03)
    img = place(img, fig, 980, 560, 40)
    pill(img, (40, capy + 40), "Silnik: ¯\\_(ツ)_/¯", (255, 196, 61), (12, 46, 108), 28, 5) if False else pill(img, (36, capy + 40), "Unity ≠ Unreal", (255, 196, 61), (12, 46, 108), 30, 5)
    footer(img, (255, 255, 255), (12, 46, 108))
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
    base = Image.open(cut).convert('RGBA') if os.path.exists(cut) else cutout(src)
    fig = put_on_card(base, q, scr, inset=0.04)
    img = place(img, fig, 900, 560, 40)
    pill(img, (40, capy + 60), "CV: angielski – biegły", (14, 70, 50), (210, 250, 228), 28, -5)
    pill(img, (720, capy + 150), "Google Translate?", (255, 255, 255), (14, 70, 50), 26, 6)
    footer(img, (14, 70, 50), (236, 255, 170))
    img.convert("RGB").save(out)


if __name__ == "__main__":
    {"pon": pon, "czw": czw, "pt": pt}[sys.argv[1]](sys.argv[2], sys.argv[3])
    print("ok", sys.argv[3])
