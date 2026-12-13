"""
Sitelerin farklı URL'lerini ortak "sayfa anlamına" eşler — birleşik yolculuk tek dille okunur:
home · pseo-area · treatment · price · package · guide · origin · doctor · clinic · contact · qa · blog · reviews ·
redirect (tıkla-ara yönlendirme sayfaları) · booking · thanks · page
"""
import re

_RULES = {
    "dt": [  # dentaltourism.tr: sayfa türü şablondan (PAGE_TYPE) gelir; bu tablo yalnızca yedek
        (r"^/(?:[a-z]{2}/)?$", "home"),
        (r"/(?:treatments|behandlungen|tedaviler|lechenie|behandelingen|traitements|trattamenti|tratamientos)/[^/]+/[^/]+/$", "treatment-city"),
        (r"/(?:treatments|behandlungen|tedaviler|lechenie|behandelingen|traitements|trattamenti|tratamientos)/", "treatment"),
        (r"/(?:prices|preise|fiyatlar|ceny|prijzen|prix|prezzi|precios)/", "price"),
        (r"/(?:packages|pakete|paketler|pakety|pakketten|forfaits|pacchetti|paquetes)/", "package"),
        (r"/(?:guide|ratgeber|rehber|gid|gids|rakovodstvo)/", "guide"),
        (r"/(?:dental-clinic|zahnarzt|dis-klinigi|stomatologiya)/", "pseo-area"),
        (r"/(?:dental-holidays-from|dentalen-turizam-ot|stomatologicheskiy-tur-iz)/", "origin"),
        (r"/(?:clinics|kliniken|klinikler|kliniki)/", "clinic"),
        (r"/(?:dentists|zahnaerzte|dis-hekimleri|stomatologi)/", "doctor"),
        (r"/blog/", "blog"),
        (r"/(?:contact|kontakt|iletisim|kontakty)/", "contact"),
        (r"/(?:about|ueber-uns|hakkimizda|o-nas)/", "about"),
    ],
    "drd": [  # drdevrim.com (Nuxt): TR kökte, diğer diller /lang/<kod>/
        (r"^/(?:lang/[a-z]{2}/?)?$", "home"),
        (r"^/(?:en/dentist|de/zahnarzt|ru/stomatolog|uk/stomatolog|bg/zabolekar|disci|haftasonu|en-iyi-disci|"
         r"uzman-dis-hekimi|prof-dis-hekimi|estetik-dis-klinigi|acik-disci|pazar-acik-disci|bayramda-acik-disci)(?:/|$)",
         "pseo-area"),
        (r"^/hizmetler/", "treatment"),
        (r"^/doktorlar", "doctor"),
        (r"^/iletisim", "contact"),
        (r"^/hasta-yorumlari", "reviews"),
        (r"^/blog", "blog"),
    ],
    "dbs": [  # devrimbirikensipahi.com.tr (Django): TR kökte, diğer diller /<kod>/
        (r"^/(?:[a-z]{2}/)?$", "home"),
        (r"/(?:telefon|whatsapp|maps|instagram)-yonlendirme/", "redirect"),
        (r"/randevu-al", "booking"),
        (r"/(?:tesekkur|callme-tesekkur)", "thanks"),
        (r"/onay/", "confirmation"),
        (r"/dental-tourism", "dental-tourism"),
        (r"/(?:acil-dis|emergency|notfall|urgence|urgenza|urgencia)", "emergency"),   # "acil diş hekimi" — şimdi, hemen
        (r"/(?:neden-biz|why-us|warum-wir|waarom-wij|pourquoi|perche|por-que|dlaczego|pochemu|zashto)", "about"),
        (r"/sisli-dis-(?:hekimi|klinigi)", "pseo-area"),
        (r"^/(?:(?:hafta-sonu|bayramda|gece|pazar)-)?acik-disci(?:/|$)", "pseo-area"),   # niyet + açık dişçi aileleri
        (r"/(?:kvkk|privacy|accounts|gizlilik)/", "page"),
        (r"/(?:soru-cevap|question-and-answer)/", "qa"),
        (r"/blog/", "blog"),
        (r"^/(?:[a-z]{2}/)?[a-z0-9-]+/?$", "treatment"),  # kategori sayfaları (8 tedavi slug'ı)
        # pSEO (pseo uygulaması, 26.11.2026): /<aile>/<ilçe>/[<semt>/] — bölge ya da tedavi+bölge; ayrımı pseo_kind yapar
        (r"^/[a-z0-9-]{3,}/[a-z0-9-]+/(?:[a-z0-9-]+/)?$", "pseo-area"),
    ],
    "eks": [  # ekinsipahi.com.tr (Nuxt, statik): İngilizce kökte, diğer diller /tr /ru /de /fr ve 13.12.2026'dan beri
              # /it /ro /ar /da /nl /sv /pl /bg (Arapçada adresler İngilizce). İstemci türü kendisi de bildirir (data-page);
              # bu tablo ipucu gelmediğinde kullanılan yedektir.
        (r"^/(?:(?:tr|ru|de|fr|it|ro|ar|da|nl|sv|pl|bg)/)?$", "home"),
        (r"/(?:treatments|tedaviler|lechenie|behandlungen|soins|trattamenti|tratamente|behandlinger|behandelingen|"
         r"behandlingar|leczenie)(?:/|$)", "treatment"),
        (r"/(?:dentist|dis-hekimi|stomatolog|zahnarzt|dentiste|hafta-sonu-acik-disci|dentista|tandlaege|tandarts|"
         r"tandlakare|dentysta|zabolekar)/[^/]+/?$", "pseo-area"),
        (r"/(?:dentists|hekimler|vrachi|zahnaerzte|dentistes|dentisti|medici|tandlaeger|tandartsen|tandlakarna|dentysci|"
         r"zabolekari)/?$", "doctor"),
        (r"/(?:contact|iletisim|kontakty|kontakt|contatti|kontakti)/?$", "contact"),
        (r"/(?:emergency-dentist|acil-dis-hekimi|srochnyj-stomatolog|zahnschmerzen-zahnarzt|urgence-dentaire|"
         r"dentista-urgenze|dentist-urgente|akut-tandlaege|spoed-tandarts|akut-tandlakare|dentysta-pilnie|"
         r"speshen-zabolekar)", "emergency"),
        (r"/(?:dental-treatment-in-istanbul|yurt-disindan-gelenler|lechenie-zubov-v-stambule|zahnbehandlung-in-istanbul|"
         r"soins-dentaires-a-istanbul|cure-dentali-istanbul|tratament-dentar-istanbul|tandbehandling-i-istanbul|"
         r"tandbehandeling-in-istanbul|leczenie-zebow-stambul|lechenie-na-zabi-v-istanbul)", "dental-tourism"),
        (r"/(?:privacy|kvkk|konfidencialnost|datenschutz|confidentialite|confidentialitate|privatliv|integritet|"
         r"prywatnosc|poveritelnost)/?$", "page"),   # aydınlatma metni: sinyal yok
        # kalan tek parçalı adresler = niyet sayfaları (akşam / hafta sonu / pazar açık, İngilizce konuşan hekim)
        (r"^/(?:(?:tr|ru|de|fr|it|ro|ar|da|nl|sv|pl|bg)/)?[a-z0-9-]+/?$", "pseo-area"),
    ],
}
_COMPILED = {site: [(re.compile(p), t) for p, t in rules] for site, rules in _RULES.items()}


# Kardeş sitelerin anlam taşımayan ipuçları: devrimbirikensipahi pSEO şablonu "pseo", drdevrim bilinmeyen rota "other".
# Bunlarda türü yol kuralları belirler; yoksa motor sayfayı tanımaz ve hiç kanıt üretmez (5.12.2026: dbs'in 374 pSEO
# sayfasının tamamı — /implant-tedavisi/<ilçe>/ dahil — bu yüzden boştu).
_GENERIC_HINTS = {"pseo", "other", "page", "legal"}


def _by_rules(site, path):
    for pattern, kind in _COMPILED.get(site, ()):
        if pattern.search(path or "/"):
            return kind
    return "page"


def page_type_for(site, path, hint=""):
    """hint: sayfanın kendi bildirdiği tür (dentaltourism şablonları PAGE_TYPE gönderir) — anlamlıysa o kazanır.
    Kardeş sitelerde bölge sayfası tedavi ailesindeyse (/implant-tedavisi/fatih/) tür "treatment-city" olur."""
    hint = str(hint or "")[:40]
    path = path or "/"
    if site == "drd":   # /lang/en/hizmetler/… → /hizmetler/… (dil öneki tür belirlemez)
        path = re.sub(r"^/lang/[a-z]{2}(?=/|$)", "", path) or "/"
    if site == "dt":
        return hint or _by_rules(site, path)
    if hint and hint not in _GENERIC_HINTS:
        kind = hint
    else:
        kind = _by_rules(site, path)
        if hint == "pseo" and kind != "emergency":   # /acil-disci/<ilçe>/ ve /acil-dis-hekimi/ "emergency" kalır
            kind = "pseo-area"
    if kind == "pseo-area":
        from apps.persona.pages import pseo_kind

        kind = pseo_kind(path)
    return kind
