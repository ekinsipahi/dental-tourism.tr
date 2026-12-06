#!/usr/bin/env python3
"""Search Console + Google Analytics 4 — SALT OKUNUR raporlar (izin: scripts/google_veri_oauth.py).

  venv/bin/python scripts/google_veri.py siteler                  # erişilen Search Console mülkleri + GA4 mülkleri
  venv/bin/python scripts/google_veri.py gsc <mülk> [--gun 480]   # günlük tıklama/gösterim → haftalık seyir, sorgu ve sayfa karşılaştırması
  venv/bin/python scripts/google_veri.py ga <mülk no> [--gun 365] # haftalık oturum, kanal kırılımı, iniş sayfaları
  venv/bin/python scripts/google_veri.py incele <mülk> <url listesi> [--sinir 1900]  # URL Denetleme: Google'daki dizin durumu

Ham yanıtlar docs/gsc/ ve docs/ga/ altına JSON olarak da kaydedilir (git'e girmez). Hiçbir şey yazmaz/değiştirmez;
gizli değerleri ekrana basmaz. <mülk> Search Console'daki adıyla verilir: "sc-domain:drdevrim.com" ya da "https://…/".
"""
import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
ENV = KOK / ".env"


def env():
    d = {}
    for line in ENV.read_text(encoding="utf8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            d[k.strip()] = v.strip().strip('"').strip("'")
    return d


def erisim_anahtari():
    e = env()
    rt = e.get("GOOGLE_VERI_REFRESH_TOKEN")
    if not rt:
        sys.exit("İzin yok: önce  venv/bin/python scripts/google_veri_oauth.py  çalıştırılmalı.")
    cid = e.get("GOOGLE_VERI_CLIENT_ID") or e.get("GOOGLE_ADS_CLIENT_ID")
    secret = e.get("GOOGLE_VERI_CLIENT_SECRET") or e.get("GOOGLE_ADS_CLIENT_KEY")
    data = urllib.parse.urlencode({"client_id": cid, "client_secret": secret,
                                   "refresh_token": rt, "grant_type": "refresh_token"}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=data), timeout=30) as r:
            return json.load(r)["access_token"]
    except urllib.error.HTTPError as ex:
        sys.exit(f"Google izni reddetti ({ex.code}): {ex.read().decode()[:200]}")


def cagir(url, token, govde=None):
    req = urllib.request.Request(url, data=json.dumps(govde).encode() if govde is not None else None,
                                 headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as ex:
        sys.exit(f"API hata döndü ({ex.code}) {url.split('?')[0]}: {ex.read().decode()[:400]}")


def kaydet(klasor, ad, veri):
    hedef = KOK / "docs" / klasor
    hedef.mkdir(parents=True, exist_ok=True)
    yol = hedef / ad
    yol.write_text(json.dumps(veri, ensure_ascii=False, indent=1), encoding="utf8")
    return yol


def hafta(gun):  # ISO hafta başı (pazartesi)
    d = date.fromisoformat(gun)
    return (d - timedelta(days=d.weekday())).isoformat()


# ── Search Console ───────────────────────────────────────────────────────────
def gsc_sorgu(token, site, bas, son, boyutlar, satir=25000):
    url = f"https://www.googleapis.com/webmasters/v3/sites/{urllib.parse.quote(site, safe='')}/searchAnalytics/query"
    return cagir(url, token, {"startDate": bas, "endDate": son, "dimensions": boyutlar, "rowLimit": satir}).get("rows", [])


def siteler(args):
    t = erisim_anahtari()
    print("Search Console mülkleri:")
    for s in cagir("https://www.googleapis.com/webmasters/v3/sites", t).get("siteEntry", []):
        print(f"  {s['siteUrl']:45s} {s.get('permissionLevel')}")
    print("\nGoogle Analytics 4 mülkleri:")
    for h in cagir("https://analyticsadmin.googleapis.com/v1beta/accountSummaries?pageSize=200", t).get("accountSummaries", []):
        for p in h.get("propertySummaries", []):
            print(f"  {p['property'].split('/')[-1]:14s} {p.get('displayName')}  (hesap: {h.get('displayName')})")


def gsc(args):
    t = erisim_anahtari()
    son = date.today() - timedelta(days=2)                      # son iki gün eksik gelir
    bas = son - timedelta(days=args.gun)
    gunluk = gsc_sorgu(t, args.mulk, bas.isoformat(), son.isoformat(), ["date"])
    ad = args.mulk.replace("sc-domain:", "").replace("https://", "").replace("http://", "").strip("/").replace("/", "_")
    print(f"{args.mulk} — {bas} → {son} | günlük satır: {len(gunluk)} | kayıt: {kaydet('gsc', f'{ad}-gunluk.json', gunluk)}")
    hf = defaultdict(lambda: [0, 0, 0.0])
    for r in gunluk:
        h = hf[hafta(r["keys"][0])]
        h[0] += r["clicks"]; h[1] += r["impressions"]; h[2] += r["position"] * r["impressions"]
    print("\nHafta (pazartesi)   tıklama  gösterim  ort. sıra")
    for h in sorted(hf):
        c, i, p = hf[h]
        print(f"  {h}   {int(c):7d}  {int(i):8d}  {p / i if i else 0:8.1f}")
    # son 28 gün ile önceki 28 gün: en çok kaybeden / kazanan sorgular ve sayfalar
    b2, s1 = son - timedelta(days=27), son
    b1, s0 = b2 - timedelta(days=28), b2 - timedelta(days=1)
    for boyut, baslik in (("query", "Sorgu"), ("page", "Sayfa")):
        yeni = {r["keys"][0]: r for r in gsc_sorgu(t, args.mulk, b2.isoformat(), s1.isoformat(), [boyut], 5000)}
        eski = {r["keys"][0]: r for r in gsc_sorgu(t, args.mulk, b1.isoformat(), s0.isoformat(), [boyut], 5000)}
        kaydet("gsc", f"{ad}-{boyut}-son28.json", list(yeni.values())); kaydet("gsc", f"{ad}-{boyut}-onceki28.json", list(eski.values()))
        fark = sorted(((k, (yeni.get(k) or {}).get("clicks", 0) - (eski.get(k) or {}).get("clicks", 0)) for k in set(yeni) | set(eski)), key=lambda x: x[1])
        tn, te = sum(r["clicks"] for r in yeni.values()), sum(r["clicks"] for r in eski.values())
        print(f"\n{baslik}: son 28 gün {int(tn)} tıklama, önceki 28 gün {int(te)} tıklama ({len(yeni)} / {len(eski)} satır)")
        print("  en çok kaybeden:")
        for k, d in fark[:args.ilk]:
            if d < 0:
                e_, y_ = eski.get(k) or {}, yeni.get(k) or {}
                print(f"    {int(d):+5d}  {k[:90]}  (sıra {e_.get('position', 0):.1f} → {y_.get('position', 0):.1f}; gösterim {int(e_.get('impressions', 0))} → {int(y_.get('impressions', 0))})")
        print("  en çok kazanan:")
        for k, d in reversed(fark[-args.ilk:]):
            if d > 0:
                print(f"    {int(d):+5d}  {k[:90]}")


# ── Google Analytics 4 ───────────────────────────────────────────────────────
def ga_rapor(token, mulk, bas, son, boyutlar, olcumler, satir=10000):
    url = f"https://analyticsdata.googleapis.com/v1beta/properties/{mulk}:runReport"
    govde = {"dateRanges": [{"startDate": bas, "endDate": son}], "dimensions": [{"name": b} for b in boyutlar],
             "metrics": [{"name": o} for o in olcumler], "limit": satir}
    y = cagir(url, token, govde)
    return [([d["value"] for d in r.get("dimensionValues", [])], [float(m["value"]) for m in r.get("metricValues", [])]) for r in y.get("rows", [])]


def ga(args):
    t = erisim_anahtari()
    son = date.today() - timedelta(days=1)
    bas = son - timedelta(days=args.gun)
    satirlar = ga_rapor(t, args.mulk, bas.isoformat(), son.isoformat(), ["isoYearIsoWeek", "sessionDefaultChannelGroup"], ["sessions", "totalUsers"])
    print(f"GA4 {args.mulk} — {bas} → {son} | kayıt: {kaydet('ga', f'{args.mulk}-hafta-kanal.json', satirlar)}")
    hf, kanallar = defaultdict(lambda: defaultdict(float)), defaultdict(float)
    for (h, k), (s, _u) in satirlar:
        hf[h][k] += s; kanallar[k] += s
    ilk = [k for k, _ in sorted(kanallar.items(), key=lambda x: -x[1])[:6]]
    print("\nHafta     toplam  " + "  ".join(f"{k[:14]:>14s}" for k in ilk))
    for h in sorted(hf):
        print(f"  {h}  {int(sum(hf[h].values())):6d}  " + "  ".join(f"{int(hf[h].get(k, 0)):14d}" for k in ilk))
    b2 = son - timedelta(days=27)
    b1, s0 = b2 - timedelta(days=28), b2 - timedelta(days=1)
    yeni = {d[0]: m[0] for d, m in ga_rapor(t, args.mulk, b2.isoformat(), son.isoformat(), ["landingPage"], ["sessions"], 2000)}
    eski = {d[0]: m[0] for d, m in ga_rapor(t, args.mulk, b1.isoformat(), s0.isoformat(), ["landingPage"], ["sessions"], 2000)}
    kaydet("ga", f"{args.mulk}-inis-son28.json", yeni); kaydet("ga", f"{args.mulk}-inis-onceki28.json", eski)
    fark = sorted(((k, yeni.get(k, 0) - eski.get(k, 0)) for k in set(yeni) | set(eski)), key=lambda x: x[1])
    print(f"\nİniş sayfaları: son 28 gün {int(sum(yeni.values()))} oturum, önceki 28 gün {int(sum(eski.values()))} oturum")
    print("  en çok kaybeden:")
    for k, d in fark[:args.ilk]:
        if d < 0:
            print(f"    {int(d):+5d}  {k[:90]}  ({int(eski.get(k, 0))} → {int(yeni.get(k, 0))})")


def _dns_onbellek():
    """WSL'de DNS sorgularının bir kısmı 'Temporary failure in name resolution' ile düşüyor: çözümü bellekte tut, düşerse yeniden dene."""
    import socket
    import time
    if getattr(socket, "_onbellekli", False):
        return
    asil, bellek = socket.getaddrinfo, {}

    def getaddrinfo(*a, **k):
        anahtar = (a, tuple(sorted(k.items())))
        if anahtar not in bellek:
            for deneme in range(6):
                try:
                    bellek[anahtar] = asil(*a, **k)
                    break
                except socket.gaierror:
                    if deneme == 5:
                        raise
                    time.sleep(2 * (deneme + 1))
        return bellek[anahtar]
    socket.getaddrinfo, socket._onbellekli = getaddrinfo, True


def incele(args):
    """URL Denetleme API: her URL için Google'ın dizin durumu. Sonuç satır satır JSON (docs/gsc/<ad>-denetleme.jsonl);
    yarıda kalırsa yeniden çalıştırınca denetlenmiş URL'leri atlar. Kota: mülk başına günde 2.000, dakikada 600.
    Bir çağrı Google tarafında ~7 sn sürdüğü için --isci kadar paralel istek atılır (varsayılan 4)."""
    import threading
    import time
    from concurrent.futures import ThreadPoolExecutor

    _dns_onbellek()
    urls = [u.strip() for u in Path(args.dosya).read_text(encoding="utf8").splitlines() if u.strip()]
    ad = args.mulk.split(":")[-1].replace("https://", "").strip("/").split(".")[0]
    cikti = KOK / "docs" / "gsc" / f"{ad}-denetleme.jsonl"
    cikti.parent.mkdir(parents=True, exist_ok=True)
    bitti = set()
    if cikti.exists():
        for s in cikti.read_text(encoding="utf8").splitlines():
            if s.strip():
                d = json.loads(s)
                if d["sonuc"].get("hata") != "ag":  # ağ hatasıyla yazılanlar yeniden denenir
                    bitti.add(d["url"])
    kalan = [u for u in urls if u not in bitti][:args.sinir]
    print(f"{args.mulk}: {len(urls)} URL, önceden denetlenen {len(bitti)}, şimdi {len(kalan)}", flush=True)
    kilit, durum = threading.Lock(), {"token": erisim_anahtari(), "alindi": time.time(), "n": 0, "kota": False}

    def anahtar(yenile=False):
        with kilit:
            if yenile or time.time() - durum["alindi"] > 2700:
                durum["token"], durum["alindi"] = erisim_anahtari(), time.time()
            return durum["token"]

    def tek(u):
        if durum["kota"]:
            return
        govde = json.dumps({"inspectionUrl": u, "siteUrl": args.mulk, "languageCode": "tr"}).encode()
        sonuc = {"hata": "ag", "mesaj": "denenmedi"}
        for deneme in range(6):
            req = urllib.request.Request("https://searchconsole.googleapis.com/v1/urlInspection/index:inspect", data=govde,
                                         headers={"Authorization": f"Bearer {anahtar()}", "Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=90) as r:
                    sonuc = json.load(r).get("inspectionResult", {})
                break
            except urllib.error.HTTPError as ex:
                metin = ex.read().decode()[:300]
                if ex.code == 429 or "quota" in metin.lower():
                    durum["kota"] = True
                    print(f"Kota doldu ({ex.code}); yarın kaldığı yerden devam eder. {metin}", flush=True)
                    return
                if ex.code == 401:
                    anahtar(yenile=True)
                    continue
                if ex.code >= 500 and deneme < 5:
                    time.sleep(5 * (deneme + 1))
                    continue
                sonuc = {"hata": ex.code, "mesaj": metin}
                break
            except Exception as ex:  # DNS / ağ zaman aşımı: bekle, yeniden dene
                sonuc = {"hata": "ag", "mesaj": str(ex)[:200]}
                time.sleep(5 * (deneme + 1))
        with kilit:
            with cikti.open("a", encoding="utf8") as f:
                f.write(json.dumps({"url": u, "sonuc": sonuc}, ensure_ascii=False) + "\n")
            durum["n"] += 1
            if durum["n"] % 100 == 0:
                print(f"  {durum['n']}/{len(kalan)}", flush=True)
        time.sleep(args.ara)

    with ThreadPoolExecutor(max_workers=args.isci) as havuz:
        list(havuz.map(tek, kalan))
    print(f"Bitti: {cikti}")


def main():
    ap = argparse.ArgumentParser(description="Search Console + GA4 salt okunur raporlar")
    alt = ap.add_subparsers(dest="komut", required=True)
    alt.add_parser("siteler")
    d = alt.add_parser("incele"); d.add_argument("mulk"); d.add_argument("dosya")
    d.add_argument("--sinir", type=int, default=1900); d.add_argument("--ara", type=float, default=0.25)
    d.add_argument("--isci", type=int, default=4)
    g = alt.add_parser("gsc"); g.add_argument("mulk"); g.add_argument("--gun", type=int, default=480); g.add_argument("--ilk", type=int, default=15)
    a = alt.add_parser("ga"); a.add_argument("mulk"); a.add_argument("--gun", type=int, default=365); a.add_argument("--ilk", type=int, default=15)
    args = ap.parse_args()
    {"siteler": siteler, "gsc": gsc, "ga": ga, "incele": incele}[args.komut](args)


if __name__ == "__main__":
    main()
