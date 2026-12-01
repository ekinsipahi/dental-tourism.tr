"""Programatik SEO: konu/paket/fiyat sayfaları — 16 dil, fiyatsız, gerçek foto, backlink, sitemap."""
import re

from django.core.management import call_command
from django.urls import reverse
from django.utils import translation

from dental_tourism.languages import LANGUAGE_META

from apps.clinics.models import Clinic, ClinicImage
from apps.seo.models import SeoTopic
from apps.seo.topics import TOPICS

from .base import SeededTestCase

MONEY = re.compile(r"[€£$]\s?\d|\d\s?(?:€|EUR|GBP|USD)\b|\d+\s?[–-]\s?\d+\s?%")


def _visible(html):
    return re.sub(r"<(script|style)[^>]*>.*?</\1>", "", html, flags=re.S)


class PseoTests(SeededTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        call_command("seed_topics", "--no-keywords", verbosity=0, stdout=open("/dev/null", "w"))
        clinic = Clinic.primary()
        ClinicImage.objects.create(clinic=clinic, image_url="https://cdn.example.com/real.jpg", alt="Clinic room")
        clinic.instagram = "drdevrimbirikensipahi"
        clinic.save()

    def test_all_topics_live_in_16_languages(self):
        from apps.seo.topics import POSITIONING_LANGS

        self.assertEqual(SeoTopic.objects.count(), len(TOPICS))
        for t in SeoTopic.objects.all():
            if t.key in POSITIONING_LANGS:  # konumlandırma rehberi: yalnız aranan dillerde
                self.assertEqual(sorted(t.live_languages()), sorted(POSITIONING_LANGS[t.key]), t.key)
                continue
            self.assertEqual(len(t.live_languages()), len(LANGUAGE_META), t.key)

    def test_turkey_teeth_gone_wrong_guide(self):
        t = SeoTopic.objects.get(key="turkey-teeth-gone-wrong")
        r = self.client.get("/guide/turkey-teeth-gone-wrong/")
        self.assertEqual(r.status_code, 200)
        import html as htmllib

        html = r.content.decode()
        self.assertIn("<title>Turkey Teeth Gone Wrong? What Can Be Fixed | 35 Years' Experience", htmllib.unescape(html))
        self.assertIn('content="index,follow', html)
        self.assertIn("instagram.com/p/De126fAoJGH", html)
        for bad in ("guarantee", "Guarantee", "emergency", "cheap", "£", "€", "$"):
            self.assertNotIn(bad, _visible(html), bad)
        self.assertTrue(t.show_cases)
        # başka dilde yazılmadı → o dilin adresi dizine girmez
        with translation.override("de"):
            de_url = reverse("guides:detail", kwargs={"slug": t.localized("de").slug})
        r_de = self.client.get(de_url, follow=True)
        self.assertIn("noindex", r_de.content.decode())

    def test_guide_pages_render_without_prices_with_photo_and_backlinks(self):
        for lang in ("en", "de", "ar", "tr", "bg"):
            for t in SeoTopic.objects.all():
                with translation.override(lang):
                    url = reverse("guides:detail", kwargs={"slug": t.localized(lang).slug})
                r = self.client.get(url)
                self.assertEqual(r.status_code, 200, url)
                html = r.content.decode()
                self.assertEqual(html.count("<h1"), 1, url)
                self.assertIsNone(MONEY.search(_visible(html)), url)
                self.assertNotIn("{rating}", html, url)  # meta'daki yer tutucu Google puanıyla dolmalı
                self.assertIn("https://cdn.example.com/real.jpg", html)
                self.assertIn("instagram.com/drdevrimbirikensipahi", html)
                # hekim siteleri o anki dilin ana sayfasına: drdevrim.com /lang/<dil>/, devrimbirikensipahi.com.tr /<dil>/
                self.assertIn('href="https://drdevrim.com/' + ("" if lang == "tr" else f"lang/{lang}/") + '"', html)
                self.assertIn("https://devrimbirikensipahi.com.tr/" + ("" if lang == "tr" else f"{lang}/"), html)

    def test_package_and_price_pages(self):
        for name, kwargs in [("packages:index", {}), ("prices:index", {}),
                             ("packages:treatment", {"slug": "dental-implants"}),
                             ("prices:detail", {"slug": "dental-implants"}),
                             ("origins:detail", {"country": "australia"})]:
            with translation.override("en"):
                url = reverse(name, kwargs=kwargs)
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)
            self.assertIsNone(MONEY.search(_visible(r.content.decode())), url)

    def test_area_pages_in_every_language(self):
        from apps.seo.area_data import AREAS

        for lang in LANGUAGE_META:
            with translation.override(lang):
                urls = [reverse("areas:index")] + [reverse("areas:detail", kwargs={"area": k}) for k in AREAS]
            for url in urls:
                r = self.client.get(url)
                self.assertEqual(r.status_code, 200, url)
                html = r.content.decode()
                self.assertEqual(html.count("<h1"), 1, url)
                self.assertIsNone(MONEY.search(_visible(html)), url)
                self.assertIn("https://cdn.example.com/real.jpg", html)  # her sayfada gerçek fotoğraf
                self.assertNotIn("%(", re.search(r"<title>(.*?)</title>", html, re.S).group(1), url)
        with translation.override("tr"):
            self.assertEqual(reverse("areas:detail", kwargs={"area": "nisantasi"}), "/tr/dis-klinigi/nisantasi/")
        self.assertIn("Taksim", self.client.get("/dental-clinic/taksim/").content.decode())
        self.assertEqual(self.client.get("/dental-clinic/kadikoy/").status_code, 404)

    def test_treatment_package_pages_are_noindex_and_out_of_sitemap(self):
        # Paket sayfaları tedavi sayfasıyla aynı sorgularda yarışıyordu (GSC 90 gün, %92 ortak) → dizin dışı.
        with translation.override("en"):
            url = reverse("packages:treatment", kwargs={"slug": "dental-implants"})
            treatment_url = reverse("treatments:detail", kwargs={"slug": "dental-implants"})
        html = self.client.get(url).content.decode()
        self.assertIn('content="noindex,follow"', html)
        self.assertNotIn('<link rel="alternate" hreflang="de"', html)
        self.assertNotIn("noindex", self.client.get(treatment_url).content.decode())
        xml = self.client.get("/sitemap.xml").content.decode()
        self.assertNotIn(url, xml)
        self.assertIn("/packages/</loc>", xml)  # paket dizin sayfası haritada kalır

    def test_positioning_guides_render_clean(self):
        from apps.seo.topics import POSITIONING_LANGS

        for key, langs in POSITIONING_LANGS.items():
            t = SeoTopic.objects.get(key=key)
            for lang in langs:
                with translation.override(lang):
                    url = reverse("guides:detail", kwargs={"slug": t.localized(lang).slug})
                r = self.client.get(url)
                self.assertEqual(r.status_code, 200, url)
                html = r.content.decode()
                self.assertEqual(html.count("<h1"), 1, url)
                self.assertIn('content="index,follow', html, url)
                self.assertLessEqual(len(TOPICS[key]["en"]["meta_title"]), 65, key)  # Seo.full_title 65'te "…" ile keser
                self.assertNotIn("…</title>", html, url)
                vis = _visible(html)
                self.assertIsNone(MONEY.search(vis), url)
                self.assertIsNone(re.search(r"(?i)guarant|emergenc|\bcheap", vis), url)

    def test_treatment_videos_embedded_and_preferred(self):
        # Hekim 1.12.2026: Marissa'nın kompozit lamina videosu gömülü. Tedavi sayfası o tedavinin videolarını
        # gömülü (tıklayınca youtube-nocookie) gösterir; rehber/fiyat sayfalarında aynı tedavinin videosu öne alınır.
        from apps.clinics.models import Review
        from apps.treatments.models import Treatment

        clinic = Clinic.primary()
        comp = Treatment.objects.get(slug="composite-veneers")
        other = Treatment.objects.exclude(pk=comp.pk).filter(is_active=True).first()
        for i in range(5):  # önde duran 5 başka tedavi videosu
            Review.objects.create(clinic=clinic, treatment=other, author_name=f"P{i}.", video_id=f"other{i}", order=i)
        Review.objects.create(clinic=clinic, treatment=comp, author_name="Marissa G.", video_id="iVhUafgUj10", order=99)
        from django.core.cache import caches

        caches["local"].clear()  # klinik paketi (videolar) 5 dk süreç içi önbellekte — önceki testlerden kalmasın
        with translation.override("en"):
            url = reverse("treatments:detail", kwargs={"slug": comp.localized("en").slug})
        html = self.client.get(url).content.decode()
        self.assertIn('data-yt="iVhUafgUj10"', html)
        self.assertNotIn('data-yt="other0"', html)
        self.assertIn("youtube-nocookie.com/embed/", html)
        guide = self.client.get("/guide/composite-bonding-vs-veneers/").content.decode()
        self.assertIn("shorts/iVhUafgUj10", guide)  # 4'lü video ızgarasında kompozit videosu öne alındı

    def test_teeth_done_merged_into_dental_care_turkey(self):
        # 1.12.2026 birleştirme: eski adresler 301, bölümler dental-care-turkey'de, yanlış ödeme cümlesi yok.
        r = self.client.get("/guide/getting-teeth-done-in-turkey/")
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r["Location"], "/guide/dental-care-turkey/")
        dc = SeoTopic.objects.get(key="dental-care-turkey")
        for lang in ("en", "de", "fr", "tr"):
            with translation.override(lang):
                url = reverse("guides:detail", kwargs={"slug": dc.localized(lang).slug})
            html = self.client.get(url).content.decode()
            self.assertGreaterEqual(html.count("<h2"), 7, url)
            vis = _visible(html)
            m = re.search(r"(?i)instal|ratenzahlung|kreditkarte;|garanti", vis)
            self.assertIsNone(m, f"{url}: …{vis[max(0, m.start() - 200):m.start() + 60] if m else ''}")
        html = self.client.get("/guide/dental-care-turkey/").content.decode()
        self.assertIn("Where to get teeth done in Turkey", html)
        self.assertIn("We do not accept credit cards", html)
        self.assertFalse(SeoTopic.objects.filter(key="teeth-done-in-turkey", is_active=True).exists())

    def test_treatment_pages_link_to_positioning_guides(self):
        # İç bağlantı: tedavi sayfası → ilgili rehber (yalnız rehberin yazıldığı dilde)
        from apps.treatments.models import Treatment

        t = Treatment.objects.get(slug="porcelain-veneers")
        with translation.override("en"):
            en = self.client.get(reverse("treatments:detail", kwargs={"slug": t.localized("en").slug})).content.decode()
        self.assertIn('href="/guide/veneers-vs-crowns/"', en)
        self.assertIn('href="/guide/composite-bonding-vs-veneers/"', en)
        with translation.override("es"):
            es = self.client.get(reverse("treatments:detail", kwargs={"slug": t.localized("es").slug})).content.decode()
        self.assertIn("carillas-o-coronas", es)                    # es sürümü var
        self.assertNotIn("composite-bonding-vs-veneers", es)        # es sürümü yok → bağlantı da yok
        guide = self.client.get("/guide/composite-bonding-vs-veneers/").content.decode()
        self.assertIn("Veneers without shaving teeth", guide)
        self.assertIn("Do they shave your teeth for veneers?", guide)

    def test_composite_page_says_no_cutting_and_minimal_porcelain(self):
        # Hekim 1.12.2026: kompozit laminada hiç kesilmez; porselen/e.max ~0,5 mm (<1 mm). Eski "In most cases…" yok.
        from apps.treatments.models import Treatment

        t = Treatment.objects.get(slug="composite-veneers")
        with translation.override("en"):
            html = self.client.get(reverse("treatments:detail", kwargs={"slug": t.localized("en").slug})).content.decode()
        self.assertIn("We do not cut the teeth for composite veneers.", html)
        self.assertIn("about 0.5 mm, less than 1 mm", html)
        self.assertNotIn("In most cases no enamel needs to be removed", html)

    def test_aftercare_guide_replaces_guarantee_wording(self):
        # Hekim 1.12.2026: "garanti" yok; takip WhatsApp, ödeme nakit/havale, kredi kartı yok. Eski adresler 301.
        r = self.client.get("/guide/dental-guarantee-aftercare-turkey/")
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r["Location"], "/guide/dental-aftercare-payment-turkey/")
        r_de = self.client.get("/de/ratgeber/garantie-nachsorge-zahnbehandlung-tuerkei/")
        self.assertEqual(r_de.status_code, 301)
        self.assertIn("nachsorge-und-zahlung", r_de["Location"])
        for lang in ("en", "de", "tr", "ru", "ar"):
            t = SeoTopic.objects.get(key="dental-guarantee-aftercare")
            with translation.override(lang):
                url = reverse("guides:detail", kwargs={"slug": t.localized(lang).slug})
            html = _visible(self.client.get(url).content.decode())
            self.assertIsNone(re.search(r"(?i)guarant|garanti|гарант|ضمان", html), url)
        html = self.client.get("/guide/dental-aftercare-payment-turkey/").content.decode()
        self.assertIn("bank transfer", html)
        self.assertIn("We do not accept credit cards", html)
        with translation.override("en"):
            price = self.client.get(reverse("prices:detail", kwargs={"slug": "dental-implants"})).content.decode()
        self.assertNotIn("guarantee", _visible(price).lower())

    def test_aftercare_migration_fixes_clinic_payment_faq(self):
        import importlib

        from django.apps import apps as django_apps

        from apps.clinics.models import ClinicTranslation

        mig = importlib.import_module("apps.seo.migrations.0006_aftercare_odeme_2026_12_01")
        clinic = Clinic.primary()
        faq = [{"question": f"Q{i}", "answer": "x"} for i in range(8)]
        faq.append({"question": "What payment methods do you accept?", "answer": "We accept cash and credit card payments."})
        Clinic.objects.filter(pk=clinic.pk).update(faq=faq)
        de_faq = [dict(f) for f in faq]
        de_faq[8]["answer"] = "Wir akzeptieren Barzahlung und Kreditkartenzahlung."
        ClinicTranslation.objects.update_or_create(clinic=clinic, language_code="de", defaults={"faq": de_faq})
        mig.forwards(django_apps, None)
        clinic.refresh_from_db()
        self.assertEqual(clinic.faq[8]["answer"], mig.PAYMENT["en"])
        self.assertIn("credit cards", clinic.faq[8]["answer"])
        de = ClinicTranslation.objects.get(clinic=clinic, language_code="de")
        self.assertEqual(de.faq[8]["answer"], mig.PAYMENT["de"])
        self.assertNotIn("Kreditkartenzahlung", de.faq[8]["answer"])

    def test_zero_impression_area_and_origin_pages_are_noindex(self):
        # 90 gün 0 gösterim alan dil/sayfa çiftleri (apps/seo/dizin_disi.py) dizin dışı, haritada yok; sayfa açık kalır.
        xml = self.client.get("/sitemap.xml").content.decode()
        for dead, alive in [("/dental-clinic/taksim/", "/tr/dis-klinigi/nisantasi/"),
                            ("/dental-holidays-from/new-zealand/", "/dental-holidays-from/australia/")]:
            r = self.client.get(dead)
            self.assertEqual(r.status_code, 200, dead)
            self.assertIn('content="noindex,follow"', r.content.decode(), dead)
            self.assertNotIn(f"https://dentaltourism.tr{dead}", xml)
            html = self.client.get(alive).content.decode()
            self.assertNotIn("noindex", html, alive)
            self.assertNotIn(f'href="https://dentaltourism.tr{dead}"', html)  # hreflang'da ölü sürüm yok
            self.assertIn(f"https://dentaltourism.tr{alive}", xml)

    def test_single_sitemap_contains_every_section(self):
        xml = self.client.get("/sitemap.xml").content.decode()
        self.assertIn("<urlset", xml)
        self.assertNotIn("<sitemapindex", xml)                    # indeks değil, tek sitemap
        for path in ("/guide/", "/packages/", "/prices/", "/dental-holidays-from/", "/treatments/", "/tr/dis-klinigi/nisantasi/"):
            self.assertIn(path, xml)
        self.assertGreaterEqual(xml.count("<url>"), len(TOPICS) * len(LANGUAGE_META))
        self.assertIn('hreflang="x-default"', xml)

    def test_untranslated_topic_language_redirects_to_canonical_slug(self):
        t = SeoTopic.objects.get(key="dental-tourism")
        with translation.override("de"):
            url = reverse("guides:detail", kwargs={"slug": t.slug})  # EN slug, DE prefix
        r = self.client.get(url)
        self.assertEqual(r.status_code, 301)
        self.assertIn("zahntourismus", r["Location"])
