"""Persona kanıtı sitenin HER sayfasından toplanır (5.12.2026).

Önceki hatalar:
- devrimbirikensipahi pSEO şablonu sayfa türünü "pseo" diye bildiriyordu; motor bu türü tanımadığı için 374 sayfanın
  tamamı (/implant-tedavisi/<ilçe>/ dahil) hiç kanıt üretmiyordu.
- dentaltourism'de çevrilmiş URL'ler beacon isteğinin dilinde çözülüyordu; İngilizce dışındaki sayfalar çözülemiyordu.
- Yeni rehberlerin, bölge ve liste sayfalarının sinyali yoktu.
"""
import json

from django.test import Client
from django.urls import reverse
from django.utils import translation

from apps.persona.models import VisitorSession as PersonaSession
from apps.persona.pages import TOPIC_SIGNALS, kind_type, page_signal
from apps.tracking.models import PageView
from apps.tracking.pagetypes import page_type_for

from .base import BROWSER_UA, SeededTestCase

DBS = "https://devrimbirikensipahi.com.tr"


def ext(client, path, body, origin=DBS):
    return client.post(path, data=json.dumps(body), content_type="text/plain", HTTP_USER_AGENT=BROWSER_UA, HTTP_ORIGIN=origin)


class SisterSitePageTypeTests(SeededTestCase):
    def test_generic_hints_are_resolved_by_path(self):
        cases = (
            ("dbs", "/implant-tedavisi/fatih/", "pseo", "treatment-city"),
            ("dbs", "/kanal-tedavisi/kagithane/", "pseo", "treatment-city"),
            ("dbs", "/dis-klinigi/sisli/bomonti/", "pseo", "pseo-area"),
            ("dbs", "/acik-disci/fatih/", "pseo", "pseo-area"),
            ("dbs", "/gece-acik-disci/", "pseo", "pseo-area"),
            ("dbs", "/acil-disci/fatih/", "pseo", "emergency"),
            ("dbs", "/acil-dis-hekimi/", "pseo", "emergency"),
            ("dbs", "/implant-tedavisi/", "treatment", "treatment"),       # şablonun anlamlı ipucu kazanır
            ("dbs", "/implant-tedavisi/fatih/", "", "treatment-city"),      # ipucusuz (olay beacon'ı) da aynı sonuç
            ("dbs", "/dis-klinigi/sisli/", "", "pseo-area"),
            ("dbs", "/kvkk/", "legal", "page"),
            ("drd", "/haftasonu/avcilar/gumuspala/", "pseo-area", "pseo-area"),   # semt adındaki "gum" tedavi sayılmaz
            ("drd", "/en/dentist/fatih/kumkapi/", "pseo-area", "pseo-area"),
            ("drd", "/acik-disci/", "other", "pseo-area"),
            ("drd", "/bilinmeyen-sayfa/", "other", "page"),
            ("drd", "/hizmetler/implant/", "treatment", "treatment"),
        )
        for site, path, hint, expected in cases:
            self.assertEqual(page_type_for(site, path, hint), expected, f"{site} {path} [{hint}]")

    def test_every_dbs_pseo_family_gives_a_signal(self):
        for path in ("/implant-tedavisi/fatih/", "/kanal-tedavisi/sisli/", "/dis-cekimi/besiktas/", "/zirkonyum-kaplama/kadikoy/",
                     "/ortodonti/kucukcekmece/", "/dis-klinigi/sisli/bomonti/", "/dis-hekimi-tavsiye/gaziosmanpasa/",
                     "/acik-disci/fatih/", "/pazar-acik-disci/uskudar/", "/acil-disci/fatih/", "/hafta-sonu-acik-disci/",
                     "/bayramda-acik-disci/", "/gece-acik-disci/", "/acil-dis-hekimi/"):
            kind, sig = page_signal(path, "dbs", "pseo")
            self.assertTrue(sig, path)
            self.assertTrue(kind_type(kind), path)
        _, implant = page_signal("/implant-tedavisi/fatih/", "dbs", "pseo")
        self.assertGreater(implant.get("fear", 0), 0)       # implant sinyali (korku) + "yakınında arıyor"
        self.assertGreater(implant.get("ready", 0), 0)
        _, gece = page_signal("/gece-acik-disci/", "dbs", "pseo")
        self.assertGreater(gece.get("urgency", 0), 0.9)

    def test_beacon_from_implant_district_page_reaches_the_persona(self):
        c, sid, vid = Client(), "4" * 24, "d" * 32
        ext(c, "/api/t/pageview/", {"site": "dbs", "vid": vid, "sid": sid, "url": DBS + "/implant-tedavisi/fatih/", "title": "t",
                                    "page_type": "pseo"})
        ext(c, "/api/t/event/", {"site": "dbs", "vid": vid, "sid": sid, "events": [
            {"event_type": "time_on_page", "data": {"seconds": 40, "segment": 0}, "page_url": "/implant-tedavisi/fatih/", "page_type": "pseo"},
            {"event_type": "phone_click", "data": {"label": "Hemen Ara", "position": "hero"}, "page_url": "/implant-tedavisi/fatih/",
             "page_type": "pseo"}]})
        self.assertEqual(PageView.objects.get(session__session_key=f"dbs:{sid}").page_type, "treatment-city")
        p = PersonaSession.objects.get(session_key=f"dbs:{sid}")
        why = " | ".join(e["l"] for e in (p.evidence or []))
        self.assertIn("treatment-city@/implant-tedavisi/fatih — 40 sn", why)
        self.assertGreater(p.page_scores.get("skeptic", 0), 0.3)
        self.assertEqual(p.phone_clicks, 1)


class DentalTourismCoverageTests(SeededTestCase):
    def test_translated_urls_resolve_whatever_language_the_beacon_request_has(self):
        for lang in ("de", "uk", "tr", "pl"):
            with translation.override(lang):
                price, home = reverse("prices:index"), reverse("core:home")
            for active in ("en", "fr"):                      # beacon isteğinin dili sayfanınkinden farklı
                with translation.override(active):
                    kind, sig = page_signal(price, "dt")
                    self.assertEqual(kind, "prices:index", f"{price} ({active})")
                    self.assertTrue(sig)
                    self.assertEqual(page_signal(home, "dt")[0], "core:home", home)

    def test_list_area_and_blog_category_pages_have_signals(self):
        for name in ("core:home", "treatments:list", "clinics:list", "blog:post_list", "areas:index"):
            kind, sig = page_signal(reverse(name), "dt")
            self.assertEqual(kind, name)
            self.assertTrue(sig, name)
        self.assertEqual(kind_type("areas:detail"), "pseo-area")     # bölge sayfaları gezinme sırasına girer
        self.assertEqual(kind_type("blog:category:safety-and-quality"), "blog")

    def test_every_guide_topic_has_a_persona_signal(self):
        from apps.seo.topics import TOPICS

        self.assertEqual([k for k in TOPICS if k not in TOPIC_SIGNALS], [])


class ReplayTests(SeededTestCase):
    def test_migration_replays_old_sessions_with_the_new_page_logic(self):
        import importlib

        c, sid, vid = Client(), "5" * 24, "e" * 32
        ext(c, "/api/t/pageview/", {"site": "dbs", "vid": vid, "sid": sid, "url": DBS + "/implant-tedavisi/sisli/", "title": "t",
                                    "page_type": "pseo"})
        ext(c, "/api/t/event/", {"site": "dbs", "vid": vid, "sid": sid, "events": [
            {"event_type": "engaged", "data": {"kind": "touch"}, "page_url": "/implant-tedavisi/sisli/"},
            {"event_type": "time_on_page", "data": {"seconds": 50, "segment": 0}, "page_url": "/implant-tedavisi/sisli/"}]})
        # Eski hâl: tür "pseo" diye kayıtlı, persona kanıtı boş
        PageView.objects.filter(session__session_key=f"dbs:{sid}").update(page_type="pseo")
        PersonaSession.objects.filter(session_key=f"dbs:{sid}").update(page_scores={}, pages_seen=[], evidence=[])
        importlib.import_module("apps.persona.migrations.0013_replay_page_signals").replay(None, None)
        self.assertEqual(PageView.objects.get(session__session_key=f"dbs:{sid}").page_type, "treatment-city")
        p = PersonaSession.objects.get(session_key=f"dbs:{sid}")
        self.assertIn("treatment-city@/implant-tedavisi/sisli — 50 sn", " | ".join(e["l"] for e in (p.evidence or [])))
        self.assertGreater(p.page_scores.get("skeptic", 0), 0.3)

    def test_rebuild_uses_every_session_of_the_visitor(self):
        """Persona satırı ziyaretçi başınadır ve son oturuma bağlanır; önceki oturumda bakılan sayfa kaybolmamalı."""
        from apps.persona.rebuild import rebuild_many

        c, vid, ilk, son = Client(), "f" * 32, "6" * 24, "7" * 24
        ext(c, "/api/t/pageview/", {"site": "dbs", "vid": vid, "sid": ilk, "url": DBS + "/implant-tedavisi/fatih/", "title": "t",
                                    "page_type": "pseo"})
        ext(c, "/api/t/event/", {"site": "dbs", "vid": vid, "sid": ilk, "events": [
            {"event_type": "engaged", "data": {"kind": "touch"}, "page_url": "/implant-tedavisi/fatih/"},
            {"event_type": "time_on_page", "data": {"seconds": 45, "segment": 0}, "page_url": "/implant-tedavisi/fatih/"}]})
        ext(c, "/api/t/pageview/", {"site": "dbs", "vid": vid, "sid": son, "url": DBS + "/", "title": "t", "page_type": "home"})
        ext(c, "/api/t/event/", {"site": "dbs", "vid": vid, "sid": son, "events": [
            {"event_type": "phone_click", "data": {"label": "Hemen Ara", "position": "hero"}, "page_url": "/"}]})
        self.assertEqual(PersonaSession.objects.filter(visitor_id=vid).count(), 1)
        self.assertEqual(PersonaSession.objects.get(visitor_id=vid).session_key, f"dbs:{son}")   # son oturuma bağlı
        PersonaSession.objects.filter(visitor_id=vid).update(page_scores={}, pages_seen=[], evidence=[], phone_clicks=0)
        rebuild_many(days=30)
        p = PersonaSession.objects.get(visitor_id=vid)
        why = " | ".join(e["l"] for e in (p.evidence or []))
        self.assertIn("treatment-city@/implant-tedavisi/fatih — 45 sn", why)     # önceki oturumun sayfası
        self.assertEqual(p.phone_clicks, 1)                                          # son oturumun tıklaması
