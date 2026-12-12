"""12.12.2026 — dentaltourism.tr → devrimbirikensipahi.com.tr birleşmesi (hekim kararı 11–12.12: "dt'yi direkt kendimize almamız
gerekiyor", "dentaltourism.tr'yi komple relative olarak yönlendirme").

Her herkese açık dt sayfası 301 ile dbs'e gider:
  1. Değerli sayfalar → dbs'teki İKİZİ, aynı göreli yol (birlesme_ikiz.IKIZ; dt İngilizce öneksiz → /en/…, dt /tr/… → öneksiz).
  2. dt'nin kendi eski-slug yönlendirmeleri (seo.Redirect tablosu) önce uygulanır, sonra 1–4.
  3. Türkçe: semt → dbs semt sayfası, tedavi/fiyat/paket → dbs tedavi sayfası, hakkımızda → /neden-biz/, diğer → /.
  4. Diğer diller: "İstanbul'da (en iyi) diş kliniği" rehberleri ve klinik profili → o dilin dbs İstanbul sayfası (varsa),
     fiyat/paket sayfasının aynı dilde aynı adlı tedavi ikizi varsa → ikiz, kalan her şey → dbs'in o dildeki ana sayfası.
dt'nin arka ucu yerinde kalır: /admin/, /api/ (merkezi izleme /api/t/), /static/ (dt-track.js), /media/, /healthz,
robots.txt, site haritaları. llms.txt → dbs llms.txt. Kapatmak için Render ortamında DT_BIRLESME=False.
"""

from django.conf import settings
from django.http import HttpResponsePermanentRedirect

from .birlesme_ikiz import IKIZ

DBS = "https://devrimbirikensipahi.com.tr"
HARIC = ("/admin", "/api/", "/static/", "/media/", "/healthz", "/robots.txt", "/sitemap", "/favicon.ico",
         "/apple-touch-icon.png", "/site.webmanifest")
DILLER = {"de", "nl", "fr", "it", "es", "pl", "ru", "uk", "ar", "sv", "da", "no", "ro", "bg", "az", "tr"}

# dbs'te dile özel "İstanbul'da diş kliniği" sayfası olan diller (dbs clinic/yabanci_sayfalar.py GRUPLAR["klinik"])
ISTANBUL = {"en": "/en/dentist-istanbul/", "de": "/de/zahnklinik-istanbul/", "fr": "/fr/clinique-dentaire-istanbul/",
            "ru": "/ru/stomatologiya-stambul/", "ar": "/ar/tabib-asnan-istanbul/", "tr": "/sisli-dis-klinigi/"}

# dt semt sayfaları (seo/area_data.py) → dbs semt sayfası
TR_SEMT = {
    "sisli": "/sisli-dis-klinigi/", "osmanbey": "/dis-klinigi/sisli/osmanbey/", "nisantasi": "/dis-klinigi/sisli/nisantasi/",
    "mecidiyekoy": "/dis-klinigi/sisli/mecidiyekoy/", "taksim": "/dis-klinigi/beyoglu/", "gayrettepe": "/dis-klinigi/besiktas/",
    "kagithane": "/dis-klinigi/kagithane/", "besiktas": "/dis-klinigi/besiktas/", "ortakoy": "/dis-klinigi/besiktas/ortakoy/",
    "levent": "/dis-klinigi/besiktas/levent/", "4-levent": "/dis-klinigi/besiktas/levent/",
    "etiler": "/dis-klinigi/besiktas/etiler/", "maslak": "/dis-klinigi/sariyer/maslak/",
}
TR_HEKIM = {"devrim-biriken-sipahi": "/blog/en-iyi-disci/devrim-biriken-sipahi/"}

# Türkçe tedavi/fiyat/paket slug'ı → dbs tedavi sayfası (ilk eşleşen)
TR_TEDAVI = (
    ("implant", "/implant-tedavisi/"), ("all-on", "/implant-tedavisi/"), ("kanal", "/kanal-tedavisi/"),
    ("tas", "/dis-tasi-temizligi/"), ("temizl", "/dis-tasi-temizligi/"), ("cekim", "/dis-cekimi/"),
    ("yirmi", "/dis-cekimi/"), ("cerrahi", "/dis-cekimi/"), ("cocuk", "/cocuk-dis-hekimi/"), ("agri", "/dis-agrisi-tedavisi/"),
    ("lamina", "/estetik-dis-hekimi/"), ("zirkon", "/estetik-dis-hekimi/"), ("beyaz", "/estetik-dis-hekimi/"),
    ("gulus", "/estetik-dis-hekimi/"), ("kaplama", "/estetik-dis-hekimi/"), ("kompozit", "/estetik-dis-hekimi/"),
    ("bonding", "/estetik-dis-hekimi/"), ("hollywood", "/estetik-dis-hekimi/"), ("porselen", "/estetik-dis-hekimi/"),
    ("estetik", "/estetik-dis-hekimi/"),
)


def _istanbul_sluglari() -> set:
    from apps.seo.topics import TOPICS
    out = set()
    for anahtar in ("best-dental-clinic-istanbul", "best-dental-clinic-turkey", "dental-clinic-istanbul"):
        out |= set(TOPICS[anahtar]["slugs"].values())
    return out


ISTANBUL_SLUGLARI = _istanbul_sluglari()
# aynı dilde aynı slug'lı ikiz (paket/fiyat sayfası → tedavi ikizi): (dil, son slug) → dbs yolu
_IKIZ_SLUG = {}
for _dt, _dbs in IKIZ.items():
    _p = [x for x in _dt.split("/") if x]
    _IKIZ_SLUG.setdefault((_p[0] if _p[0] in DILLER else "en", _p[-1]), _dbs)


def ana_sayfa(lang: str) -> str:
    return "/" if lang == "tr" else f"/{lang}/"


def _tr(rest: list) -> str:
    if not rest:
        return "/"
    seg, son = rest[0], rest[-1]
    if seg == "dis-klinigi":
        return TR_SEMT.get(son, "/sisli-dis-klinigi/") if len(rest) > 1 else "/sisli-dis-klinigi/"
    if seg == "hakkimizda":
        return "/neden-biz/"
    if seg == "dis-hekimleri":
        return TR_HEKIM.get(son, "/")
    if seg == "rehber" and len(rest) > 1 and rest[1] in ISTANBUL_SLUGLARI:
        return "/sisli-dis-klinigi/"
    if seg in ("tedaviler", "fiyatlar", "paketler"):
        if len(rest) > 1:
            for parca, hedef in TR_TEDAVI:
                if parca in rest[1]:
                    return hedef
        return "/sisli-dis-klinigi/"
    if seg == "blog":
        return "/blog/"
    return "/"


def hedef(path: str) -> str:
    """dt yolu → dbs yolu (her zaman bir dbs sayfası döner)."""
    if path in IKIZ:
        return IKIZ[path]
    parca = [p for p in path.split("/") if p]
    if not parca:
        return "/en/"
    if parca[0] == "llms.txt":
        return "/llms.txt"
    for n in range(len(parca) - 1, 0, -1):          # ikizin alt yolu (/treatments/x/istanbul/) → ikiz
        ust = "/" + "/".join(parca[:n]) + "/"
        if ust in IKIZ:
            return IKIZ[ust]
    if parca[0] in DILLER:
        lang, rest = parca[0], parca[1:]
    elif parca[0] == "en":
        lang, rest = "en", parca[1:]
    else:
        lang, rest = "en", parca
    if lang == "tr":
        return _tr(rest)
    if any(p in ISTANBUL_SLUGLARI for p in rest) or "dr-devrim-sipahi" in rest:
        return ISTANBUL.get(lang, ana_sayfa(lang))
    if len(rest) > 1 and (lang, rest[-1]) in _IKIZ_SLUG:
        return _IKIZ_SLUG[(lang, rest[-1])]
    return ana_sayfa(lang)


def _eski_slug(path: str) -> str:
    """dt'nin kendi eski-slug yönlendirmesi (seo.Redirect; 5 dk önbellek, seo.middleware ile aynı anahtar)."""
    from django.core.cache import caches

    from apps.seo.models import Redirect
    tablo = caches["local"].get("redirects:map")
    if tablo is None:
        tablo = {o: (n, p, pk) for o, n, p, pk in Redirect.objects.values_list("old_path", "new_path", "permanent", "pk")}
        caches["local"].set("redirects:map", tablo, 300)
    hit = tablo.get(path)
    return hit[0] if hit else path


class DbsBirlesmeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        if not getattr(settings, "DT_BIRLESME", False) or path.startswith(HARIC):
            return self.get_response(request)
        if path not in IKIZ:
            try:
                path = _eski_slug(path)
            except Exception:       # DB erişilemezse yönlendirme yine çalışsın
                pass
        url = DBS + hedef(path)
        qs = request.META.get("QUERY_STRING", "")
        return HttpResponsePermanentRedirect(url + ("?" + qs if qs else ""))
