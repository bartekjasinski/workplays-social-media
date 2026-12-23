#!/usr/bin/env python3
"""Dane oferty wprost ze strony https://workplays.it/offer/... (JSON-LD + sekcja „Warunki”).
Nic nie zgadujemy: czego nie ma na stronie, tego nie ma na grafice.

    from dane import pobierz; o = pobierz(url)
Klucze: title, company, city, mode, contract, dimension, salary (np. „7 800–10 200 zł”), smin, smax,
        until („13 lutego”), logo (data URI) – brakujące = None.
"""
import base64, datetime, html, json, re, subprocess, urllib.parse

MIES = "stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października listopada grudnia".split()
NB = "\u00a0"


def _curl(url):
    r = subprocess.run(["curl", "-sfL", "-m", "30", url], capture_output=True)
    if r.returncode or not r.stdout:
        raise RuntimeError(f"nie pobrano: {url}")
    return r.stdout


def tys(n):
    return f"{int(n):,}".replace(",", NB)


def pobierz(url):
    x = _curl(url).decode("utf-8", "ignore")
    job = {}
    for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', x, re.S):
        try:
            d = json.loads(m.group(1))
        except ValueError:
            continue
        if isinstance(d, dict) and d.get("@type") == "JobPosting":
            job = d
    if not job:
        raise RuntimeError("brak JobPosting w JSON-LD – oferta wygasła albo zły adres")
    t = re.sub(r"<(script|style|svg)\b.*?</\1>", "", x, flags=re.S)
    t = [s.strip() for s in html.unescape(re.sub(r"<[^>]+>", "\n", t)).split("\n") if s.strip()]
    war = {}
    if "Warunki" in t:
        seg = t[t.index("Warunki") + 1:][:16]
        for k in ("Tryb pracy", "Forma zatrudnienia", "Wymiar pracy"):
            if k in seg and seg.index(k) + 1 < len(seg):
                war[k] = seg[seg.index(k) + 1]
    v = ((job.get("baseSalary") or {}).get("value") or {})
    smin, smax = v.get("minValue"), v.get("maxValue")
    cur = {"pln": "zł", "eur": "€", "usd": "$"}.get(str((job.get("baseSalary") or {}).get("currency", "")).lower(), "zł")
    loc = [((p.get("address") or {}).get("addressLocality")) for p in (job.get("jobLocation") or [])]
    logo = None
    lu = (job.get("hiringOrganization") or {}).get("logo")
    if lu:  # domena DigitalOcean bywa zablokowana, więc przez proxy obrazów strony (przyjmuje tylko q=75)
        try:
            b = _curl("https://workplays.it/_next/image?url=" + urllib.parse.quote(lu, safe="") + "&w=640&q=75")
            logo = "data:image/png;base64," + base64.b64encode(b).decode()
        except RuntimeError:
            pass
    until = None
    if job.get("validThrough"):
        d = datetime.date.fromisoformat(job["validThrough"][:10]); until = f"{d.day}{NB}{MIES[d.month - 1]}"
    return dict(url=url, title=job["title"], company=(job.get("hiringOrganization") or {}).get("name"),
                city=next((c for c in loc if c), None), mode=war.get("Tryb pracy"), contract=war.get("Forma zatrudnienia"),
                dimension=war.get("Wymiar pracy"), smin=smin, smax=smax, cur=cur,
                salary=(f"{tys(smin)}–{tys(smax)}{NB}{cur}" if smin and smax and smin != smax else f"{tys(smin)}{NB}{cur}" if smin else None),
                monthly=(v.get("unitText") == "MONTH"), until=until, logo=logo)


if __name__ == "__main__":
    import sys
    o = pobierz(sys.argv[1]); o["logo"] = bool(o["logo"]); print(json.dumps(o, ensure_ascii=False, indent=1))
