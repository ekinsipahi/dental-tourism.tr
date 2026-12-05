"""Klinik kimliği (29.11.2026, hekim onayı): yapılandırılmış veri Google İşletme Profili ile aynı adres, konum, telefon
biçimi ve saati verir; kardeş siteler (devrimbirikensipahi.com.tr, drdevrim.com) aynı değerleri kullanır.
Sayfada GÖRÜNEN adres ve telefon değişmez."""
import importlib
import json
import re
from decimal import Decimal

from django.apps import apps as django_apps
from django.urls import reverse

from apps.clinics.models import Clinic

from .base import SeededTestCase

STREET = "Merkez, Abide-i Hürriyet Cd No:148 D:11 kat 4"
PIN = (41.066152, 28.986969)


def _clinic_blocks(html):
    out = []

    def walk(o):
        if isinstance(o, dict):
            t = o.get("@type")
            if set(t if isinstance(t, list) else [t]) & {"Dentist", "MedicalClinic"} and "address" in o:
                out.append(o)
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        walk(json.loads(block))
    return out


class ClinicIdentityTests(SeededTestCase):
    def test_schema_matches_business_profile(self):
        for url in (reverse("core:home"), reverse("clinics:detail", kwargs={"slug": "dr-devrim-sipahi"})):
            with self.subTest(url=url):
                blocks = _clinic_blocks(self.client.get(url).content.decode())
                self.assertTrue(blocks, "klinik şeması yok")
                for b in blocks:
                    self.assertEqual(b["telephone"], "+905055771883")
                    self.assertEqual(b["address"]["streetAddress"], STREET)
                    self.assertEqual(b["address"]["addressLocality"], "Şişli")
                    self.assertEqual(b["address"]["postalCode"], "34360")
                    self.assertEqual(b["address"]["addressCountry"], "TR")
                    self.assertIn("addressRegion", b["address"])
                    self.assertEqual((b["geo"]["latitude"], b["geo"]["longitude"]), PIN)

    def test_visible_address_and_phone_unchanged(self):
        html = self.client.get(reverse("core:contact")).content.decode()
        self.assertIn("Abide-i Hürriyet Cd No:148 D:11 Kat 4, 34360 Şişli/İstanbul", html)
        self.assertIn("+90 505 577 18 83", html)

    def test_hours_close_at_midnight_in_schema_only(self):
        c = Clinic.objects.get(slug="dr-devrim-sipahi")
        c.opening_hours = ["Mo-Su 05:00-23:59"]
        c.save(update_fields=["opening_hours"])
        from apps.core.seo import _clinic_schema

        self.assertEqual(_clinic_schema(c, c.localized(), None, False)["openingHours"], ["Mo-Su 05:00-00:00"])
        self.assertEqual(Clinic.objects.get(pk=c.pk).opening_hours, ["Mo-Su 05:00-23:59"])     # kayıt aynı kalır

    def test_falls_back_to_address_without_street_address(self):
        c = Clinic.objects.get(slug="dr-devrim-sipahi")
        c.street_address = ""
        from apps.core.seo import _clinic_schema

        self.assertEqual(_clinic_schema(c, c.localized(), None, False)["address"]["streetAddress"], c.address)

    def test_migration_aligns_old_values_but_respects_admin_edits(self):
        mig = importlib.import_module("apps.clinics.migrations.0013_clinic_identity_matches_gbp")
        c = Clinic.objects.get(slug="dr-devrim-sipahi")
        # canlıdaki eski durum
        Clinic.objects.filter(pk=c.pk).update(street_address="", longitude=Decimal("28.982098"),
                                              maps_url="https://maps.app.goo.gl/nVmTfMKXq2jTeNvy5")
        mig.forwards(django_apps, None)
        c.refresh_from_db()
        self.assertEqual((c.street_address, float(c.latitude), float(c.longitude), c.maps_url),
                         (STREET, PIN[0], PIN[1], "https://www.google.com/maps?cid=1419264768655628024"))
        # admin'den elle değiştirilmiş değerlere dokunulmaz
        Clinic.objects.filter(pk=c.pk).update(street_address="Elle yazılan", longitude=Decimal("29.000000"),
                                              maps_url="https://example.com/harita")
        mig.forwards(django_apps, None)
        c.refresh_from_db()
        self.assertEqual((c.street_address, float(c.longitude), c.maps_url), ("Elle yazılan", 29.0, "https://example.com/harita"))


class Saatler0723Tests(SeededTestCase):
    """Hekim 5.12.2026: klinik her gün 07:00–23:00 açık — klinik kaydı ve merkez rehberi (clinics/0015)."""

    def test_migration_updates_hours(self):
        import importlib

        from django.apps import apps as django_apps

        mig = importlib.import_module("apps.clinics.migrations.0015_saatler_07_23_2026_12_05")
        c = Clinic.primary()
        Clinic.objects.filter(pk=c.pk).update(opening_hours=["Mo-Su 05:00-23:59"])
        mig.ileri(django_apps, None)
        self.assertEqual(Clinic.objects.get(pk=c.pk).opening_hours, ["Mo-Su 07:00-23:00"])
