"""
apps/tracking/service.py

Her request'te çağrılır. Session'ı bulur veya oluşturur.
Traffic source'u otomatik tespit eder.
Cihaz bilgilerini parse eder.
"""
import hashlib
import logging
from datetime import timedelta
from django.utils import timezone
from django.core.cache import cache, caches

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .models import VisitorSession

logger = logging.getLogger(__name__)

# Lazy import — device-detector opsiyonel
try:
    from device_detector import DeviceDetector
    DEVICE_DETECTOR_AVAILABLE = True
except ImportError:
    DEVICE_DETECTOR_AVAILABLE = False


def _hash_ip(ip: str) -> str:
    """IP'yi SHA256 ile hash'le — GDPR uyumlu."""
    return hashlib.sha256(ip.encode()).hexdigest()[:32]


def _get_client_ip(request) -> str:
    """Proxy arkasında da gerçek IP'yi al."""
    x_forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded:
        return x_forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "")


def _detect_traffic_source(request) -> dict:
    """
    URL parametrelerine bakarak trafik kaynağını tespit et.
    Hiçbiri yoksa referrer'a bak.
    """
    from .models import TrafficSource

    params = request.GET

    # Google Ads — gclid var mı?
    gclid = params.get("gclid", "").strip()
    if gclid:
        return {
            "traffic_source": TrafficSource.GOOGLE_ADS,
            "gclid":          gclid,
            "google_campaign": params.get("utm_campaign", ""),
            "google_adgroup":  params.get("utm_content", ""),
            "google_keyword":  params.get("utm_term", ""),
            "google_matchtype": params.get("matchtype", ""),
            "google_network":   params.get("network", ""),
        }

    # Meta Ads — fbclid var mı?
    fbclid = params.get("fbclid", "").strip()
    if fbclid:
        return {
            "traffic_source": TrafficSource.META_ADS,
            "fbclid":         fbclid,
            "fb_campaign":    params.get("utm_campaign", ""),
            "fb_adset":       params.get("utm_content", ""),
            "fb_ad":          params.get("utm_term", ""),
            "fb_placement":   params.get("placement", ""),
        }

    # UTM parametreleri var mı?
    utm_source = params.get("utm_source", "").lower()
    utm_medium = params.get("utm_medium", "").lower()

    # gclid'siz Google Ads tıklaması: iOS'ta gclid yerine gbraid / wbraid gelir, bazı tarayıcılar gclid'i siler.
    # Reklamın son URL ekindeki utm_source=google&utm_medium=cpc kampanyayı / reklam grubunu / kelimeyi yine taşır.
    if params.get("gbraid") or params.get("wbraid") or ("google" in utm_source and "cpc" in utm_medium):
        return {
            "traffic_source": TrafficSource.GOOGLE_ADS,
            "google_campaign": params.get("utm_campaign", ""),
            "google_adgroup":  params.get("utm_content", ""),
            "google_keyword":  params.get("utm_term", ""),
            "google_matchtype": params.get("matchtype", ""),
            "google_network":   params.get("network", ""),
            **{f"utm_{k}": params.get(f"utm_{k}", "") for k in ["source", "medium", "campaign", "content", "term"]},
        }

    if utm_source:
        if utm_source in ["facebook", "instagram", "meta"] or "fb" in utm_source:
            source = TrafficSource.META_ADS
        elif utm_medium == "email":
            source = TrafficSource.EMAIL
        elif utm_source == "whatsapp":
            source = TrafficSource.WHATSAPP
        else:
            source = TrafficSource.REFERRAL
        return {"traffic_source": source, **{
            f"utm_{k}": params.get(f"utm_{k}", "")
            for k in ["source", "medium", "campaign", "content", "term"]
        }}

    # Referrer'a bak
    referrer = request.META.get("HTTP_REFERER", "").lower()
    if referrer:
        if "google" in referrer:
            return {"traffic_source": TrafficSource.GOOGLE_ORG, "referrer_url": referrer}
        if "bing" in referrer or "msn" in referrer:
            return {"traffic_source": TrafficSource.BING_ORG, "referrer_url": referrer}
        if any(s in referrer for s in ["facebook", "instagram", "twitter", "linkedin", "tiktok"]):
            return {"traffic_source": TrafficSource.SOCIAL, "referrer_url": referrer}
        return {"traffic_source": TrafficSource.REFERRAL, "referrer_url": referrer}

    return {"traffic_source": TrafficSource.DIRECT}


def _parse_device(user_agent: str) -> dict:
    """
    User-Agent'tan cihaz bilgilerini çıkar.
    device-detector varsa kullan, yoksa basit regex.
    """
    if not user_agent:
        return {}

    if DEVICE_DETECTOR_AVAILABLE:
        try:
            dd = DeviceDetector(user_agent).parse()
            return {
                "device_type":    dd.device_type() or "",
                "device_brand":   dd.device_brand() or "",
                "device_model":   dd.device_model() or "",
                "os_name":        dd.os_name() or "",
                "os_version":     dd.os_version() or "",
                "browser_name":   dd.client_name() or "",
                "browser_version": dd.client_version() or "",
            }
        except Exception:
            pass

    # Basit fallback
    ua_lower = user_agent.lower()
    device_type = "desktop"
    if "mobile" in ua_lower or "android" in ua_lower:
        device_type = "mobile"
    elif "tablet" in ua_lower or "ipad" in ua_lower:
        device_type = "tablet"

    os_name = ""
    if "iphone" in ua_lower or "ipad" in ua_lower:
        os_name = "iOS"
    elif "android" in ua_lower:
        os_name = "Android"
    elif "windows" in ua_lower:
        os_name = "Windows"
    elif "mac" in ua_lower:
        os_name = "macOS"
    elif "linux" in ua_lower:
        os_name = "Linux"

    browser_name = ""
    if "chrome" in ua_lower and "chromium" not in ua_lower:
        browser_name = "Chrome"
    elif "safari" in ua_lower and "chrome" not in ua_lower:
        browser_name = "Safari"
    elif "firefox" in ua_lower:
        browser_name = "Firefox"
    elif "edge" in ua_lower:
        browser_name = "Edge"

    return {
        "device_type":  device_type,
        "os_name":      os_name,
        "browser_name": browser_name,
    }


ACTIVE_TTL = 60 * 30  # "bu ziyaretçi son 30 dk içinde görüldü" işareti (süreç içi bellek)


def attach_lazy_session(request):
    """Sayfa GET'i veritabanına DOKUNMAZ: takip oturumu ilk JS beacon'ında (pageview / event) açılır — "JS yok =
    insan değil" (tarayıcı gibi görünen ama JS çalıştırmayan tarayıcılar günde yüzlerce boş oturum açıyordu).
    request.tracking_session tembel bir vekildir (yalnızca gerçekten kullanan kod — lead formu — yükler/oluşturur);
    request.tracking_source (WhatsApp mesajındaki kaynak etiketi) işaretten, yoksa bu isteğin referrer/UTM'inden gelir."""
    from django.core.cache import caches
    from django.utils.functional import SimpleLazyObject

    key = request.session.session_key
    marker = caches["local"].get(f"tracking_active:{key}") if key else None
    request.tracking_session = SimpleLazyObject(lambda: get_or_create_session(request))
    if marker:
        request.tracking_source = marker.get("traffic_source", "")
    else:
        try:
            request.tracking_source = _detect_traffic_source(request).get("traffic_source", "")
        except Exception:  # noqa: BLE001
            request.tracking_source = ""


class PageRequest:
    """Beacon isteği + SAYFANIN bağlamı: yol, sorgu parametreleri (gclid/utm), referrer ve dil sayfadan;
    oturum, çerezler, IP ve User-Agent beacon isteğinden. get_or_create_session / get_or_create_persona bunu bir
    request gibi kullanır — böylece ilk beacon'da açılan oturum, sayfa GET'inde açılmış gibi doğru veriyle dolar."""

    def __init__(self, request, url, referrer=""):
        from urllib.parse import urlparse

        from django.conf import settings
        from django.http import QueryDict

        from dental_tourism.languages import LANGUAGE_META

        self._request = request
        u = urlparse(url or "")
        self.path = (u.path or "/")[:500]
        self.GET = QueryDict(u.query or "")
        meta = dict(request.META)
        meta["HTTP_REFERER"] = (referrer or "")[:1000]
        self.META = meta
        parts = self.path.strip("/").split("/") if self.path.strip("/") else []
        if parts and parts[0] == "lang" and len(parts) > 1:   # drdevrim.com: /lang/<code>/…
            parts = parts[1:]
        first = parts[0] if parts else ""
        self.LANGUAGE_CODE = first if first in LANGUAGE_META else settings.LANGUAGE_CODE

    def __getattr__(self, name):  # session, COOKIES, user, _dt_vid … gerçek istekten
        return getattr(self._request, name)


class _ExternalSession:
    """Dış site beacon'ı için Django oturumu yerine geçen nesne: anahtar istemciden (site:sid) gelir."""

    def __init__(self, key):
        self.session_key = key

    def save(self):
        return None


class ExternalPageRequest(PageRequest):
    """Kardeş siteden (drdevrim.com, devrimbirikensipahi.com.tr) gelen çerezsiz beacon: kimlik ve oturum gövdeden."""

    def __init__(self, request, site, sid, vid, url, referrer=""):
        super().__init__(request, url, referrer)
        self.site = site
        # Önek yoksa kardeş sitenin kendi varsayılan dili (ikisinde de kök Türkçe) — dentaltourism'in dili değil
        from django.conf import settings
        from dental_tourism.languages import LANGUAGE_META
        parts = [p for p in self.path.strip("/").split("/") if p]
        if parts and parts[0] == "lang":
            parts = parts[1:]
        if not (parts and parts[0] in LANGUAGE_META):
            self.LANGUAGE_CODE = settings.TRACKING_SITES.get(site, {}).get("default_language", self.LANGUAGE_CODE)
        self.session = _ExternalSession(f"{site}:{sid}")
        self.COOKIES = {}
        self._dt_vid = vid or ""
        self.is_bot = False
        self.tracking_source = ""


def get_or_create_external_session(preq):
    """Dış site oturumu: session_key = '<site>:<sid>'. Varsa döner, yoksa sayfa bağlamıyla oluşturur."""
    from .models import VisitorSession

    key = preq.session.session_key
    session = VisitorSession.objects.filter(session_key=key).first()
    if session is None:
        session = _create_session(preq, key, site=preq.site)
    else:
        _maybe_increment_session(preq, session)
    caches["local"].set(f"tracking_active:{key}", {"traffic_source": session.traffic_source}, ACTIVE_TTL)
    preq.tracking_session = session
    return session


def merge_visitor(old_vid, new_vid):
    """Siteler arası geçişte kimlik birleşmesi: eski kimlikle açılmış oturumlar yeni kimliğe bağlanır (geçmiş korunur)."""
    from apps.persona.models import VisitorSession as PersonaSession

    from .models import VisitorSession

    if not old_vid or not new_vid or old_vid == new_vid:
        return 0
    n = VisitorSession.objects.filter(visitor_id=old_vid).update(visitor_id=new_vid)
    n += PersonaSession.objects.filter(visitor_id=old_vid).update(visitor_id=new_vid)
    return n


def real_session(request):
    """request.tracking_session'ın gerçek nesnesi (tembel vekilse yükler)."""
    from django.utils.functional import LazyObject, empty

    s = getattr(request, "tracking_session", None)
    if isinstance(s, LazyObject):
        if s._wrapped is empty:
            s._setup()
        return s._wrapped
    return s


def get_or_create_session(request) -> "VisitorSession":
    """
    Ana giriş noktası. Her middleware çağrısında burası çalışır.

    1. Django session key al (yoksa oluştur)
    2. Cache'e bak (hızlı yol)
    3. DB'ye bak
    4. Yoksa oluştur — tüm bilgileri parse et
    """
    from .models import VisitorSession

    if not request.session.session_key:
        request.session.create()

    session_key = request.session.session_key
    cache_key   = f"tracking_session:{session_key}"
    from django.core.cache import caches

    local = caches["local"]

    # Cache hit
    cached_id = cache.get(cache_key)
    if cached_id:
        try:
            session = VisitorSession.objects.get(id=cached_id)
            # Returning visitor — sayacı artır
            _maybe_increment_session(request, session)
            local.set(f"tracking_active:{session_key}", {"traffic_source": session.traffic_source}, ACTIVE_TTL)
            return session
        except VisitorSession.DoesNotExist:
            cache.delete(cache_key)

    # DB'de var mı?
    session = VisitorSession.objects.filter(session_key=session_key).first()

    if session:
        _maybe_increment_session(request, session)
    else:
        session = _create_session(request, session_key)

    cache.set(cache_key, session.id, 60 * 30)  # 30 dk cache
    local.set(f"tracking_active:{session_key}", {"traffic_source": session.traffic_source}, ACTIVE_TTL)
    return session


def _maybe_increment_session(request, session):
    """
    Eğer son görülmeden bu yana 30+ dk geçtiyse yeni session sayılır.
    Traffic source güncellenebilir (yeni kampanyadan geldiyse).
    """
    now = timezone.now()
    threshold = now - timedelta(minutes=30)

    if session.last_seen < threshold:
        # Yeni ziyaret
        session.session_count += 1
        # Yeni traffic source var mı?
        source_data = _detect_traffic_source(request)
        fields = {"session_count", "last_seen"}
        if source_data.get("gclid") or source_data.get("fbclid") or source_data.get("traffic_source") == "google_ads":
            # Paid source gelmiş — güncelle (kampanya / reklam grubu / kelime dahil)
            for key, val in source_data.items():
                if val and hasattr(session, key):
                    setattr(session, key, val)
                    fields.add(key)
            session.traffic_source = source_data["traffic_source"]
            fields.add("traffic_source")
        session.save(update_fields=sorted(fields))


def _create_session(request, session_key: str, site: str = "dt") -> "VisitorSession":
    """Yeni session oluştur — tüm bilgileri doldur."""
    from .models import VisitorSession

    ip = _get_client_ip(request)
    ua = request.META.get("HTTP_USER_AGENT", "")

    source_data = _detect_traffic_source(request)
    device_data = _parse_device(ua)

    from .visitor import get_visitor_id

    vid = get_visitor_id(request)
    prev = VisitorSession.objects.filter(visitor_id=vid).order_by("-last_seen").first() if vid else None
    if prev is not None:
        # Reklam atfını kaybetme: bu ziyarette reklam parametresi yoksa öncekini devral (ilk dokunuş korunur)
        for f in ("gclid", "fbclid", "utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term",
                  "google_campaign", "google_keyword", "fb_campaign"):
            if not source_data.get(f) and getattr(prev, f, None):
                source_data[f] = getattr(prev, f)
    # Alanlar tek sözlükte birleştirilir: kaynak tespiti de referrer_url döndürebilir (çift anahtar hatası olmasın)
    fields = {
        "session_key": session_key,
        "site": site,
        "visitor_id": vid,
        "session_count": (prev.session_count + 1) if prev else 1,
        "landing_page": request.path[:500],
        "referrer_url": request.META.get("HTTP_REFERER", "")[:1000],
        "ip_hash": _hash_ip(ip) if ip else "",
        "ip_address": ip or None,
        "user_agent": ua[:500],
        "language_code": request.LANGUAGE_CODE if hasattr(request, "LANGUAGE_CODE") else "",
    }
    fields.update({k: v for k, v in source_data.items() if v not in (None, "") or k not in fields})
    fields.update(device_data)
    session = VisitorSession.objects.create(**fields)

    # IP bazlı coğrafya (opsiyonel — harici servis gerekir)
    _enrich_geo_async(session.id, ip)

    logger.info(f"New session: {session_key[:12]} | {source_data.get('traffic_source')} | {device_data.get('device_type')}")
    return session


def _enrich_geo_async(session_id, ip: str):
    """
    IP'den ülke/şehir bilgisi çek.
    Sınırlı arka plan thread havuzunda çalışır — response'u bloklamaz (Redis/Celery yok).
    """
    import ipaddress

    try:
        if not ip or not ipaddress.ip_address(ip).is_global:
            return
    except ValueError:
        return
    try:
        from django.db import transaction

        from apps.localization.dispatch import run_in_background

        from .tasks import enrich_geo_task
        # atomic blok içinde (olay beacon'ı) başlatılırsa thread satırı henüz göremez → commit sonrası
        transaction.on_commit(lambda: run_in_background(enrich_geo_task, str(session_id), ip))
    except Exception:  # noqa: BLE001
        pass


def current_mindset(session_key):
    """Persona motorunun bu oturum için anlık teşhisi (aklındaki: fiyat / lüks / kalite / korku …)."""
    if not session_key:
        return {}
    try:
        from apps.persona.mindset import snapshot
        from apps.persona.models import VisitorSession as PersonaSession

        return snapshot(PersonaSession.objects.filter(session_key=session_key).first())
    except Exception:  # noqa: BLE001
        logger.exception("mindset snapshot failed")
        return {}


def record_event(session, event_type: str, data: dict, page_url: str = ""):
    """
    Event kaydet ve session aggregate'lerini güncelle.
    API view'dan çağrılır.
    """
    from .models import TrackingEvent

    data = data if isinstance(data, dict) else {}
    mind = current_mindset(session.session_key) if event_type in (
        TrackingEvent.PHONE_CLICK, TrackingEvent.WHATSAPP_CLICK, TrackingEvent.FORM_SUBMIT) else {}
    TrackingEvent.objects.create(
        mind       = mind.get("top", "")[:20],
        mindset    = mind,
        session    = session,
        event_type = event_type,
        data       = data,
        page_url   = page_url[:500],
        label      = str(data.get("label", ""))[:120],
        position   = str(data.get("position", ""))[:60],
        persona    = str(data.get("persona", ""))[:20],
        stage      = str(data.get("stage", ""))[:20],
        language   = str(data.get("lang", ""))[:10],
    )
    # İletişim tıklamasında konum yoksa hemen zenginleştir (kim / nereden)
    if event_type in (TrackingEvent.PHONE_CLICK, TrackingEvent.WHATSAPP_CLICK, TrackingEvent.FORM_SUBMIT) \
            and not session.ip_country and session.ip_address:
        _enrich_geo_async(session.id, session.ip_address)

    _update_session_from_event(session, event_type, data, page_url)
    cache.delete(f"tracking_session:{session.session_key}")


def _update_session_from_event(session, event_type: str, data: dict, page_url: str = ""):
    """Session'daki sayaçları güncelle."""
    from .models import TrackingEvent

    update_fields = ["last_seen"]

    if event_type == TrackingEvent.WHATSAPP_CLICK:
        session.whatsapp_clicks += 1
        session.whatsapp_clicked_at = timezone.now()
        update_fields.extend(["whatsapp_clicks", "whatsapp_clicked_at"])

    elif event_type == TrackingEvent.PHONE_CLICK:
        session.phone_clicks += 1
        update_fields.append("phone_clicks")

    elif event_type == TrackingEvent.MAPS_CLICK:
        session.map_clicks += 1
        update_fields.append("map_clicks")

    elif event_type == TrackingEvent.CTA_CLICK:
        session.cta_clicks += 1
        update_fields.append("cta_clicks")

    elif event_type == TrackingEvent.FORM_START:
        session.form_starts += 1
        update_fields.append("form_starts")

    elif event_type == TrackingEvent.FORM_SUBMIT:
        session.form_submits += 1
        if not session.is_lead:
            session.is_lead = True
            session.lead_at = timezone.now()
            update_fields.extend(["form_submits", "is_lead", "lead_at"])
        else:
            update_fields.append("form_submits")

    elif event_type == TrackingEvent.VIDEO_PLAY:
        session.video_plays += 1
        update_fields.append("video_plays")

    elif event_type == TrackingEvent.SCROLL_DEPTH:
        depth = data.get("depth", 0)
        if depth > session.avg_scroll_depth:
            session.avg_scroll_depth = depth
            update_fields.append("avg_scroll_depth")

    elif event_type == TrackingEvent.TIME_ON_PAGE:
        session.total_time_sec += _int(data.get("seconds"), 1800)  # page_views pageview API'de sayılır (çift sayma yok)
        update_fields.append("total_time_sec")
        # Çıkış beacon'ı son sayfanın özetini taşır: okuma süresi + en derin kaydırma → PageView satırına (yolculukta görünür)
        _finish_last_pageview(session, _int(data.get("seconds"), 1800), _int(data.get("max_scroll"), 100), page_url)

    elif event_type == TrackingEvent.FORM_SUBMIT and str(data.get("form", "")) == "calendly":
        pass  # Calendly randevusu: form_submit sayaçları yukarıda işlendi (is_lead=True)

    # İnsan kanıtı: ilk hareket + "datacenter" bot bayrağının kalkması (VPN / kurumsal proxy arkasındaki gerçek kişi)
    from .bots import unflag_on_engagement

    update_fields += unflag_on_engagement(session, event_type)

    session.save(update_fields=update_fields)


def _int(v, cap):
    try:
        return max(0, min(int(float(v)), cap))
    except (TypeError, ValueError):
        return 0


def _finish_last_pageview(session, seconds, max_scroll, page_url=""):
    """Çıkış beacon'ının ait olduğu PageView satırına süre ve kaydırma derinliği yazılır (segmentler toplanır; derinlik
    en büyük değer). SPA geçişinde yeni sayfanın beacon'ı önce işlenebilir → yola göre eşleştirilir, yoksa en son satır."""
    from urllib.parse import urlparse

    from django.db.models import F, Case, When, Value, FloatField

    from .models import PageView

    path = (urlparse(page_url).path if page_url else "") or ""
    recent = list(PageView.objects.filter(session=session).order_by("-timestamp").values_list("id", "url")[:5])
    if not recent:
        return
    pv = next((i for i, u in recent if path and (urlparse(u).path or "/").rstrip("/") == path.rstrip("/")), recent[0][0])
    PageView.objects.filter(id=pv).update(
        time_on_page_sec=F("time_on_page_sec") + seconds,
        scroll_depth=Case(When(scroll_depth__lt=max_scroll, then=Value(float(max_scroll))), default=F("scroll_depth"),
                          output_field=FloatField()),
    )


def match_whatsapp(wa_phone: str, wa_message: str, received_at=None) -> dict:
    """
    Gelen WhatsApp mesajını session ile eşleştir.

    Algoritma:
    1. Son 30 dakikada WA butonuna basan sessionları bul
    2. Varsa → eşleştir, confidence = 1.0
    3. Yoksa → manuel eşleştirme gerekiyor, confidence = 0
    """
    from .models import VisitorSession, WhatsAppMatch, Lead

    if received_at is None:
        received_at = timezone.now()

    window_start = received_at - timedelta(minutes=30)

    # Son 30 dk'da WA butonuna basan sessionlar
    candidates = VisitorSession.objects.filter(
        whatsapp_clicked_at__gte=window_start,
        whatsapp_clicked_at__lte=received_at,
        whatsapp_matched=False,
    ).order_by("-whatsapp_clicked_at")  # En yakın zamanlı önce

    if not candidates.exists():
        # Eşleştirme yok — pending kayıt oluştur
        match = WhatsAppMatch.objects.create(
            wa_phone       = wa_phone,
            wa_message     = wa_message,
            wa_received_at = received_at,
            match_confidence = 0.0,
        )
        return {"matched": False, "match_id": str(match.id), "confidence": 0.0}

    best = candidates.first()
    time_diff = abs((received_at - best.whatsapp_clicked_at).total_seconds())

    # Confidence: 30 dakikada 0'dan 1'e lineer düşüş
    confidence = max(0.0, 1.0 - (time_diff / 1800))

    # Eşleştir
    match = WhatsAppMatch.objects.create(
        session            = best,
        wa_phone           = wa_phone,
        wa_message         = wa_message,
        wa_received_at     = received_at,
        button_clicked_at  = best.whatsapp_clicked_at,
        time_diff_seconds  = int(time_diff),
        match_confidence   = confidence,
    )

    best.whatsapp_matched     = True
    best.whatsapp_match_phone = wa_phone
    best.whatsapp_match_time  = received_at
    best.is_lead              = True
    best.lead_at              = received_at
    best.save(update_fields=["whatsapp_matched", "whatsapp_match_phone",
                              "whatsapp_match_time", "is_lead", "lead_at"])

    # Lead oluştur
    lead = Lead.objects.create(
        session        = best,
        source         = Lead.SOURCE_WHATSAPP,
        phone          = wa_phone,
        message        = wa_message,
        traffic_source = best.traffic_source,
        gclid          = best.gclid or "",
        fbclid         = best.fbclid or "",
        utm_campaign   = best.utm_campaign,
        utm_source     = best.utm_source,
        device_type    = best.device_type,
        ip_country     = best.real_country,
        ip_city        = best.ip_city,
        whatsapp_matched           = True,
        whatsapp_match_confidence  = confidence,
    )
    match.lead = lead
    match.save(update_fields=["lead"])

    logger.info(f"WA matched: {wa_phone} → {best.session_key[:12]} (conf: {confidence:.0%}, diff: {int(time_diff)}s)")

    return {
        "matched":    True,
        "match_id":   str(match.id),
        "session_id": str(best.id),
        "lead_id":    lead.id,
        "confidence": confidence,
        "time_diff":  int(time_diff),
    }

def create_lead(request, *, name="", phone="", email="", message="", page="", language="",
                source="form", clinic=None, treatment=None):
    """Form / API'den gelen lead'i oluşturur, oturum + persona bağlamını kopyalar, bildirim gönderir."""
    from django.conf import settings
    from django.core.mail import send_mail

    from apps.clinics.models import Clinic

    from .models import Lead

    session = real_session(request)  # lead: tembel vekil değil gerçek nesne (FK ataması için)
    persona = (getattr(request, "persona", None) or {}).get("persona", "")
    clinic = clinic or Clinic.primary()
    mind = current_mindset(request.session.session_key)
    lead = Lead.objects.create(
        mind=mind.get("top", "")[:20], mindset=mind,
        session=session, clinic=clinic, treatment=treatment, persona=persona if persona != "unknown" else "",
        source=source, name=name[:200], phone=phone[:30], email=email[:254], message=message,
        page=page[:500], language=language[:10],
        traffic_source=session.traffic_source if session else "",
        gclid=(session.gclid or "") if session else "",
        fbclid=(session.fbclid or "") if session else "",
        utm_campaign=session.utm_campaign if session else "",
        utm_source=session.utm_source if session else "",
        device_type=session.device_type if session else "",
        ip_country=session.real_country if session else "",
        ip_city=session.ip_city if session else "",
    )
    if session:
        session.mark_lead()
        # İletişim listesinde görünsün (kim / ne zaman / cihaz / konum) — form da bir iletişim eylemidir
        record_event(session, "form_submit", {
            "label": f"Lead #{lead.pk} — {source}", "position": "form", "lead": lead.pk,
            "persona": persona, "stage": (getattr(request, "persona", None) or {}).get("stage", ""), "lang": language,
        }, page)
    if request.session.session_key:
        try:
            from apps.persona.engine import record_event as persona_record

            persona_record(request.session.session_key, "form_submit", {"lead": lead.pk}, page)
        except Exception:  # noqa: BLE001
            logger.exception("persona conversion record failed")

    from apps.persona.mindset import describe

    recipient = (clinic.email if clinic and clinic.email else None) or settings.LEAD_NOTIFY_EMAIL
    if recipient and settings.EMAIL_ENABLED:  # başta kapalı — lead admin'de (Lead'ler) toplanır
        s_ = session
        where = ", ".join(filter(None, [getattr(s_, "ip_city", ""), getattr(s_, "ip_region", ""),
                                        getattr(s_, "real_country", "")])) if s_ else ""
        device = " / ".join(filter(None, [getattr(s_, "device_type", ""), getattr(s_, "device_brand", ""),
                                          getattr(s_, "device_model", ""), getattr(s_, "os_name", ""),
                                          getattr(s_, "browser_name", "")])) if s_ else ""
        body = (f"Yeni lead #{lead.pk}\nİsim: {name}\nTelefon: {phone}\nE-posta: {email}\n"
                f"Dil: {language}\nSayfa: {page}\nPersona: {persona}\n"
                f"Aklındaki: {describe(mind)}\n"
                f"Kaynak: {lead.traffic_source} {lead.utm_campaign} {getattr(s_, 'google_keyword', '') or getattr(s_, 'utm_term', '') or ''}\n"
                f"Konum: {where or '-'}  ({getattr(s_, 'ip_org', '') or '-'})\nCihaz: {device or '-'}\n"
                f"Ziyaret sayısı: {getattr(s_, 'session_count', 1) if s_ else 1} · Telefon tıklaması: "
                f"{getattr(s_, 'phone_clicks', 0) if s_ else 0} · WhatsApp tıklaması: {getattr(s_, 'whatsapp_clicks', 0) if s_ else 0}\n"
                f"\nMesaj:\n{message}")
        try:
            send_mail(f"[Lead] {name or phone} — {language.upper()}", body, settings.DEFAULT_FROM_EMAIL,
                      [recipient], fail_silently=True)
        except Exception:  # noqa: BLE001
            logger.exception("lead mail failed")
    return lead


def lead_from_click(event):
    """İletişim tıklamasından (telefon / WhatsApp / form) hasta kaydı: tıklamanın oturumundaki kaynak bilgisi
    (gclid, kampanya, reklam grubu, kelime) Lead'e kopyalanır — "bu hasta hangi reklamdan geldi" sorusunun kaydı.
    Aynı oturum + aynı kanal için ikinci kayıt açılmaz. Döner: (lead, yeni_mi)."""
    from .models import Lead, TrackingEvent

    s = event.session
    source = {TrackingEvent.WHATSAPP_CLICK: Lead.SOURCE_WHATSAPP, TrackingEvent.FORM_SUBMIT: Lead.SOURCE_FORM,
              TrackingEvent.BOOKING_STEP: Lead.SOURCE_BOOKING}.get(event.event_type, Lead.SOURCE_PHONE)
    old = Lead.objects.filter(session=s, source=source).first()
    if old:
        return old, False
    when = timezone.localtime(event.timestamp).strftime("%d.%m.%Y %H:%M")
    ref = str((event.data or {}).get("ref") or "")[:8]
    parts = [f"Tıklama: {when}", f"WhatsApp başvuru no: Web {ref}" if ref else "", f"buton: {event.label}" if event.label else "",
             f"reklam grubu: {s.google_adgroup or s.utm_content}" if (s.google_adgroup or s.utm_content) else "",
             f"kelime: {s.google_keyword or s.utm_term}" if (s.google_keyword or s.utm_term) else "",
             f"eşleme: {s.google_matchtype}" if s.google_matchtype else ""]
    lead = Lead.objects.create(
        session=s, site=s.site, source=source, status=Lead.STATUS_CONTACTED, contacted_at=event.timestamp,
        page=(event.page_url or s.landing_page or "")[:500], language=(event.language or "")[:10],
        persona=event.persona or "", mind=event.mind or "", mindset=event.mindset or {},
        traffic_source=s.traffic_source or "", gclid=s.gclid or "", fbclid=s.fbclid or "",
        utm_campaign=(s.google_campaign or s.utm_campaign or "")[:255], utm_source=s.utm_source or "",
        device_type=s.device_type or "", ip_country=s.ip_country or "", ip_city=s.ip_city or "",
        currency="TRY", notes=" · ".join(x for x in parts if x),
    )
    s.mark_lead()
    return lead, True
