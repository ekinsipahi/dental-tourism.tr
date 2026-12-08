"""9.12.2026: dört İngilizce tedavi sayfası "… Turkey" aramalarını da taşır (başlık + H1); diğer diller değişmez."""
import importlib

from apps.treatments.models import Treatment

from .base import SeededTestCase

goc = importlib.import_module("apps.treatments.migrations.0007_turkiye_basliklari_2026_12_09")


class TurkiyeBasliklariTests(SeededTestCase):
    def test_ingilizce_baslik_ve_h1(self):
        beklenen = {
            "dental-implants": ("Dental Implants Turkey 2026", "Dental Implants in Istanbul, Turkey"),
            "porcelain-veneers": ("Porcelain Veneers Turkey", "Porcelain Veneers in Istanbul, Turkey"),
            "zirconia-crowns": ("Zirconia Crowns Turkey", "Zirconia Crowns in Istanbul, Turkey"),
            "teeth-whitening": ("Teeth Whitening Turkey", "Teeth Whitening in Istanbul, Turkey"),
        }
        for anahtar, (baslik, h1) in beklenen.items():
            t = Treatment.objects.get(key=anahtar)
            r = self.client.get(f"/treatments/{t.slug}/")
            self.assertEqual(r.status_code, 200, anahtar)
            govde = r.content.decode()
            self.assertIn(f"<h1>{h1}</h1>", govde, anahtar)
            baslik_etiketi = govde.split("<title>", 1)[1].split("</title>", 1)[0]
            self.assertTrue(baslik_etiketi.startswith(baslik), baslik_etiketi)
            self.assertIn("Istanbul", baslik_etiketi)
            self.assertLessEqual(len(baslik_etiketi.replace("&amp;", "&")), 65, baslik_etiketi)
            self.assertNotIn("…", baslik_etiketi)

    def test_diger_tedavi_h1_degismez(self):
        t = Treatment.objects.get(key="root-canal")
        self.assertIn(f"<h1>{t.name} in Istanbul</h1>", self.client.get(f"/treatments/{t.slug}/").content.decode())

    def test_goc_eski_basligi_degistirir_ve_hash_tasir(self):
        from django.apps import apps as django_apps
        from apps.treatments.models import TreatmentTranslation

        t = Treatment.objects.get(key="dental-implants")
        eski, yeni = goc.BASLIK["dental-implants"]
        Treatment.objects.filter(pk=t.pk).update(meta_title=eski)
        t.refresh_from_db()
        eski_hash = goc._hash(t)
        tr = TreatmentTranslation.objects.filter(treatment=t).first()
        TreatmentTranslation.objects.filter(pk=tr.pk).update(source_hash=eski_hash)
        diger_baslik = tr.meta_title
        goc.forwards(django_apps, None)
        t.refresh_from_db(); tr.refresh_from_db()
        self.assertEqual(t.meta_title, yeni)
        self.assertEqual(tr.source_hash, goc._hash(t))
        self.assertEqual(tr.meta_title, diger_baslik)          # diğer dilin başlığına dokunulmaz
        goc.forwards(django_apps, None)                         # ikinci kez: değişiklik yok
        t.refresh_from_db()
        self.assertEqual(t.meta_title, yeni)
        # admin düzenlemesi korunur
        Treatment.objects.filter(pk=t.pk).update(meta_title="Admin başlığı")
        goc.forwards(django_apps, None)
        t.refresh_from_db()
        self.assertEqual(t.meta_title, "Admin başlığı")
