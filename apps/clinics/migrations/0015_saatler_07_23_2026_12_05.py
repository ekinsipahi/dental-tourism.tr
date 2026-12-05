"""Çalışma saatleri: her gün 07:00–23:00 (hekim 5.12.2026; önceki 05:00–00:00).
Klinik kaydı (şema openingHours + klinik sayfasındaki saat satırı) ve merkez rehberindeki cümle. Yalnız eski değer duruyorsa değişir."""
from django.db import migrations

ESKI = ["Mo-Su 05:00-23:59", "Mo-Su 05:00-00:00"]
YENI = "Mo-Su 07:00-23:00"
ESKI_CUMLE = "open every day from 05:00 to midnight."
YENI_CUMLE = "open every day from 07:00 to 23:00."


def ileri(apps, schema_editor):
    Clinic = apps.get_model("clinics", "Clinic")
    for c in Clinic.objects.all():
        saat = list(c.opening_hours or [])
        yeni = [YENI if h in ESKI else h for h in saat]
        if yeni != saat:
            c.opening_hours = yeni
            c.save(update_fields=["opening_hours"])
    SeoTopic = apps.get_model("seo", "SeoTopic")
    for t in SeoTopic.objects.filter(key="save-your-natural-teeth"):
        if ESKI_CUMLE in t.body:
            SeoTopic.objects.filter(pk=t.pk).update(body=t.body.replace(ESKI_CUMLE, YENI_CUMLE))


class Migration(migrations.Migration):
    dependencies = [("clinics", "0014_clinic_google_puani_2026_11_30"), ("seo", "0009_konumlandirma_kelime_kapsami")]
    operations = [migrations.RunPython(ileri, migrations.RunPython.noop)]
