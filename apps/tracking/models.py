"""
apps/tracking/models.py

Modüler tracking sistemi.
Google Ads (gclid) olabilir de olmayabilir de.
Meta Ads (fbclid) olabilir de olmayabilir de.
Organic, Direct, Referral hepsi takip edilir.

Temel mantık:
  Visitor → Session → Events → Conversion (opsiyonel)

Her şey VisitorSession üzerinden geçer.
"""
import uuid
from django.db import models
from django.utils import timezone


# ── Traffic Source ────────────────────────────────────────────────────────────

class TrafficSource:
    """UTM ve ad platform parametrelerinden trafik kaynağı tespiti."""
    GOOGLE_ADS    = "google_ads"
    META_ADS      = "meta_ads"
    GOOGLE_ORG    = "google_organic"
    BING_ORG      = "bing_organic"
    SOCIAL        = "social"
    REFERRAL      = "referral"
    DIRECT        = "direct"
    EMAIL         = "email"
    WHATSAPP      = "whatsapp_direct"
    UNKNOWN       = "unknown"

    CHOICES = [
        (GOOGLE_ADS,  "Google Ads"),
        (META_ADS,    "Meta Ads (FB/IG)"),
        (GOOGLE_ORG,  "Google Organic"),
        (BING_ORG,    "Bing Organic"),
        (SOCIAL,      "Social Media"),
        (REFERRAL,    "Referral"),
        (DIRECT,      "Direct"),
        (EMAIL,       "Email"),
        (WHATSAPP,    "WhatsApp Direct"),
        (UNKNOWN,     "Unknown"),
    ]


# ── VisitorSession ─────────────────────────────────────────────────────────────

class VisitorSession(models.Model):
    """
    Her ziyaretçi = 1 session.
    Session key cookie'den veya fingerprint'ten gelir.
    Tüm tracking bu model üzerinden döner.
    """
    id             = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session_key    = models.CharField(max_length=64, unique=True, db_index=True)
    visitor_id     = models.CharField(max_length=40, blank=True, db_index=True)  # dt_vid — kalıcı ziyaretçi
    site           = models.CharField(max_length=12, default="dt", db_index=True,
                                      help_text="Hangi site: dt = dentaltourism.tr, drd = drdevrim.com, dbs = devrimbirikensipahi.com.tr")
    created_at     = models.DateTimeField(auto_now_add=True)
    last_seen      = models.DateTimeField(auto_now=True)
    # Bot bayrağı: "" = insan; "datacenter" (IP kuruluşu bulut/VPS, hiç dokunmadı), "webdriver" (otomasyon). Bkz. bots.py.
    bot_reason     = models.CharField(max_length=20, blank=True, default="", db_index=True)
    engaged_at     = models.DateTimeField(null=True, blank=True, help_text="İlk insan hareketi (parmak/fare/klavye/tekerlek)")

    # ── Trafik kaynağı ──
    traffic_source = models.CharField(max_length=30, choices=TrafficSource.CHOICES, default=TrafficSource.UNKNOWN)
    landing_page   = models.CharField(max_length=500, blank=True)
    referrer_url   = models.CharField(max_length=1000, blank=True)

    # ── Google Ads ── (opsiyonel — gclid yoksa null)
    gclid          = models.CharField(max_length=255, null=True, blank=True, db_index=True)
    google_campaign = models.CharField(max_length=255, blank=True)
    google_adgroup  = models.CharField(max_length=255, blank=True)
    google_keyword  = models.CharField(max_length=255, blank=True)
    google_matchtype = models.CharField(max_length=20, blank=True)
    google_network  = models.CharField(max_length=20, blank=True)

    # ── Meta Ads ── (opsiyonel — fbclid yoksa null)
    fbclid         = models.CharField(max_length=255, null=True, blank=True, db_index=True)
    fb_campaign    = models.CharField(max_length=255, blank=True)
    fb_adset       = models.CharField(max_length=255, blank=True)
    fb_ad          = models.CharField(max_length=255, blank=True)
    fb_placement   = models.CharField(max_length=100, blank=True)

    # ── UTM parametreleri ── (herhangi bir kaynaktan gelebilir)
    utm_source   = models.CharField(max_length=255, blank=True)
    utm_medium   = models.CharField(max_length=255, blank=True)
    utm_campaign = models.CharField(max_length=255, blank=True)
    utm_content  = models.CharField(max_length=255, blank=True)
    utm_term     = models.CharField(max_length=255, blank=True)

    # ── Cihaz & teknik bilgi ──
    ip_hash        = models.CharField(max_length=64, blank=True)   # SHA256 - GDPR
    ip_country     = models.CharField(max_length=5, blank=True)    # TR, DE, NL...
    ip_city        = models.CharField(max_length=100, blank=True)
    # ipinfo.io zenginleştirmesi (IPINFO_TOKEN .env) — iletişim tıklamalarında "nereden" bilgisi
    ip_address     = models.GenericIPAddressField(null=True, blank=True)
    ip_region      = models.CharField(max_length=100, blank=True)
    ip_postal      = models.CharField(max_length=20, blank=True)
    ip_org         = models.CharField(max_length=200, blank=True, help_text="İnternet sağlayıcısı / kurum (ASN)")
    ip_timezone    = models.CharField(max_length=50, blank=True)
    ip_loc         = models.CharField(max_length=40, blank=True, help_text="enlem,boylam (yaklaşık)")
    geo_source     = models.CharField(max_length=20, blank=True)
    user_agent     = models.TextField(blank=True)
    device_type    = models.CharField(max_length=20, blank=True)   # desktop/mobile/tablet
    device_brand   = models.CharField(max_length=50, blank=True)   # Apple, Samsung...
    device_model   = models.CharField(max_length=50, blank=True)   # iPhone 15, Galaxy S24...
    os_name        = models.CharField(max_length=30, blank=True)   # iOS, Android, Windows
    os_version     = models.CharField(max_length=20, blank=True)
    browser_name   = models.CharField(max_length=30, blank=True)
    browser_version = models.CharField(max_length=20, blank=True)
    screen_width   = models.PositiveSmallIntegerField(null=True, blank=True)
    screen_height  = models.PositiveSmallIntegerField(null=True, blank=True)
    language_code  = models.CharField(max_length=10, blank=True)
    timezone_name  = models.CharField(max_length=50, blank=True)

    # ── Davranış metrikleri ──
    page_views          = models.PositiveIntegerField(default=0)
    total_time_sec      = models.PositiveIntegerField(default=0)
    avg_scroll_depth    = models.FloatField(default=0.0)
    session_count       = models.PositiveIntegerField(default=1)  # kaç kez döndü

    # ── Conversion sinyalleri ──
    whatsapp_clicks     = models.PositiveIntegerField(default=0)
    phone_clicks        = models.PositiveIntegerField(default=0)
    form_starts         = models.PositiveIntegerField(default=0)
    form_submits        = models.PositiveIntegerField(default=0)
    cta_clicks          = models.PositiveIntegerField(default=0)
    video_plays         = models.PositiveIntegerField(default=0)
    map_clicks          = models.PositiveIntegerField(default=0)

    # ── WhatsApp eşleştirme ──
    # Kullanıcı WA butonuna bastıktan sonra WA'dan mesaj atarsa eşleştirme
    whatsapp_clicked_at  = models.DateTimeField(null=True, blank=True)
    whatsapp_matched     = models.BooleanField(default=False)
    whatsapp_match_phone = models.CharField(max_length=30, blank=True)
    whatsapp_match_time  = models.DateTimeField(null=True, blank=True)

    # ── Persona ──
    assigned_persona   = models.CharField(max_length=30, blank=True)
    persona_confidence = models.FloatField(default=0.0)

    # ── Conversion durumu ──
    is_lead       = models.BooleanField(default=False)  # Form doldurdu / WA yazdı
    is_converted  = models.BooleanField(default=False)  # Hasta oldu
    is_qualified  = models.BooleanField(default=False)  # Uygun hasta
    lead_at       = models.DateTimeField(null=True, blank=True)
    converted_at  = models.DateTimeField(null=True, blank=True)

    # ── Notlar ──
    notes = models.TextField(blank=True)  # Admin manuel not

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["gclid"]),
            models.Index(fields=["fbclid"]),
            models.Index(fields=["traffic_source"]),
            models.Index(fields=["created_at"]),
            models.Index(fields=["ip_country"]),
            models.Index(fields=["is_lead"]),
            models.Index(fields=["whatsapp_clicked_at"]),
        ]

    def __str__(self):
        src = self.traffic_source
        country = f" [{self.ip_country}]" if self.ip_country else ""
        return f"{self.session_key[:12]}... | {src}{country} | {self.created_at.strftime('%d.%m %H:%M')}"

    @property
    def has_paid_source(self):
        return self.gclid or self.fbclid

    @property
    def conversion_intent_score(self):
        """0-100 arası intent skoru — admin'de gösterilir."""
        score = 0
        score += min(self.whatsapp_clicks * 25, 50)
        score += min(self.phone_clicks * 5, 10)  # telefon hattı yanıtlanmıyor: niyet var, iletişim yok
        score += min(self.form_submits * 30, 60)
        score += min(self.cta_clicks * 5, 20)
        score += min(self.video_plays * 5, 10)
        if self.total_time_sec > 120: score += 10
        if self.avg_scroll_depth > 70: score += 10
        if self.session_count > 1: score += 10
        return min(score, 100)

    @property
    def tz_country(self):
        """Tarayıcı saat diliminden ülke (timezone_name, tracker.js gönderir)."""
        from .geo import tz_country

        return tz_country(self.timezone_name)

    @property
    def via_proxy(self):
        """IP ülkesi tarayıcı saat dilimiyle çelişiyor → proxy / VPN (ör. Zscaler) arkasında."""
        tc = self.tz_country
        return bool(tc and self.ip_country and tc != self.ip_country)

    @property
    def real_country(self):
        return self.tz_country if self.via_proxy else self.ip_country

    def mark_lead(self):
        if not self.is_lead:
            self.is_lead = True
            self.lead_at = timezone.now()
            self.save(update_fields=["is_lead", "lead_at"])

    def mark_converted(self):
        self.is_converted = True
        self.converted_at = timezone.now()
        self.save(update_fields=["is_converted", "converted_at"])


# ── PageView ──────────────────────────────────────────────────────────────────

class PageView(models.Model):
    """Her sayfa görüntülemesi."""
    session    = models.ForeignKey(VisitorSession, on_delete=models.CASCADE, related_name="pageviews")
    url        = models.CharField(max_length=500)
    title      = models.CharField(max_length=300, blank=True)
    referrer   = models.CharField(max_length=500, blank=True)
    page_type  = models.CharField(max_length=40, blank=True, db_index=True,
                                  help_text="Üç sitede ortak anlam: home, pseo-area, treatment, price, package, guide, doctor, clinic, contact, qa, blog, redirect …")
    timestamp  = models.DateTimeField(auto_now_add=True)
    time_on_page_sec = models.PositiveIntegerField(default=0)
    scroll_depth     = models.FloatField(default=0.0)
    is_exit          = models.BooleanField(default=False)

    class Meta:
        ordering = ["-timestamp"]
        indexes = [models.Index(fields=["session", "timestamp"])]

    def __str__(self):
        return f"{self.url} @ {self.timestamp.strftime('%H:%M:%S')}"


# ── TrackingEvent ─────────────────────────────────────────────────────────────

class TrackingEvent(models.Model):
    """
    Kullanıcının yaptığı her eylem.
    Frontend JS → /api/tracking/event/ → buraya yazılır.
    """
    # Event tipleri
    WHATSAPP_CLICK   = "whatsapp_click"
    PHONE_CLICK      = "phone_click"
    MAPS_CLICK       = "maps_click"
    CTA_CLICK        = "cta_click"
    FORM_START       = "form_start"
    FORM_SUBMIT      = "form_submit"
    VIDEO_PLAY       = "video_play"
    VIDEO_PROGRESS   = "video_progress"
    SCROLL_DEPTH     = "scroll_depth"
    TIME_ON_PAGE     = "time_on_page"
    SECTION_VIEW     = "section_view"
    INSTAGRAM_CLICK  = "instagram_click"
    YOUTUBE_CLICK    = "youtube_click"
    BEFORE_AFTER     = "before_after_interact"
    CHATBOT_OPEN     = "chatbot_open"
    CHATBOT_MSG      = "chatbot_message"
    LANG_SWITCH      = "language_switch"
    REVIEW_READ      = "review_read"
    EMAIL_CLICK      = "email_click"
    NAV_CLICK        = "nav_click"     # iç gezinme (tedavi kartı, semt çipi …) — CTA değil
    CONTACT_RETURN   = "contact_return"  # telefon / WhatsApp / harita tıklamasından sonra siteye dönüş (kaç sn uzak kaldı)
    # 2026-11-18: davranışın "nedeni" için eklenen olaylar
    SECTION_TIME     = "section_time"    # bölümde geçen süre (çıkışta)
    ENGAGED          = "engaged"         # ilk insan hareketi (parmak / fare / klavye / tekerlek) — bot ayrımı
    UI_CLICK         = "ui_click"        # menü, sekme, slayt oku, dil açılır listesi… (href'siz buton / # bağlantı)
    OUTBOUND_CLICK   = "outbound_click"  # başka bir siteye giden bağlantı (Google yorumları vb.)
    GALLERY_VIEW     = "gallery_view"    # galeri fotoğrafına dokundu / büyüttü
    PHONE_COPY       = "phone_copy"      # telefon numarasını kopyaladı (masaüstünde aramanın karşılığı)
    TEXT_COPY        = "text_copy"       # adres / metin kopyaladı
    TAB_RETURN       = "tab_return"      # başka sekmeye gitti, 20+ sn sonra geri geldi (karşılaştırma yapıyor)
    EXIT_INTENT      = "exit_intent"     # fare pencereyi üstten terk etti (masaüstü)
    FORM_ABANDON     = "form_abandon"    # forma başladı, göndermeden çıktı (son alan)
    BOOKING_STEP     = "booking_step"    # Calendly adımı (takvime baktı / saat seçti / randevu aldı)
    JS_ERROR         = "js_error"        # sayfada JS hatası (bozuk buton = kayıp hasta)
    RAGE_CLICK       = "rage_click"      # aynı yere 1 sn içinde 3+ tıklama (çalışmayan öğe)
    CONSENT          = "consent"         # çerez onayı (kabul / ret)
    BOUNCE           = "bounce"          # 10 sn altı, kaydırmasız çıkış

    EVENT_CHOICES = [
        (WHATSAPP_CLICK,  "WhatsApp Click"),
        (PHONE_CLICK,     "Phone Click"),
        (MAPS_CLICK,      "Maps Click"),
        (CTA_CLICK,       "CTA Click"),
        (FORM_START,      "Form Start"),
        (FORM_SUBMIT,     "Form Submit"),
        (VIDEO_PLAY,      "Video Play"),
        (VIDEO_PROGRESS,  "Video Progress"),
        (SCROLL_DEPTH,    "Scroll Depth"),
        (TIME_ON_PAGE,    "Time on Page"),
        (SECTION_VIEW,    "Section View"),
        (INSTAGRAM_CLICK, "Instagram Click"),
        (YOUTUBE_CLICK,   "YouTube Click"),
        (BEFORE_AFTER,    "Before/After Interact"),
        (CHATBOT_OPEN,    "Chatbot Open"),
        (CHATBOT_MSG,     "Chatbot Message"),
        (LANG_SWITCH,     "Language Switch"),
        (REVIEW_READ,     "Review Read"),
        (EMAIL_CLICK,     "E-mail Click"),
        (NAV_CLICK,       "Navigation Click"),
        (CONTACT_RETURN,  "Contact Return"),
        (SECTION_TIME,    "Section Time"), (ENGAGED, "Engaged"), (UI_CLICK, "UI Click"), (OUTBOUND_CLICK, "Outbound Click"),
        (GALLERY_VIEW,    "Gallery View"), (PHONE_COPY, "Phone Copied"), (TEXT_COPY, "Text Copied"),
        (TAB_RETURN,      "Tab Return"), (EXIT_INTENT, "Exit Intent"), (FORM_ABANDON, "Form Abandon"),
        (BOOKING_STEP,    "Booking Step"), (JS_ERROR, "JS Error"), (RAGE_CLICK, "Rage Click"), (CONSENT, "Consent"),
        (BOUNCE,          "Bounce"),
    ]

    session    = models.ForeignKey(VisitorSession, on_delete=models.CASCADE, related_name="events")
    event_type = models.CharField(max_length=30, choices=EVENT_CHOICES)
    timestamp  = models.DateTimeField(auto_now_add=True)
    page_url   = models.CharField(max_length=500, blank=True)
    data       = models.JSONField(default=dict)
    # Tıklama anının bağlamı (iletişim tıklamaları için): hangi buton, sayfanın neresi, o anki persona / aşama / dil
    label      = models.CharField(max_length=120, blank=True, help_text="Buton metni")
    position   = models.CharField(max_length=60, blank=True, help_text="navbar / hero / footer / stage-dock / wa-float…")
    persona    = models.CharField(max_length=20, blank=True)
    stage      = models.CharField(max_length=20, blank=True)
    language   = models.CharField(max_length=10, blank=True)
    # Persona motorunun tıklama anındaki teşhisi: "bu kişinin aklında şu an ne var?"
    mind       = models.CharField(max_length=20, blank=True, db_index=True,
                                  help_text="Tıklama anında en olası persona (fiyat / lüks / kalite / korku / şüphe …)")
    mindset    = models.JSONField(default=dict, blank=True, help_text="Olasılıklar + nedenleri (sayfa, SSS, tıklama)")

    class Meta:
        ordering = ["-timestamp"]
        indexes = [
            models.Index(fields=["session", "event_type"]),
            models.Index(fields=["event_type", "timestamp"]),
        ]

    def __str__(self):
        return f"{self.event_type} | {self.timestamp.strftime('%H:%M:%S')}"


CONTACT_EVENTS = (TrackingEvent.PHONE_CLICK, TrackingEvent.WHATSAPP_CLICK, TrackingEvent.FORM_SUBMIT,
                  TrackingEvent.CONTACT_RETURN,  # dönüş olayı iletişim listesinde tıklamanın hemen altında görünür
                  TrackingEvent.PHONE_COPY, TrackingEvent.BOOKING_STEP)

# "Gerçek ziyaretçi" tanımı — TEK YER: JS beacon'ı göndermiş (page_views>0) ve bot bayrağı olmayan oturum.
# Admin KPI'ları, HumanFilter, /api/tracking/dashboard/ ve persona panosu bunu kullanır (bkz. bots.py).
HUMAN_Q = models.Q(page_views__gt=0, bot_reason="")


class ContactClickManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(event_type__in=CONTACT_EVENTS).select_related("session")


class ContactClick(TrackingEvent):
    """Admin görünümü: telefon / WhatsApp / form — kim, ne zaman, hangi cihazla, nereden."""
    objects = ContactClickManager()

    class Meta:
        proxy = True
        ordering = ["-timestamp"]
        verbose_name = "İletişim tıklaması"
        verbose_name_plural = "📞 İletişim tıklamaları (WhatsApp / form / telefon denemesi)"


SOCIAL_EVENTS = (TrackingEvent.INSTAGRAM_CLICK, TrackingEvent.MAPS_CLICK, TrackingEvent.EMAIL_CLICK,
                 TrackingEvent.YOUTUBE_CLICK)


class SocialClickManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(event_type__in=SOCIAL_EVENTS).select_related("session")


class SocialClick(TrackingEvent):
    """Admin görünümü: Instagram / YouTube / yol tarifi / e-posta — iletişim değil, ilgi ve güven sinyali."""
    objects = SocialClickManager()

    class Meta:
        proxy = True
        ordering = ["-timestamp"]
        verbose_name = "Sosyal / yol tarifi tıklaması"
        verbose_name_plural = "🔗 Sosyal / yol tarifi / e-posta tıklamaları"


# ── Lead ──────────────────────────────────────────────────────────────────────

class Lead(models.Model):
    """
    Form dolduran, WA yazan veya telefon eden her potansiyel hasta.
    """
    SOURCE_FORM      = "form"
    SOURCE_WHATSAPP  = "whatsapp"
    SOURCE_PHONE     = "phone"
    SOURCE_CHATBOT   = "chatbot"
    SOURCE_CALLME    = "callme"    # "beni ara" formu (devrimbirikensipahi CallMeLead)
    SOURCE_BOOKING   = "booking"   # randevu formu
    SOURCE_CHOICES   = [
        (SOURCE_FORM,     "Contact Form"),
        (SOURCE_WHATSAPP, "WhatsApp"),
        (SOURCE_PHONE,    "Phone Call"),
        (SOURCE_CHATBOT,  "AI Chatbot"),
        (SOURCE_CALLME,   "Call-me Form"),
        (SOURCE_BOOKING,  "Booking Form"),
    ]
    EXTERNAL_SOURCES = (SOURCE_FORM, SOURCE_CHATBOT, SOURCE_CALLME, SOURCE_BOOKING)  # /api/t/lead/ kabul eder

    STATUS_NEW       = "new"
    STATUS_CONTACTED = "contacted"
    STATUS_QUALIFIED = "qualified"
    STATUS_BOOKED    = "booked"
    STATUS_TREATED   = "treated"
    STATUS_LOST      = "lost"
    STATUS_CHOICES   = [
        (STATUS_NEW,       "New"),
        (STATUS_CONTACTED, "Contacted"),
        (STATUS_QUALIFIED, "Qualified"),
        (STATUS_BOOKED,    "Appointment Booked"),
        (STATUS_TREATED,   "Treated / Converted"),
        (STATUS_LOST,      "Lost"),
    ]

    session      = models.ForeignKey(VisitorSession, on_delete=models.SET_NULL, null=True, blank=True, related_name="leads")
    clinic       = models.ForeignKey("clinics.Clinic", on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name="leads", help_text="Lead'in yönlendirildiği klinik")
    treatment    = models.ForeignKey("treatments.Treatment", on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name="leads")
    persona      = models.CharField(max_length=20, blank=True)
    mind         = models.CharField(max_length=20, blank=True, db_index=True,
                                    help_text="Form gönderildiğinde persona motorunun teşhisi (aklındaki)")
    mindset      = models.JSONField(default=dict, blank=True)
    source       = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    status       = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW)
    # Hangi sitenin formu: dt = dentaltourism.tr, drd = drdevrim.com, dbs = devrimbirikensipahi.com.tr (/api/t/lead/)
    site         = models.CharField(max_length=12, default="dt", db_index=True)
    external_id  = models.CharField(max_length=60, blank=True, db_index=True,
                                    help_text="Kardeş sitenin kendi kayıt kimliği (sunucudan sunucuya aktarımda tekrar önleme)")

    # İletişim bilgileri
    name         = models.CharField(max_length=200, blank=True)
    phone        = models.CharField(max_length=30, blank=True)
    email        = models.EmailField(blank=True)
    message      = models.TextField(blank=True)

    # Sayfa bilgisi
    page         = models.CharField(max_length=500, blank=True)
    language     = models.CharField(max_length=10, blank=True)

    # Traffic source (session'dan kopyalanır — session silinse bile kalır)
    traffic_source = models.CharField(max_length=30, blank=True)
    gclid          = models.CharField(max_length=255, blank=True)
    fbclid         = models.CharField(max_length=255, blank=True)
    utm_campaign   = models.CharField(max_length=255, blank=True)
    utm_source     = models.CharField(max_length=255, blank=True)

    # Cihaz (session'dan kopyalanır)
    device_type    = models.CharField(max_length=20, blank=True)
    ip_country     = models.CharField(max_length=5, blank=True)
    ip_city        = models.CharField(max_length=100, blank=True)

    # Zaman
    created_at     = models.DateTimeField(auto_now_add=True)
    contacted_at   = models.DateTimeField(null=True, blank=True)
    qualified_at   = models.DateTimeField(null=True, blank=True)
    booked_at      = models.DateTimeField(null=True, blank=True)
    treated_at     = models.DateTimeField(null=True, blank=True)

    # Conversion değeri
    conversion_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    currency         = models.CharField(max_length=5, default="EUR")

    # WhatsApp eşleştirme
    whatsapp_matched = models.BooleanField(default=False)
    whatsapp_match_confidence = models.FloatField(default=0.0)  # 0-1

    # Admin notları
    notes          = models.TextField(blank=True)
    assigned_to    = models.CharField(max_length=100, blank=True)  # Hangi staff

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["source"]),
            models.Index(fields=["created_at"]),
            models.Index(fields=["gclid"]),
            models.Index(fields=["phone"]),
        ]

    def __str__(self):
        name = self.name or "Anonymous"
        return f"{name} | {self.source} | {self.status} | {self.created_at.strftime('%d.%m.%Y %H:%M')}"

    def mark_qualified(self):
        self.status = self.STATUS_QUALIFIED
        self.qualified_at = timezone.now()
        self.save(update_fields=["status", "qualified_at"])
        if self.session:
            self.session.is_qualified = True
            self.session.save(update_fields=["is_qualified"])


# ── WhatsAppMatch ─────────────────────────────────────────────────────────────

class WhatsAppMatch(models.Model):
    """
    Kullanıcı WA butonuna bastıktan sonra WA'dan mesaj attığında
    session ile eşleştirme yapılır.

    Eşleştirme mantığı:
    - Kullanıcı WA butonuna bastı → whatsapp_clicked_at kayıt
    - Max 30 dakika içinde WA'dan mesaj geldi → eşleştir
    - Telefon numarası + zaman penceresi kullanılır
    """
    session         = models.ForeignKey(VisitorSession, on_delete=models.SET_NULL, null=True, blank=True)
    lead            = models.ForeignKey(Lead, on_delete=models.SET_NULL, null=True, blank=True)

    wa_phone        = models.CharField(max_length=30)      # WA'dan gelen numara
    wa_message      = models.TextField(blank=True)          # İlk mesaj
    wa_received_at  = models.DateTimeField()

    button_clicked_at = models.DateTimeField(null=True, blank=True)  # Session'daki click zamanı
    time_diff_seconds = models.IntegerField(null=True, blank=True)   # Fark (saniye)

    match_confidence = models.FloatField(default=0.0)  # 0-1
    is_manual        = models.BooleanField(default=False)  # Manuel eşleştirme mi?
    matched_at       = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-wa_received_at"]

    def __str__(self):
        conf = f"{self.match_confidence:.0%}"
        return f"WA: {self.wa_phone} → Session: {self.session_id} [{conf}]"


# ── AdConversion ─────────────────────────────────────────────────────────────

class AdConversion(models.Model):
    """
    Google Ads veya Meta Ads'e gönderilecek conversion event.
    Lead qualified/converted olduğunda oluşturulur.
    """
    PLATFORM_GOOGLE = "google"
    PLATFORM_META   = "meta"
    PLATFORM_CHOICES = [
        (PLATFORM_GOOGLE, "Google Ads"),
        (PLATFORM_META,   "Meta Ads"),
    ]

    STATUS_PENDING = "pending"
    STATUS_SENT    = "sent"
    STATUS_FAILED  = "failed"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_SENT,    "Sent"),
        (STATUS_FAILED,  "Failed"),
    ]

    lead            = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name="ad_conversions")
    platform        = models.CharField(max_length=10, choices=PLATFORM_CHOICES)
    conversion_name = models.CharField(max_length=100)  # "lead", "qualified_lead", "booking"
    conversion_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    currency        = models.CharField(max_length=5, default="EUR")

    # Platform-specific IDs
    gclid           = models.CharField(max_length=255, blank=True)
    fbclid          = models.CharField(max_length=255, blank=True)
    event_id        = models.CharField(max_length=255, blank=True)  # Meta dedup

    status          = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_PENDING)
    sent_at         = models.DateTimeField(null=True, blank=True)
    error_message   = models.TextField(blank=True)
    created_at      = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.platform} | {self.conversion_name} | {self.status}"


# ── Tarama bütçesi ────────────────────────────────────────────────────────────

class CrawlHit(models.Model):
    """Botların sunucu isteği sayacı: (site, gün, bot, doğrulama, durum kodu, yol) başına bir satır.
    Kaynak: kardeş sitenin arka ucu → POST /api/t/crawl/ (apps/tracking/crawl.py). IP saklanmaz."""
    VERIFIED = [("y", "IP doğrulandı"), ("n", "Sahte (IP aralık dışında)"), ("-", "Doğrulama yok")]

    site       = models.CharField(max_length=12, db_index=True)
    day        = models.DateField(db_index=True)
    bot        = models.CharField(max_length=24)
    group      = models.CharField(max_length=10, db_index=True)   # google / bing / yandex / yz / seo / sosyal / diger
    verified   = models.CharField(max_length=1, choices=VERIFIED, default="-")
    status     = models.PositiveSmallIntegerField()
    kind       = models.CharField(max_length=8, default="sayfa")  # sayfa / statik / dosya / diger
    path       = models.CharField(max_length=300)                 # sorgu dizgisi dahil
    hits       = models.PositiveIntegerField(default=0)
    ms_total   = models.PositiveBigIntegerField(default=0)        # sunucu yanıt süresi toplamı (ms)
    first_seen = models.DateTimeField()
    last_seen  = models.DateTimeField()

    class Meta:
        verbose_name = "Tarama isteği (bot)"
        verbose_name_plural = "Tarama bütçesi (bot istekleri)"
        ordering = ["-day", "-hits"]
        constraints = [models.UniqueConstraint(fields=["site", "day", "bot", "verified", "status", "path"],
                                               name="crawlhit_tekil")]
        indexes = [models.Index(fields=["site", "group", "day"], name="crawlhit_site_grup_gun")]

    def __str__(self):
        return f"{self.site} {self.day} {self.bot} {self.status} {self.path} ×{self.hits}"
