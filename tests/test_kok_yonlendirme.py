"""9.12.2026: liste sayfası olmayan URL kökleri 404 vermez, en yakın ilgili sayfaya 301 gider (her dilde)."""
from django.test import TestCase
from django.urls import reverse
from django.utils import translation


class KokYonlendirmeTests(TestCase):
    def _kontrol(self, kaynak_ad, hedef_ad, dil):
        with translation.override(dil):
            kaynak, hedef = reverse(kaynak_ad), reverse(hedef_ad)
        r = self.client.get(kaynak)
        self.assertEqual((r.status_code, r["Location"]), (301, hedef), f"{dil}: {kaynak}")
        return kaynak, hedef

    def test_hekim_koku_klinik_listesine(self):
        for dil in ("en", "tr", "de", "ru", "ar", "bg"):
            kaynak, hedef = self._kontrol("doctors:index", "clinics:list", dil)
            self.assertNotEqual(kaynak, hedef)
        self.assertEqual(self.client.get("/dentists/")["Location"], "/clinics/")
        self.assertEqual(self.client.get("/tr/dis-hekimleri/")["Location"], "/tr/klinikler/")

    def test_koken_koku_paketlere(self):
        for dil in ("en", "de", "pl", "nl"):
            self._kontrol("origins:index", "packages:index", dil)
        self.assertEqual(self.client.get("/dental-holidays-from/")["Location"], "/packages/")
