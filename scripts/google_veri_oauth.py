#!/usr/bin/env python3
"""Search Console + Google Analytics için tek seferlik, SALT OKUNUR Google izni. Hiçbir gizli değeri ekrana basmaz.

Kullanım (kendi terminalinde çalıştır):
  venv/bin/python scripts/google_veri_oauth.py            # bağlantıyı yazdırır, onayı bekler, .env'e yazar
  venv/bin/python scripts/google_veri_oauth.py code '<tarayıcının gittiği localhost adresi>'   # yedek yol

Ne yapar: tarayıcıda açacağın bağlantıda Search Console ve Analytics'in sahibi olan Google hesabını seçip "İzin ver"
dersin; betik yalnızca OKUMA yetkisi veren bir yenileme anahtarını .env'e GOOGLE_VERI_REFRESH_TOKEN olarak yazar.
İzin istediğin an https://myaccount.google.com/permissions adresinden kaldırılır.

Gerekenler: .env'de GOOGLE_VERI_CLIENT_ID ve GOOGLE_VERI_CLIENT_SECRET ("Desktop app" tipi OAuth istemcisi; yoksa
GOOGLE_ADS_CLIENT_ID / GOOGLE_ADS_CLIENT_KEY kullanılır);
Google Cloud projesinde şu üç API açık olmalı: Search Console API, Google Analytics Data API, Google Analytics Admin API.
İzin ekranı "Testing" durumundaysa hesabın "Test users" listesinde olmalı.
"""
import http.server
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ENV = Path(__file__).resolve().parents[1] / ".env"
PORT = 8765
REDIRECT = f"http://localhost:{PORT}/"
SCOPES = ["https://www.googleapis.com/auth/webmasters.readonly", "https://www.googleapis.com/auth/analytics.readonly"]
ANAHTAR = "GOOGLE_VERI_REFRESH_TOKEN"


def env():
    d = {}
    for line in ENV.read_text(encoding="utf8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            d[k.strip()] = v.strip().strip('"').strip("'")
    return d


def onay_adresi(cid):
    q = {"client_id": cid, "redirect_uri": REDIRECT, "response_type": "code", "scope": " ".join(SCOPES),
         "access_type": "offline", "prompt": "consent"}
    return "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(q)


def kodu_degistir(code, cid, secret):
    data = urllib.parse.urlencode({"code": code, "client_id": cid, "client_secret": secret,
                                   "redirect_uri": REDIRECT, "grant_type": "authorization_code"}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=data), timeout=30) as r:
            tok = json.load(r)
    except urllib.error.HTTPError as ex:
        sys.exit(f"Google hata döndü ({ex.code}): {ex.read().decode()[:300]}")
    rt = tok.get("refresh_token")
    if not rt:
        sys.exit("Cevapta yenileme anahtarı yok; betiği yeniden çalıştırıp izni baştan ver.")
    lines = [l for l in ENV.read_text(encoding="utf8").splitlines() if not l.startswith(ANAHTAR + "=")]
    lines.append(f"{ANAHTAR}={rt}")
    ENV.write_text("\n".join(lines) + "\n", encoding="utf8")
    print(f"Tamam: izin .env'e yazıldı (uzunluk {len(rt)}). Verilen kapsam: {tok.get('scope')}")


def bekle_ve_al():
    """Tarayıcının döneceği localhost adresini dinler; kodu döndürür."""
    sonuc = {}

    class Isleyici(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            sonuc["code"] = (q.get("code") or [None])[0]
            sonuc["hata"] = (q.get("error") or [None])[0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write("<p style='font:16px system-ui;padding:2rem'>Tamam, bu sekmeyi kapatabilirsin.</p>".encode())

        def log_message(self, *a):
            pass

    with http.server.HTTPServer(("127.0.0.1", PORT), Isleyici) as srv:
        srv.timeout = 300
        srv.handle_request()
    return sonuc


def main():
    e = env()
    # Önce bu iş için açılmış istemci (GOOGLE_VERI_*), yoksa Ads istemcisi. İstemcinin projesinde üç API açık olmalı.
    cid = e.get("GOOGLE_VERI_CLIENT_ID") or e.get("GOOGLE_ADS_CLIENT_ID")
    secret = e.get("GOOGLE_VERI_CLIENT_SECRET") or e.get("GOOGLE_ADS_CLIENT_KEY")
    if not cid or not secret:
        sys.exit(".env'de GOOGLE_VERI_CLIENT_ID / GOOGLE_VERI_CLIENT_SECRET (ya da GOOGLE_ADS_CLIENT_ID / _KEY) yok")
    if len(sys.argv) > 2 and sys.argv[1] == "code":
        m = re.search(r"[?&]code=([^&\s]+)", sys.argv[2])
        kodu_degistir(urllib.parse.unquote(m.group(1)) if m else sys.argv[2].strip(), cid, secret)
        return
    print("1) Bu bağlantıyı tarayıcıda aç, Search Console ve Analytics'in bağlı olduğu Google hesabını seç, 'İzin ver' de:\n")
    print(onay_adresi(cid))
    print(f"\n2) Onaydan sonra tarayıcı {REDIRECT} adresine döner; bekliyorum (5 dakika)…")
    s = bekle_ve_al()
    if s.get("hata"):
        sys.exit(f"İzin verilmedi: {s['hata']}")
    if not s.get("code"):
        sys.exit("Kod gelmedi. Tarayıcı 'bağlanılamadı' dediyse adres çubuğundaki adresi kopyalayıp şunu çalıştır:\n"
                 "  venv/bin/python scripts/google_veri_oauth.py code '<kopyaladığın adres>'")
    kodu_degistir(s["code"], cid, secret)


if __name__ == "__main__":
    main()
