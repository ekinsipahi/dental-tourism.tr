"""Tarama bütçesi kaydı (/api/t/crawl/): bot sınıflama, IP doğrulama, sayaç birleştirme, anahtar ve rapor."""
import json
import time
from io import StringIO

from django.core.management import call_command
from django.test import TestCase, override_settings

GOOGLE_UA = ("Mozilla/5.0 (Linux; Android 6.0.1; Nexus 5X Build/MMB29P) AppleWebKit/537.36 (KHTML, like Gecko) "
             "Chrome/131.0.0.0 Mobile Safari/537.36 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)")
GOOGLE_IP = "66.249.66.1"      # googlebot.json içindeki 66.249.66.0/27
SAHTE_IP = "203.0.113.9"


def istek(yol="/sisli-dis-klinigi/", durum=200, ua=GOOGLE_UA, ip=GOOGLE_IP, ms=120, c="text/html; charset=utf-8"):
    return {"p": yol, "s": durum, "ua": ua, "ip": ip, "ms": ms, "c": c, "t": time.time()}


@override_settings(DT_LEAD_KEY="")   # yerel .env anahtarı testleri etkilemesin
class TaramaKaydiTests(TestCase):
    def setUp(self):
        from django.core.cache import cache

        cache.clear()

    def gonder(self, istekler, site="dbs", **baslik):
        return self.client.post("/api/t/crawl/", data=json.dumps({"site": site, "hits": istekler}),
                                content_type="text/plain", HTTP_USER_AGENT="dbs-tarama-kaydi/1", **baslik)

    def test_siniflama(self):
        from apps.tracking.crawl import sinifla

        self.assertEqual(sinifla(GOOGLE_UA), ("googlebot-mobil", "google"))
        self.assertEqual(sinifla("Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)"),
                         ("googlebot-masaustu", "google"))
        self.assertEqual(sinifla("Googlebot-Image/1.0"), ("googlebot-image", "google"))
        self.assertEqual(sinifla("Mozilla/5.0 (compatible; Google-InspectionTool/1.0;)"), ("google-inspection", "google"))
        self.assertEqual(sinifla("Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)"), ("bingbot", "bing"))
        self.assertEqual(sinifla("Mozilla/5.0 (compatible; GPTBot/1.2; +https://openai.com/gptbot)"), ("gptbot", "yz"))
        self.assertEqual(sinifla("Mozilla/5.0 (compatible; AhrefsBot/7.0; +http://ahrefs.com/robot/)"), ("ahrefs", "seo"))
        self.assertEqual(sinifla("tarama-kaydi-deneme-bot"), ("diger", "diger"))

    def test_ip_dogrulama(self):
        from apps.tracking.crawl import dogrula

        self.assertEqual(dogrula("google", GOOGLE_IP), "y")
        self.assertEqual(dogrula("google", "2001:4860:4801:10::1"), "y")
        self.assertEqual(dogrula("google", SAHTE_IP), "n")
        self.assertEqual(dogrula("bing", "157.55.39.10"), "y")
        self.assertEqual(dogrula("yz", SAHTE_IP), "-")
        self.assertEqual(dogrula("google", "bozuk"), "-")

    def test_ayni_adres_tek_satirda_birikir(self):
        from apps.tracking.models import CrawlHit

        r = self.gonder([istek(), istek(ms=80), istek("/dis-klinigi/kartal/", 410), istek("/static/css/site.css", c="text/css")])
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {"ok": True, "n": 4})
        self.gonder([istek()])
        satir = CrawlHit.objects.get(path="/sisli-dis-klinigi/")
        self.assertEqual((satir.site, satir.bot, satir.group, satir.verified, satir.status, satir.kind, satir.hits, satir.ms_total),
                         ("dbs", "googlebot-mobil", "google", "y", 200, "sayfa", 3, 320))
        self.assertEqual(CrawlHit.objects.get(path="/dis-klinigi/kartal/").status, 410)
        self.assertEqual(CrawlHit.objects.get(path="/static/css/site.css").kind, "statik")
        self.assertEqual(CrawlHit.objects.count(), 3)

    def test_sahte_googlebot_ayri_sayilir_ve_ip_saklanmaz(self):
        from apps.tracking.models import CrawlHit

        self.gonder([istek(), istek(ip=SAHTE_IP)])
        self.assertEqual(sorted(CrawlHit.objects.values_list("verified", "hits")), [("n", 1), ("y", 1)])
        self.assertFalse(any("ip" in f.name for f in CrawlHit._meta.fields))

    def test_bozuk_govde_ve_site(self):
        from apps.tracking.models import CrawlHit

        self.assertEqual(self.gonder([istek()], site="yok").status_code, 400)
        self.assertEqual(self.gonder([istek()], site="dt").status_code, 400)
        self.assertEqual(self.client.post("/api/t/crawl/", data="{", content_type="text/plain").status_code, 400)
        self.assertEqual(self.client.get("/api/t/crawl/").status_code, 405)
        r = self.gonder([{"p": "yol-degil", "s": 200}, {"p": "/a/", "s": "x"}, {"p": "/b/", "s": 999}, "metin", istek("/" + "u" * 500)])
        self.assertEqual(r.json()["n"], 1)
        self.assertEqual(len(CrawlHit.objects.get().path), 300)

    @override_settings(DT_LEAD_KEY="gizli-anahtar")
    def test_anahtar_tanimliysa_zorunlu(self):
        from apps.tracking.models import CrawlHit

        self.assertEqual(self.gonder([istek()]).status_code, 403)
        self.assertEqual(self.gonder([istek()], HTTP_X_DT_KEY="yanlis").status_code, 403)
        self.assertEqual(self.gonder([istek()], HTTP_X_DT_KEY="gizli-anahtar").status_code, 200)
        self.assertEqual(CrawlHit.objects.count(), 1)

    def test_anahtar_merkezde_yoksa_baslik_yok_sayilir(self):
        self.assertEqual(self.gonder([istek()], HTTP_X_DT_KEY="bir-sey").status_code, 200)

    def test_rapor_bosa_gideni_gosterir(self):
        self.gonder([istek(), istek("/dis-klinigi/kartal/", 410), istek("/eski-yazi/", 404), istek("/blog/?page=2"),
                     istek(ip=SAHTE_IP), istek(ua="Mozilla/5.0 (compatible; AhrefsBot/7.0)", ip=SAHTE_IP)])
        out = StringIO()
        call_command("tarama_raporu", stdout=out)
        metin = out.getvalue()
        self.assertIn("6 bot isteği", metin)
        self.assertIn("Seçili grup: google · 4 istek", metin)     # sahte Googlebot ve Ahrefs hariç
        self.assertIn("Boşa giden sayfa isteği (200 dışı): 2 / 4", metin)
        self.assertIn("410 /dis-klinigi/kartal/", metin)
        self.assertIn("404 /eski-yazi/", metin)
        self.assertIn("/blog/?page=2", metin)
        self.assertIn("Taranan farklı 200 sayfa: 2", metin)

    def test_admin_listesi_acilir(self):
        from django.contrib.auth import get_user_model

        self.gonder([istek()])
        self.client.force_login(get_user_model().objects.create_superuser("adm", "a@a.com", "pw"))
        r = self.client.get("/admin/tracking/crawlhit/", HTTP_USER_AGENT="Mozilla/5.0 AppleWebKit/537.36 Chrome/120 Safari/537.36")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "/sisli-dis-klinigi/")
