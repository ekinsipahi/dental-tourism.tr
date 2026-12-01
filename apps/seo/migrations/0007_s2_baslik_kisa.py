"""S2 rehber başlığı 68 → 64 karakter: Seo.full_title 65'i aşan başlığı "…" ile kesiyordu (canlıda görüldü, 1.12.2026).
Konu açılışta oluştuğu için topics.py değişikliği canlıya yansımaz; yalnız eski başlık duruyorsa değiştirir."""
from django.db import migrations

OLD = "What Are Turkey Teeth & Why Are Teeth Shaved? | 35 Years' Experience"
NEW = "What Are Turkey Teeth? Why Teeth Are Cut | 35 Years' Experience"


def forwards(apps, schema_editor):
    SeoTopic = apps.get_model("seo", "SeoTopic")
    SeoTopic.objects.filter(key="what-are-turkey-teeth", meta_title=OLD).update(meta_title=NEW)


class Migration(migrations.Migration):
    dependencies = [("seo", "0006_aftercare_odeme_2026_12_01")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
