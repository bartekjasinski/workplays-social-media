#!/usr/bin/env python3
"""Memy v9 (tydzień 2026-12-07) – nowe pozy z ElevenLabs (laptop, clipboard, złota rama)
i trzy NOWE układy, inne niż w v7/v8:
  pon – postać po lewej, wiadomość od rekrutera po prawej + naklejka „98%”, podpis na dole (lila)
  czw – podpis wyrównany do lewej, pionowy pasek kroków formularza po prawej (musztarda)
  pt  – „galeria”: snop światła na postać, muzealna tabliczka z opisem dzieła (morski)
Postać zostaje na swoim jasnoszarym tle i jest wtapiana gradientem (jak v8, bez wycinania).

Użycie: python3 pose_memes_v9.py <pon|czw|pt> <src.png> <out.png>
"""
import os, sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pose_memes import quad_of, pill
from pose_memes_v6 import put_on_surface
from pose_memes_v7 import bg_color, photo
from meme_v4 import pop, mono, tw, wrap, fit

W, H = 1080, 1350


def mask_layer(color, fn, pattern=None):
    """Warstwa koloru z maską alfa liczoną funkcją fn(x, y) -> 0..1 (numpy)."""
    lay = Image.new("RGBA", (W, H), color + (255,))
    if pattern:
        p = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pattern(p); lay.alpha_composite(p)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    m = np.clip(fn(xx, yy), 0, 1)
    lay.putalpha(Image.fromarray((m * 255).astype("uint8")))
    return lay


def marker_underline(d, x0, x1, y, color, width=7, seed=3):
    """Odręczne podkreślenie markerem (lekko falujące, dwa pociągnięcia) zamiast elipsy."""
    rnd = random.Random(seed)
    for k in range(2):
        pts = []
        n = 14
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            pts.append((x, y + k * 9 + math.sin(i * 0.9 + k) * 2.5 + rnd.uniform(-1.2, 1.2)))
        d.line(pts, fill=color, width=width - 2 * k, joint="curve")


def smooth(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def text_block(img, text, x, y, mw, color, start, mn=34, lines=4, upper=True, align="left", lh=1.14):
    d = ImageDraw.Draw(img)
    s = text.upper() if upper else text
    f = fit(d, s, mw, start, mn, lines, lambda z: pop(z, "Bold"))
    for ln in wrap(d, s, f, mw):
        xx = x if align == "left" else x + (mw - tw(d, ln, f)) // 2
        d.text((xx, y), ln, font=f, fill=color)
        y += int(f.size * lh)
    return y


def card(img, box, fill, r=30, shadow=True, outline=None, width=0):
    if shadow:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((box[0] + 6, box[1] + 18, box[2] + 6, box[3] + 18), radius=r, fill=(20, 10, 40, 90))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
    ImageDraw.Draw(img).rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def logo_corner(img, x, y, color):
    d = ImageDraw.Draw(img)
    d.text((x, y), "workplays.it", font=pop(28, "SemiBold"), fill=color)


# ------------------------------------------------------------------ PON: lila, postać lewo, DM prawo, podpis dół
def pon(src, out):
    img = Image.new("RGBA", (W, H), bg_color(src) + (255,))
    LIL = (150, 120, 230)
    def dots(b):
        d = ImageDraw.Draw(b)
        for y in range(10, H, 34):
            for x in range(10 + (17 if (y // 34) % 2 else 0), W, 34):
                d.ellipse((x, y, x + 6, y + 6), fill=(255, 255, 255, 46))
    # lila wchodzi od prawej-góry i z dołu
    # laptop: treść ekranu
    q = quad_of(src)
    sw, sh = 520, 430
    scr = Image.new("RGBA", (sw, sh), (255, 255, 255, 255)); d = ImageDraw.Draw(scr)
    d.rectangle((0, 0, sw, 64), fill=(236, 233, 250))
    d.text((24, 14), "Oferta dla Ciebie", font=pop(30, "Bold"), fill=(60, 40, 120))
    d.text((24, 92), "Senior Java", font=pop(58, "Bold"), fill=(20, 20, 40))
    d.text((24, 160), "Developer", font=pop(58, "Bold"), fill=(20, 20, 40))
    d.text((24, 248), "system bankowy", font=pop(40, "Medium"), fill=(90, 90, 120))
    d.text((24, 296), "COBOL mile widziany", font=pop(40, "Bold"), fill=(210, 40, 40))
    marker_underline(d, 20, 24 + tw(d, "COBOL mile widziany", pop(40, "Bold")) + 6, 362, (228, 48, 48), 7)
    from pose_memes_v6 import put_on_surface as pos
    fig = pos(Image.open(src).convert("RGBA"), src, q, scr, inset=0.0)
    img.alpha_composite(photo(fig, src, 900, 390, 1090))
    img.alpha_composite(mask_layer(LIL, lambda x, y: np.maximum(smooth((x - 660) / 140) * smooth((1080 - y) / 60), smooth((y - 1070) / 50)), dots))
    # DM od rekrutera (prawo-góra)
    bx = (560, 90, 1040, 520)
    card(img, bx, (255, 255, 255, 255), r=34)
    d = ImageDraw.Draw(img)
    d.ellipse((bx[0] + 30, bx[1] + 30, bx[0] + 100, bx[1] + 100), fill=(255, 196, 61))
    d.text((bx[0] + 50, bx[1] + 40), "R", font=pop(40, "Bold"), fill=(60, 40, 120))
    d.text((bx[0] + 120, bx[1] + 34), "Rekruter", font=pop(32, "Bold"), fill=(20, 20, 40))
    d.text((bx[0] + 120, bx[1] + 74), "wiadomość prywatna · teraz", font=pop(22, "Medium"), fill=(130, 130, 150))
    y = bx[1] + 134
    for ln in wrap(d, "Cześć! Twój profil pasuje do naszej oferty idealnie. Kiedy możemy pogadać?", pop(32, "Medium"), bx[2] - bx[0] - 60):
        d.text((bx[0] + 30, y), ln, font=pop(32, "Medium"), fill=(30, 30, 50)); y += 44
    y += 14
    d.rounded_rectangle((bx[0] + 30, y, bx[2] - 30, y + 64), radius=16, fill=(246, 244, 252))
    d.text((bx[0] + 50, y + 14), "Twój stack: Unity · C# · 3 gry", font=pop(26, "SemiBold"), fill=(90, 70, 160))
    # naklejka 98%
    S = 250
    st = Image.new("RGBA", (S, S), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.ellipse((0, 0, S - 1, S - 1), fill=(112, 238, 142))
    sd.ellipse((14, 14, S - 15, S - 15), outline=(20, 70, 40), width=4)
    f = pop(80, "Bold"); sd.text(((S - tw(sd, "98%", f)) // 2, 50), "98%", font=f, fill=(14, 50, 30))
    f2 = pop(22, "Bold")
    sd.text(((S - tw(sd, "DOPASOWANIA", f2)) // 2, 152), "DOPASOWANIA", font=f2, fill=(14, 50, 30))
    st = st.rotate(14, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(st, (760, 460))
    # podpis na dole
    text_block(img, "Kiedy rekruter pisze, że Twój profil pasuje idealnie", 60, 1140, 960, (255, 255, 255), 60, lines=2, align="center")
    logo_corner(img, 60, 1296, (40, 20, 90))
    img.convert("RGB").save(out)


# ------------------------------------------------------------------ CZW: musztarda, podpis do lewej, kroki formularza po prawej
def czw(src, out):
    img = Image.new("RGBA", (W, H), bg_color(src) + (255,))
    MUS = (240, 186, 50)
    def lines(b):
        d = ImageDraw.Draw(b)
        for y in range(0, H, 46):
            d.line((0, y, W, y), fill=(255, 255, 255, 40), width=2)
        d.line((70, 0, 70, H), fill=(220, 70, 60, 90), width=3)
    img.alpha_composite(mask_layer(MUS, lambda x, y: np.maximum(smooth((470 - y) / 160), smooth((x - 700) / 160) * smooth((1240 - y) / 200)), lines))
    q = quad_of(src)
    sw, sh = 420, 600
    pap = Image.new("RGBA", (sw, sh), (255, 255, 255, 255)); d = ImageDraw.Draw(pap)
    d.text((26, 22), "DOŚWIADCZENIE", font=pop(40, "Bold"), fill=(30, 30, 50))
    y = 96
    for lab in ["Firma", "Stanowisko", "Od – do", "Obowiązki"]:
        d.text((26, y), lab + ":", font=pop(30, "SemiBold"), fill=(110, 110, 130))
        d.line((26, y + 62, sw - 26, y + 62), fill=(170, 170, 190), width=3); y += 90
    d.text((26, y + 6), "(wszystko jest", font=pop(34, "Bold"), fill=(210, 40, 40))
    d.text((26, y + 50), "w załączonym CV)", font=pop(34, "Bold"), fill=(210, 40, 40))
    fig = put_on_surface(Image.open(src).convert("RGBA"), src, q, pap, inset=0.0)
    img.alpha_composite(photo(fig, src, 980, 420, 1330))
    # podpis
    yb = text_block(img, "Kiedy załączasz CV, a formularz każe przepisać je ręcznie", 60, 64, 940, (40, 26, 0), 66, lines=3)
    # kroki
    steps = [("Załącz CV", "done"), ("Dane osobowe", "done"), ("Doświadczenie", "now"), ("Edukacja", ""), ("Umiejętności", ""),
             ("Portfolio", ""), ("List motywacyjny", ""), ("Ankieta", ""), ("Test osobowości", "")]
    bx = (720, yb + 40, 1040, yb + 40 + 92 * len(steps) + 40)
    card(img, bx, (255, 255, 255, 240), r=28)
    d = ImageDraw.Draw(img)
    y = bx[1] + 30
    for i, (s, st) in enumerate(steps):
        cx, cy = bx[0] + 50, y + 26
        if i < len(steps) - 1:
            d.line((cx, cy + 24, cx, cy + 92 - 24), fill=(210, 210, 220), width=4)
        col = (46, 170, 90) if st == "done" else (230, 120, 30) if st == "now" else (200, 200, 212)
        d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=col)
        d.text((cx - tw(d, str(i + 1), pop(24, "Bold")) // 2, cy - 18), str(i + 1), font=pop(24, "Bold"), fill=(255, 255, 255))
        d.text((cx + 40, cy - 18), s, font=pop(26, "Bold" if st == "now" else "Medium"), fill=(30, 30, 50) if st else (150, 150, 165))
        y += 92
    pill(img, (bx[0] - 20, bx[1] - 34), "KROK 3 Z 9", (210, 40, 40), (255, 255, 255), 28, 6)
    logo_corner(img, 60, 1296, (60, 40, 0))
    img.convert("RGB").save(out)


# ------------------------------------------------------------------ PT: galeria, snop światła, tabliczka muzealna
def pt(src, out):
    img = Image.new("RGBA", (W, H), bg_color(src) + (255,))
    TEAL = (18, 92, 98)
    def wall(b):
        d = ImageDraw.Draw(b)
        for x in range(0, W, 60):
            d.rectangle((x, 0, x + 28, H), fill=(255, 255, 255, 14))
    # ściana galerii: morska po bokach i u góry, jasny „snop” w środku na postać
    def m(x, y):
        cone_half = 200 + (y / H) * 260
        inside = smooth((cone_half - np.abs(x - 540)) / 120)
        return np.clip(1 - inside * smooth((y - 200) / 120), 0, 1)
    q = quad_of(src)
    sw, sh = 470, 180
    strip = Image.new("RGBA", (sw, sh), (255, 255, 255, 255)); d = ImageDraw.Draw(strip)
    f = pop(140, "Bold"); d.text(((sw - tw(d, "404", f)) // 2, -12), "404", font=f, fill=(210, 40, 40))
    fig = put_on_surface(Image.open(src).convert("RGBA"), src, q, strip, inset=0.0)
    img.alpha_composite(photo(fig, src, 820, 540, 1180))
    img.alpha_composite(mask_layer(TEAL, m, wall))
    # lampa galeryjna u góry
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((430, 300, 650, 336), radius=14, fill=(30, 30, 36))
    d.polygon([(460, 336), (620, 336), (590, 360), (490, 360)], fill=(50, 50, 58))
    # podpis
    text_block(img, "Kiedy po 37 aplikacjach klikasz link do portfolio w swoim CV", 60, 60, 960, (255, 255, 255), 60, lines=3, align="center")
    # tabliczka muzealna
    bx = (600, 1070, 1030, 1290)
    card(img, bx, (248, 244, 232, 255), r=10)
    d = ImageDraw.Draw(img)
    d.text((bx[0] + 30, bx[1] + 24), "Moje portfolio", font=pop(36, "Bold"), fill=(30, 30, 40))
    d.text((bx[0] + 30, bx[1] + 72), "Link w CV, 2026", font=pop(26, "Medium"), fill=(90, 90, 100))
    d.text((bx[0] + 30, bx[1] + 112), "Wysłane do 37 studiów", font=pop(26, "Medium"), fill=(90, 90, 100))
    d.text((bx[0] + 30, bx[1] + 158), "Stan: 404 Not Found", font=pop(28, "Bold"), fill=(200, 40, 40))
    pill(img, (40, 1262), "workplays.it", TEAL, (210, 240, 236), 26)
    img.convert("RGB").save(out)


if __name__ == "__main__":
    {"pon": pon, "czw": czw, "pt": pt}[sys.argv[1]](sys.argv[2], sys.argv[3])
    print("ok", sys.argv[3])
