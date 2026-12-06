"""Bulgarca klinik + hekim sayfaları kendi dilinde meta başlık / açıklama taşır (Ubersuggest denetimi 6.12.2026:
/bg/zabolekari/ekin-sipahi/ İngilizce başlıkla çıkıyordu). Göç eski tohum metnini değiştirir, admin düzenlemesini korur;
metinler apps/clinics/profile_meta.json ile aynıdır."""
import importlib
import json
import re
from pathlib import Path

from django.core.management import call_command

from .base import SeededTestCase

ROOT = Path(__file__).resolve().parents[1]
GOC = "apps.clinics.migrations.0016_bg_profil_meta_2026_12_06"
KIRIL = re.compile(r"[а-яА-Я]")


class BgProfilMetaTests(SeededTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        from apps.clinics.models import Clinic, Doctor

        Doctor.objects.get_or_create(slug="ekin-sipahi", defaults={  # canlıda import_old_site ile gelir
            "clinic": Clinic.primary(), "honorific": "Dt.", "name": "Ekin Sipahi", "source_language": "en"})
        call_command("seed_profile_translations", verbosity=0, stdout=open("/dev/null", "w"))

    def _satir(self, model, ust, slug):
        from django.apps import apps as registry

        return registry.get_model("clinics", model).objects.get(**{f"{ust}__slug": slug, "language_code": "bg"})

    def test_goc_metinleri_dosyayla_ayni_ve_alan_sinirlarinda(self):
        m = importlib.import_module(GOC)
        dosya = json.loads((ROOT / "apps/clinics/profile_meta.json").read_text(encoding="utf-8"))
        anahtar = {"dr-devrim-sipahi": "clinic"}
        for (model, ust, slug), alanlar in m.DEGISIM.items():
            bg = dosya[anahtar.get(slug, slug)]["bg"]
            for alan, (eski, yeni) in alanlar.items():
                self.assertEqual(yeni, bg[alan], (slug, alan))
                self.assertLessEqual(len(yeni), 70 if alan == "meta_title" else 170, (slug, alan))
                self.assertTrue(KIRIL.search(yeni), (slug, alan))

    def test_goc_tohum_metnini_degistirir_admin_duzenlemesini_korur(self):
        from django.apps import apps as registry

        m = importlib.import_module(GOC)
        for (model, ust, slug), alanlar in m.DEGISIM.items():  # canlıdaki durum: tohumun yazdığı eski metin / boş alan
            tr = self._satir(model, ust, slug)
            for alan, (eski, yeni) in alanlar.items():
                setattr(tr, alan, eski)
            tr.save()
        elle = self._satir("DoctorTranslation", "doctor", "devrim-biriken-sipahi")
        elle.meta_title = "Клиниката го написа сама"
        elle.save()

        m.ileri(registry, None)

        for (model, ust, slug), alanlar in m.DEGISIM.items():
            tr = self._satir(model, ust, slug)
            for alan, (eski, yeni) in alanlar.items():
                beklenen = "Клиниката го написа сама" if (slug, alan) == ("devrim-biriken-sipahi", "meta_title") else yeni
                self.assertEqual(getattr(tr, alan), beklenen, (slug, alan))
        m.ileri(registry, None)  # ikinci çalıştırma bir şey değiştirmez
        self.assertEqual(self._satir("DoctorTranslation", "doctor", "ekin-sipahi").meta_title,
                         m.DEGISIM[("DoctorTranslation", "doctor", "ekin-sipahi")]["meta_title"][1])

    def test_bulgarca_hekim_sayfasi_bulgarca_baslikla_acilir(self):
        from django.apps import apps as registry

        from apps.clinics.models import Doctor

        importlib.import_module(GOC).ileri(registry, None)
        ekin = Doctor.objects.get(slug="ekin-sipahi")
        from django.utils import translation

        with translation.override("bg"):
            url = ekin.get_absolute_url()
        self.assertTrue(url.startswith("/bg/"), url)
        html = self.client.get(url).content.decode()
        baslik = re.search(r"<title>(.*?)</title>", html, re.S).group(1)
        aciklama = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
        self.assertIn("зъболекар", baslik)
        self.assertNotIn("Dentist in", baslik)
        self.assertIn("Зъболекарят", aciklama)
        self.assertNotIn("works with his mother", aciklama)
