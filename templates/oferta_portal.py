#!/usr/bin/env python3
"""WorkPlays – „Oferta tygodnia” w oprawie nowego workplays.it (od 23.12.2026; wariant domyślny „e”
w oferta_template.py). Prośba Bartka 23.12: grafika zgodna z nową odsłoną strony i z nowym logo.

Elementy przeniesione ze strony:
  - tło #f4f5f2, czarny pasek #101110 z nowym logo (templates/logo_wp_on_dark.png),
  - font strony: Familjen Grotesk (templates/fonts/FamiljenGrotesk-VF.ttf, waga 400–700),
    etykiety: JetBrains Mono, akcent miętowy #6ef08a,
  - karta oferty jak na liście ofert: kafel z logo firmy, tytuł, „Firma · Miasto · Tryb”, tagi
    (czarny „Polecane” z zielonym tekstem, szare poziom/technologie, pastelowa kategoria),
    zielony badge z widełkami, przycisk „Aplikuj”, „N dni do końca”,
  - każdy format (4:5, 1:1, 9:16) składany osobno.

JSON (jak oferta_template.py) + opcjonalnie: "logo_url" (hiringOrganization.logo z JSON-LD),
"mode" (Stacjonarna/Hybrydowa/Zdalna), "category" (np. Marketing), "valid_through" (ISO z JSON-LD),
"week". Wszystkie dane tylko z JSON-LD oferty.
"""
import datetime, io, os, urllib.parse, urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, "fonts")
BG = (244, 245, 242)
INK = (16, 17, 16)
SUBTLE = (106, 112, 103)
MINT = (110, 240, 138)
CARD = (255, 255, 255)
FEAT = (240, 250, 241)          # tło „polecanej” karty
FEAT_BORDER = (205, 236, 210)
SAL_BG = (220, 245, 224)
SAL_FG = (16, 92, 38)
CHIP = (236, 237, 233)
CAT = (255, 236, 214); CAT_FG = (170, 88, 20)
W = 1080


def fam(size, wght=700):
    f = ImageFont.truetype(os.path.join(FD, "FamiljenGrotesk-VF.ttf"), size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def mono(size, bold=True):
    return ImageFont.truetype(os.path.join(FD, "JetBrainsMono-Bold.ttf" if bold else "JetBrainsMono-Regular.ttf"), size)


def tw(d, s, f):
    b = d.textbbox((0, 0), s, font=f); return b[2] - b[0]


def wrap(d, s, f, mw):
    out, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if tw(d, t, f) <= mw or not cur: cur = t
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out


def shadow_card(img, box, r, fill, border=None, blur=28, alpha=38, off=14):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((box[0], box[1] + off, box[2], box[3] + off), radius=r, fill=(20, 30, 20, alpha))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(img).rounded_rectangle(box, radius=r, fill=fill, outline=border, width=3 if border else 0)


def chip(d, x, y, text, f, bg, fg, padx=22, h=None):
    h = h or int(f.size * 1.85)
    w = tw(d, text, f) + 2 * padx
    d.rounded_rectangle((x, y, x + w, y + h), radius=h // 2, fill=bg)
    bb = d.textbbox((0, 0), text, font=f)
    d.text((x + padx, y + (h - (bb[3] - bb[1])) // 2 - bb[1]), text, font=f, fill=fg)
    return w


def fetch_logo(url, cache_dir=None):
    """Logo firmy przez proxy obrazów workplays.it (domena DigitalOcean bywa zablokowana)."""
    if not url:
        return None
    prox = "https://workplays.it/_next/image?url=" + urllib.parse.quote(url, safe="") + "&w=384&q=75"
    import ssl, subprocess
    ca = os.environ.get("SSL_CERT_FILE") or os.environ.get("REQUESTS_CA_BUNDLE") or "/root/.ccr/ca-bundle.crt"
    ctx = ssl.create_default_context(cafile=ca) if os.path.exists(ca) else ssl.create_default_context()
    for u in (prox, url):
        try:
            with urllib.request.urlopen(u, timeout=20, context=ctx) as r:
                return Image.open(io.BytesIO(r.read())).convert("RGBA")
        except Exception:
            pass
        try:  # zapasowo curl (zna ustawienia proxy środowiska)
            data = subprocess.run(["curl", "-sfL", "-m", "20", u], capture_output=True, timeout=30).stdout
            if data:
                return Image.open(io.BytesIO(data)).convert("RGBA")
        except Exception:
            pass
    return None


def logo_tile(img, box, o, logo):
    d = ImageDraw.Draw(img)
    r = int((box[2] - box[0]) * 0.18)
    d.rounded_rectangle(box, radius=r, fill=(255, 255, 255), outline=(226, 228, 222), width=3)
    if logo is not None:
        s = (box[2] - box[0]) * 0.78
        lg = logo.copy(); lg.thumbnail((int(s), int(s)), Image.LANCZOS)
        m = Image.new("L", (box[2] - box[0], box[3] - box[1]), 0)
        ImageDraw.Draw(m).rounded_rectangle((3, 3, m.width - 3, m.height - 3), radius=r - 3, fill=255)
        tile = Image.new("RGBA", m.size, (0, 0, 0, 0))
        tile.alpha_composite(lg, ((m.width - lg.width) // 2, (m.height - lg.height) // 2))
        tile.putalpha(Image.fromarray(__import__("numpy").minimum(__import__("numpy").asarray(tile.split()[3]), __import__("numpy").asarray(m))))
        img.alpha_composite(tile, (box[0], box[1]))
    else:
        d.rounded_rectangle(box, radius=r, fill=INK)
        f = fam(int((box[2] - box[0]) * 0.45))
        t = o["company"][:1].upper()
        d.text(((box[0] + box[2] - tw(d, t, f)) // 2, box[1] + (box[3] - box[1]) * 0.2), t, font=f, fill=MINT)


def days_left(o):
    vt = o.get("valid_through")
    if not vt:
        return None
    try:
        end = datetime.date.fromisoformat(vt[:10])
        ref = datetime.date.fromisoformat(o["post_date"]) if o.get("post_date") else datetime.date.today()
        n = (end - ref).days
        return n if n > 0 else None
    except Exception:
        return None


LAYOUT = {
    1350: dict(bar=110, logo=50, head=64, pad=56, tile=150, title=78, meta=34, chip=28, sal=88, btn=40, gap=1.0, details=False),
    1080: dict(bar=96, logo=44, head=0, pad=48, tile=124, title=66, meta=30, chip=25, sal=74, btn=34, gap=0.8, details=False),
    1920: dict(bar=130, logo=58, head=84, pad=64, tile=190, title=100, meta=40, chip=32, sal=112, btn=46, gap=1.25, details=True),
}


def render(o, H=1350, logo=None):
    L = LAYOUT[H]
    M = 60
    img = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(img)
    week = o.get("week") or datetime.date.today().isocalendar()[1]

    # pasek górny jak na stronie
    d.rectangle((0, 0, W, L["bar"]), fill=INK)
    lg = Image.open(os.path.join(HERE, "logo_wp_on_dark.png")).convert("RGBA")
    s = L["logo"] / lg.height
    lg = lg.resize((round(lg.width * s), L["logo"]), Image.LANCZOS)
    img.alpha_composite(lg, (M, (L["bar"] - L["logo"]) // 2))
    lab = f"OFERTA TYGODNIA · Nº {week:02d}"
    fl = mono(int(L["bar"] * 0.2))
    d.text((W - M - tw(d, lab, fl), int(L["bar"] * 0.39)), lab, font=fl, fill=MINT)

    # --- zawartość karty (mierzymy, potem rysujemy)
    cx0, cx1 = M, W - M
    P = L["pad"]
    inner = cx1 - cx0 - 2 * P
    ft = fam(L["title"])
    tsize = L["title"]
    while True:
        tl = wrap(d, o["title"], ft, inner)
        if len(tl) <= 3 or tsize < 44: break
        tsize -= 4; ft = fam(tsize)
    fmeta = fam(L["meta"], 500)
    meta = " · ".join([x for x in [o["company"], o.get("location"), o.get("mode")] if x])
    ml = wrap(d, meta, fmeta, inner)
    fchip = fam(L["chip"], 600)
    chips = [("Polecane", INK, MINT)]
    if o.get("level"): chips.append((o["level"], CHIP, INK))
    for t in (o.get("tags") or [])[:3]: chips.append((t, CHIP, INK))
    if o.get("category"): chips.append((o["category"], CAT, CAT_FG))
    # zawijanie chipów
    rows, cur, x = [], [], 0
    for c in chips:
        w = tw(d, c[0], fchip) + 44 + 12
        if x + w > inner and cur: rows.append(cur); cur, x = [], 0
        cur.append(c); x += w
    if cur: rows.append(cur)
    chip_h = int(fchip.size * 1.85)
    fsal = fam(L["sal"]); sal = o["salary"].replace(" – ", "–").replace(" - ", "–")
    while tw(d, sal, fsal) > inner - 60: fsal = fam(fsal.size - 4)
    sal_h = int(fsal.size * 1.2) + 60
    fbtn = fam(L["btn"])
    btn_h = int(L["btn"] * 2.3)
    det = []
    if L.get("details"):
        if o.get("project"): det.append(("PROJEKT", o["project"]))
        if o.get("contract"): det.append(("UMOWA", o["contract"]))
        if o.get("location"): det.append(("GDZIE", " · ".join(x for x in [o.get("location"), o.get("mode")] if x)))
    fdk, fdv = mono(24), fam(34, 600)
    det_lines = [(k, wrap(d, v, fdv, inner - 200)) for k, v in det]
    det_h = sum(len(v) * 44 + 30 for _, v in det_lines) + (int(26 * L["gap"]) if det else 0)

    g = L["gap"]
    parts_h = (L["tile"] + int(28 * g) + len(tl) * int(tsize * 1.04) + int(14 * g) + len(ml) * int(L["meta"] * 1.3)
               + int(26 * g) + len(rows) * (chip_h + 12) + det_h + int(30 * g) + sal_h + int(34 * g) + btn_h)
    card_h = parts_h + 2 * P
    # nagłówek nad kartą (jak „81 ofert pracy…” na stronie) – tylko gdy jest miejsce
    head_txt = "Oferta tygodnia w gamedevie"
    fh = fam(L["head"]) if L["head"] else None
    hl = []
    if fh:
        hl = wrap(d, head_txt, fh, W - 2 * M)
        if len(hl) > 1:
            hl = ["Oferta tygodnia", "w gamedevie"]
    foot_h = 70
    avail = H - L["bar"] - foot_h
    head_h = len(hl) * int(L["head"] * 1.15) + 30 if fh else 0
    free = max(avail - card_h - head_h, 30)
    y = L["bar"] + free * 0.45
    if fh:
        for i, ln in enumerate(hl):
            d.text((M, y + i * int(L["head"] * 1.15)), ln, font=fh, fill=INK)
        y += head_h
    card = (cx0, int(y), cx1, int(y + card_h))
    shadow_card(img, card, 40, FEAT, FEAT_BORDER)
    d = ImageDraw.Draw(img)
    x0, yy = cx0 + P, card[1] + P
    T = L["tile"]
    logo_tile(img, (x0, yy, x0 + T, yy + T), o, logo)
    d = ImageDraw.Draw(img)
    # „N dni do końca” w prawym górnym rogu karty
    dl = days_left(o)
    fnew = fam(int(L["chip"]), 600)
    nh = int(fnew.size * 1.85); nw = tw(d, "Nowa", fnew) + 72
    nx = cx1 - P - nw
    d.rounded_rectangle((nx, yy, nx + nw, yy + nh), radius=nh // 2, fill=(220, 245, 224))
    d.ellipse((nx + 22, yy + nh / 2 - 7, nx + 36, yy + nh / 2 + 7), fill=(40, 180, 80))
    bb = d.textbbox((0, 0), "Nowa", font=fnew)
    d.text((nx + 48, yy + (nh - (bb[3] - bb[1])) // 2 - bb[1]), "Nowa", font=fnew, fill=SAL_FG)
    if dl:
        tdl = f"{dl} dni do końca"; fdl = fam(int(L["meta"] * 0.8), 500)
        d.text((cx1 - P - tw(d, tdl, fdl), yy + nh + 16), tdl, font=fdl, fill=SUBTLE)
    yy += T + int(28 * g)
    for ln in tl:
        d.text((x0, yy), ln, font=ft, fill=INK); yy += int(tsize * 1.04)
    yy += int(14 * g)
    for ln in ml:
        d.text((x0, yy), ln, font=fmeta, fill=(70, 74, 68)); yy += int(L["meta"] * 1.3)
    yy += int(26 * g)
    for row in rows:
        x = x0
        for t, bg, fg in row:
            x += chip(d, x, yy, t, fchip, bg, fg) + 12
        yy += chip_h + 12
    if det_lines:
        yy += int(26 * g)
        for k, vl in det_lines:
            d.line((x0, yy, cx1 - P, yy), fill=(205, 222, 207), width=2)
            d.text((x0, yy + 20), k, font=fdk, fill=SUBTLE)
            vy = yy + 12
            for ln in vl:
                d.text((x0 + 200, vy), ln, font=fdv, fill=INK); vy += 44
            yy += len(vl) * 44 + 30
    yy += int(30 * g)
    # widełki
    d.rounded_rectangle((x0, yy, cx1 - P, yy + sal_h), radius=28, fill=SAL_BG)
    bb = d.textbbox((0, 0), sal, font=fsal)
    d.text((x0 + 32, yy + (sal_h - (bb[3] - bb[1])) // 2 - bb[1] - 8), sal, font=fsal, fill=SAL_FG)
    note = (o.get("salary_note") or "miesięcznie")
    fn = mono(int(L["chip"] * 0.8), False)
    d.text((cx1 - P - 30 - tw(d, note.upper(), fn), yy + sal_h - int(fn.size * 1.9)), note.upper(), font=fn, fill=SAL_FG)
    yy += sal_h + int(34 * g)
    # przycisk
    bt = "Aplikuj na workplays.it"
    bw = tw(d, bt, fbtn) + 2 * int(L["btn"] * 1.1) + int(L["btn"] * 1.4)
    d.rounded_rectangle((x0, yy, x0 + bw, yy + btn_h), radius=btn_h // 2, fill=MINT)
    bb = d.textbbox((0, 0), bt, font=fbtn)
    tx = x0 + int(L["btn"] * 1.1)
    d.text((tx, yy + (btn_h - (bb[3] - bb[1])) // 2 - bb[1]), bt, font=fbtn, fill=INK)
    ax, ay, a = tx + tw(d, bt, fbtn) + int(L["btn"] * 0.5), yy + btn_h // 2, int(L["btn"] * 0.7)
    d.line((ax, ay, ax + a, ay), fill=INK, width=5)
    d.line((ax + a * .55, ay - a * .4, ax + a + 1, ay), fill=INK, width=5)
    d.line((ax + a * .55, ay + a * .4, ax + a + 1, ay), fill=INK, width=5)

    # stopka
    ff = mono(22, False)
    ft2 = "Oferty pracy w gamedev i tech · z widełkami"
    d.text((M, H - foot_h + 12), ft2, font=ff, fill=SUBTLE)
    fw = fam(26, 700); d.text((W - M - tw(d, "workplays.it", fw), H - foot_h + 8), "workplays.it", font=fw, fill=INK)
    return img


def export_all(o, base):
    logo = fetch_logo(o.get("logo_url"))
    for H, suf in [(1350, "_4x5"), (1080, "_1x1"), (1920, "_9x16")]:
        render(o, H, logo).convert("RGB").save(base + suf + ".png", optimize=True)


if __name__ == "__main__":
    import json, sys
    o = json.load(open(sys.argv[1], encoding="utf-8"))
    export_all(o, os.path.splitext(sys.argv[2])[0]); print("ok")
