"""Hekim 12.12.2026: "dentaltourism'deki karalama kampanyası gibi dili değiştir, dbs'deki dile yakınlaştır."

Arayüz metinleri ve rehberler başka klinikleri hedef alan / karşılaştırmalı kalıplar taşımaz; yalnızca ne yaptığımızı söyler."""
import importlib
import re
from pathlib import Path

import polib
from django.core.management import call_command

from .base import SeededTestCase

ROOT = Path(__file__).resolve().parents[1]
SERT = re.compile(
    r"call cent(?:re|er)|sales team|sales talk|trust us blindly|template smile|cheapest offer|hidden costs?|hidden fees?|"
    r"not a factory|no upselling|biggest advertising|cheap smile|never left alone|no pressure, no rush", re.I)
# Türkçe karşılıkları (derlenmiş çeviride de kalmamalı)
SERT_TR = re.compile(r"çağrı merkezi|satış ekibi|satış ağzı|körü körüne|gizli maliyet|gizli ücret|fabrika değil|baskı yok, acele yok", re.I)


class TonTests(SeededTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        call_command("seed_topics", "--no-keywords", verbosity=0, stdout=open("/dev/null", "w"))

    def test_kaynakta_karsilastirmali_kalip_yok(self):
        dosyalar = list((ROOT / "templates").rglob("*.html")) + [ROOT / "apps/seo/topics.py"]
        dosyalar += [p for p in (ROOT / "apps").rglob("*.py")
                     if "/migrations/" not in str(p) and "persona/simulation" not in str(p) and "/tests" not in str(p)]
        for p in dosyalar:
            m = SERT.search(p.read_text(encoding="utf-8"))
            self.assertIsNone(m, f"{p.relative_to(ROOT)}: {m.group(0) if m else ''}")

    def test_arayuz_cevirilerinde_yok(self):
        en = [e.msgid for e in polib.pofile(str(ROOT / "locale/tr/LC_MESSAGES/django.po")) if not e.obsolete]
        for msgid in en:
            self.assertIsNone(SERT.search(msgid), msgid)
        for e in polib.pofile(str(ROOT / "locale/tr/LC_MESSAGES/django.po")):
            if not e.obsolete:
                self.assertIsNone(SERT_TR.search(e.msgstr), e.msgstr)
        # her dilde her canlı metin çevrili kalır
        for po_yolu in sorted((ROOT / "locale").glob("*/LC_MESSAGES/django.po")):
            po = polib.pofile(str(po_yolu))
            self.assertEqual(len(po.untranslated_entries()), 0, po_yolu.parent.parent.name)

    def test_sayfalarda_yok(self):
        for yol in ("/", "/tr/", "/de/", "/packages/", "/prices/", "/about/", "/guide/dental-care-turkey/",
                    "/guide/best-dental-clinic-in-istanbul/", "/guide/dental-clinic-istanbul/"):
            r = self.client.get(yol, follow=True)
            self.assertEqual(r.status_code, 200, yol)
            govde = r.content.decode()
            m = SERT.search(govde) or SERT_TR.search(govde)
            self.assertIsNone(m, f"{yol}: {m.group(0) if m else ''}")

    def test_goc_eski_cumleyi_degistirir_admin_duzenlemesini_korur(self):
        from django.apps import apps as registry

        from apps.seo.models import SeoTopic

        g = importlib.import_module("apps.seo.migrations.0011_ton_karsilastirmasiz_2026_12_12")
        self.assertGreaterEqual(len(g.DEGISIM["dental-care-turkey"]), 17)           # İngilizce + 16 dil
        d = g.DEGISIM["dental-clinic-istanbul"]
        s = SeoTopic.objects.get(key="dental-clinic-istanbul")
        s.body = "Intro.\n\n" + d["en"]["body"][0] + "\n\nWe are a dentist-led clinic."
        s.save()
        de = s.get_translation("de", live_only=False)
        de.body, de.source_hash = "Einleitung.\n\n" + d["de"]["body"][0] + "\n\nText.", g._hash(s)
        de.save()
        s2 = SeoTopic.objects.get(key="dental-care-turkey")
        s2.lead = "Edited by the clinic."
        s2.save()

        g.forwards(registry, None)
        g.forwards(registry, None)                                                # ikinci koşu bir şey bozmaz

        s.refresh_from_db(); de.refresh_from_db(); s2.refresh_from_db()
        self.assertEqual(s.body, "Intro.\n\n" + d["en"]["body"][1] + "\n\nWe are a dentist-led clinic.")
        self.assertEqual(de.body, "Einleitung.\n\n" + d["de"]["body"][1] + "\n\nText.")
        self.assertEqual(de.source_hash, g._hash(s))
        self.assertEqual(s2.lead, "Edited by the clinic.")
        self.assertNotIn("factory", s.body)

    def test_icerik_blogu_gocu_ana_sayfa_metinlerini_degistirir(self):
        from django.apps import apps as registry

        from apps.core.models import ContentBlock

        g = importlib.import_module("apps.core.migrations.0008_ton_karsilastirmasiz_2026_12_12")
        self.assertEqual(len(g.DEGISIM), 4)
        for key, alan, eski, yeni in g.DEGISIM:
            self.assertIsNotNone(SERT.search(eski) or re.search(r"no pressure", eski, re.I), eski)
            self.assertIsNone(SERT.search(yeni), yeni)
            ContentBlock.objects.update_or_create(key=key, defaults={alan: eski})
        korunan = g.DEGISIM[3][0]
        ContentBlock.objects.filter(key=korunan).update(**{g.DEGISIM[3][1]: "Edited by the clinic."})
        g.forwards(registry, None)
        for key, alan, eski, yeni in g.DEGISIM[:3]:
            self.assertEqual(getattr(ContentBlock.objects.get(key=key), alan), yeni)
        self.assertEqual(getattr(ContentBlock.objects.get(key=korunan), g.DEGISIM[3][1]), "Edited by the clinic.")
