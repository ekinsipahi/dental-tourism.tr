"""12.12.2026: dentaltourism.tr → devrimbirikensipahi.com.tr birleşmesi (apps/core/birlesme.py)."""
import csv
from pathlib import Path

from django.core.cache import caches
from django.test import TestCase, override_settings

from apps.core.birlesme import DBS, hedef
from apps.core.birlesme_ikiz import IKIZ
from apps.seo.models import Redirect


@override_settings(DT_BIRLESME=True)
class DbsBirlesmeTests(TestCase):
    def setUp(self):
        caches["local"].delete("redirects:map")

    def _git(self, kaynak, beklenen):
        r = self.client.get(kaynak)
        self.assertEqual((r.status_code, r["Location"]), (301, DBS + beklenen), kaynak)

    def test_ikizler_ayni_goreli_yola(self):
        self.assertGreaterEqual(len(IKIZ), 30)
        for dt, dbs in IKIZ.items():
            self._git(dt, dbs)
            if dt.startswith("/tr/"):
                self.assertEqual(dbs, dt[3:])
            elif dt.split("/")[1] in ("treatments", "guide", "blog"):
                self.assertEqual(dbs, "/en" + dt)
            else:
                self.assertEqual(dbs, dt)

    def test_degerli_sayfalar(self):
        beklenen = {
            "/": "/en/",
            "/ar/": "/ar/", "/ro/": "/ro/", "/bg/": "/bg/", "/tr/": "/",
            "/tr/dis-klinigi/etiler/": "/dis-klinigi/besiktas/etiler/",
            "/tr/dis-klinigi/osmanbey/": "/dis-klinigi/sisli/osmanbey/",
            "/tr/dis-klinigi/nisantasi/": "/dis-klinigi/sisli/nisantasi/",
            "/tr/hakkimizda/": "/neden-biz/",
            "/tr/fiyatlar/": "/sisli-dis-klinigi/",
            "/tr/paketler/porselen-lamina/": "/estetik-dis-hekimi/",
            "/tr/rehber/istanbul-en-iyi-dis-klinigi/": "/sisli-dis-klinigi/",
            "/tr/dis-hekimleri/devrim-biriken-sipahi/": "/blog/en-iyi-disci/devrim-biriken-sipahi/",
            "/tr/dis-hekimleri/ekin-sipahi/": "/",
            "/tr/klinikler/dr-devrim-sipahi/": "/",
            "/clinics/dr-devrim-sipahi/": "/en/dentist-istanbul/",
            "/ru/kliniki/dr-devrim-sipahi/": "/ru/stomatologiya-stambul/",
            "/ru/gid/stomatologiya-stambul/": "/ru/stomatologiya-stambul/",
            "/ru/gid/luchshaya-stomatologiya-turcii-otzyvy/": "/ru/stomatologiya-stambul/",
            "/fr/guide/meilleure-clinique-dentaire-istanbul/": "/fr/clinique-dentaire-istanbul/",
            "/bg/rakovodstvo/nay-dobrata-dentalna-klinika-v-istanbul/": "/bg/",
            "/da/guide/bedste-tandklinik-istanbul/": "/da/",
            "/sv/priser/": "/sv/", "/da/priser/porcelaensfacader/": "/da/", "/es/precios/blanqueamiento-dental/": "/es/",
            "/nl/pakketten/composiet-facings/": "/nl/behandelingen/composiet-facings/",
            "/treatments/composite-veneers/istanbul/": "/en/treatments/composite-veneers/",
            "/ar/iyadat-asnan/taksim/": "/ar/",
            "/about/": "/en/", "/da/om-os/": "/da/", "/pl/kontakt/": "/pl/",
            "/dental-holidays-from/canada/": "/en/",
            "/llms.txt": "/llms.txt",
        }
        for kaynak, hedef_yol in beklenen.items():
            self._git(kaynak, hedef_yol)

    def test_csv_deki_her_sayfa_dbs_e_gider(self):
        dosya = Path(__file__).resolve().parent.parent / "docs/gsc/dt-dbs-birlesme-2026-12-11/degerli-sayfalar.csv"
        if not dosya.exists():                      # docs/gsc yalnızca yerelde (git dışı)
            self.skipTest("degerli-sayfalar.csv yok")
        with dosya.open(encoding="utf-8") as f:
            for satir in csv.DictReader(f):
                r = self.client.get(satir["yol"])
                self.assertEqual(r.status_code, 301, satir["yol"])
                self.assertTrue(r["Location"].startswith(DBS + "/"), satir["yol"])

    def test_sorgu_dizesi_korunur(self):
        r = self.client.get("/de/ratgeber/bestes-land-fuer-zahntourismus/?dtv=abc")
        self.assertEqual(r["Location"], DBS + "/de/ratgeber/bestes-land-fuer-zahntourismus/?dtv=abc")

    def test_eski_slug_once_dt_tablosundan(self):
        Redirect.objects.update_or_create(old_path="/sv/guide/fixa-tanderna-i-turkiet/",
                                          defaults={"new_path": "/sv/guide/tandvard-turkiet/"})
        self._git("/sv/guide/fixa-tanderna-i-turkiet/", "/sv/guide/tandvard-turkiet/")

    def test_arka_uc_yonlenmez(self):
        for yol in ("/healthz", "/robots.txt", "/sitemap.xml", "/admin/login/"):
            r = self.client.get(yol)
            self.assertNotEqual(r.status_code, 301, yol)
            self.assertFalse(r.get("Location", "").startswith(DBS), yol)
        self.assertFalse(self.client.get("/api/t/collect/").get("Location", "").startswith(DBS))
        self.assertFalse(self.client.get("/static/js/dt-track.js").get("Location", "").startswith(DBS))

    def test_hedef_her_zaman_dbs_yolu(self):
        for yol in ("/xx-bilinmeyen/", "/de/irgendwas/", "/tr/bilinmeyen/sayfa/", "/blog/foo/bar/", "/en/", "/uk/pakety/"):
            self.assertTrue(hedef(yol).startswith("/"), yol)
        self.assertEqual(hedef("/uk/pakety/"), "/uk/")


class BirlesmeKapaliTests(TestCase):
    def test_testlerde_ve_kapaliyken_dt_calisir(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
