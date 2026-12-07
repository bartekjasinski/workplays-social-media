#!/usr/bin/env python3
"""TEST v10 (7.12.2026): postać wycięta w ElevenLabs (birefnet-v2-bg-removal → PNG z przezroczystością)
na PEŁNYM, spójnym gradiencie – bez szarego tła i bez widocznego wtapiania.
Użycie: python3 pose_memes_v10_test.py <oryginal.png> <alpha.png> <out.png>
"""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pose_memes import quad_of, pill
from pose_memes_v6 import put_on_surface
from pose_memes_v9 import text_block, card, marker_underline
from meme_v4 import pop, tw, wrap
W, H = 1080, 1350

def gradient(c1, c2, c3):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = np.clip((xx / W) * 0.45 + (yy / H) * 0.75, 0, 1)
    a = np.zeros((H, W, 3), np.float32)
    for i in range(3):
        a[..., i] = np.where(t < .5, c1[i] + (c2[i] - c1[i]) * (t / .5), c2[i] + (c3[i] - c2[i]) * ((t - .5) / .5))
    img = Image.fromarray(a.astype("uint8")).convert("RGBA")
    # miękka poświata za postacią
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((40, 300, 780, 1150), fill=(255, 255, 255, 70))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
    d = ImageDraw.Draw(img)
    for y in range(10, H, 34):
        for x in range(10 + (17 if (y // 34) % 2 else 0), W, 34):
            d.ellipse((x, y, x + 5, y + 5), fill=(255, 255, 255, 34))
    return img

def place(img, fig, target_h, cx, bottom):
    bb = fig.getbbox(); fig = fig.crop(bb)
    s = target_h / fig.height
    fig = fig.resize((round(fig.width * s), round(fig.height * s)), Image.LANCZOS)
    x, y = int(cx - fig.width / 2), int(bottom - fig.height)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((x + fig.width * .15, bottom - 30, x + fig.width * .85, bottom + 30), fill=(30, 10, 60, 120))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    img.alpha_composite(fig, (x, y))

def main(orig, alpha, out):
    img = gradient((196, 176, 255), (140, 100, 235), (70, 40, 150))
    q = quad_of(orig)
    sw, sh_ = 520, 430
    scr = Image.new("RGBA", (sw, sh_), (255, 255, 255, 255)); d = ImageDraw.Draw(scr)
    d.rectangle((0, 0, sw, 64), fill=(236, 233, 250))
    d.text((24, 14), "Oferta dla Ciebie", font=pop(30, "Bold"), fill=(60, 40, 120))
    d.text((24, 92), "Senior Java", font=pop(58, "Bold"), fill=(20, 20, 40))
    d.text((24, 160), "Developer", font=pop(58, "Bold"), fill=(20, 20, 40))
    d.text((24, 248), "system bankowy", font=pop(40, "Medium"), fill=(90, 90, 120))
    d.text((24, 296), "COBOL mile widziany", font=pop(40, "Bold"), fill=(210, 40, 40))
    marker_underline(d, 20, 30 + tw(d, "COBOL mile widziany", pop(40, "Bold")), 362, (228, 48, 48), 7)
    fig = put_on_surface(Image.open(alpha).convert("RGBA"), orig, q, scr, inset=0.0)
    place(img, fig, 860, 380, 1110)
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
    S = 250
    st = Image.new("RGBA", (S, S), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.ellipse((0, 0, S - 1, S - 1), fill=(112, 238, 142)); sd.ellipse((14, 14, S - 15, S - 15), outline=(20, 70, 40), width=4)
    f = pop(80, "Bold"); sd.text(((S - tw(sd, "98%", f)) // 2, 50), "98%", font=f, fill=(14, 50, 30))
    f2 = pop(22, "Bold"); sd.text(((S - tw(sd, "DOPASOWANIA", f2)) // 2, 152), "DOPASOWANIA", font=f2, fill=(14, 50, 30))
    img.alpha_composite(st.rotate(14, expand=True, resample=Image.BICUBIC), (760, 460))
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(band).rectangle((0, 1120, W, H), fill=(40, 20, 90, 150))
    img.alpha_composite(band)
    text_block(img, "Kiedy rekruter pisze, że Twój profil pasuje idealnie", 60, 1140, 960, (255, 255, 255), 60, lines=2, align="center")
    ImageDraw.Draw(img).text((60, 1296), "workplays.it", font=pop(28, "SemiBold"), fill=(112, 238, 142))
    img.convert("RGB").save(out)

if __name__ == "__main__":
    main(*sys.argv[1:4]); print("ok")
