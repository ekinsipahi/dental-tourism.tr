"""Reklam takibi: Google Ads tıklamasının kampanya / reklam grubu / kelime bilgisi kardeş site oturumuna yazılır
(gclid'li ve gclid'siz), iletişim tıklamasından hasta kaydı açılır, reklam raporu bunları toplar."""
import json
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import Client
from django.urls import reverse

from .base import BROWSER_UA, SeededTestCase

VID = "c" * 32
ORIGIN = "https://devrimbirikensipahi.com.tr"
EK = "utm_source=google&utm_medium=cpc&utm_campaign=k2-tedavi&utm_content=dis-cekimi&utm_term=di%C5%9F+%C3%A7ekimi&matchtype=e&network=g"


def _post(client, path, body):
    return client.post(path, data=json.dumps(body), content_type="text/plain", HTTP_USER_AGENT=BROWSER_UA, HTTP_ORIGIN=ORIGIN)


def _visit(client, sid, query):
    url = f"{ORIGIN}/dis-cekimi/?{query}"
    r = _post(client, "/api/t/pageview/", {"site": "dbs", "vid": VID, "sid": sid, "url": url, "title": "Diş Çekimi",
                                           "referrer": "https://www.google.com/"})
    assert r.status_code == 200, r.content
    return url


class ReklamTakipTests(SeededTestCase):
    def test_ad_click_with_gclid_keeps_campaign_adgroup_keyword_and_match_type(self):
        from apps.tracking.models import VisitorSession

        _visit(Client(), "d" * 24, EK + "&gclid=Cj0abc")
        s = VisitorSession.objects.get(session_key="dbs:" + "d" * 24)
        self.assertEqual((s.traffic_source, s.gclid, s.google_campaign, s.google_adgroup, s.google_keyword, s.google_matchtype),
                         ("google_ads", "Cj0abc", "k2-tedavi", "dis-cekimi", "diş çekimi", "e"))

    def test_ad_click_without_gclid_is_still_google_ads(self):
        from apps.tracking.models import VisitorSession

        _visit(Client(), "e" * 24, EK)                       # gclid'i silen tarayıcı
        _visit(Client(), "f" * 24, "gbraid=0AAAAAB&utm_campaign=k1-belirti")   # iOS
        a = VisitorSession.objects.get(session_key="dbs:" + "e" * 24)
        b = VisitorSession.objects.get(session_key="dbs:" + "f" * 24)
        self.assertEqual((a.traffic_source, a.google_campaign, a.google_keyword, a.utm_medium), ("google_ads", "k2-tedavi", "diş çekimi", "cpc"))
        self.assertEqual((b.traffic_source, b.google_campaign), ("google_ads", "k1-belirti"))
        self.assertFalse(a.gclid)

    def test_lead_is_opened_from_a_click_once_and_report_counts_it(self):
        from apps.tracking.models import ContactClick, Lead

        c = Client()
        url = _visit(c, "9" * 24, EK + "&gclid=Cj0xyz")
        for _ in range(2):
            _post(c, "/api/t/event/", {"site": "dbs", "vid": VID, "sid": "9" * 24, "url": url, "events": [
                {"event_type": "phone_click", "data": {"element": "phone", "label": "Hemen Ara", "position": "hero"},
                 "page_url": "/dis-cekimi/"}]})
        self.assertEqual(ContactClick.objects.filter(event_type="phone_click").count(), 2)

        admin = get_user_model().objects.create_superuser("reklam-admin", "r@example.com", "x")
        ac = Client()
        ac.force_login(admin)
        ids = list(ContactClick.objects.values_list("pk", flat=True))
        r = ac.post(reverse("admin:tracking_contactclick_changelist"), {"action": "open_lead", "_selected_action": ids}, follow=True)
        self.assertEqual(r.status_code, 200)
        lead = Lead.objects.get()                              # iki basış, tek kayıt
        self.assertEqual((lead.site, lead.source, lead.gclid, lead.utm_campaign, lead.traffic_source, lead.status),
                         ("dbs", "phone", "Cj0xyz", "k2-tedavi", "google_ads", "contacted"))
        self.assertIn("kelime: diş çekimi", lead.notes)
        self.assertIn("reklam grubu: dis-cekimi", lead.notes)

        lead.status, lead.conversion_value = Lead.STATUS_TREATED, 100
        lead.save()
        out = StringIO()
        call_command("reklam_raporu", "--site", "dbs", stdout=out)
        text = out.getvalue()
        self.assertIn("1 reklam ziyareti", text)
        self.assertIn("k2-tedavi › dis-cekimi › diş çekimi", text)
        row = next(l for l in text.splitlines() if l.rstrip().endswith("k2-tedavi › dis-cekimi › diş çekimi") and "phone_click" not in l)
        self.assertEqual(row.split()[:7], ["1", "1", "0", "0", "1", "1", "100"])

    def test_whatsapp_reference_is_stored_shown_searchable_and_copied_to_the_lead(self):
        from apps.tracking.models import ContactClick, Lead
        from apps.tracking.service import lead_from_click

        c = Client()
        url = _visit(c, "8" * 24, EK + "&gclid=Cj0wa")
        _post(c, "/api/t/event/", {"site": "dbs", "vid": VID, "sid": "8" * 24, "url": url, "events": [
            {"event_type": "whatsapp_click", "data": {"element": "whatsapp", "label": "WhatsApp", "ref": "4K7Q"}, "page_url": "/dis-cekimi/"}]})
        click = ContactClick.objects.get(event_type="whatsapp_click")
        self.assertEqual(click.data.get("ref"), "4K7Q")
        admin = get_user_model().objects.create_superuser("reklam-admin2", "r2@example.com", "x")
        ac = Client()
        ac.force_login(admin)
        r = ac.get(reverse("admin:tracking_contactclick_changelist"), {"q": "4K7Q"})
        self.assertContains(r, "Web 4K7Q")
        self.assertNotContains(ac.get(reverse("admin:tracking_contactclick_changelist"), {"q": "ZZZZ"}), "Web 4K7Q")
        lead, _ = lead_from_click(click)
        self.assertEqual(lead.source, Lead.SOURCE_WHATSAPP)
        self.assertIn("WhatsApp başvuru no: Web 4K7Q", lead.notes)

    def test_tracker_adds_the_reference_only_for_ad_visitors_on_direct_whatsapp_links(self):
        js = open("static/js/dt-track.js", encoding="utf-8").read()
        self.assertIn('if (!(ATTR.gclid || /cpc|ppc/i.test(ATTR.utm_medium || ""))) return "";', js)
        self.assertIn('"(Web " + ref + ")"', js)
        self.assertIn("if (waRef) data.ref = waRef;", js)
        self.assertNotIn("\u200b", js.lower())                     # görünmez karakterle gizli kod yok: hasta ne gönderdiğini görür
