"""Muayene ücreti hiçbir yerde belirtilmez (hekim 5.12.2026). Ana sayfa içerik bloklarındaki "free" ifadeleri kalkar.

Yalnız alan hâlâ eski metinse değişir (admin düzenlemesi korunur). Diğer dillerde blok çevirisi yoksa şablondaki
(gettext) varsayılan gösterilir; o metinler kodda ve .po dosyalarında düzeltildi."""
import hashlib
import json

from django.db import migrations

FIELDS = ("eyebrow", "title", "subtitle", "body", "button_text", "items")  # ContentBlock.TRANSLATED_FIELDS

DEGISIM = [
    ("home-hero-default", "button_text", "Free assessment — WhatsApp", "Assessment — WhatsApp"),
    ("home-hero-price", "button_text", "Get a free price quote", "Get a price quote"),
    ("home-hero-ready", "body", "Free evaluation, personal treatment plan, fixed price. Reply within 24 hours.",
     "Evaluation, personal treatment plan, fixed price. Reply within 24 hours."),
    ("home-hero-skeptic", "button_text", "Ask any question — free", "Ask any question"),
    ("home-contact", "eyebrow", "Free initial evaluation", "Initial evaluation"),
]


def _hash(obj):
    raw = json.dumps({f: getattr(obj, f) for f in FIELDS}, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(raw.encode()).hexdigest()


def forwards(apps, schema_editor):
    ContentBlock = apps.get_model("core", "ContentBlock")
    ContentBlockTranslation = apps.get_model("core", "ContentBlockTranslation")
    for key, alan, eski, yeni in DEGISIM:
        block = ContentBlock.objects.filter(key=key).first()
        if block is None or (getattr(block, alan) or "").strip() != eski:
            continue
        old_hash = _hash(block)
        setattr(block, alan, yeni)
        block.save(update_fields=[alan])
        new_hash = _hash(block)
        ContentBlockTranslation.objects.filter(block=block, source_hash=old_hash).update(source_hash=new_hash)


class Migration(migrations.Migration):
    dependencies = [("core", "0006_language_choices_bg")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
