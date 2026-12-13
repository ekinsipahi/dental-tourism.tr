#!/usr/bin/env python3
"""Google Ads API için tek seferlik OAuth: refresh token üretir ve .env'e yazar. Hiçbir gizli değeri ekrana basmaz.

Kullanım:
  python scripts/ads_oauth.py url            # onay adresini yazdırır (tarayıcıda aç, Google hesabıyla onayla)
  python scripts/ads_oauth.py code '<tarayıcının yönlendiği localhost adresi veya code=... değeri>'
                                             # kodu refresh token ile değiştirir, .env'e GOOGLE_ADS_REFRESH_TOKEN yazar
  python scripts/ads_oauth.py dinle [dakika]  # onay sayfasını tarayıcıda açar, localhost:8765'e dönen kodu kendisi yakalar
                                             # ve refresh token'ı .env'e yazar (adres ekrana basılmaz; varsayılan bekleme 9 dk)
  python scripts/ads_oauth.py hesap          # bağlantıyı dener: bu girişin erişebildiği Ads hesaplarını ve adlarını listeler
                                             # (salt okunur). "CLOUD_PROJECT_NOT_APPROVED_FOR_PRODUCTION" = Cloud projesi yalnızca
                                             # test erişiminde → console.cloud.google.com/google/ads-apis/overview → Explorer access
Gerekli .env anahtarları: GOOGLE_ADS_CLIENT_ID, GOOGLE_ADS_CLIENT_KEY (client secret).
Geliştirici anahtarı (developer token) gerekmez: 9.9.2026'da kaldırıldı, erişim düzeyi OAuth istemcisinin Cloud projesine bağlı.
OAuth istemcisi "Desktop app" tipinde olmalı; yönlendirme adresi http://localhost:8765/ kullanılır.
"""
import json, re, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ENV = Path(__file__).resolve().parents[1] / ".env"
REDIRECT = "http://localhost:8765/"
SCOPE = "https://www.googleapis.com/auth/adwords"


def env():
    d = {}
    for line in ENV.read_text(encoding="utf8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            d[k.strip()] = v.strip().strip('"').strip("'")
    return d


def dinle(cid, dakika):
    """Onay sayfasını açar, http://localhost:8765/ adresine dönen kodu yakalar. Adresi ve kodu ekrana basmaz."""
    import http.server, secrets, subprocess, time
    state = secrets.token_urlsafe(16)
    q = {"client_id": cid, "redirect_uri": REDIRECT, "response_type": "code", "scope": SCOPE,
         "access_type": "offline", "prompt": "consent", "state": state}
    url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(q)
    sonuc = {}

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            p = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            if p.get("state", [""])[0] != state:
                govde, kod = "Beklenmeyen istek.", 400
            elif "code" in p:
                sonuc["code"] = p["code"][0]; govde, kod = "Tamam. Bu sekmeyi kapatabilirsiniz.", 200
            else:
                sonuc["hata"] = p.get("error", ["bilinmiyor"])[0]; govde, kod = "Onay verilmedi: " + sonuc["hata"], 200
            self.send_response(kod); self.send_header("Content-Type", "text/plain; charset=utf-8"); self.end_headers()
            self.wfile.write(govde.encode("utf8"))

        def log_message(self, *a):
            pass

    srv = http.server.HTTPServer(("127.0.0.1", 8765), H)
    srv.timeout = 2
    acildi = False
    for komut in (["powershell.exe", "-NoProfile", "-Command", f"Start-Process '{url}'"], ["wslview", url], ["xdg-open", url]):
        try:
            if subprocess.run(komut, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30).returncode == 0:
                acildi = True
                break
        except Exception:
            continue
    print("onay sayfası tarayıcıda açıldı" if acildi else "tarayıcı açılamadı: 'url' komutunun yazdırdığı adresi elle açın", flush=True)
    bitis = time.time() + dakika * 60
    while time.time() < bitis and not sonuc:
        srv.handle_request()
    srv.server_close()
    if "code" not in sonuc:
        sys.exit("onay alınamadı: " + sonuc.get("hata", "süre doldu"))
    return sonuc["code"]


API = "https://googleads.googleapis.com/v26/"


def _ads(path, tok, body=None):
    req = urllib.request.Request(API + path, headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"},
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as ex:
        raw = ex.read().decode("utf8", "replace")
        try:
            return ex.code, json.loads(raw)
        except ValueError:
            return ex.code, {"error": {"message": raw[:300]}}


def hesap(e):
    """Erişilebilen Ads hesapları (salt okunur). Anahtar / token yazdırmaz."""
    rt = e.get("GOOGLE_ADS_REFRESH_TOKEN")
    if not rt:
        sys.exit(".env'de GOOGLE_ADS_REFRESH_TOKEN yok — önce: python scripts/ads_oauth.py dinle")
    data = urllib.parse.urlencode({"client_id": e["GOOGLE_ADS_CLIENT_ID"], "client_secret": e["GOOGLE_ADS_CLIENT_KEY"],
                                   "refresh_token": rt, "grant_type": "refresh_token"}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=data), timeout=30) as r:
            tok = json.load(r)["access_token"]
    except urllib.error.HTTPError as ex:
        sys.exit(f"yenileme anahtarı geçersiz ({ex.code}) — 'dinle' adımını tekrarla")
    kod, j = _ads("customers:listAccessibleCustomers", tok)
    if kod != 200:
        sys.exit(f"hesap listesi alınamadı ({kod}): {j.get('error', {}).get('message', '')[:200]}")
    secili = (e.get("GOOGLE_ADS_CUSTOMER_ID") or "").replace("-", "")
    for ad in j.get("resourceNames", []):
        cid = ad.split("/")[-1]
        q = "SELECT customer.descriptive_name, customer.manager, customer.currency_code, customer.auto_tagging_enabled FROM customer LIMIT 1"
        kod, c = _ads(f"customers/{cid}/googleAds:search", tok, {"query": q})
        isaret = "  ← .env'deki hesap" if cid == secili else ""
        if kod == 200 and c.get("results"):
            m = c["results"][0]["customer"]
            print(f"{cid}  {m.get('descriptiveName', '(adsız)')}  yönetici={m.get('manager', False)}  para={m.get('currencyCode')}  "
                  f"otomatik etiketleme={m.get('autoTaggingEnabled', False)}{isaret}")
        else:
            hata = json.dumps(c, ensure_ascii=False)
            neden = "CLOUD_PROJECT_NOT_APPROVED_FOR_PRODUCTION" if "CLOUD_PROJECT_NOT_APPROVED_FOR_PRODUCTION" in hata else \
                c.get("error", {}).get("message", "")[:160]
            print(f"{cid}  okunamadı ({kod}): {neden}{isaret}")


def main():
    e = env()
    cid, secret = e.get("GOOGLE_ADS_CLIENT_ID"), e.get("GOOGLE_ADS_CLIENT_KEY")
    if not cid or not secret:
        sys.exit(".env'de GOOGLE_ADS_CLIENT_ID / GOOGLE_ADS_CLIENT_KEY yok")
    cmd = sys.argv[1] if len(sys.argv) > 1 else "url"
    if cmd == "hesap":
        return hesap(e)
    if cmd == "url":
        q = {"client_id": cid, "redirect_uri": REDIRECT, "response_type": "code", "scope": SCOPE,
             "access_type": "offline", "prompt": "consent"}
        print("https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(q))
        return
    if cmd == "dinle":
        code = dinle(cid, float(sys.argv[2]) if len(sys.argv) > 2 else 9)
        cmd = "code"
    elif cmd == "code":
        raw = sys.argv[2]
        m = re.search(r"[?&]code=([^&\s]+)", raw)
        code = urllib.parse.unquote(m.group(1)) if m else raw.strip()
    if cmd == "code":
        data = urllib.parse.urlencode({"code": code, "client_id": cid, "client_secret": secret,
                                       "redirect_uri": REDIRECT, "grant_type": "authorization_code"}).encode()
        req = urllib.request.Request("https://oauth2.googleapis.com/token", data=data)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                tok = json.load(r)
        except urllib.error.HTTPError as ex:
            sys.exit(f"Google hata döndü ({ex.code}): {ex.read().decode()[:300]}")
        rt = tok.get("refresh_token")
        if not rt:
            sys.exit("Cevapta refresh_token yok (daha önce verilmiş olabilir; 'url' adımını prompt=consent ile tekrarla).")
        lines = [l for l in ENV.read_text(encoding="utf8").splitlines() if not l.startswith("GOOGLE_ADS_REFRESH_TOKEN=")]
        lines.append(f"GOOGLE_ADS_REFRESH_TOKEN={rt}")
        ENV.write_text("\n".join(lines) + "\n", encoding="utf8")
        print(f"refresh token .env'e yazıldı (uzunluk {len(rt)}); kapsam: {tok.get('scope')}")
        return
    sys.exit("bilinmeyen komut")


if __name__ == "__main__":
    main()
