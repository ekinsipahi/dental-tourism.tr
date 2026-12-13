"""ekinsipahi.com.tr (site kodu: eks) merkezi takibe bağlı: köken, dil, sayfa türü ve persona sinyali.
Adresler yeni sitenin rota tablosundan (app/data/rota.json) alınmış gerçek adreslerdir."""
import json

from django.test import Client

from apps.persona.models import PERSONA_READY, PERSONA_TRUST, PERSONA_URGENCY
from apps.persona.pages import page_signal
from apps.tracking.pagetypes import page_type_for

from .base import BROWSER_UA, SeededTestCase

VID = "a" * 32
SID = "c" * 24
ORIGIN = "https://ekinsipahi.com.tr"


def _post(client, path, body, origin=ORIGIN):
    return client.post(path, data=json.dumps(body), content_type="text/plain", HTTP_USER_AGENT=BROWSER_UA, HTTP_ORIGIN=origin)


class EksPageTypeTests(SeededTestCase):
    def test_paths_resolve_without_a_hint_in_all_five_languages(self):
        cases = {
            "/": "home", "/tr/": "home", "/ru/": "home", "/de/": "home", "/fr/": "home",
            "/treatments/": "treatment", "/treatments/dental-implants/": "treatment",
            "/tr/tedaviler/kanal-tedavisi/": "treatment", "/ru/lechenie/implantaciya-zubov/": "treatment",
            "/de/behandlungen/zirkonkronen/": "treatment", "/fr/soins/blanchiment-des-dents/": "treatment",
            "/dentist/fatih/": "pseo-area", "/tr/dis-hekimi/bakirkoy/": "pseo-area", "/ru/stomatolog/taksim/": "pseo-area",
            "/de/zahnarzt/bayrampasa/": "pseo-area", "/fr/dentiste/nisantasi/": "pseo-area",
            "/tr/hafta-sonu-acik-disci/fatih/": "pseo-area",
            "/dentists/": "doctor", "/tr/hekimler/": "doctor", "/ru/vrachi/": "doctor", "/de/zahnaerzte/": "doctor", "/fr/dentistes/": "doctor",
            "/contact/": "contact", "/tr/iletisim/": "contact", "/ru/kontakty/": "contact", "/de/kontakt/": "contact",
            "/emergency-dentist-istanbul/": "emergency", "/tr/acil-dis-hekimi-istanbul/": "emergency",
            "/ru/srochnyj-stomatolog-stambul/": "emergency", "/de/zahnschmerzen-zahnarzt-istanbul/": "emergency",
            "/fr/urgence-dentaire-istanbul/": "emergency",
            "/dental-treatment-in-istanbul/": "dental-tourism", "/ru/lechenie-zubov-v-stambule/": "dental-tourism",
            "/fr/soins-dentaires-a-istanbul/": "dental-tourism", "/tr/yurt-disindan-gelenler/": "dental-tourism",
            "/privacy/": "page", "/tr/kvkk/": "page", "/ru/konfidencialnost/": "page", "/de/datenschutz/": "page",
            "/fr/confidentialite/": "page",
            "/weekend-dentist-istanbul/": "pseo-area", "/de/zahnarzt-sonntag-istanbul/": "pseo-area",
            "/ru/stomatolog-vecherom-stambul/": "pseo-area", "/fr/dentiste-istanbul-anglais/": "pseo-area",
        }
        for path, kind in cases.items():
            self.assertEqual(page_type_for("eks", path), kind, path)

    def test_client_hint_wins_and_area_pages_are_never_read_as_treatment_city(self):
        self.assertEqual(page_type_for("eks", "/dentist-open-sunday-istanbul/", "pseo-area"), "pseo-area")
        self.assertEqual(page_type_for("eks", "/de/zahnarzt/bakirkoy/", "pseo-area"), "pseo-area")
        self.assertEqual(page_type_for("eks", "/emergency-dentist-istanbul/", "emergency"), "emergency")
        self.assertEqual(page_type_for("eks", "/something-new/", "other"), "pseo-area")   # anlamsız ipucu → yol kuralı
        self.assertEqual(page_type_for("eks", "/tr/kvkk/", "page"), "page")
        self.assertEqual(page_signal("/tr/kvkk/", "eks", "page")[1], {})

    def test_treatment_pages_map_to_canonical_treatments(self):
        cases = {
            "/treatments/dental-implants/": "dental-implants", "/treatments/wisdom-tooth-removal/": "oral-surgery",
            "/ru/lechenie/cirkonievye-koronki/": "zirconia-crowns", "/ru/lechenie/otbelivanie-zubov/": "teeth-whitening",
            "/ru/lechenie/udalenie-zuba-mudrosti/": "oral-surgery", "/de/behandlungen/wurzelbehandlung/": "root-canal-treatment",
            "/de/behandlungen/zahnaufhellung/": "teeth-whitening", "/de/behandlungen/weisheitszahn-entfernen/": "oral-surgery",
            "/fr/soins/traitement-de-canal/": "root-canal-treatment", "/fr/soins/blanchiment-des-dents/": "teeth-whitening",
            "/tr/tedaviler/implant-tedavisi/": "dental-implants",
        }
        from apps.persona.pages import TREATMENT_SIGNALS, ext_treatment

        for path, key in cases.items():
            self.assertEqual(ext_treatment(path), key, path)
            self.assertEqual(page_signal(path, "eks", "treatment")[1], TREATMENT_SIGNALS[key], path)

    def test_intent_pages_carry_their_search_intent(self):
        self.assertGreaterEqual(page_signal("/weekend-dentist-istanbul/", "eks", "pseo-area")[1][PERSONA_URGENCY], 1.0)
        self.assertGreaterEqual(page_signal("/tr/gece-acik-disci-istanbul/", "eks", "pseo-area")[1][PERSONA_URGENCY], 1.0)
        self.assertGreaterEqual(page_signal("/tr/hafta-sonu-acik-disci/fatih/", "eks", "pseo-area")[1][PERSONA_URGENCY], 1.0)
        self.assertIn(PERSONA_TRUST, page_signal("/ru/stomatolog-dlya-inostrancev-stambul/", "eks", "pseo-area")[1])
        self.assertIn(PERSONA_READY, page_signal("/de/zahnarzt/bakirkoy/", "eks", "pseo-area")[1])
        self.assertGreaterEqual(page_signal("/fr/urgence-dentaire-istanbul/", "eks", "emergency")[1][PERSONA_URGENCY], 1.0)

    def test_eight_narrow_languages_resolve_page_types_treatments_and_intents(self):
        """13.12.2026: it / ro / ar / da / nl / sv / pl / bg — dil başına 20 sayfa; adresler yeni sitenin rota tablosundan."""
        from apps.persona.pages import ext_treatment

        types = {
            "/it/": "home", "/ro/": "home", "/ar/": "home", "/da/": "home", "/nl/": "home", "/sv/": "home", "/pl/": "home", "/bg/": "home",
            "/it/trattamenti/": "treatment", "/ro/tratamente/implanturi-dentare/": "treatment", "/ar/treatments/dental-implants/": "treatment",
            "/da/behandlinger/rodbehandling/": "treatment", "/nl/behandelingen/tanden-bleken/": "treatment",
            "/sv/behandlingar/rotfyllning/": "treatment", "/pl/leczenie/korony-cyrkonowe/": "treatment", "/bg/lechenie/zabni-implanti/": "treatment",
            "/it/dentista/sisli/": "pseo-area", "/ro/dentist/taksim/": "pseo-area", "/ar/dentist/sultanahmet/": "pseo-area",
            "/da/tandlaege/sisli/": "pseo-area", "/nl/tandarts/taksim/": "pseo-area", "/sv/tandlakare/sultanahmet/": "pseo-area",
            "/pl/dentysta/sisli/": "pseo-area", "/bg/zabolekar/taksim/": "pseo-area",
            "/it/dentisti/": "doctor", "/ro/medici/": "doctor", "/ar/dentists/": "doctor", "/da/tandlaeger/": "doctor",
            "/nl/tandartsen/": "doctor", "/sv/tandlakarna/": "doctor", "/pl/dentysci/": "doctor", "/bg/zabolekari/": "doctor",
            "/it/contatti/": "contact", "/ro/contact/": "contact", "/da/kontakt/": "contact", "/bg/kontakti/": "contact",
            "/it/dentista-urgenze-istanbul/": "emergency", "/ro/dentist-urgente-istanbul/": "emergency",
            "/ar/emergency-dentist-istanbul/": "emergency", "/da/akut-tandlaege-istanbul/": "emergency",
            "/nl/spoed-tandarts-istanbul/": "emergency", "/sv/akut-tandlakare-istanbul/": "emergency",
            "/pl/dentysta-pilnie-stambul/": "emergency", "/bg/speshen-zabolekar-istanbul/": "emergency",
            "/it/cure-dentali-istanbul/": "dental-tourism", "/ro/tratament-dentar-istanbul/": "dental-tourism",
            "/da/tandbehandling-i-istanbul/": "dental-tourism", "/nl/tandbehandeling-in-istanbul/": "dental-tourism",
            "/sv/tandbehandling-i-istanbul/": "dental-tourism", "/pl/leczenie-zebow-stambul/": "dental-tourism",
            "/bg/lechenie-na-zabi-v-istanbul/": "dental-tourism",
            "/it/privacy/": "page", "/ro/confidentialitate/": "page", "/da/privatliv/": "page", "/sv/integritet/": "page",
            "/pl/prywatnosc/": "page", "/bg/poveritelnost/": "page",
            "/it/dentista-domenica-istanbul/": "pseo-area", "/pl/dentysta-angielski-stambul/": "pseo-area",
        }
        for path, kind in types.items():
            self.assertEqual(page_type_for("eks", path), kind, path)
        treatments = {
            "/it/trattamenti/impianti-dentali/": "dental-implants", "/it/trattamenti/devitalizzazione/": "root-canal-treatment",
            "/it/trattamenti/estrazione-dente-del-giudizio/": "oral-surgery", "/it/trattamenti/sbiancamento-dentale/": "teeth-whitening",
            "/it/trattamenti/faccette-in-composito/": "composite-veneers", "/ro/tratamente/fatete-compozit/": "composite-veneers",
            "/ro/tratamente/extractie-masea-de-minte/": "oral-surgery", "/ro/tratamente/albire-dentara/": "teeth-whitening",
            "/da/behandlinger/kompositfacader/": "composite-veneers", "/da/behandlinger/rodbehandling/": "root-canal-treatment",
            "/da/behandlinger/fjernelse-af-visdomstand/": "oral-surgery", "/da/behandlinger/tandblegning/": "teeth-whitening",
            "/nl/behandelingen/wortelkanaalbehandeling/": "root-canal-treatment", "/nl/behandelingen/verstandskies-trekken/": "oral-surgery",
            "/nl/behandelingen/tanden-bleken/": "teeth-whitening", "/sv/behandlingar/rotfyllning/": "root-canal-treatment",
            "/sv/behandlingar/utdragning-av-visdomstand/": "oral-surgery", "/sv/behandlingar/tandblekning/": "teeth-whitening",
            "/pl/leczenie/korony-cyrkonowe/": "zirconia-crowns", "/pl/leczenie/licowki-kompozytowe/": "composite-veneers",
            "/pl/leczenie/usuwanie-zebow-madrosci/": "oral-surgery", "/pl/leczenie/wybielanie-zebow/": "teeth-whitening",
            "/bg/lechenie/tsirkonievi-koroni/": "zirconia-crowns", "/bg/lechenie/izvazhdane-na-zub-mudrets/": "oral-surgery",
            "/bg/lechenie/izbelvane-na-zabi/": "teeth-whitening", "/bg/lechenie/kompozitni-faseti/": "composite-veneers",
        }
        for path, key in treatments.items():
            self.assertEqual(ext_treatment(path), key, path)
        for path in ("/it/dentista-aperto-sera-istanbul/", "/ro/dentist-weekend-istanbul/", "/da/sondag-tandlaege-istanbul/",
                     "/nl/tandarts-avond-open-istanbul/", "/sv/tandlakare-helg-istanbul/", "/pl/dentysta-niedziela-stambul/",
                     "/bg/vecheren-zabolekar-istanbul/", "/ar/dentist-open-late-istanbul/"):
            self.assertGreaterEqual(page_signal(path, "eks", "pseo-area")[1][PERSONA_URGENCY], 1.0, path)
        for path in ("/it/dentista-inglese-istanbul/", "/nl/tandarts-istanbul-engels/", "/bg/zabolekar-s-angliyski-istanbul/",
                     "/ar/english-speaking-dentist-istanbul/"):
            self.assertIn(PERSONA_TRUST, page_signal(path, "eks", "pseo-area")[1], path)

    def test_older_sites_keep_their_page_types(self):
        self.assertEqual(page_type_for("drd", "/en/dentist/sisli/nisantasi"), "pseo-area")
        self.assertEqual(page_type_for("drd", "/hizmetler/implant"), "treatment")
        self.assertEqual(page_type_for("dbs", "/implant-tedavisi/fatih/", "pseo"), "treatment-city")
        self.assertEqual(page_type_for("dbs", "/hafta-sonu-acik-disci/"), "pseo-area")


class EksBeaconTests(SeededTestCase):
    def test_pageview_opens_an_eks_session_with_language_and_page_type(self):
        from apps.persona.models import VisitorSession as PersonaSession
        from apps.tracking.models import PageView, VisitorSession

        c = Client()
        r = _post(c, "/api/t/pageview/", {"site": "eks", "vid": VID, "sid": SID, "url": "https://ekinsipahi.com.tr/ru/stomatolog/taksim/",
                                           "title": "Стоматолог рядом с районом Таксим", "page_type": "pseo-area",
                                           "referrer": "https://www.google.com/"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r["Access-Control-Allow-Origin"], ORIGIN)
        s = VisitorSession.objects.get(session_key=f"eks:{SID}")
        self.assertEqual((s.site, s.visitor_id, s.landing_page, s.language_code), ("eks", VID, "/ru/stomatolog/taksim/", "ru"))
        self.assertEqual(PageView.objects.get(session=s).page_type, "pseo-area")
        self.assertEqual(PersonaSession.objects.get(session_key=f"eks:{SID}").site, "eks")
        self.assertNotIn("sessionid", r.cookies)

    def test_root_is_english_www_origin_is_allowed_and_other_origins_are_not(self):
        from apps.tracking.models import VisitorSession

        c = Client()
        r = _post(c, "/api/t/pageview/", {"site": "eks", "vid": VID, "sid": SID, "url": "https://www.ekinsipahi.com.tr/dentist/fatih/"},
                  origin="https://www.ekinsipahi.com.tr")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(VisitorSession.objects.get(session_key=f"eks:{SID}").language_code, "en")
        bad = _post(c, "/api/t/pageview/", {"site": "eks", "vid": VID, "sid": "d" * 24, "url": "https://x.example/"}, origin="https://x.example")
        self.assertEqual(bad.status_code, 403)

    def test_whatsapp_click_is_counted_for_the_site(self):
        from apps.tracking.models import VisitorSession

        c = Client()
        _post(c, "/api/t/pageview/", {"site": "eks", "vid": VID, "sid": SID, "url": "https://ekinsipahi.com.tr/tr/dis-hekimi/bakirkoy/"})
        r = _post(c, "/api/t/event/", {"site": "eks", "vid": VID, "sid": SID, "events": [
            {"event_type": "whatsapp_click", "data": {"element": "whatsapp", "position": "hero"}, "page_url": "/tr/dis-hekimi/bakirkoy/"}]})
        self.assertEqual(r.status_code, 200)
        s = VisitorSession.objects.get(session_key=f"eks:{SID}")
        self.assertEqual((s.site, s.language_code, s.whatsapp_clicks), ("eks", "tr", 1))

    def test_clicked_buttons_turn_into_a_persona_with_evidence(self):
        """Acil sayfası + bölge sayfası + WhatsApp ve telefon tıklaması: merkez bu ziyaretçiye persona çıkarır ve kanıtını yazar."""
        from apps.persona.models import VisitorSession as PersonaSession
        from apps.tracking.models import ContactClick, VisitorSession

        c = Client()
        for url, kind in (("/tr/acil-dis-hekimi/", "emergency"), ("/tr/dis-hekimi/bakirkoy/", "pseo-area")):
            _post(c, "/api/t/pageview/", {"site": "eks", "vid": VID, "sid": SID, "url": "https://ekinsipahi.com.tr" + url,
                                           "page_type": kind, "referrer": "https://www.google.com/"})
        r = _post(c, "/api/t/event/", {"site": "eks", "vid": VID, "sid": SID, "events": [
            {"event_type": "whatsapp_click", "data": {"element": "whatsapp", "position": "hero"}, "page_url": "/tr/dis-hekimi/bakirkoy/"},
            {"event_type": "phone_click", "data": {"element": "phone", "position": "sticky"}, "page_url": "/tr/dis-hekimi/bakirkoy/"}]})
        self.assertEqual(r.status_code, 200)
        p = PersonaSession.objects.get(session_key=f"eks:{SID}")
        self.assertEqual((p.site, p.whatsapp_clicks, p.phone_clicks, p.assigned_persona), ("eks", 1, 1, PERSONA_READY))
        self.assertGreater(p.persona_confidence, 0.5)
        self.assertGreaterEqual(p.page_scores[PERSONA_URGENCY], 1.0)
        labels = " | ".join(e["l"] for e in p.evidence)
        self.assertIn("WhatsApp", labels)
        self.assertIn("Telefonu", labels)
        s = VisitorSession.objects.get(session_key=f"eks:{SID}")
        self.assertEqual((s.traffic_source, s.landing_page), ("google_organic", "/tr/acil-dis-hekimi/"))
        self.assertEqual(ContactClick.objects.filter(session=s).count(), 2)   # yönetimde "İletişim tıklamaları" listesi

    def test_netlify_address_is_accepted_until_the_domain_is_connected(self):
        from apps.tracking.models import VisitorSession

        r = _post(Client(), "/api/t/pageview/", {"site": "eks", "vid": VID, "sid": SID, "url": "https://dtekinsipahi.netlify.app/tr/"},
                  origin="https://dtekinsipahi.netlify.app")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(VisitorSession.objects.get(session_key=f"eks:{SID}").language_code, "tr")

    def test_admin_lists_the_site(self):
        from django.contrib.auth import get_user_model

        admin = get_user_model().objects.create_superuser("adm", "a@a.com", "pw")
        self.client.force_login(admin)
        self.assertEqual(self.client.get("/admin/tracking/visitorsession/?site=eks").status_code, 200)
