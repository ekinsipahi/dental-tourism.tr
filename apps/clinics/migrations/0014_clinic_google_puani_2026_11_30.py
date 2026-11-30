from decimal import Decimal

from django.db import migrations

# Hekim 30.11.2026: "puan bilgisini doğru yapman lazım, hepsinde." Sitede 4.9 / 100 yazıyordu; Google İşletme Profili
# 5.0 puan, 82 yorum (29.11.2026). Kardeş siteler (devrimbirikensipahi.com.tr, drdevrim.com) aynı değerleri kullanır.
# Kalıcı çözüm: puan ve yorum sayısının Google'dan otomatik güncellenmesi (Places API anahtarı bekleniyor).
SLUG = "dr-devrim-sipahi"


def ileri(apps, schema_editor):
    Clinic = apps.get_model("clinics", "Clinic")
    Clinic.objects.filter(slug=SLUG).update(google_rating=Decimal("5.0"), google_review_count=82)


class Migration(migrations.Migration):
    dependencies = [
        ("clinics", "0013_clinic_identity_matches_gbp"),
    ]

    operations = [migrations.RunPython(ileri, migrations.RunPython.noop)]
