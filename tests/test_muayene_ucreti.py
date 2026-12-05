"""Hekim 5.12.2026: "hiçbir yerde muayenemiz ücretsizdir deme, muayene ücretiyle ilgili hiçbir şey belirtme."

Muayene / ön değerlendirme / konsültasyon / teklif için "ücretsiz – free – kostenlos …" ifadesi ne kaynak dosyalarda,
ne üretilen sayfalarda, ne de (göçlerden sonra) veritabanında kalmalı."""
import importlib
import re
from pathlib import Path

from django.core.management import call_command

from .base import SeededTestCase

ROOT = Path(__file__).resolve().parents[1]
EN = re.compile(
    r"\bfree\b[^.\n<]{0,40}\b(?:examination|exam|consultation|assessment|evaluation|check-?up|quote|treatment plan|second opinion)"
    r"|\b(?:examination|consultation|assessment|evaluation|check-?up|quote)\b[^.\n<]{0,30}\b(?:is|are|—|-)\s*free\b"
    r"|\bfree of charge\b|why is it free|examination fee|consultation fee", re.I)
DIGER = re.compile(
    r"ücretsiz|bedava|muayene ücreti|kostenlos\w*|gratuit\w*|gratis\w*|gratuito|gratuita|бесплатн\w*|безкоштовн\w*|безплатн\w*|"
    r"مجان\w*|pulsuz\w*|ödənişsiz\w*|bezpłatn\w*|darmow\w*|kostnadsfri\w*|kosteloo?s\w*|vederlagsfri\w*", re.I)
# Muayene ücreti değil: başarısız implantın yenilenmesi (hekimin kendi yanıtı, bakım yazısı).
IZINLI = "which is not replaced free of charge"


def _ihlal(text):
    text = text.replace(IZINLI, "")
    return EN.search(text) or DIGER.search(text)


class MuayeneUcretiTests(SeededTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        call_command("seed_topics", "--no-keywords", verbosity=0, stdout=open("/dev/null", "w"))

    def test_kaynak_dosyalarda_ucretsiz_muayene_ifadesi_yok(self):
        files = [ROOT / "locale/_source/msgids.json", ROOT / "apps/core/seed_content.py",
                 ROOT / "apps/core/management/commands/seed_data.py", ROOT / "apps/core/data/old_site_content.json",
                 ROOT / "apps/seo/topics.py", ROOT / "apps/blog/content_machine.py"]
        for pattern in ("locale/_source/*.txt", "apps/treatments/treatment_content/*.json", "apps/seo/topic_content/*.json",
                        "templates/**/*.html", "apps/blog/content/posts/*/*.md"):
            files += sorted(ROOT.glob(pattern))
        self.assertGreater(len(files), 120)
        for f in files:
            text = f.read_text(encoding="utf-8")
            if f.name == "content_machine.py":  # yasak, yazı üreten prompt'ta kural olarak geçer
                self.assertIn("NEVER say that an examination, consultation or assessment is free", text)
                continue
            m = _ihlal(text)
            self.assertIsNone(m, f"{f.relative_to(ROOT)}: {m.group(0) if m else ''}")

    def test_derlenmis_arayuz_cevirilerinde_yok(self):
        import polib

        for po_file in sorted((ROOT / "locale").glob("*/LC_MESSAGES/django.po")):
            for e in polib.pofile(str(po_file)):
                if e.obsolete:
                    continue
                m = _ihlal(e.msgid + "\n" + e.msgstr + "\n" + "\n".join(e.msgstr_plural.values()))
                self.assertIsNone(m, f"{po_file.parent.parent.name}: {e.msgid[:60]}")

    def test_sayfalarda_yok(self):
        for url in ("/", "/tr/", "/de/", "/ru/", "/ar/", "/contact/", "/about/", "/treatments/dental-implants/",
                    "/treatments/root-canal-treatment/", "/de/behandlungen/dental-implants/", "/guide/dental-care-turkey/",
                    "/guide/dental-clinic-istanbul/", "/guide/dental-surgery-turkey/"):
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)
            html = re.sub(r"<script\b.*?</script>|<style\b.*?</style>", " ", r.content.decode(), flags=re.S)
            m = _ihlal(html)
            self.assertIsNone(m, f"{url}: {html[max(0, m.start() - 80):m.end() + 40] if m else ''}")

    def test_goc_eski_metni_degistirir_admin_duzenlemesini_korur(self):
        from django.apps import apps as registry

        from apps.core.models import ContentBlock
        from apps.seo.models import SeoTopic
        from apps.treatments.models import Treatment

        mt = importlib.import_module("apps.treatments.migrations.0006_muayene_ucreti_yok_2026_12_05")
        ms = importlib.import_module("apps.seo.migrations.0010_muayene_ucreti_yok_2026_12_05")
        mc = importlib.import_module("apps.core.migrations.0007_muayene_ucreti_yok_2026_12_05")

        # 1) tedavi: İngilizce + Almanca eski metinde, çeviri senkron → ikisi de değişir, source_hash taşınır
        d = mt.DEGISIM["root-canal-treatment"]
        t = Treatment.objects.get(slug="root-canal-treatment")
        t.meta_description = d["en"]["meta_description"][0]
        t.faq = [{"question": "Can the tooth be saved?", "answer": d["en"]["faq"][0]}, {"question": "Other", "answer": "Stays."}]
        t.save()
        de = t.get_translation("de", live_only=False)
        de.meta_description, de.source_hash = d["de"]["meta_description"][0], mt._hash(t)
        de.save()
        # 2) admin'in elle değiştirdiği açıklama korunur
        t2 = Treatment.objects.get(slug="tooth-fillings")
        t2.meta_description = "Edited by the clinic."
        t2.save()
        # 3) rehber + içerik bloğu
        ds = ms.DEGISIM["dental-clinic-istanbul"]
        s = SeoTopic.objects.get(key="dental-clinic-istanbul")
        s.meta_description = ds["en"]["meta_description"][0]
        s.save()
        key, alan, eski, yeni = mc.DEGISIM[0]
        ContentBlock.objects.update_or_create(key=key, defaults={alan: eski})

        mt.forwards(registry, None)
        ms.forwards(registry, None)
        mc.forwards(registry, None)

        t.refresh_from_db(); de.refresh_from_db(); t2.refresh_from_db(); s.refresh_from_db()
        self.assertEqual(t.meta_description, d["en"]["meta_description"][1])
        self.assertEqual([qa["answer"] for qa in t.faq], [d["en"]["faq"][1], "Stays."])
        self.assertEqual(de.meta_description, d["de"]["meta_description"][1])
        self.assertEqual(de.source_hash, mt._hash(t))
        self.assertEqual(t2.meta_description, "Edited by the clinic.")
        self.assertEqual(s.meta_description, ds["en"]["meta_description"][1])
        self.assertEqual(getattr(ContentBlock.objects.get(key=key), alan), yeni)
        for obj in (t, de, s):
            self.assertIsNone(_ihlal(obj.meta_description))
