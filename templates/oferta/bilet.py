#!/usr/bin/env python3
"""Oferta tygodnia – „bilet” (wersja A z 23.12.2026): układ dawnej karty-biletu, wykonanie od nowa.
HTML + Chromium (playwright): prawdziwe wycięcia i perforacja, ikony i kolory z workplays.it, nowe logo.
    python3 bilet.py --url https://workplays.it/offer/... --lead "Jedno zdanie o pracy." --out media/…/wt-oferta
"""
import argparse, base64, html, os
from playwright.sync_api import sync_playwright
from dane import pobierz

HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(HERE)
b64 = lambda p: base64.b64encode(open(p, "rb").read()).decode()
I = {  # ikony „Warunki” ze strony oferty (duotone 256×256)
 "pin": '<path class="t" d="M128 24a80 80 0 0 0-80 80c0 72 80 128 80 128s80-56 80-128a80 80 0 0 0-80-80Zm0 112a32 32 0 1 1 32-32 32 32 0 0 1-32 32Z"/><path d="M128 64a40 40 0 1 0 40 40 40 40 0 0 0-40-40Zm0 64a24 24 0 1 1 24-24 24 24 0 0 1-24 24Zm0-112a88.1 88.1 0 0 0-88 88c0 31.4 14.5 64.7 42 96.3a254.200 254.200 0 0 0 41.400 38.300 8 8 0 0 0 9.200 0 254.200 254.200 0 0 0 41.400-38.300c27.500-31.600 42-64.900 42-96.300a88.100 88.100 0 0 0-88-88Zm0 206c-16.500-13-72-60.800-72-118a72 72 0 0 1 144 0c0 57.200-55.500 105-72 118Z"/>',
 "laptop": '<path class="t" d="M216,72V176H40V72A16,16,0,0,1,56,56H200A16,16,0,0,1,216,72Z"/><path d="M232,168h-8V72a24,24,0,0,0-24-24H56A24,24,0,0,0,32,72v96H24a8,8,0,0,0-8,8v16a24,24,0,0,0,24,24H216a24,24,0,0,0,24-24V176A8,8,0,0,0,232,168ZM48,72a8,8,0,0,1,8-8H200a8,8,0,0,1,8,8v96H48ZM224,192a8,8,0,0,1-8,8H40a8,8,0,0,1-8-8v-8H224ZM152,88a8,8,0,0,1-8,8H112a8,8,0,0,1,0-16h32A8,8,0,0,1,152,88Z"/>',
 "doc": '<path class="t" d="M136,228V196l64-64,32,32-64,64Z"/><g fill="none" stroke="currentColor" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"><path d="M100,224H56a8,8,0,0,1-8-8V40a8,8,0,0,1,8-8h88l48,48v12"/><path d="M88,104h56M88,144h36"/><path d="M136,228V196l64-64,32,32-64,64Z"/></g>',
 "clock": '<path class="t" d="M224,128a96,96,0,1,1-96-96A96,96,0,0,1,224,128Z"/><path d="M128,24A104,104,0,1,0,232,128,104.11,104.11,0,0,0,128,24Zm0,192a88,88,0,1,1,88-88A88.1,88.1,0,0,1,128,216Zm64-88a8,8,0,0,1-8,8H128a8,8,0,0,1-8-8V72a8,8,0,0,1,16,0v48h48A8,8,0,0,1,192,128Z"/>',
 "cal": '<path class="t" d="M216,48V88H40V48a8,8,0,0,1,8-8H208A8,8,0,0,1,216,48Z"/><path d="M208,32H184V24a8,8,0,0,0-16,0v8H88V24a8,8,0,0,0-16,0v8H48A16,16,0,0,0,32,48V208a16,16,0,0,0,16,16H208a16,16,0,0,0,16-16V48A16,16,0,0,0,208,32ZM72,48v8a8,8,0,0,0,16,0V48h80v8a8,8,0,0,0,16,0V48h24V80H48V48ZM208,208H48V96H208V208Z"/>',
}
# rozmiary na format: H, góra logo, start biletu, dół biletu, tytuł, lead?, padding, kafel, widełki
FMT = {"_4x5": dict(H=1350, hd=54, top=146, bot=1296, title=114, lead=1, pad=60, tile=112, sal=124, fact=37, gap=1.0),
       "_1x1": dict(H=1080, hd=48, top=134, bot=1032, title=94, lead=0, pad=54, tile=92, sal=112, fact=34, gap=.8),
       "_9x16": dict(H=1920, hd=170, top=292, bot=1560, title=126, lead=1, pad=60, tile=140, sal=124, fact=40, gap=1.25)}


MOTYW = {"ciemny": dict(bg="#0e0f0e", body="#1b1e1b", ink="#f4f5f2", sub="#a6ada3", lead="#c9cec6", logo="logo_wp_on_dark.png", duo=.55, ram=""),
         "jasny": dict(bg="#e3e6e0", body="#ffffff", ink="#101110", sub="#6a7067", lead="#434841", logo="logo_wp_on_light.png", duo=1, ram="outline:2.5px solid #dfe2dc;outline-offset:-2.5px")}


def strona(o, L):
    C = MOTYW[o.get("motyw", "ciemny")]
    e = lambda s: html.escape(str(s))
    facts = [("pin", o["city"]), ("laptop", o["mode"] and {"Hybrydowa": "Hybrydowo", "Zdalna": "Zdalnie", "Stacjonarna": "Stacjonarnie"}.get(o["mode"], o["mode"])),
             ("doc", o["contract"]), ("clock", o["dimension"])]
    facts = [(i, v) for i, v in facts if v]
    F = "".join(f'<li><svg viewBox="0 0 256 256">{I[i]}</svg>{e(v)}</li>' for i, v in facts)
    logo = f'<img class="co" src="{o["logo"]}">' if o["logo"] else ""
    g = L["gap"]
    return f"""<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:F;src:url(data:font/ttf;base64,{b64(T+'/fonts/FamiljenGrotesk-VF.ttf')});font-weight:400 700}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:{L['H']}px;background:{C['bg']};color:{C['ink']};font:500 36px/1.25 F;position:relative;overflow:hidden;-webkit-font-smoothing:antialiased}}
header{{position:absolute;left:60px;right:60px;top:{L['hd']}px;height:58px;display:flex;justify-content:space-between;align-items:center}}
header img{{height:58px}} header b{{font-size:36px;font-weight:600;letter-spacing:-.01em}}
#bg{{position:absolute;inset:0}}
.t{{position:absolute;left:60px;width:960px;top:{L['top']}px;height:{L['bot']-L['top']}px;display:flex;flex-direction:column}}
.up{{flex:1;padding:{L['pad']}px {L['pad']}px 0;display:flex;flex-direction:column;justify-content:space-between}}
.who{{display:flex;align-items:center;gap:28px;font-size:{int(L['tile']*.36)}px;line-height:1.15;font-weight:700;letter-spacing:-.01em}}
.who span{{display:block;font-weight:500;color:{C['sub']};font-size:.74em;letter-spacing:0;margin-top:4px}}
.co{{width:{L['tile']}px;height:{L['tile']}px;border-radius:{int(L['tile']*.19)}px;background:#fff;object-fit:contain;{C['ram']}}}
h1{{font-size:{L['title']}px;line-height:.96;font-weight:700;letter-spacing:-.035em;margin-left:-.04em;text-wrap:balance}}
.lead{{font-size:36px;line-height:1.3;color:{C['lead']};margin-top:{int(30*g)}px;text-wrap:pretty;max-width:800px}}
ul{{list-style:none;display:grid;grid-template-columns:auto 1fr;column-gap:72px;row-gap:{int(22*g)}px;font-size:{L['fact']}px;font-weight:600;letter-spacing:-.01em;padding-bottom:{int(L['pad']*.95)}px}}
li{{display:flex;align-items:center;gap:20px}} li svg{{width:1.25em;height:1.25em;fill:currentColor;flex:none}} .t path.t,li .t{{position:static;fill:#6ef08a;opacity:{C['duo']}}}
.st{{color:#101110;padding:{int(L['pad']*.8)}px {L['pad']}px {int(L['pad']*.92)}px}}
.sal{{font-size:{L['sal']}px;line-height:1;font-weight:700;letter-spacing:-.028em;white-space:nowrap;margin-left:-.03em}}
.go{{display:flex;justify-content:space-between;align-items:center;margin-top:{int(30*g)}px;font-size:36px;font-weight:600;line-height:1.2}}
.key{{background:#101110;color:#fff;font-size:38px;font-weight:700;letter-spacing:-.01em;border-radius:22px;padding:25px 34px 27px;display:flex;gap:20px;align-items:center}}
.key svg{{width:38px;height:38px}}
</style><body>
<svg id=bg width=1080 height={L['H']}></svg>
<header><img src="data:image/png;base64,{b64(T+'/'+C['logo'])}"><b>Oferta tygodnia</b></header>
<div class=t><div class=up>
 <div class=who>{logo}<div>{e(o['company'])}{f"<span>{e(o['niche'])}</span>" if o.get('niche') else ''}</div></div>
 <div><h1>{e(o['title'])}</h1>{f'<p class=lead>{e(o["lead"])}</p>' if L['lead'] and o.get('lead') else ''}</div>
 <ul>{F}</ul></div>
 <div class=st><div class=sal>{e(o['salary'])}</div>
 <div class=go><span>{'miesięcznie' if o['monthly'] else ''}{f"<br>oferta do {e(o['until'])}" if o['until'] else ''}</span>
 <div class=key>Aplikuj na workplays.it<svg viewBox="0 0 256 256" fill=none stroke="#6ef08a" stroke-width=24 stroke-linecap=round stroke-linejoin=round><path d="M40 128h172M144 60l68 68-68 68"/></svg></div></div></div>
</div>
<script>
document.fonts.ready.then(()=>{{
 const h=document.querySelector('h1'); let s={L['title']}; while((h.scrollWidth>h.clientWidth+2||h.offsetHeight>s*{'2.1' if L['H']<1200 else '3.05'})&&s>56)h.style.fontSize=(s-=2)+'px';
 const q=document.querySelector('.sal'); let z={L['sal']}; const mw=960-2*{L['pad']}; const r=document.createRange(); r.selectNodeContents(q); while(r.getBoundingClientRect().width>mw&&z>60)q.style.fontSize=(z-=1)+'px';
 const x0=60,x1=1020,y0={L['top']},y2={L['bot']},y1=Math.round(document.querySelector('.st').getBoundingClientRect().top),R=44,N=30,hr=7.5,st=26;
 // korpus i kupon: narożne wycięcia (N) + rząd dziurek na linii oderwania
 const body=`M${{x0+R}} ${{y0}}H${{x1-R}}A${{R}} ${{R}} 0 0 1 ${{x1}} ${{y0+R}}V${{y1-N}}A${{N}} ${{N}} 0 0 0 ${{x1-N}} ${{y1}}H${{x0+N}}A${{N}} ${{N}} 0 0 0 ${{x0}} ${{y1-N}}V${{y0+R}}A${{R}} ${{R}} 0 0 1 ${{x0+R}} ${{y0}}Z`;
 const stub=`M${{x0+N}} ${{y1}}H${{x1-N}}A${{N}} ${{N}} 0 0 0 ${{x1}} ${{y1+N}}V${{y2-R}}A${{R}} ${{R}} 0 0 1 ${{x1-R}} ${{y2}}H${{x0+R}}A${{R}} ${{R}} 0 0 1 ${{x0}} ${{y2-R}}V${{y1+N}}A${{N}} ${{N}} 0 0 0 ${{x0+N}} ${{y1}}Z`;
 const a=x0+N,b=x1-N,n=Math.floor((b-a-st)/st),off=(b-a-(n-1)*st)/2; let c=''; for(let i=0;i<n;i++)c+=`<circle cx="${{a+off+i*st}}" cy="${{y1}}" r="${{hr}}"/>`;
 document.getElementById('bg').innerHTML=`<path d="${{body}}" fill="{C['body']}"/><path d="${{stub}}" fill="#6ef08a"/><g fill="{C['bg']}">${{c}}</g>`;
 document.body.dataset.ok=1;
}});
</script>"""


def renderuj(o, base):
    with sync_playwright() as p:
        b = p.chromium.launch()
        for suf, L in FMT.items():
            pg = b.new_page(viewport=dict(width=1080, height=L["H"]))
            pg.set_content(strona(o, L)); pg.wait_for_selector("body[data-ok]", timeout=20000)
            pg.screenshot(path=base + suf + ".png"); pg.close()
        b.close()


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--url", required=True); a.add_argument("--lead"); a.add_argument("--niche"); a.add_argument("--title"); a.add_argument("--out", required=True)
    a = a.parse_args(); o = pobierz(a.url); o["lead"] = a.lead; o["niche"] = a.niche
    if a.title: o["title"] = a.title
    if not o["salary"]: raise SystemExit("Oferta nie ma widełek – wybierz inną.")
    renderuj(o, a.out); print("ok", a.out)
