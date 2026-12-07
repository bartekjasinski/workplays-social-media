"""WorkPlays TikTok – odcinek „Opowiedz coś o sobie” (2026-12-07).

Inny wygląd niż poprzednie odcinki (żeby filmiki się od siebie różniły):
- tło: ciepłe śliwkowo-bordowe zamiast granatu, poświaty bursztyn + koral,
- akcent odcinka: bursztyn (255,196,61); zieleń WorkPlays tylko w CTA,
- hook jako okno wideorozmowy (REC, licznik czasu), w którym rekruterka „pisze” pytanie,
- zamiast osobnej sceny na każdy punkt: transkrypt rozmowy – trzy dymki „zdań” dokładane jeden pod drugim
  + stoper 30 s, którego pierścień zapełnia się w trakcie,
- „bez życiorysu od przedszkola”: oś czasu przedszkole → … przekreślana.
Użycie: python3 render_osobie.py <maskotka.mp4|none> <out.mp4> [czasy podglądu...]
"""
import math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

LOGO_PATH = "/home/claude/workplays-social-media/templates/logo_alpha.png"
W, H, FPS = 1080, 1920, 30
END = 30.7
LIME = (112, 238, 142); WHITE = (245, 245, 245); GREY = (196, 170, 190); RED = (255, 92, 92)
DARK = (34, 14, 34); AMBER = (255, 196, 61); CORAL = (255, 128, 104); PLUM = (74, 30, 72)
FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FM = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"
_fc = {}
def F(p, s):
    k = (p, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, s)
    return _fc[k]
def cl(x): return max(0.0, min(1.0, x))
def eo(t): t = cl(t); return 1 - (1 - t) ** 3
def back(t):
    t = cl(t); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
def lerp(a, b, t): return a + (b - a) * t

# timingi z transkrypcji take 1
T = dict(hook=0.10, bubble=0.14, pada=3.03, cv=5.46, cvi=6.40,
         trzy=7.47, z1=8.67, rola=11.27, silnik=11.87, best=13.50,
         z2=14.20, proj=14.95, ty=18.13, z3=19.19, studio=21.36, rola2=22.25,
         sek=23.51, bez=24.64, przed=25.58, cta=26.77)
SCENES = [("hook", 0.0), ("cv", T["cv"]), ("trzy", T["trzy"]), ("sek", T["sek"]), ("cta", T["cta"]), ("end", 99)]

logo = Image.open(LOGO_PATH).convert("RGBA")

GRAD = Image.new("RGB", (1, H))
for y in range(H):
    k = y / H; GRAD.putpixel((0, y), (int(lerp(46, 16, k)), int(lerp(16, 6, k)), int(lerp(44, 22, k))))
GRAD = GRAD.resize((W, H)).convert("RGBA")
def bg(t):
    s = 8; g = Image.new("RGBA", (W // s, H // s), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    cx = (W * 0.25 + 240 * math.sin(t * 0.28)) / s; cy = (H * 0.25 + 180 * math.cos(t * 0.22)) / s
    d.ellipse([cx - 60, cy - 60, cx + 60, cy + 60], fill=(255, 170, 60, 55))
    cx2 = (W * 0.8 - 200 * math.sin(t * 0.25 + 1)) / s; cy2 = (H * 0.72 + 120 * math.sin(t * 0.2)) / s
    d.ellipse([cx2 - 55, cy2 - 55, cx2 + 55, cy2 + 55], fill=(255, 90, 90, 45))
    g = g.filter(ImageFilter.GaussianBlur(20)).resize((W, H), Image.BILINEAR)
    f = GRAD.copy(); f.alpha_composite(g)
    # delikatna siatka kropek (inna faktura niż w poprzednich odcinkach)
    return f

DOTS = Image.new("RGBA", (W, H), (0, 0, 0, 0))
_dd = ImageDraw.Draw(DOTS)
for yy in range(40, H, 48):
    for xx in range(24 + (24 if (yy // 48) % 2 else 0), W, 48):
        _dd.ellipse((xx, yy, xx + 4, yy + 4), fill=(255, 255, 255, 18))

def txt(d, xy, s, f, fill=WHITE, a=1.0, anchor="la"):
    d.text(xy, s, font=f, fill=fill + (int(255 * cl(a)),), anchor=anchor)
def pill(d, cx, cy, s, f, a=1.0, bgc=AMBER, fg=DARK, padx=30, pady=16):
    tw = d.textlength(s, font=f); w, h = tw + 2 * padx, f.size + 2 * pady
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], h / 2, fill=bgc + (int(255 * cl(a)),))
    d.text((cx, cy + 2), s, font=f, fill=fg + (int(255 * cl(a)),), anchor="mm")
    return w
def marker(d, x1, x2, y, k, col=AMBER, w=8):
    if k <= 0: return
    xe = lerp(x1, x2, cl(k)); pts = []
    n = 16
    for i in range(n + 1):
        x = lerp(x1, xe, i / n); pts.append((x, y + 3 * math.sin(i * 0.9)))
    d.line(pts, fill=col + (255,), width=w, joint="curve")

# ---------------------------------------------------------------- HOOK: okno wideorozmowy
def s_hook(d, t):
    lt = t - T["hook"]; a = cl(lt / 0.2); k = back(lt / 0.45)
    x0, y0, x1, y1 = 90, 170 + 40 * (1 - k), W - 90, 830 + 40 * (1 - k)
    d.rounded_rectangle([x0, y0, x1, y1], 36, fill=(24, 10, 26, int(235 * a)), outline=(255, 255, 255, int(40 * a)), width=3)
    d.rounded_rectangle([x0, y0, x1, y0 + 80], 36, fill=(255, 255, 255, int(22 * a)))
    blink = 1 if int(t * 2) % 2 == 0 else 0.35
    d.ellipse([x0 + 36, y0 + 26, x0 + 64, y0 + 54], fill=RED + (int(255 * a * blink),))
    txt(d, (x0 + 80, y0 + 40), "REC", F(FB, 30), WHITE, a, "lm")
    mm = int(t); txt(d, (x1 - 40, y0 + 40), f"Rozmowa · 00:{mm:02d}", F(FM, 30), GREY, a, "rm")
    # awatar rekruterki
    cx, cy = x0 + 110, y0 + 190
    d.ellipse([cx - 56, cy - 56, cx + 56, cy + 56], fill=CORAL + (int(255 * a),))
    txt(d, (cx, cy + 2), "R", F(FB, 56), DARK, a, "mm")
    txt(d, (cx + 80, cy - 22), "Rekruterka", F(FB, 40), WHITE, a, "lm")
    txt(d, (cx + 80, cy + 24), "Studio gier · etap 1", F(FM, 28), GREY, a, "lm")
    # dymek z pisanym pytaniem
    lb = t - T["bubble"]
    if lb > 0:
        ab = cl(lb / .2); by = y0 + 290
        d.rounded_rectangle([x0 + 50, by, x1 - 50, by + 200], 30, fill=(255, 255, 255, int(240 * ab)))
        d.polygon([(x0 + 90, by), (x0 + 150, by), (x0 + 100, by - 40)], fill=(255, 255, 255, int(240 * ab)))
        full = "Opowiedz coś o sobie."; n = int(len(full) * cl(lb / 1.0))
        txt(d, (x0 + 90, by + 100), full[:n] + ("|" if n < len(full) and int(t * 6) % 2 else ""), F(FB, 66), DARK, ab, "lm")
    l3 = t - T["pada"]
    if l3 > 0:
        txt(d, (W / 2, 950 + 25 * (1 - eo(l3 / .3))), "Tak zaczyna się", F(FM, 56), GREY, l3 / .2, "mm")
        txt(d, (W / 2, 1030 + 25 * (1 - eo((l3 - .12) / .3))), "prawie każda rozmowa", F(FB, 64), AMBER, (l3 - .12) / .2, "mm")

# ---------------------------------------------------------------- CV: nie recytuj
CVL = ["2008–2011  Przedszkole nr 12", "2011–2019  Szkoła podstawowa", "2019–2023  Liceum, mat-fiz",
       "2023  Kurs Unity (online)", "2024  Game jam, 2. miejsce", "Hobby: gry, rower, gry", "Znajomość MS Office"]
def s_cv(d, t):
    lt = t - T["cv"]
    a = cl(lt / .2)
    d.rounded_rectangle([140, 170, W - 140, 900], 24, fill=(255, 255, 255, int(235 * a)))
    txt(d, (190, 220), "CV", F(FB, 54), DARK, a)
    for i, s in enumerate(CVL):
        li = lt - .05 * i
        txt(d, (190, 320 + i * 78), s, F(FM, 36), (70, 60, 80), cl(li / .15))
    ls = t - T["cvi"]
    if ls > 0:
        k = back(ls / .35)
        st = Image.new("RGBA", (760, 200), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([6, 6, 754, 194], 26, outline=RED + (255,), width=12)
        sd.text((380, 102), "NIE RECYTUJ", font=F(FB, 92), fill=RED + (255,), anchor="mm")
        st = st.rotate(-8, expand=True, resample=Image.BICUBIC)
        sz = max(1, int(st.width * (1.6 - 0.6 * k)))
        st = st.resize((sz, max(1, int(st.height * sz / st.width))), Image.LANCZOS)
        st.putalpha(st.split()[3].point(lambda v: int(v * cl(ls / .12))))
        d._image.alpha_composite(st, (int(W / 2 - st.width / 2), int(560 - st.height / 2)))

# ---------------------------------------------------------------- 3 ZDANIA: transkrypt + stoper
def stopwatch(d, cx, cy, r, prog, a):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(24, 10, 26, int(220 * a)))
    d.arc([cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8], 0, 360, fill=(255, 255, 255, int(40 * a)), width=14)
    if prog > 0:
        d.arc([cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8], -90, -90 + 360 * prog, fill=AMBER + (int(255 * a),), width=14)
    d.rounded_rectangle([cx - 16, cy - r - 30, cx + 16, cy - r - 6], 6, fill=AMBER + (int(255 * a),))
    txt(d, (cx, cy + 2), f"{int(round(30 * prog)):02d}s", F(FB, 46), WHITE, a, "mm")

def bubble(d, y, num, title, lt, body):
    a = cl(lt / .2); k = eo(lt / .35); x = 90 + 60 * (1 - k)
    h = 230
    d.rounded_rectangle([x, y, W - 90, y + h], 30, fill=(255, 255, 255, int(28 * a)), outline=AMBER + (int(160 * a),), width=3)
    d.ellipse([x + 26, y + 28, x + 106, y + 108], fill=AMBER + (int(255 * a),))
    txt(d, (x + 66, y + 70), str(num), F(FB, 54), DARK, a, "mm")
    txt(d, (x + 130, y + 68), title, F(FB, 52), WHITE, a, "lm")
    body(d, x, y, a)

def s_trzy(d, t):
    lt = t - T["trzy"]
    txt(d, (110, 150), "POWIEDZ", F(FB, 56), GREY, cl(lt / .2), "lm")
    k = back(lt / .4)
    txt(d, (110, 230), "3 ZDANIA", F(FB, int(110 * max(k, .05))), AMBER, cl(lt / .15), "lm")
    prog = cl((t - T["z1"]) / (T["sek"] - T["z1"]))
    stopwatch(d, W - 210, 200, 110, prog, cl(lt / .3))
    # 1
    l1 = t - T["z1"]
    if l1 > 0:
        def b1(d, x, y, a):
            px = x + 40
            for key, lab in [("rola", "rola"), ("silnik", "silnik"), ("best", "w czym jesteś najlepszy")]:
                f = F(FB, 36); w = d.textlength(lab, font=f) + 52
                l = t - T[key]
                if l > 0:
                    kk = back(l / .35)
                    pill(d, px + w / 2, y + 172, lab, F(FB, max(1, int(36 * kk))), cl(l / .15), padx=26, pady=12)
                px += w + 18
        bubble(d, 380, 1, "Kim jesteś teraz", l1, b1)
    l2 = t - T["z2"]
    if l2 > 0:
        def b2(d, x, y, a):
            l = t - T["proj"]
            if l > 0: txt(d, (x + 130, y + 138), "1 projekt, z którego jesteś dumny", F(FM, 38), GREY, cl(l / .2), "lm")
            l3 = t - T["ty"]
            if l3 > 0:
                txt(d, (x + 130, y + 186), "i co zrobiłeś TY", F(FB, 40), WHITE, cl(l3 / .15), "lm")
                w = d.textlength("i co zrobiłeś TY", font=F(FB, 40))
                marker(d, x + 130, x + 130 + w, y + 212, (l3 - .1) / .35)
        bubble(d, 640, 2, "Jeden projekt", l2, b2)
    l3 = t - T["z3"]
    if l3 > 0:
        def b3(d, x, y, a):
            for i, (key, lab) in enumerate([("studio", "to studio"), ("rola2", "ta rola")]):
                l = t - T[key]
                if l > 0:
                    kk = back(l / .35); px = x + 150 + i * 240
                    pill(d, px, y + 172, lab, F(FB, max(1, int(40 * kk))), cl(l / .15), bgc=CORAL, padx=28, pady=12)
        bubble(d, 900, 3, "Dlaczego właśnie tu", l3, b3)

# ---------------------------------------------------------------- 30 SEKUND
STEPS = ["Przedszkole", "Liceum", "Studia", "…"]
def s_sek(d, t):
    lt = t - T["sek"]; k = back(lt / .45)
    txt(d, (W / 2, 330), "30", F(FB, int(300 * max(k, .05))), AMBER, cl(lt / .15), "mm")
    txt(d, (W / 2, 520), "SEKUND", F(FB, 96), WHITE, cl((lt - .2) / .2), "mm")
    lb = t - T["bez"]
    if lb > 0:
        txt(d, (W / 2, 660 + 20 * (1 - eo(lb / .3))), "bez życiorysu od przedszkola", F(FM, 50), GREY, lb / .2, "mm")
        y = 820
        d.line([(150, y), (lerp(150, W - 150, eo(lb / .6)), y)], fill=(255, 255, 255, 90), width=4)
        for i, s in enumerate(STEPS):
            li = lb - .1 * i
            if li < 0: continue
            x = 150 + i * (W - 300) / (len(STEPS) - 1)
            d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=GREY + (int(255 * cl(li / .15)),))
            txt(d, (x, y + 52), s, F(FM, 32), GREY, cl(li / .15), "mm")
        lp = t - T["przed"]
        if lp > 0:
            d.line([(120, y - 70), (lerp(120, W - 120, eo(lp / .35)), y + 110)], fill=RED + (255,), width=10)

# ---------------------------------------------------------------- CTA
def s_cta(d, t, frame):
    lt = t - T["cta"]; k = back(lt / .45); a = cl(lt / .2)
    lw = int(520 * max(k, .05)); lg = logo.resize((lw, max(1, int(logo.height * lw / logo.width))), Image.LANCZOS)
    lg.putalpha(lg.split()[3].point(lambda v: int(v * a)))
    frame.alpha_composite(lg, (int(W / 2 - lw / 2), int(420 - lg.height / 2)))
    txt(d, (W / 2, 600), "workplays.it", F(FB, 120), LIME, (lt - .2) / .2, "mm")
    l4 = lt - .55
    txt(d, (W / 2, 715 + 25 * (1 - eo(l4 / .3))), "Praca w gamedevie", F(FM, 58), WHITE, l4 / .25, "mm")
    l3 = lt - .9; bob = 6 * math.sin(lt * 6) if l3 > .4 else 0
    pill(d, W / 2, 850 + bob + 30 * (1 - eo(l3 / .3)), "Daj się znaleźć  >", F(FB, 60), l3 / .2, bgc=LIME, padx=50, pady=26)

DRAW = dict(hook=s_hook, cv=s_cv, trzy=s_trzy, sek=s_sek)
OFF = 120
def board(t, frame):
    for i in range(len(SCENES) - 1):
        name, st = SCENES[i]; nxt = SCENES[i + 1][1]
        if st <= t < nxt:
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
            if name == "cta": s_cta(d, t, layer)
            else: DRAW[name](d, t)
            out = cl((nxt - t) / 0.18); dy = int(-40 * (1 - out))
            if out < 1: layer.putalpha(layer.split()[3].point(lambda v: int(v * out)))
            frame.alpha_composite(layer, (0, dy + OFF))

BUST = 600; BH = 512
BX, BY = W - BUST + 30, H - BH
GLOW = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(GLOW).ellipse([BX + 90, BY + 60, BX + BUST - 90, BY + BUST + 120], fill=(255, 160, 80, 70))
GLOW = GLOW.filter(ImageFilter.GaussianBlur(60))

def main():
    src, out = sys.argv[1], sys.argv[2]
    previews = [float(x) for x in sys.argv[3:]]
    keycol = os.environ.get("KEYCOL", "0x00A73C")
    mf = None
    if src != "none":
        mf = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf",
            f"fps={FPS},crop=960:820:0:0,colorkey={keycol}:0.26:0.10,despill=type=green,scale={BUST}:{BH}",
            "-pix_fmt", "rgba", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    enc = None
    if not previews:
        enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    n = int(END * FPS); last = None; fsz = BUST * BH * 4
    for i in range(n):
        t = i / FPS
        if mf:
            raw = mf.stdout.read(fsz)
            if raw and len(raw) == fsz: last = Image.frombytes("RGBA", (BUST, BH), raw)
        if previews and not any(abs(t - p) < 0.5 / FPS for p in previews): continue
        fr = bg(t); fr.alpha_composite(DOTS); board(t, fr); fr.alpha_composite(GLOW)
        if last is not None:
            ent = eo(t / 0.35); fr.alpha_composite(last, (BX, int(BY + (1 - ent) * 200)))
        if previews: fr.convert("RGB").save(f"prev_{t:05.2f}.jpg", quality=85)
        else: enc.stdin.write(fr.tobytes())
    if mf: mf.stdout.close(); mf.wait()
    if enc: enc.stdin.close(); enc.wait()

if __name__ == "__main__":
    main()
