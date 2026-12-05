"""5.12.2026 — son 30 günü bir kez daha, bu kez ziyaretçinin TÜM oturumlarıyla yeniden kurar.

0013 yeniden kurmayı çalıştırdı; ancak yeniden kurma yalnızca persona satırının bağlı olduğu (en son) oturumu okuyordu.
Dönen ziyaretçilerde önceki oturumların sayfaları (ör. 29.11'de /implant-tedavisi/gaziosmanpasa/) kanıta girmiyordu.
apps/persona/rebuild.py artık ziyaretçinin bütün insan oturumlarını zaman sırasıyla işler. Ham veriye dokunmaz;
idempotent; boş veritabanında hiçbir şey yapmaz; hata deploy'u durdurmaz.
"""
import logging

from django.db import migrations

logger = logging.getLogger(__name__)


def replay(apps, schema_editor):
    try:
        from apps.persona.rebuild import rebuild_many
        from apps.tracking.models import PageView

        if not PageView.objects.exists():
            return
        logger.info("persona replay (ziyaretçi bazlı): %s", rebuild_many(days=30))
    except Exception:  # noqa: BLE001
        logger.exception("persona replay atlandı")


class Migration(migrations.Migration):
    dependencies = [("persona", "0013_replay_page_signals")]
    operations = [migrations.RunPython(replay, migrations.RunPython.noop)]
