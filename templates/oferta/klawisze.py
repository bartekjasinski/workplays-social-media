#!/usr/bin/env python3
"""Oferta tygodnia – „klawisze” (wersja B z 23.12.2026). Pomysł z nowego logo, które jest klawiszem:
widełki oferty wpisane na klawiszach 3D, a spacja to „Aplikuj na workplays.it”.
Render: three.js w Chromium, światło sumowane z wielu próbek (miękkie cienie). Dane: dane.py.
    python3 klawisze.py --url https://workplays.it/offer/... --out media/…/wt-oferta
"""
import argparse, base64, html, json, os
from playwright.sync_api import sync_playwright
from dane import pobierz

HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(HERE)
b64 = lambda p: base64.b64encode(open(p, "rb").read()).decode()
# cy = środek bloku klawiszy na obrazie (px), kw = szerokość bloku (px)
FMT = {"_4x5": dict(H=1350, hd=60, top=186, cy=968, kw=980, title=132, tile=108, fact=38),
       "_1x1": dict(H=1080, hd=46, top=132, cy=716, kw=970, title=104, tile=88, fact=34, one=80),
       "_9x16": dict(H=1920, hd=170, top=330, cy=1270, kw=970, title=138, tile=124, fact=39)}

# postać stojąca na klawiszu „–” (opcja --postac): h = wysokość, cx = środek, dol = stopy (px)
POSTAC = {"_4x5": dict(h=525, cx=924, dol=768), "_1x1": dict(h=404, cx=925, dol=512, title=92), "_9x16": dict(h=525, cx=924, dol=1068)}

JS = r"""
async function klawisze(cfg){
 await document.fonts.load('700 100px F'); await document.fonts.ready;
 const W=1080,H=cfg.H,R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});
 R.setSize(W,H); R.shadowMap.enabled=true; R.shadowMap.type=THREE.PCFShadowMap; R.toneMapping=THREE.NoToneMapping;
 const S=new THREE.Scene(), lin=h=>new THREE.Color(h);
 // --- klawisz: przekroje jak w logo (podstawa 32, góra 26×24,5 przesunięta do tyłu), zaokrąglona krawędź, lekko wklęsły wierzch
 function rr(w,h,r,n){const p=[];const c=[[w/2-r,h/2-r,0],[-w/2+r,h/2-r,1],[-w/2+r,-h/2+r,2],[w/2-r,-h/2+r,3]];
  for(const [x,y,q] of c)for(let i=0;i<=n;i++){const a=(q+i/n)*Math.PI/2;p.push([x+r*Math.cos(a),y+r*Math.sin(a)])}return p}
 function geom(w,d){const n=10,h=.62,b=.075,rings=[];
  const side=(t)=>({w:w-(.19*t),d:d-(.235*t),r:.225-.045*t,o:-.05*t});
  rings.push([side(0),0]);rings.push([side(0),.03]);
  for(let i=1;i<=8;i++)rings.push([side(i/8),.03+(h-b-.03)*i/8]);
  const T=side(1);for(let i=1;i<=8;i++){const a=i/8*Math.PI/2,k=b*(1-Math.cos(a));rings.push([{w:T.w-2*k,d:T.d-2*k,r:Math.max(.03,T.r-k),o:T.o},h-b+b*Math.sin(a)])}
  const E={w:T.w-2*b,d:T.d-2*b,r:Math.max(.03,T.r-b),o:T.o};
  for(let i=1;i<=14;i++){const s=1-i/14;rings.push([{w:E.w*s+1e-4,d:E.d*s+1e-4,r:E.r*s+1e-5,o:E.o},h-.035*(1-s*s)])}
  const P=[],U=[],X=[];const m=rr(1,1,.2,n).length;
  for(const [s,y] of rings)for(const [x,z] of rr(s.w,s.d,s.r,n)){P.push(x,y,z+s.o);U.push((x+w/2)/w,1-(z+s.o+d/2)/d)}
  for(let i=0;i<rings.length-1;i++)for(let j=0;j<m;j++){const a=i*m+j,b2=i*m+(j+1)%m,c=a+m,e=b2+m;X.push(a,c,b2,b2,c,e)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));g.setIndex(X);g.computeVertexNormals();return g}
 function tex(k){const u=420,c=document.createElement('canvas');c.width=Math.round(k.w*u);c.height=Math.round(u*1.10/.95);const x=c.getContext('2d');
  x.fillStyle=k.bg;x.fillRect(0,0,c.width,c.height);x.fillStyle=k.fg;x.textAlign='center';x.textBaseline='alphabetic';
  const cx=c.width/2,cy=c.height*.455;x.font=`700 ${k.fs*u}px F`;if('letterSpacing'in x)x.letterSpacing=(k.ls||0)+'px';
  const m=x.measureText(k.t);x.fillText(k.t,cx+(k.dx||0)*u,cy+(k.cap?m.actualBoundingBoxAscent/2-m.actualBoundingBoxDescent/2:k.fs*u*.34));
  if(k.arrow){const w=m.width,ax=cx+(k.dx||0)*u+w/2+u*.17,L=u*.24;x.strokeStyle=k.fg;x.lineWidth=u*.042;x.lineCap='round';x.lineJoin='round';x.beginPath();x.moveTo(ax,cy);x.lineTo(ax+L,cy);x.moveTo(ax+L*.58,cy-L*.42);x.lineTo(ax+L,cy);x.lineTo(ax+L*.58,cy+L*.42);x.stroke()}
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=16;t.generateMipmaps=true;return t}
 const G=new THREE.Group();S.add(G);const u=1.0;
 for(const k of cfg.keys){const m=new THREE.Mesh(geom(k.w-.05,1.10),new THREE.MeshPhysicalMaterial({map:tex(k),roughness:k.rough||.55,metalness:0,specularIntensity:.45,shadowSide:THREE.DoubleSide}));m.position.set(k.x,k.y||0,k.z);m.castShadow=m.receiveShadow=true;G.add(m)}
 const F=new THREE.Mesh(new THREE.PlaneGeometry(80,80),new THREE.MeshPhysicalMaterial({color:lin(cfg.floor),roughness:1,specularIntensity:0}));F.rotation.x=-Math.PI/2;F.receiveShadow=true;S.add(F);
 // --- kamera: lekko z przodu, długi obiektyw; skalowanie tak, by blok miał zadaną szerokość i środek
 const cam=new THREE.PerspectiveCamera(16,W/H,1,200),el=cfg.el*Math.PI/180;const tgt=new THREE.Vector3(0,.3,0);
 let dist=26;const box=new THREE.Box3().setFromObject(G);
 const proj=()=>{cam.position.set(0,.3+Math.sin(el)*dist,Math.cos(el)*dist);cam.lookAt(tgt);cam.updateMatrixWorld();cam.updateProjectionMatrix();let a=[1e9,-1e9,1e9,-1e9];
  for(const x of [box.min.x,box.max.x])for(const y of [box.min.y,box.max.y])for(const z of [box.min.z,box.max.z]){const v=new THREE.Vector3(x,y,z).project(cam);const px=(v.x+1)/2*W,py=(1-v.y)/2*H;a=[Math.min(a[0],px),Math.max(a[1],px),Math.min(a[2],py),Math.max(a[3],py)]}return a};
 for(let i=0;i<12;i++){const a=proj();dist*=(a[1]-a[0])/cfg.kw}
 const a=proj(),oy=(a[2]+a[3])/2-cfg.cy;
 // --- sumowanie światła
 const N=cfg.N,rt=new THREE.WebGLRenderTarget(W,H,{type:THREE.FloatType,colorSpace:THREE.LinearSRGBColorSpace});
 const L=new THREE.DirectionalLight(0xffffff,1);L.castShadow=true;L.shadow.mapSize.set(2048,2048);const sc=L.shadow.camera;sc.left=-6;sc.right=6;sc.top=6;sc.bottom=-6;sc.near=1;sc.far=60;L.shadow.bias=-.0012;L.shadow.normalBias=.0;S.add(L);S.add(L.target);
 const acc=new Float32Array(W*H*4),buf=new Float32Array(W*H*4);const hal=(i,b)=>{let f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i=Math.floor(i/b)}return r};
 const key=new THREE.Vector3(...cfg.key).normalize(),kt=new THREE.Vector3().crossVectors(key,new THREE.Vector3(0,1,0)).normalize(),kb=new THREE.Vector3().crossVectors(key,kt);
 const nk=Math.round(N*.45);
 for(let i=0;i<N;i++){const r1=hal(i+1,2),r2=hal(i+1,3);const v=new THREE.Vector3();
  if(i<nk){const r=.30*Math.sqrt(hal(i+1,2)),t=6.2832*hal(i+1,3);v.copy(key).addScaledVector(kt,r*Math.cos(t)).addScaledVector(kb,r*Math.sin(t)).normalize();L.intensity=cfg.ik*N/nk;L.color.set(0xfffaf2)}
  else{const j=i-nk+1,q=hal(j,2)*.94,t=6.2832*hal(j,3);const s=Math.sqrt(q);v.set(s*Math.cos(t),Math.sqrt(1-q),s*Math.sin(t));L.intensity=cfg.is/v.y*N/(N-nk);L.intensity=Math.min(L.intensity,cfg.is*4*N/(N-nk));L.color.set(0xf3f8ff)}
  L.position.copy(v).multiplyScalar(30);cam.setViewOffset(W,H,hal(i+1,5)-.5,oy+hal(i+1,7)-.5,W,H);
  R.setRenderTarget(rt);R.render(S,cam);R.readRenderTargetPixels(rt,0,0,W,H,buf);for(let p=0;p<acc.length;p++)acc[p]+=buf[p]}
 // --- normalizacja do koloru podłogi i zapis sRGB
 const f=lin(cfg.floor);let m=[0,0,0],c=0;for(let y=H-60;y<H-20;y+=4)for(let x=8;x<60;x+=4){const p=(y*W+x)*4;m[0]+=acc[p];m[1]+=acc[p+1];m[2]+=acc[p+2];c++}
 const g=[f.r/(m[0]/c),f.g/(m[1]/c),f.b/(m[2]/c)],e=v=>v<=.0031308?12.92*v:1.055*Math.pow(v,1/2.4)-.055;
 const cv=document.getElementById('k');cv.width=W;cv.height=H;const cx=cv.getContext('2d'),im=cx.createImageData(W,H);
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){const s=((H-1-y)*W+x)*4,d=(y*W+x)*4;const n=(Math.random()-.5)*1.2;for(let q=0;q<3;q++){let v=acc[s+q]*g[q];v=v>.82?.82+(1-.82)*(1-Math.exp(-(v-.82)/(1-.82))):v;im.data[d+q]=Math.max(0,Math.min(255,e(v)*255+n))}im.data[d+3]=255}
 cx.putImageData(im,0,0);const z=proj;document.body.dataset.ok=1;
}
"""


MOTYW = {"jasny": dict(floor="#e9ebe6", ink="#101110", sub="#555b52", logo="logo_wp_on_light.png", key="#fbfbf9", fn="#cfd4cb", fnfg="#101110", ik=1.35, isk=.80),
         "ciemny": dict(floor="#171917", ink="#f4f5f2", sub="#a6ada3", logo="logo_wp_on_dark.png", key="#fbfbf9", fn="#5a6158", fnfg="#f4f5f2", ik=1.35, isk=.80)}


def uklad(o, C):
    """Rozstaw klawiszy: rząd 1 = dolne widełki i myślnik, rząd 2 = górne widełki i waluta, rząd 3 = spacja."""
    bg, fg = C["key"], "#101110"
    gap = .22
    a, b = str(int(o["smin"])), str(int(o["smax"]))
    def rzad(s, z, last, wlast):
        ks, x = [], 0
        for i, c in enumerate(s):
            if i and (len(s) - i) % 3 == 0: x += gap
            ks.append(dict(t=c, x=x + .5, z=z, w=1, fs=.86, bg=bg, fg=fg, cap=1)); x += 1
        return ks, x
    ra, xa = rzad(a, 0, "–", 1); rb, xb = rzad(b, 1, o["cur"], 1)
    total = max(xa + 1, xb + 1.0) + (gap if False else 0)
    total = max(total, xb + 1.1)
    ra.append(dict(t="–", x=xa + (total - xa) / 2, z=0, w=total - xa, fs=.86, bg=C["fn"], fg=C["fnfg"]))
    rb.append(dict(t=o["cur"], x=xb + (total - xb) / 2, z=1, w=total - xb, fs=.66, bg=C["fn"], fg=C["fnfg"]))
    sp = [dict(t="Aplikuj na workplays.it", x=total / 2, z=2, w=total, fs=.44, bg="#6ef08a", fg=fg, arrow=1, dx=-.2, rough=.42)]
    ks = ra + rb + sp
    for k in ks: k["x"] -= total / 2; k["z"] = (k["z"] - 1) * 1.15
    return ks


def strona(o, L, suf=""):
    ps = POSTAC[suf] if o.get("postac") else None
    if ps: L = dict(L, title=ps.get("title", L["title"]), one=0)
    C = MOTYW[o.get("motyw", "jasny")]
    e = lambda s: html.escape(str(s))
    tryb = {"Hybrydowa": "hybrydowo", "Zdalna": "zdalnie", "Stacjonarna": "stacjonarnie"}.get(o["mode"], o["mode"])
    fakty = ", ".join(x for x in [o["city"], tryb] if x)
    f2 = ", ".join(x for x in [o["contract"], (o["dimension"] or "").lower() or None] if x)
    f2 = f2[:1].upper() + f2[1:]
    cfg = dict(H=L["H"], keys=uklad(o, C), floor=C["floor"], el=69, cy=L["cy"], kw=L["kw"], N=int(os.environ.get("N", 220)), key=[-.62, 1, .30], ik=C["ik"], **{"is": C["isk"]})
    img = ""
    if ps:
        from PIL import Image
        iw, ih = Image.open(o["postac"]).size; pw = ps["h"] * iw / ih
        img = (f'<div style="position:absolute;left:{ps["cx"]-pw*.24+10:.0f}px;top:{ps["dol"]-14}px;width:{pw*.5:.0f}px;height:22px;border-radius:50%;background:rgba(20,30,20,.42);filter:blur(8px)"></div>'
               f'<img style="position:absolute;left:{ps["cx"]-pw/2:.0f}px;top:{ps["dol"]-ps["h"]}px;height:{ps["h"]}px" src="data:image/png;base64,{b64(o["postac"])}">')
    logo = f'<img class=co src="{o["logo"]}">' if o["logo"] else ""
    return f"""<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:F;src:url(data:font/ttf;base64,{b64(T+'/fonts/FamiljenGrotesk-VF.ttf')});font-weight:400 700}}
*{{box-sizing:border-box;margin:0;padding:0}} body{{width:1080px;height:{L['H']}px;position:relative;overflow:hidden;font:600 36px/1.2 F;color:{C['ink']};background:{C['floor']};-webkit-font-smoothing:antialiased}}
#k{{position:absolute;inset:0}} header{{position:absolute;left:60px;right:60px;top:{L['hd']}px;height:58px;display:flex;justify-content:space-between;align-items:center;font-size:36px;letter-spacing:-.01em}} header img{{height:58px}}
.m{{position:absolute;left:60px;right:60px;top:{L['top']}px}}
h1{{font-size:{L['title']}px;line-height:.93;font-weight:700;letter-spacing:-.04em;margin-left:-.045em;text-wrap:balance}}
.r{{display:flex;align-items:center;gap:26px;margin-top:{int(L['title']*.32)}px;font-size:{L['fact']}px;line-height:1.24;letter-spacing:-.01em}} .r b{{font-weight:700}} .r span{{text-wrap:balance;color:{C['sub']};font-weight:500;display:block}}
.co{{width:{L['tile']}px;height:{L['tile']}px;border-radius:{int(L['tile']*.19)}px;background:#fff;object-fit:contain}}
</style><body><canvas id=k></canvas>
<header><img src="data:image/png;base64,{b64(T+'/'+C['logo'])}">Oferta tygodnia</header>
<div class=m><h1>{e(o['title'])}</h1><div class=r>{logo}<div><b>{e(o['company'])}</b>{'<br>' if ps else ', '}{e(fakty)}<span>{e(f2)}{', oferta do ' + e(o['until']) if o['until'] else ''}</span></div></div></div>{img}
<script>{open(HERE+'/three-0.160.0.min.js').read()}</script><script>{JS}
const h=document.querySelector('h1');document.fonts.ready.then(()=>{{let s={L['title']};const one={L.get('one',0)};if(one){{h.style.whiteSpace='nowrap';while(h.scrollWidth>h.clientWidth+2&&s>one)h.style.fontSize=(s-=1)+'px';if(h.scrollWidth>h.clientWidth+2){{h.style.whiteSpace='';s={L['title']-14};h.style.fontSize=s+'px';document.querySelector('.r').style.marginTop='20px'}}}}while((h.scrollWidth>h.clientWidth+2||h.offsetHeight>s*2)&&s>56)h.style.fontSize=(s-=2)+'px';klawisze({json.dumps(cfg)}).catch(e=>{{document.body.dataset.ok='err '+e}})}});</script>"""


def renderuj(o, base, only=None):
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        for suf, L in FMT.items():
            if only and suf not in only: continue
            pg = b.new_page(viewport=dict(width=1080, height=L["H"])); pg.on("console", lambda m: print("[js]", m.text[:200]) if m.type == "error" else None)
            pg.set_content(strona(o, L, suf)); pg.wait_for_selector("body[data-ok]", timeout=560000)
            ok = pg.evaluate("document.body.dataset.ok")
            if ok != "1": raise SystemExit(ok)
            pg.screenshot(path=base + suf + ".png"); pg.close()
        b.close()


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--url", required=True); a.add_argument("--title"); a.add_argument("--out", required=True); a.add_argument("--only", nargs="*")
    a = a.parse_args(); o = pobierz(a.url)
    if a.title: o["title"] = a.title
    if not (o["smin"] and o["smax"]): raise SystemExit("Oferta nie ma widełek – wybierz inną.")
    renderuj(o, a.out, a.only); print("ok", a.out)
