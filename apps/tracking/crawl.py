"""
Tarama bütçesi kaydı: arama motoru / yapay zekâ / SEO botlarının SUNUCUYA yaptığı istekler.

Kardeş sitenin arka ucu (devrimbirikensipahi — devrim_website/tarama.py) bot isteklerini toplu olarak
POST /api/t/crawl/ ucuna yollar; burada bot ailesi belirlenir, IP botun yayımladığı aralıkla doğrulanır ve
(site, gün, bot, doğrulama, durum kodu, yol) başına TEK satırda sayaç artırılır (CrawlHit). IP saklanmaz.

Doğrulama: Google ve Bing tarayıcı IP aralıklarını yayımlar (botip.json = depodaki kopya; süreç günde bir kez arka
planda resmi adreslerden tazeler). "y" = IP aralıkta, "n" = Google/Bing olduğunu söylüyor ama IP aralıkta değil
(sahte), "-" = bu bot için yayımlanmış aralık yok. Search Console'daki Tarama İstatistikleri toplamı verir; bu kayıt
hangi adreslerin tarandığını verir (Cloudflare'in önbellekten verdiği statik dosyalar sunucuya hiç ulaşmaz).
"""
import ipaddress
import json
import logging
import re
import threading
import time
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

logger = logging.getLogger(__name__)

# (bot kodu, grup, UA deseni) — ilk eşleşen kazanır
KURALLAR = [(kod, grup, re.compile(desen, re.I)) for kod, grup, desen in (
    ("google-inspection", "google", r"google-inspectiontool"),
    ("googlebot-image", "google", r"googlebot-image"),
    ("googlebot-video", "google", r"googlebot-video"),
    ("google-ads", "google", r"adsbot-google|mediapartners-google|google-adwords"),
    ("google-other", "google", r"googleother|google-cloudvertexbot|storebot-google"),
    ("googlebot-mobil", "google", r"googlebot.*(android|mobile)|(android|mobile).*googlebot"),
    ("googlebot-masaustu", "google", r"googlebot"),
    ("google-diger", "google", r"apis-google|feedfetcher-google|google-read-aloud|google-site-verification|"
                               r"google-safety|google favicon|google-pagerenderer"),
    ("bingbot", "bing", r"bingbot|bingpreview|msnbot|adidxbot"),
    ("yandex", "yandex", r"yandex"),
    ("gptbot", "yz", r"gptbot"),
    ("oai-searchbot", "yz", r"oai-searchbot"),
    ("chatgpt-user", "yz", r"chatgpt-user"),
    ("claude", "yz", r"claudebot|claude-user|claude-searchbot|anthropic"),
    ("perplexity", "yz", r"perplexity"),
    ("bytespider", "yz", r"bytespider"),
    ("ccbot", "yz", r"ccbot"),
    ("amazonbot", "yz", r"amazonbot"),
    ("applebot", "yz", r"applebot"),
    ("meta", "yz", r"meta-externalagent|meta-externalfetcher|facebookbot"),
    ("ahrefs", "seo", r"ahrefs"),
    ("semrush", "seo", r"semrush"),
    ("mj12", "seo", r"mj12bot"),
    ("dotbot", "seo", r"dotbot"),
    ("dataforseo", "seo", r"dataforseo"),
    ("seo-diger", "seo", r"serpstat|seokicks|screaming frog|siteaudit|rogerbot|blexbot|barkrowler|ubersuggest"),
    ("sosyal", "sosyal", r"facebookexternalhit|whatsapp|telegrambot|twitterbot|linkedinbot|pinterest|discordbot|slackbot"),
    ("duckduckbot", "diger", r"duckduckbot"),
    ("baidu", "diger", r"baiduspider"),
    ("petalbot", "diger", r"petalbot"),
)]
RESMI_ADRESLER = {
    "google": [f"https://developers.google.com/static/search/apis/ipranges/{ad}.json" for ad in
               ("googlebot", "special-crawlers", "user-triggered-fetchers", "user-triggered-fetchers-google")],
    "bing": ["https://www.bing.com/toolbox/bingbot.json"],
}
TAZELEME_SN = 24 * 3600
PARTI_AZAMI = 200
YOL_AZAMI = 300

_kilit = threading.Lock()
_aglar: dict[str, list] = {}
_tazeleme = {"zaman": 0.0, "suruyor": False}


def sinifla(ua: str) -> tuple[str, str]:
    """UA → (bot kodu, grup). Tanınmayan botlar ("diger", "diger")."""
    for kod, grup, desen in KURALLAR:
        if desen.search(ua or ""):
            return kod, grup
    return "diger", "diger"


def _yukle():
    veri = json.loads((Path(__file__).parent / "botip.json").read_text())
    return {grup: [ipaddress.ip_network(a) for a in v["aglar"]] for grup, v in veri.items()}


def _aglar_al():
    if not _aglar:
        with _kilit:
            if not _aglar:
                _aglar.update(_yukle())
    return _aglar


def _resmi_listeyi_cek():
    """Arka planda: resmi adreslerden IP aralıkları; biri bile eksik gelirse o grubun eski listesi kalır."""
    import urllib.request

    try:
        for grup, adresler in RESMI_ADRESLER.items():
            yeni = set()
            for adres in adresler:
                istek = urllib.request.Request(adres, headers={"User-Agent": "Mozilla/5.0 (tarama-kaydi)"})
                with urllib.request.urlopen(istek, timeout=10) as r:
                    for p in json.loads(r.read().decode("utf-8"))["prefixes"]:
                        yeni.add(ipaddress.ip_network(p.get("ipv4Prefix") or p.get("ipv6Prefix")))
            if len(yeni) >= 10:
                _aglar[grup] = sorted(yeni, key=str)
        dogrula.cache_clear()
    except Exception as e:  # noqa: BLE001
        logger.warning("bot IP listesi tazelenemedi: %s", e)
    finally:
        _tazeleme["suruyor"] = False


def tazele_gerekirse():
    from django.conf import settings

    if getattr(settings, "TESTING", False) or _tazeleme["suruyor"] or time.time() - _tazeleme["zaman"] < TAZELEME_SN:
        return
    _tazeleme.update(zaman=time.time(), suruyor=True)
    threading.Thread(target=_resmi_listeyi_cek, daemon=True).start()


@lru_cache(maxsize=8192)
def dogrula(grup: str, ip: str) -> str:
    """'y' = IP botun yayımladığı aralıkta, 'n' = değil (sahte), '-' = bu grup için aralık yok / IP okunamadı."""
    aglar = _aglar_al().get(grup)
    if not aglar:
        return "-"
    try:
        adres = ipaddress.ip_address((ip or "").strip())
    except ValueError:
        return "-"
    return "y" if any(adres.version == ag.version and adres in ag for ag in aglar) else "n"


def tur(yol: str, icerik_turu: str) -> str:
    """sayfa (HTML) / statik (css, js, görsel, yazı tipi) / dosya (robots, sitemap, llms, json) / diger."""
    c = (icerik_turu or "").lower()
    y = (yol or "").split("?")[0].lower()
    if y.startswith(("/static/", "/media/")) or c.startswith(("image/", "font/", "text/css", "video/")) or "javascript" in c:
        return "statik"
    if c.startswith("text/html"):
        return "sayfa"
    if c.startswith(("text/plain", "application/xml", "text/xml", "application/json")) or y.endswith((".xml", ".txt")):
        return "dosya"
    return "sayfa" if not c and "." not in y.rsplit("/", 1)[-1] else "diger"


def kaydet(site: str, istekler: list) -> int:
    """istekler: [{p: yol, s: durum, ua, ip, ms, c: içerik türü, t: epoch sn}] → sayaç satırlarına yazar; döner: istek sayısı."""
    from datetime import datetime, timedelta
    from datetime import timezone as dt_tz

    from django.db import IntegrityError, transaction
    from django.db.models import F
    from django.utils import timezone

    from .models import CrawlHit

    tazele_gerekirse()
    simdi = timezone.now()
    toplam: dict[tuple, list] = defaultdict(lambda: [0, 0, None, None, "", ""])
    for i in istekler[:PARTI_AZAMI]:
        if not isinstance(i, dict):
            continue
        yol = str(i.get("p") or "")[:YOL_AZAMI]
        try:
            durum = int(i.get("s") or 0)
            ms = max(0, min(int(i.get("ms") or 0), 120000))
            an = datetime.fromtimestamp(float(i.get("t") or 0), tz=dt_tz.utc)
        except (TypeError, ValueError, OverflowError, OSError):
            continue
        if not yol.startswith("/") or not 100 <= durum <= 599:
            continue
        if abs(an - simdi) > timedelta(days=2):
            an = simdi
        kod, grup = sinifla(str(i.get("ua") or "")[:400])
        anahtar = (timezone.localtime(an).date(), kod, dogrula(grup, str(i.get("ip") or "")[:45]), durum, yol)
        t = toplam[anahtar]
        t[0] += 1
        t[1] += ms
        t[2] = an if t[2] is None or an < t[2] else t[2]
        t[3] = an if t[3] is None or an > t[3] else t[3]
        t[4], t[5] = grup, tur(yol, str(i.get("c") or ""))
    n = 0
    for (gun, kod, dogru, durum, yol), (adet, ms, ilk, son, grup, tur_) in toplam.items():
        anahtar = dict(site=site, day=gun, bot=kod, verified=dogru, status=durum, path=yol)
        try:
            if not CrawlHit.objects.filter(**anahtar).update(hits=F("hits") + adet, ms_total=F("ms_total") + ms, last_seen=son):
                try:
                    with transaction.atomic():
                        CrawlHit.objects.create(**anahtar, group=grup, kind=tur_, hits=adet, ms_total=ms,
                                                first_seen=ilk, last_seen=son)
                except IntegrityError:  # öbür süreç aynı anda açtı
                    CrawlHit.objects.filter(**anahtar).update(hits=F("hits") + adet, ms_total=F("ms_total") + ms, last_seen=son)
            n += adet
        except Exception as e:  # noqa: BLE001
            logger.error("tarama kaydı yazılamadı: %s", e)
    return n
