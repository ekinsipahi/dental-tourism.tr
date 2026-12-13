"""
reklam_raporu — Google Ads'ten gelen ziyaretçi ne yaptı? SALT-OKUNUR rapor.

    manage.py reklam_raporu                    # dbs, son 7 gün
    manage.py reklam_raporu --days 30 --site dbs --tiklama 60

Kaynak: reklam tıklamasıyla açılan oturumlar (gclid ya da son URL ekindeki utm_source=google&utm_medium=cpc).
Kampanya = utm_campaign, reklam grubu = utm_content, kelime = utm_term ({keyword}), eşleme = matchtype.
"Arama denemesi" = telefon butonuna basış (aramanın yapıldığı sitede bilinemez; "döndü" = sekmeye geri geliş süresi).
"Hasta" = İletişim tıklamaları listesinden "Hasta kaydı aç" ile açılan kayıt; "tedavi" = durumu Treated olan kayıt.
"""
from collections import defaultdict
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.tracking.models import CONTACT_EVENTS, HUMAN_Q, Lead, TrackingEvent, VisitorSession


def satirlar(oturumlar, olaylar, kayitlar):
    """(kampanya, reklam grubu, kelime) başına sayılar. Girdi: sözlük listeleri (values())."""
    t = defaultdict(lambda: {"ziyaret": 0, "telefon": 0, "whatsapp": 0, "form": 0, "hasta": 0, "tedavi": 0, "ciro": 0})
    anahtar = {}
    for s in oturumlar:
        k = (s["google_campaign"] or s["utm_campaign"] or "(kampanya adı yok)", s["google_adgroup"] or s["utm_content"] or "",
             s["google_keyword"] or s["utm_term"] or "")
        anahtar[s["id"]] = k
        t[k]["ziyaret"] += 1
    gorulen = set()
    for e in olaylar:
        k = anahtar.get(e["session_id"])
        tur = {TrackingEvent.PHONE_CLICK: "telefon", TrackingEvent.WHATSAPP_CLICK: "whatsapp",
               TrackingEvent.FORM_SUBMIT: "form"}.get(e["event_type"])
        if k is None or tur is None or (e["session_id"], tur) in gorulen:
            continue                      # aynı oturumda aynı kanala ikinci basış sayılmaz
        gorulen.add((e["session_id"], tur))
        t[k][tur] += 1
    for l in kayitlar:
        k = anahtar.get(l["session_id"])
        if k is None:
            continue
        t[k]["hasta"] += 1
        if l["status"] == Lead.STATUS_TREATED:
            t[k]["tedavi"] += 1
            t[k]["ciro"] += float(l["conversion_value"] or 0)
    return t


class Command(BaseCommand):
    help = "Google Ads ziyaretçi / arama / WhatsApp / hasta raporu (salt okunur)"

    def add_arguments(self, parser):
        parser.add_argument("--site", default="dbs")
        parser.add_argument("--days", type=int, default=7)
        parser.add_argument("--tiklama", type=int, default=40, help="Listelenecek son iletişim tıklaması sayısı")

    def handle(self, *args, **o):
        yaz = self.stdout.write
        bas = timezone.now() - timedelta(days=o["days"])
        qs = VisitorSession.objects.filter(HUMAN_Q, site=o["site"], traffic_source="google_ads", created_at__gte=bas)
        oturumlar = list(qs.values("id", "google_campaign", "google_adgroup", "google_keyword", "utm_campaign",
                                   "utm_content", "utm_term"))
        ids = [s["id"] for s in oturumlar]
        olaylar = list(TrackingEvent.objects.filter(session_id__in=ids, event_type__in=CONTACT_EVENTS)
                       .values("session_id", "event_type").order_by("timestamp"))
        kayitlar = list(Lead.objects.filter(session_id__in=ids).values("session_id", "status", "conversion_value"))
        yaz(f"== Reklam raporu · {o['site']} · son {o['days']} gün · {len(oturumlar)} reklam ziyareti (bot hariç)")
        if not oturumlar:
            yaz("Reklamdan gelen oturum yok.")
            return
        t = satirlar(oturumlar, olaylar, kayitlar)
        yaz(f"\n{'ziyaret':>7} {'tel':>4} {'wa':>4} {'form':>4} {'hasta':>5} {'tedavi':>6} {'ciro':>9}  kampanya › reklam grubu › kelime")
        for k, v in sorted(t.items(), key=lambda kv: -kv[1]["ziyaret"]):
            yaz(f"{v['ziyaret']:7d} {v['telefon']:4d} {v['whatsapp']:4d} {v['form']:4d} {v['hasta']:5d} {v['tedavi']:6d} "
                f"{v['ciro']:9.0f}  {' › '.join(x for x in k if x)}")

        yaz(f"\n-- Son iletişim tıklamaları (reklamdan gelenler; saat = İstanbul)")
        son = (TrackingEvent.objects.filter(session_id__in=ids, event_type__in=CONTACT_EVENTS)
               .select_related("session").order_by("-timestamp")[: o["tiklama"]])
        for e in son:
            s = e.session
            ek = ""
            if e.event_type == TrackingEvent.CONTACT_RETURN:
                ek = f" ({(e.data or {}).get('away_seconds', '?')} sn sonra döndü)"
            yaz(f"{timezone.localtime(e.timestamp):%d.%m %H:%M:%S}  {e.event_type:15s}{ek}  {s.device_type or '?':7s} "
                f"{(s.ip_city or '?')[:14]:14s}  {(s.google_campaign or s.utm_campaign or '')[:18]} › "
                f"{(s.google_adgroup or s.utm_content or '')[:22]} › {(s.google_keyword or s.utm_term or '')[:28]}  {e.page_url[:50]}")
