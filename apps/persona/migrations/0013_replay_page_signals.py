"""5.12.2026 — sayfa sinyali düzeltmesinden sonra geçmiş veriyi yeni mantıkla yeniden işler.

Düzeltme (apps/tracking/pagetypes.py, apps/persona/pages.py): devrimbirikensipahi pSEO sayfaları ("pseo" ipucu),
dentaltourism'in İngilizce dışındaki sayfaları ve yeni rehber / bölge / liste sayfaları artık kanıt üretiyor.
Bu adım (1) kardeş sitelerin anlamsız türle kaydedilmiş sayfa görüntülemelerini yeniden adlandırır, (2) son 30 günün
insan oturumlarını ham veriden (PageView + TrackingEvent) yeniden kurar. Ham veriye dokunmaz; idempotent.
Boş veritabanında (test, yeni kurulum) hiçbir şey yapmaz. Hata olursa deploy'u durdurmaz — günlüğe yazar.
"""
import logging
from urllib.parse import urlparse

from django.db import migrations

logger = logging.getLogger(__name__)
GENERIC = ("pseo", "other", "page", "legal", "")


def replay(apps, schema_editor):
    try:
        # Gerçek modeller: yeniden kurma motoru uygulama kodunu kullanır (tarihsel modellerde yöntemler yok)
        from apps.persona.rebuild import rebuild_many
        from apps.tracking.models import PageView
        from apps.tracking.pagetypes import page_type_for

        if not PageView.objects.exists():
            return
        renamed = 0
        rows = PageView.objects.filter(page_type__in=GENERIC).exclude(session__site="dt").select_related("session")
        for pv in rows.iterator(chunk_size=500):
            kind = page_type_for(pv.session.site, urlparse(pv.url).path or "/", pv.page_type)
            if kind != pv.page_type:
                PageView.objects.filter(pk=pv.pk).update(page_type=kind)
                renamed += 1
        stats = rebuild_many(days=30)
        logger.info("persona replay: %s sayfa türü düzeltildi, oturumlar: %s", renamed, stats)
    except Exception:  # noqa: BLE001
        logger.exception("persona replay atlandı")


class Migration(migrations.Migration):
    dependencies = [
        ("persona", "0012_alter_behaviorevent_event_type"),
        ("tracking", "0010_visitorsession_bot_reason_visitorsession_engaged_at_and_more"),
    ]
    operations = [migrations.RunPython(replay, migrations.RunPython.noop)]
