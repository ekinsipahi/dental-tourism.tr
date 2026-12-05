"""
Persona motoru — middleware ve tracking API buradan çağırır.

  get_or_create_persona(request) → şablonlara giden persona dict'i
  record_event(session_key, ...)  → davranış sinyali + dönüşüm geri bildirimi
"""
import logging
import re
import math
import random
from datetime import timedelta

from django.conf import settings
from django.core.cache import cache
from django.utils import timezone

from . import bandit
from .features import context_features, segment_key
from .intent import intent_scores
from .models import (PERSONA_FEAR, PERSONA_PREMIUM, PERSONA_PRICE, PERSONA_QUALITY, PERSONA_READY, PERSONA_SHAME,
                     PERSONA_SKEPTIC, PERSONA_THEME, PERSONA_TRUST, PERSONA_UNKNOWN, PERSONA_URGENCY,
                     PERSONAS, BehaviorEvent, PersonaExposure, VisitorSession)

logger = logging.getLogger(__name__)

CACHE_TTL = 60 * 5
VISIT_GAP = timedelta(minutes=30)
SWITCH_CONFIDENCE = 0.45
STRONG_SWITCH_CONFIDENCE = 0.60   # gösterilen persona'dan başka birine geçiş eşiği (gezinmeyle netleşen niyet)
# Dönüşüm = gerçekten bize ulaşan eylem. Normal telefon hattı YANITLANMIYOR → phone_click niyet sinyalidir (karar
# aşaması), ama bandit / ML için dönüşüm sayılmaz; yoksa model hiç cevaplanmayan bir eyleme doğru öğrenir.
CONVERSION_EVENTS = {"whatsapp_click": "whatsapp", "form_submit": "form"}

DEFAULT_RESULT = {
    "persona": PERSONA_UNKNOWN, "inferred": PERSONA_UNKNOWN, "confidence": 0.0,
    "theme_class": "theme-default", "method": "none", "is_known": False,
    "is_second_visit": False, "scores": {},
}


# ══ 1. Inference ═════════════════════════════════════════════════════════════
def behavior_scores(s: VisitorSession) -> dict:
    """Sayfa içi davranıştan persona kanıtları (log-skor katkıları)."""
    sc = {p: 0.0 for p in PERSONAS}

    # Fiyat
    sc[PERSONA_PRICE] += min(s.price_section_clicks, 4) * 0.8 + min(s.price_section_time, 180) / 45
    # Estetik
    sc[PERSONA_SHAME] += s.before_after_views * 1.2 + min(s.before_after_time, 180) / 40 + s.gallery_views * 0.4
    sc[PERSONA_PREMIUM] += s.gallery_views * 0.5
    # Kalite: hekimi, sertifikaları, malzemeyi inceleyen
    sc[PERSONA_QUALITY] += s.doctor_profile_views * 0.9 + s.certification_clicks * 0.5
    # Güvenlik / korku
    # (SSS artık soru bazında sayılıyor — mindset.apply_faq; genel "SSS açtı" sayacı persona'ya puan vermez)
    sc[PERSONA_FEAR] += s.certification_clicks * 1.5 + min(s.safety_section_time, 180) / 40 \
        + s.doctor_profile_views * 0.4
    # Güven
    sc[PERSONA_TRUST] += min(s.video_watch_time, 300) / 60 + s.video_plays * 0.6 \
        + min(s.review_section_time, 240) / 50 + s.testimonial_reads * 0.6
    # Araştırmacı
    sc[PERSONA_SKEPTIC] += s.blog_reads * 0.7 + min(s.review_section_time, 240) / 80
    if s.max_scroll_depth >= 75:
        sc[PERSONA_SKEPTIC] += 0.6
        sc[PERSONA_TRUST] += 0.4
    if s.total_time_spent_sec > 300:
        sc[PERSONA_SKEPTIC] += 0.8
        sc[PERSONA_TRUST] += 0.6
    # Acil
    sc[PERSONA_URGENCY] += s.urgency_keyword_hits * 1.5
    if 0 < s.total_time_spent_sec < 40 and s.cta_clicks:
        sc[PERSONA_URGENCY] += 0.8
    # Hazır — telefon denemesi de karar sinyalidir (dönüşüm sayılmaz ama niyet gösterir), form gönderimi en güçlüsü
    sc[PERSONA_READY] += s.cta_clicks * 0.6 + s.form_starts * 1.5 + s.whatsapp_clicks * 2.0 \
        + min(s.phone_clicks, 3) * 1.0 + min(s.form_submits, 2) * 2.0
    if s.total_sessions >= 3:
        sc[PERSONA_READY] += 1.0
        sc[PERSONA_TRUST] += 0.5
    # Site içi gezinme (fiyat sayfaları, lüks tedaviler, "en iyi klinik" rehberleri… — bkz. pages.py)
    for p, v in (s.page_scores or {}).items():
        if p in sc:
            sc[p] += float(v)
    return sc


# Her yeni ziyarette eski kanıt yarıya iner: bir kez fiyat sayfasına bakan kişi sonsuza dek "fiyatçı" kalmaz,
# bugün "en iyi klinik" rehberlerinde geziyorsa bugünkü davranışı ağır basar.
DECAY_FIELDS = ("price_section_clicks", "price_section_time", "before_after_views", "before_after_time", "gallery_views",
                "doctor_profile_views", "certification_clicks", "safety_section_time", "review_section_time",
                "testimonial_reads", "video_plays", "video_watch_time", "faq_interactions", "blog_reads",
                "urgency_keyword_hits")
VISIT_DECAY = 0.5


def decay_evidence(s: VisitorSession):
    for f in DECAY_FIELDS:
        setattr(s, f, int(getattr(s, f) * VISIT_DECAY))
    s.page_scores = {p: round(v * VISIT_DECAY, 2) for p, v in (s.page_scores or {}).items() if v * VISIT_DECAY >= 0.05}
    s.intent_scores = {p: round(v * VISIT_DECAY, 2) for p, v in (s.intent_scores or {}).items()}
    # Sayfa türü sayacı ziyaret başına: aynı rehbere yarın tekrar bakmak yine kanıt sayılır
    s.pages_seen = [k for k in (s.pages_seen or []) if k.startswith("switch:")][-5:]


def infer(s: VisitorSession) -> dict:
    """Arama niyeti öncülü + davranış kanıtı → persona olasılık dağılımı.

    Kanıt yoksa 'unknown' baskın kalır (varsayılan sayfa).
    """
    intent = (s.intent_scores or {})
    beh = behavior_scores(s)
    logits = {p: 0.9 * intent.get(p, 0.0) + beh[p] for p in PERSONAS}
    evidence = sum(v for v in logits.values() if v > 0)
    # 'unknown' kolu: kanıt arttıkça zayıflar
    logits[PERSONA_UNKNOWN] = max(0.0, 2.0 - evidence * 0.6)
    m = max(logits.values())
    exp = {k: math.exp(v - m) for k, v in logits.items()}
    z = sum(exp.values())
    return {k: round(v / z, 4) for k, v in exp.items()}


# ══ 2. Policy ═════════════════════════════════════════════════════════════════
def decide(session: VisitorSession, probs: dict):
    """Hangi varyant gösterilecek? Döner: (persona, method, propensity, features, model_version)."""
    from .ml import active_model, predict_arms

    features = context_features(session)
    model, version = active_model()
    if model is not None:
        eps = settings.PERSONA_EXPLORATION_RATE
        arms = bandit.ARMS
        if random.random() < eps:
            pick = random.choice(arms)
            return pick, "ml", eps / len(arms), features, version
        preds = predict_arms(model, features, arms)
        pick = max(preds, key=preds.get)
        return pick, "ml", (1 - eps) + eps / len(arms), features, version

    pick, propensity = bandit.choose(segment_key(session), probs)
    return pick, "bandit", propensity, features, ""


def _start_exposure(session, probs):
    persona, method, propensity, features, version = decide(session, probs)
    inferred = max(probs, key=probs.get) if probs else PERSONA_UNKNOWN
    seg = segment_key(session)
    exp = PersonaExposure.objects.create(
        session=session, visit_number=session.total_sessions, persona=persona, inferred_persona=inferred,
        segment=seg, policy=method, propensity=propensity, features=features, model_version=version or "",
    )
    bandit.record_impression(seg, persona)
    session.shown_persona = persona
    return exp


# ══ 3. Request entry point ════════════════════════════════════════════════════
def funnel_stage(session):
    """Huni aşaması — arayüz buna göre değişir (base.html data-stage):
    awareness     → ilk keşif: eğitici, sakin
    consideration → dönen / fiyat, önce-sonra, hekim, 3+ sayfa: güven kanıtı öne çıkar
    decision      → WhatsApp / telefon / form gönderdi: iletişim butonları öne çıkar
    CTA tıklaması (tedavi kartı, "ücretsiz danışmanlık" linki …) ve forma odaklanma niyet gösterir ama henüz
    iletişim değildir → consideration.
    """
    if session.whatsapp_clicks or session.phone_clicks or session.form_submits:
        return "decision"
    if (session.cta_clicks or session.form_starts or session.total_sessions >= 2 or session.total_page_views >= 3
            or session.price_section_clicks
            or session.price_section_time >= 10 or session.before_after_views or session.doctor_profile_views
            or session.testimonial_reads >= 2):
        return "consideration"
    return "awareness"


def _result(session, probs, method):
    shown = session.shown_persona or PERSONA_UNKNOWN
    inferred = max(probs, key=probs.get) if probs else PERSONA_UNKNOWN
    return {
        "persona": shown,
        "inferred": inferred,
        "confidence": round(probs.get(inferred, 0.0), 3),
        "theme_class": PERSONA_THEME.get(shown, "theme-default"),
        "method": method,
        "is_known": shown != PERSONA_UNKNOWN,
        "is_second_visit": session.total_sessions >= 2,
        "stage": funnel_stage(session),
        "scores": probs,
        "session_id": session.pk,
    }


PREVIEW_COOKIE, PREVIEW_SALT, PREVIEW_MAX_AGE = "persona_preview", "persona-preview", 60 * 60 * 24


def _forced(request):
    """?persona=price ile önizleme (DEBUG veya staff). Exposure kaydedilmez.
    Önizleme İMZALI ÇEREZDE tutulur (middleware yazar): request.user / request.session'a yalnızca ?persona= verildiğinde
    dokunulur, böylece anonim her GET'te django_session satırı okunmaz."""
    forced = request.GET.get("persona")
    preview = None
    if forced is not None:
        allowed = settings.DEBUG or (getattr(request, "user", None) is not None and request.user.is_staff)
        if allowed:
            preview = forced if forced in PERSONAS else None
            request._persona_preview = preview or ""  # PersonaMiddleware: çerezi yazar ("" → siler)
    elif request.COOKIES.get(PREVIEW_COOKIE):
        try:
            preview = request.get_signed_cookie(PREVIEW_COOKIE, salt=PREVIEW_SALT, max_age=PREVIEW_MAX_AGE)
        except Exception:  # noqa: BLE001 — bozuk / süresi dolmuş imza
            preview = None
        if preview not in PERSONAS:
            preview = None
    if preview:
        return {**DEFAULT_RESULT, "persona": preview, "inferred": preview, "confidence": 1.0,
                "theme_class": PERSONA_THEME[preview], "method": "forced", "is_known": True}
    return None


def get_or_create_persona(request, create=True):
    """create=False (sayfa GET'i): yalnızca önbellek / mevcut oturum okunur, hiçbir şey yazılmaz — yeni ziyaretçi
    varsayılan sonucu alır. create=True (ilk JS beacon'ı): oturum yoksa sayfa bağlamıyla oluşturulur."""
    if getattr(request, "is_bot", False):
        return dict(DEFAULT_RESULT)

    forced = _forced(request)
    if forced:
        return forced

    if not request.session.session_key:
        if not create:
            return dict(DEFAULT_RESULT)
        request.session.save()
    key = request.session.session_key
    cache_key = f"persona:{key}"
    cached = cache.get(cache_key)
    if cached and not request.GET.get("utm_term"):
        # Sayfa GET'inde DB'ye gidilmez: gezinmenin persona'ya etkisi (apply_page) pageview beacon'ında işlenir
        # (observe_page) ve önbelleği tazeler.
        return cached

    now = timezone.now()
    session = VisitorSession.objects.filter(session_key=key).first()
    if session is None and not create:
        return dict(DEFAULT_RESULT)  # sayfa GET'i: yeni ziyaretçi için yazma yok, oturum beacon'da açılır
    from django.utils.functional import LazyObject, empty

    tracking = getattr(request, "tracking_session", None)
    if isinstance(tracking, LazyObject) and tracking._wrapped is empty:
        tracking = None  # tembel vekil: GET'te takip oturumunu bu yüzden yükleme/oluşturma
    dirty = False  # yalnızca gerçekten değişen oturum yazılır (önbellek miss'i başına UPDATE olmasın)
    from apps.tracking.visitor import get_visitor_id

    vid = get_visitor_id(request)
    if session is None and vid:
        # Dönen ziyaretçi (yeni sessionid, aynı dt_vid): önceki kaydı bu oturuma bağla — geçmiş korunur
        session = VisitorSession.objects.filter(visitor_id=vid).order_by("-last_seen").first()
        if session is not None:
            session.session_key = key
            dirty = True
    if session is None:
        ctx = intent_scores(request)
        session = VisitorSession(
            session_key=key,
            site=getattr(request, "site", "dt"),
            language_code=getattr(request, "LANGUAGE_CODE", "") or "",
            device_type=_detect_device(request),
            referral_source=(getattr(tracking, "traffic_source", "") or getattr(request, "tracking_source", "")
                             or _detect_referral(request)),
            country_code=(getattr(tracking, "ip_country", "") or ""),
            landing_path=request.path[:500],
            search_query=ctx["query"],
            intent_scores=ctx["scores"],
            visit_started_at=now,
            visitor_id=vid,
        )
        dirty = True  # tek INSERT: aşağıda persona skorlarıyla birlikte bir kez yazılır (INSERT + UPDATE değil)
    else:
        if session.last_seen and now - session.last_seen > VISIT_GAP:
            # Yeni ziyaret
            dirty = True
            session.total_sessions += 1
            session.visit_started_at = now
            session.last_persona_at_exit = session.shown_persona
            session.shown_persona = PERSONA_UNKNOWN
            decay_evidence(session)
            ctx = intent_scores(request)
            if ctx["query"]:
                session.search_query = ctx["query"]
                merged = dict(session.intent_scores or {})
                for p, v in ctx["scores"].items():
                    merged[p] = max(merged.get(p, 0), v)
                session.intent_scores = merged
            src = getattr(tracking, "traffic_source", "") or getattr(request, "tracking_source", "")
            if src:
                session.referral_source = src
        new_lang = getattr(request, "LANGUAGE_CODE", session.language_code)
        if new_lang != session.language_code:
            session.language_code = new_lang
            dirty = True
        new_site = getattr(request, "site", "") or ""
        if new_site and new_site != session.site:   # aynı kişi kardeş siteye geçti: sayfa türleri o siteye göre çözülsün
            session.site = new_site
            dirty = True
        if vid and not session.visitor_id:
            session.visitor_id = vid
            dirty = True

    # Sayfanın persona'ya etkisi (apply_page) burada DEĞİL, pageview beacon'ında (observe_page) uygulanır
    probs = infer(session)
    best = max(probs, key=probs.get)
    if session.persona_scores != probs:
        session.persona_scores = probs
        dirty = True
    if best != session.assigned_persona:
        session.update_persona(best, probs[best], "rule")
        dirty = True

    if not settings.PERSONA_UI_ENABLED:
        # Gözlem modu: teşhis kaydedilir, arayüz varsayılan kalır, bandit deneyi yapılmaz
        if session.shown_persona != PERSONA_UNKNOWN:
            session.shown_persona = PERSONA_UNKNOWN
            dirty = True
        if dirty:
            session.save()
        result = _result(session, probs, "observe")
        result["_seen"] = list(session.pages_seen or [])
        cache.set(cache_key, result, CACHE_TTL)
        return result

    if session.pk is None:
        session.save()
    exposure = PersonaExposure.objects.filter(session=session, visit_number=session.total_sessions).first()
    method = exposure.policy if exposure else "bandit"
    if exposure is None:
        exposure = _start_exposure(session, probs)
        method = exposure.policy
    elif not exposure.converted and best != PERSONA_UNKNOWN and best != exposure.persona and (
            (exposure.persona == PERSONA_UNKNOWN and probs[best] >= SWITCH_CONFIDENCE)
            # Site içi gezinme persona'yı net biçimde değiştirdiyse (fiyatçı → lüks sayfalar…) ziyaret başına 1 kez geç
            or (probs[best] >= STRONG_SWITCH_CONFIDENCE
                and f"switch:visit{session.total_sessions}" not in (session.pages_seen or []))):
        if exposure.persona != PERSONA_UNKNOWN:
            session.pages_seen = [*(session.pages_seen or [])[-29:], f"switch:visit{session.total_sessions}"]
        # Ziyaret varsayılan sayfayla başladı ama güçlü davranış sinyali geldi → bir kez kişiselleştir
        bandit.undo_impression(exposure.segment, exposure.persona)
        exposure.delete()
        exposure = _start_exposure(session, probs)
        method = exposure.policy
    else:
        session.shown_persona = exposure.persona

    session.save()
    result = _result(session, probs, method)
    result["_seen"] = list(session.pages_seen or [])
    cache.set(cache_key, result, CACHE_TTL)
    return result


# ══ 4. Events / feedback ══════════════════════════════════════════════════════
EVENT_ALIASES = {
    "scroll_depth": "scroll", "before_after_interact": "before_after", "youtube_click": "video_play",
    "instagram_click": "social_proof", "nav_click": "click",
    "chatbot_open": "click", "chatbot_message": "click", "video_progress": "video_time",
    "ui_click": "click", "outbound_click": "click",
}
# Kardeş sitelerin bölüm kimlikleri serbest metindir (section[id] / data-track-section: "hizmetler", "doktorlar",
# "yorumlar", "sss", "fiyatlar", "galeri" …) → dentaltourism'in bölüm adlarına çevrilir. Yalnızca BİLİNMEYEN adlar
# çevrilir; "price-note" gibi bilerek sayılmayan adlar olduğu gibi kalır.
SECTION_ALIASES = (
    # "why" doctor'dan ÖNCE: "dogru-hekimlik" (değerler bölümü) 'hekim' kelimesiyle hekim sayılmasın
    ("why", ("dogru-hekimlik", "manifesto", "neden-biz", "why-us", "why", "uyum", "values", "degerler", "warum", "pourquoi", "почему")),
    ("urgency", ("hafta-sonu", "haftasonu", "weekend", "wochenende", "open-hours", "opening", "hours", "saat", "acil", "emergency",
                 "nobet", "notdienst", "urgence")),
    ("experience", ("legacy", "iki-nesil", "nesil", "deneyim", "miras", "history", "tarihce", "35-yil", "years", "jahre", "erfahrung", "опыт")),
    ("process", ("process", "surec", "how", "nasil", "benefits", "avantaj", "dijital", "digital", "teknoloji", "technology", "cad-cam",
                 "tarama", "ablauf", "procedure")),
    ("services", ("services", "hizmetler", "tedaviler", "treatments", "leistungen", "uslugi", "related", "ilgili")),
    ("blog", ("blog", "yazilar", "yazi", "topics", "articles", "article", "makale", "posts", "post")),
    ("price", ("fiyat", "price", "pricing", "preis", "prijs", "prix", "tarif", "prezz", "precio", "cennik", "cena", "цен", "ucret", "اسعار", "سعر")),
    ("reviews", ("yorum", "review", "testimonial", "bewertung", "rezension", "отзыв", "avis", "recens", "opini", "referans", "shorts", "تقييم", "تجارب")),
    ("safety", ("garanti", "guarantee", "warranty", "sertifika", "certif", "zertifik", "safety", "guven", "steril", "hijyen", "hygien", "гарант", "ضمان",
                "pain", "agri", "korku", "anxiety", "sedasyon", "sedation", "protokol", "protocol", "painless", "agrisiz")),
    ("before_after", ("once-sonra", "oncesonra", "before", "vorher", "avant", "prima-dopo", "antes", "до-после", "قبل")),
    ("gallery", ("galeri", "gallery", "galerie", "foto", "photo", "smile-gallery", "галере", "صور")),
    ("doctor", ("doktor", "doctor", "hekim", "dentist", "team", "ekip", "arzt", "zahnarzt", "врач", "hakkimizda", "about", "uber-uns", "o-nas", "kimdir", "ozgecmis", "طبيب",
                "author", "yazar")),   # blog yazar kutusu = hekim profiline bakış
    ("faq", ("sss", "faq", "soru", "fragen", "вопрос", "question", "preguntas", "domande", "pytania", "vragen", "اسئلة")),
    ("video", ("video", "youtube", "видео")),
)
SECTION_FIELDS = {
    "price": ("price_section_time", "price_section_clicks"),
    "reviews": ("review_section_time", "testimonial_reads"),
    "safety": ("safety_section_time", "certification_clicks"),
    "before_after": ("before_after_time", "before_after_views"),
    "gallery": (None, "gallery_views"),
    "doctor": (None, "doctor_profile_views"),
    "faq": (None, "faq_interactions"),
    "video": ("video_watch_time", None),
    "videos": ("video_watch_time", None),                    # "Hastalarımız videoda" bölümü (pseo/_photos.html)
    # "price-note" BİLEREK yok: kalite okuyucusu da fiyat notunu kaydırarak geçer — fiyat ilgisi yalnızca nottaki
    # butona tıklayınca sayılır (whatsapp/phone + position="price-note"), bkz. test_visitor BestClinicReaderTests
}


NON_SIGNAL_SECTIONS = {"price-note", "sidebar", "content", "hero", "cta", "contact", "footer", "nav", "iletisim", "iletisim-formu",
                       "son-cta", "calendly", "mind-nudge", "soru-sor", "icerik", "intro", "spotlight", "other-areas", "yazilar-liste"}

# Bölümde geçen SÜRE → persona (section_time; 30 sn = tam ağırlık, en fazla 2×; 5 sn altı sayılmaz).
# price / reviews / safety / before_after / video burada YOK: onlar sayaçla (behavior_scores) puanlanıyor — çift sayım olmasın.
# "Hiçbir yeni persona yok": kardeş sitelerin bölümleri mevcut 8 tipe bağlanır.
SECTION_TIME_SIGNALS = {
    "experience": ({PERSONA_TRUST: 0.4, PERSONA_QUALITY: 0.2}, "deneyim / klinik hikâyesi"),
    "process":    ({PERSONA_QUALITY: 0.5}, "süreç / teknoloji"),
    "urgency":    ({PERSONA_URGENCY: 0.6, PERSONA_READY: 0.2}, "çalışma saatleri / acil"),
    "why":        ({PERSONA_QUALITY: 0.3, PERSONA_TRUST: 0.3}, "neden biz / değerler"),
    "services":   ({PERSONA_SKEPTIC: 0.25}, "hizmet listesi"),
    "blog":       ({PERSONA_SKEPTIC: 0.3}, "yazılar"),
    "doctor":     ({PERSONA_TRUST: 0.3, PERSONA_QUALITY: 0.2}, "hekim"),
    "gallery":    ({PERSONA_PREMIUM: 0.3, PERSONA_SHAME: 0.2}, "klinik galerisi"),
    "faq":        ({PERSONA_SKEPTIC: 0.2}, "SSS"),
}
SECTION_TIME_FULL = 30
# Tıklanan bağlantı / buton / sekme METNİ → persona (SSS sözlüğüyle): "Fiyatlar" sekmesi, "Hafta sonu açık" rozeti,
# "Önce / Sonra" butonu… Puan küçük (en fazla 0.6), ziyaret başına aynı metin bir kez.
CLICK_LABEL_WEIGHT = 0.3
CLICK_LABEL_MAX = 0.6


def canonical_section(name):
    """Bölüm adı → SECTION_FIELDS anahtarı. Bilinen / bilerek sayılmayan adlar aynen; kardeş sitelerin serbest
    kimlikleri ('yorumlar', 'doktorlar', 'sss', 'fiyatlar') sözlükle çevrilir."""
    from .intent import normalize

    name = str(name or "")
    if not name or name in SECTION_FIELDS or name in NON_SIGNAL_SECTIONS:
        return name
    n = normalize(name).replace(" ", "-")
    for canon, needles in SECTION_ALIASES:
        if any(w in n for w in needles):
            return canon
    return name


def observe_page(session_key, path, page_type="", site=""):
    """Pageview beacon'ı: sayfanın persona sinyali (apply_page) + yeniden teşhis; değiştiyse yazar, önbelleği tazeler.
    Sayfa GET'i böylece hiç DB'ye gitmez (get_or_create_persona önbellekten döner).
    page_type: sayfanın bildirdiği tür ipucu (kardeş siteler: data-page); site: oturumunkinden farklıysa."""
    from django.db import transaction

    from .pages import apply_page

    with transaction.atomic():   # satır kilidi: eşzamanlı olay beacon'ı bu yazımı ezmesin (SQLite'ta etkisiz)
        session = VisitorSession.objects.select_for_update().filter(session_key=session_key).first()
        if session is None:
            return
        if site and site != session.site:
            session.site = site
        if apply_page(session, path, page_type):
            _rediagnose(session, force=True)
            session.save()
            cache.delete(f"persona:{session_key}")  # bir sonraki GET yeni teşhisi hesaplar (yalnızca okur, yazmaz)


def _rediagnose(session, force=False):
    """Kanıt değişti → persona dağılımını yeniden hesapla; en olası persona değiştiyse (ya da güven belirgin
    oynadıysa) oturuma yaz. Böylece admin'deki 'persona' alanı yalnızca sayfa beacon'ında değil, SSS okuma /
    telefon / aramadan dönüş gibi olaylardan sonra da güncel kalır. Döner: yazılacak alanlar (boşsa değişiklik yok)."""
    probs = infer(session)
    best = max(probs, key=probs.get)
    moved = abs(probs[best] - float(session.persona_confidence or 0)) >= 0.05
    if not (force or best != session.assigned_persona or moved):
        return []
    session.persona_scores = probs
    fields = ["persona_scores"]
    if best != session.assigned_persona:
        session.update_persona(best, probs[best], "rule")
        fields += ["assigned_persona", "persona_confidence", "persona_method", "persona_updated_at",
                   "persona_switches", "previous_personas"]
    elif moved:
        session.persona_confidence = probs[best]
        fields.append("persona_confidence")
    return fields


def record_event(session_key, event_type, data=None, page_url="", page_type="", session=None):
    """session: toplu olaylarda çağıran bir kez okuyup aynı nesneyi verir (her olayda SELECT yapılmasın)."""
    data = data if isinstance(data, dict) else {}
    event_type = EVENT_ALIASES.get(event_type, event_type)
    if session is None:
        session = VisitorSession.objects.filter(session_key=session_key).first()
    if session is None:
        return
    valid = {c for c, _ in BehaviorEvent.EVENT_TYPES}
    if event_type not in valid:
        return
    # Sayfa türü: olayın bildirdiği ipucu, yoksa site + yoldan (kardeş siteler: /hizmetler/… → treatment)
    page_type = _page_type(session, page_url, page_type)
    BehaviorEvent.objects.create(session=session, event_type=event_type, data=data,
                                 page_url=(page_url or "")[:500], page_type=(page_type or "")[:30])
    _update_aggregates(session, event_type, data, page_type)
    _count_evidence(session, event_type, data, page_url, page_type)
    fields = _rediagnose(session)
    if fields:
        session.save(update_fields=fields)
    if event_type in CONVERSION_EVENTS:
        _record_conversion(session, CONVERSION_EVENTS[event_type])
    cache.delete(f"persona:{session_key}")


def _page_type(session, page_url, hint=""):
    from urllib.parse import urlparse

    from .pages import page_type_of

    if not page_url:
        return str(hint or "")[:30]
    try:   # ipucu da aynı sözlükten geçer: kardeş sitenin "pseo" / "other" ipucu yol kurallarıyla anlamlandırılır
        return page_type_of(getattr(session, "site", "dt"), urlparse(page_url).path or "/", hint)[:30]
    except Exception:  # noqa: BLE001
        return str(hint or "")[:30]


# İletişim tıklamaları → kanıt: (persona ağırlıkları, etiket, sayaçla zaten puanlanıyor mu?).
# whatsapp/phone/form/cta sayaçları behavior_scores'ta puanlanır → burada yalnızca kanıt günlüğüne yazılır (çift sayım
# olmasın); harita / e-posta için sayaç yok → puan burada eklenir. Konum (position) etiketi tamamlar; fiyat notundaki
# buton ayrıca fiyat sinyali verir (price_section_clicks sayacı, _update_aggregates).
CONTACT_SIGNALS = {
    "phone_click": ({PERSONA_READY: 1.0}, "Telefonu tıkladı", True),
    "whatsapp_click": ({PERSONA_READY: 2.0}, "WhatsApp'ı tıkladı", True),
    "form_start": ({PERSONA_READY: 1.5}, "Forma başladı", True),
    "form_submit": ({PERSONA_READY: 2.0}, "Form gönderdi", True),
    "cta_click": ({PERSONA_READY: 0.6}, "Çağrı butonunu tıkladı", True),
    "maps_click": ({PERSONA_READY: 1.0, PERSONA_URGENCY: 0.3}, "Yol tarifine baktı (harita)", False),
    "email_click": ({PERSONA_READY: 0.6, PERSONA_TRUST: 0.3}, "E-posta adresini tıkladı", False),
}


def _add_scores(session, sig):
    from .pages import _add

    return _add(session, sig, 1.0)


def _count_evidence(session, event_type, data, page_url="", page_type="", now=None, save=True):
    """Persona motorunun sayacı: sayfa süresi, SSS (açtı / kaç sn okudu), fiyat sorma, iletişim tıklamaları,
    aramadan dönüş, dil değişimi, numara kopyalama, sekmeye dönüş, yarım form, Calendly adımı… → kanıt günlüğü + skor.
    now: olayın zamanı (yeniden kurarken geçmiş zaman damgası); save=False: çağıran topluca kaydeder (rebuild)."""
    from urllib.parse import urlparse

    from .mindset import add_evidence, apply_faq
    from .pages import apply_dwell

    now = now or timezone.now()
    changed = False
    position = str(data.get("position") or "")
    if event_type == "faq_open":
        changed = apply_faq(session, data.get("q", ""), str(data.get("mind", "")))
    elif event_type == "faq_read":
        changed = apply_faq(session, data.get("q", ""), str(data.get("mind", "")), seconds=_num(data.get("seconds"), 600))
    elif event_type == "time_on_page" and page_url:
        changed = apply_dwell(session, urlparse(page_url).path or "/", _num(data.get("seconds"), 1800), page_type)
    elif event_type in CONTACT_SIGNALS:
        sig, label, counted = CONTACT_SIGNALS[event_type]
        sig, extra = dict(sig), {}
        if position == "price-note" and event_type in ("whatsapp_click", "phone_click"):
            sig[PERSONA_PRICE] = 0.8        # sayaçta: price_section_clicks
            label = "Fiyatını sordu (fiyat notu)"
        elif position:
            label = f"{label} ({position})"
        started = session.visit_started_at or now
        if (event_type != "cta_click" and (now - started).total_seconds() < 45
                and "seq:fast-contact" not in (session.pages_seen or [])):
            extra[PERSONA_URGENCY] = 0.5      # girişten 45 sn içinde aradı: acelesi var (ziyaret başına bir kez)
            session.pages_seen = [*(session.pages_seen or []), "seq:fast-contact"][-40:]
        add_evidence(session, "click", label, {**sig, **extra})
        _add_scores(session, extra if counted else {**sig, **extra})
        changed = True
    elif event_type == "contact_return":
        # Telefon / WhatsApp / harita uygulamasından siteye döndü: 8+ sn uzak kaldıysa büyük olasılıkla ulaştı
        away = _num(data.get("away_seconds"), 3600)
        likely = bool(data.get("likely_contacted")) or away >= 8
        kind = str(data.get("kind") or "iletişim")
        sig = {PERSONA_READY: 1.5 if likely else 0.5}
        add_evidence(session, "click", f"{kind} sonrası siteye döndü ({away} sn uzakta)", sig)
        _add_scores(session, sig)
        changed = True
    elif event_type == "language_switch":
        # Kendi dilinde okumak istiyor: anlamaya çalışan, dikkatli okuyan ziyaretçi
        lang = str(data.get("to") or data.get("lang") or "")
        sig = {PERSONA_TRUST: 0.3, PERSONA_SKEPTIC: 0.2}
        add_evidence(session, "click", f"Dil değiştirdi{f' → {lang}' if lang else ''}", sig)
        _add_scores(session, sig)
        changed = True
    elif event_type == "cert_click":
        add_evidence(session, "click", "Sertifika / garanti inceledi", {PERSONA_FEAR: 1.5, PERSONA_QUALITY: 0.5})
        changed = True
    elif event_type == "before_after":
        add_evidence(session, "view", "Önce-sonra fotoğraflarına baktı", {PERSONA_SHAME: 1.2})
        changed = True
    elif event_type == "video_play":
        add_evidence(session, "view", "Hasta videosu izledi", {PERSONA_TRUST: 0.6})
        changed = True
    elif event_type == "social_proof":
        add_evidence(session, "click", "Instagram'da hasta hikâyelerine baktı", {PERSONA_TRUST: 0.6})
        changed = True
    elif event_type == "section_time":
        canon = canonical_section(data.get("section", ""))
        secs = _num(data.get("seconds"), 1800)
        ptype = str(page_type or _page_type(session, page_url) or "")
        if canon in ("content", "blog") and ptype in ("blog", "blog_detail", "qa") and secs >= 60:
            # Hekim yazısının gövdesinde ≥ 60 sn: gerçekten okudu (başlığa bakıp çıkmadı) — kanıt arıyor, kaliteyi soruyor
            from urllib.parse import urlparse

            key = f"read:{(urlparse(page_url).path if page_url else '')[:50]}"
            seen = list(session.pages_seen or [])
            if key not in seen:
                session.pages_seen = [*seen, key][-40:]
                factor = min(secs / 120, 1.5)
                sig = {PERSONA_SKEPTIC: round(0.4 * factor, 3), PERSONA_QUALITY: round(0.3 * factor, 3)}
                add_evidence(session, "view", f"Hekim yazısını okudu ({secs} sn)", sig)
                _add_scores(session, sig)
                changed = True
        elif canon in SECTION_TIME_SIGNALS and secs >= 5:
            key = f"sect:{canon}"
            seen = list(session.pages_seen or [])
            if seen.count(key) < 2:   # ziyaret başına en fazla iki kez (sayfa başına bir bölüm)
                session.pages_seen = [*seen, key][-40:]
                base, name = SECTION_TIME_SIGNALS[canon]
                factor = min(secs / SECTION_TIME_FULL, 2.0)
                sig = {p: round(w * factor, 3) for p, w in base.items()}
                add_evidence(session, "view", f"{name} bölümünde {secs} sn", sig)
                _add_scores(session, sig)
                changed = True
    elif event_type == "click":
        # nav_click / ui_click / outbound_click / chatbot_*: nereye tıkladığı niyeti söyler
        from .intent import normalize
        from .mindset import score_content

        el = str(data.get("element") or "")
        label = re.sub(r"\s+", " ", str(data.get("label") or data.get("text") or "")).strip()[:100]
        href = str(data.get("href") or "")
        seen = list(session.pages_seen or [])
        if el in ("chatbot_open", "chatbot_toggle"):
            if "clk:chatbot" not in seen:
                session.pages_seen = [*seen, "clk:chatbot"][-40:]
                sig = {PERSONA_READY: 0.3, PERSONA_FEAR: 0.2}
                add_evidence(session, "click", "Canlı desteği / sohbeti açtı", sig)
                _add_scores(session, sig)
                changed = True
        elif el == "chatbot_message" or data.get("message") or data.get("q"):
            text = str(data.get("message") or data.get("q") or data.get("text") or "")[:160]
            sig = {PERSONA_READY: 0.8}
            for p, v in score_content(text).items():
                sig[p] = round(sig.get(p, 0) + min(1.0, v * 0.6), 2)
            add_evidence(session, "click", f"Sohbette sordu: {text[:60]}" if text else "Sohbette yazdı", sig)
            _add_scores(session, sig)
            changed = True
        elif el == "blog" or re.search(r"/(?:blog|soru-cevap|yazilar|articles|makale)/", href):
            # Hekim yazısına / soru-cevaba tıkladı (üç sitede de): kanıt arıyor — yazı başına bir kez
            key = f"clk:blog:{href[:50]}"
            if key not in seen:
                session.pages_seen = [*seen, key][-40:]
                sig = {PERSONA_SKEPTIC: 0.3, PERSONA_QUALITY: 0.1}
                add_evidence(session, "click", f"Hekim yazısına tıkladı: {label[:40]}" if label else "Hekim yazısına tıkladı", sig)
                _add_scores(session, sig)
                changed = True
        elif el == "outbound" and re.search(r"google\.[a-z.]+/(?:maps|search|local)|g\.page|maps\.app\.goo|goo\.gl/maps", href):
            if "clk:google" not in seen:
                session.pages_seen = [*seen, "clk:google"][-40:]
                sig = {PERSONA_SKEPTIC: 0.3, PERSONA_TRUST: 0.3}
                add_evidence(session, "click", "Google'da yorumlara / haritaya gitti — doğruluyor", sig)
                _add_scores(session, sig)
                changed = True
        elif label:
            key = f"clk:{normalize(label)[:40]}"
            if key not in seen:
                sc = score_content(label)
                if sc:
                    session.pages_seen = [*seen, key][-40:]
                    sig = {p: round(min(CLICK_LABEL_MAX, v * CLICK_LABEL_WEIGHT), 3) for p, v in sc.items()}
                    add_evidence(session, "click", f"'{label[:40]}' öğesine tıkladı", sig)
                    _add_scores(session, sig)
                    changed = True
    elif event_type == "text_copy":
        text = str(data.get("label") or "")
        if re.search(r"(?i)\b(sok|sk\.|cad|cd\.|mah|mh\.|no[:.]|apt|kat|sisli|şişli|osmanbey|istanbul|street|str\.|strasse)\b", text) \
                and "clk:address" not in (session.pages_seen or []):
            session.pages_seen = [*(session.pages_seen or []), "clk:address"][-40:]
            sig = {PERSONA_READY: 0.5}
            add_evidence(session, "click", "Adresi kopyaladı", sig)
            _add_scores(session, sig)
            changed = True
    elif event_type == "phone_copy":
        # Masaüstünde numarayı kopyalamak = aramak istemek (telefon tıklamasıyla aynı niyet)
        sig = {PERSONA_READY: 1.0}
        add_evidence(session, "click", f"Telefon numarasını kopyaladı{f' ({position})' if position else ''}", sig)
        _add_scores(session, sig)
        changed = True
    elif event_type == "tab_return":
        away = _num(data.get("away_seconds"), 86400)
        if away >= 20:   # başka sekmelerde (rakip / yorum / harita) dolaşıp geri geldi: karşılaştırıyor
            sig = {PERSONA_SKEPTIC: 0.2}
            add_evidence(session, "nav", f"Başka sekmeye gitti, geri döndü ({away} sn)", sig)
            _add_scores(session, sig)
            changed = True
    elif event_type == "form_abandon":
        field = str(data.get("field") or "")[:30]
        sig = {PERSONA_SKEPTIC: 0.3}
        add_evidence(session, "click", f"Formu yarıda bıraktı{f' (son alan: {field})' if field else ''}", sig)
        _add_scores(session, sig)
        changed = True
    elif event_type == "booking_step":
        step = str(data.get("step") or "")[:40]
        label, sig = {"event_scheduled": ("Online randevu aldı (Calendly)", {PERSONA_READY: 2.5}),
                      "date_and_time_selected": ("Randevu takviminde saat seçti", {PERSONA_READY: 1.0}),
                      }.get(step, ("Randevu takvimine baktı", {PERSONA_READY: 0.5}))
        key = f"booking:{'scheduled' if step == 'event_scheduled' else 'selected' if step == 'date_and_time_selected' else 'seen'}"
        if key not in (session.pages_seen or []):   # her adım ziyaret başına bir kez puanlanır
            session.pages_seen = [*(session.pages_seen or []), key][-40:]
            add_evidence(session, "click", label, sig)
            _add_scores(session, sig)
            changed = True
    if changed and save:
        session.save(update_fields=["page_scores", "pages_seen", "evidence"])
    return changed


def _num(v, cap=3600):
    try:
        return max(0, min(int(float(v)), cap))
    except (TypeError, ValueError):
        return 0


def _update_aggregates(s, event_type, data, page_type, save=True):
    fields = {"last_seen"}

    def inc(field, by=1):
        setattr(s, field, getattr(s, field) + by)
        fields.add(field)

    if event_type == "scroll":
        d = _num(data.get("depth"), 100)
        s.avg_scroll_depth = (s.avg_scroll_depth + d) / 2 if s.avg_scroll_depth else d
        s.max_scroll_depth = max(s.max_scroll_depth, d)
        fields |= {"avg_scroll_depth", "max_scroll_depth"}
    elif event_type == "time_on_page":
        inc("total_time_spent_sec", _num(data.get("seconds"), 1800))
        # tracker.js sayfa süresini segment segment yollar (sekme her arka plana geçtiğinde bir tane);
        # sayfa görüntüleme yalnızca ilk segmentte sayılır, yoksa her sekme değişimi yeni ziyaret gibi görünür
        if _num(data.get("segment"), 10_000) == 0:
            inc("total_page_views")
            if page_type in ("blog_detail", "blog"):
                inc("blog_reads")
    elif event_type in ("section_view", "section_time"):
        section = canonical_section(data.get("section", ""))
        time_field, count_field = SECTION_FIELDS.get(section, (None, None))
        if event_type == "section_time" and time_field:
            inc(time_field, _num(data.get("seconds"), 600))
        elif event_type == "section_view" and count_field:
            inc(count_field)
    elif event_type == "price_hover":
        inc("price_section_clicks")
    elif event_type == "gallery_view":
        inc("before_after_views" if data.get("section") == "before_after" else "gallery_views")
    elif event_type == "before_after":
        inc("before_after_views")
        inc("before_after_time", _num(data.get("seconds"), 600))
    elif event_type == "cert_click":
        inc("certification_clicks")
    elif event_type == "whatsapp_click":
        inc("whatsapp_clicks")
        if data.get("position") == "price-note":  # "Fiyatımı WhatsApp'tan sor" — gerçek fiyat niyeti
            inc("price_section_clicks")
    elif event_type == "phone_click":
        inc("phone_clicks")
        if data.get("position") == "price-note":
            inc("price_section_clicks")
    elif event_type == "cta_click":
        inc("cta_clicks")
    elif event_type == "form_start":
        inc("form_starts")
    elif event_type == "form_submit":
        inc("form_submits")
    elif event_type == "faq_open":
        inc("faq_interactions")
    elif event_type == "review_read":
        inc("review_section_time", _num(data.get("seconds"), 600))
    elif event_type == "video_play":
        inc("video_plays")
    elif event_type == "social_proof":  # Instagram'da hasta hikâyelerine baktı — yorum okumak gibi güven sinyali
        inc("testimonial_reads")
    elif event_type == "video_time":
        inc("video_watch_time", _num(data.get("seconds"), 1800))
    elif event_type == "urgency_cta":
        inc("urgency_keyword_hits")
    elif event_type == "bounce":
        inc("bounce_count")
        s.last_persona_at_exit = s.shown_persona
        fields.add("last_persona_at_exit")
    if save:
        s.save(update_fields=list(fields))


def _record_conversion(session, conversion_type):
    now = timezone.now()
    if not session.converted:
        session.converted = True
        session.converted_at = now
        session.save(update_fields=["converted", "converted_at"])
    exposure = PersonaExposure.objects.filter(session=session).order_by("-created_at").first()
    if exposure and not exposure.converted:
        exposure.converted = True
        exposure.conversion_type = conversion_type
        exposure.converted_at = now
        exposure.save(update_fields=["converted", "conversion_type", "converted_at"])
        bandit.record_conversion(exposure.segment, exposure.persona)


# ══ Helpers ═══════════════════════════════════════════════════════════════════
def _detect_device(request):
    ua = request.META.get("HTTP_USER_AGENT", "").lower()
    if "ipad" in ua or "tablet" in ua:
        return "tablet"
    if "mobile" in ua or "android" in ua or "iphone" in ua:
        return "mobile"
    return "desktop"


def _detect_referral(request):
    ref = request.META.get("HTTP_REFERER", "").lower()
    if request.GET.get("gclid"):
        return "google_ads"
    if request.GET.get("fbclid"):
        return "meta_ads"
    if not ref:
        return "direct"
    if "google" in ref:
        return "google_organic"
    if "bing" in ref:
        return "bing_organic"
    if "facebook" in ref or "instagram" in ref:
        return "social"
    return "referral"
