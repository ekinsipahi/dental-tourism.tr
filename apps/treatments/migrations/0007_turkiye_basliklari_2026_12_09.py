"""İngilizce tedavi başlıkları "… Turkey" (hekim 9.12.2026: "yapmaya başla").

Ubersuggest UK hacimleri: dental implants turkey 5.400, veneers turkey 2.400, teeth whitening turkey 880, zirconia crowns
turkey 210 — "… istanbul" karşılıkları 90–260. Sayfalar zaten vardı ama başlıkta yalnız "Istanbul" geçiyordu. Yeni sayfa
açılmadı (aynı aramaya ikinci sayfa olmasın); aynı sayfanın İngilizce başlığı ikisini birden taşır. H1: apps/treatments/views.py
TURKIYE_H1. Yalnız başlık hâlâ eski metinse değişir (admin düzenlemesi korunur); senkron çevirilerin source_hash'i taşınır,
diğer dillerin başlıklarına dokunulmaz."""
import hashlib
import json

from django.db import migrations

FIELDS = ("name", "slug", "short_description", "body", "faq", "meta_title", "meta_description", "focus_keyword",
          "price_factors", "program", "refusals")  # Treatment.TRANSLATED_FIELDS

BASLIK = {
    "dental-implants": ("Dental Implants Istanbul 2026 — 3D-Planned, ★{rating} on Google",
                        "Dental Implants Turkey 2026 — Istanbul Clinic, 3D-Planned, ★{rating}"),
    "porcelain-veneers": ("Porcelain Veneers Istanbul — Natural Look, Minimal Prep (2026)",
                          "Porcelain Veneers Turkey — Istanbul, Natural Look, Minimal Prep"),
    "zirconia-crowns": ("Zirconia Crowns Istanbul — Metal-Free, Ready in About a Week",
                        "Zirconia Crowns Turkey — Istanbul, Metal-Free, Ready in a Week"),
    "teeth-whitening": ("Teeth Whitening Istanbul — Several Shades Lighter in One Visit",
                        "Teeth Whitening Turkey — Istanbul, Shades Lighter in One Visit"),
}


def _hash(obj):
    raw = json.dumps({f: getattr(obj, f) for f in FIELDS}, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(raw.encode()).hexdigest()


def forwards(apps, schema_editor):
    Model = apps.get_model("treatments", "Treatment")
    Translation = apps.get_model("treatments", "TreatmentTranslation")
    for anahtar, (eski, yeni) in BASLIK.items():
        obj = Model.objects.filter(key=anahtar, source_language="en").first()
        if obj is None or (obj.meta_title or "").strip() != eski:
            continue
        old_hash = _hash(obj)
        obj.meta_title = yeni
        obj.save(update_fields=["meta_title"])
        new_hash = _hash(obj)
        Translation.objects.filter(treatment=obj, source_hash=old_hash).update(source_hash=new_hash)


def backwards(apps, schema_editor):
    Model = apps.get_model("treatments", "Treatment")
    Translation = apps.get_model("treatments", "TreatmentTranslation")
    for anahtar, (eski, yeni) in BASLIK.items():
        obj = Model.objects.filter(key=anahtar, source_language="en").first()
        if obj is None or (obj.meta_title or "").strip() != yeni:
            continue
        old_hash = _hash(obj)
        obj.meta_title = eski
        obj.save(update_fields=["meta_title"])
        Translation.objects.filter(treatment=obj, source_hash=old_hash).update(source_hash=_hash(obj))


class Migration(migrations.Migration):
    dependencies = [("treatments", "0006_muayene_ucreti_yok_2026_12_05")]
    operations = [migrations.RunPython(forwards, backwards)]
