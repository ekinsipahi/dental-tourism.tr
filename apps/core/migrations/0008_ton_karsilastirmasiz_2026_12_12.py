"""12.12.2026 — hekim: "dentaltourism'deki karalama kampanyası gibi dili değiştir, dbs'deki dile yakınlaştır".
Ana sayfa içerik bloklarındaki karşılaştırmalı cümleler (gizli maliyet yok, körü körüne güvenmeyin, baskı yok…)
yalnızca ne yaptığımızı söyleyen hâle gelir. Yalnız alan hâlâ eski metinse değişir (admin düzenlemesi korunur).
Diğer dillerde blok çevirisi yok; şablondaki (gettext) varsayılan gösterilir, o metinler .po dosyalarında düzeltildi."""
import hashlib
import json

from django.db import migrations

FIELDS = ("eyebrow", "title", "subtitle", "body", "button_text", "items")  # ContentBlock.TRANSLATED_FIELDS

DEGISIM = [('home-hero-price',
  'body',
  'Saving a tooth usually costs far less than replacing it. CE-certified materials, a fixed written quote and no '
  'hidden costs — the price we quote is the price you pay.',
  'Saving a tooth usually costs far less than replacing it. CE-certified materials and a fixed written quote: the '
  'price we quote is the price you pay.'),
 ('home-hero-trust',
  'body',
  "Don't trust us blindly — watch our patients' real stories first. Ask anything. No pressure, no rush.",
  "Watch our patients' own stories first, then ask us anything."),
 ('home-treatments',
  'subtitle',
  'Our ethical protocol: we try to keep your natural teeth. Root canal treatment, fillings and composite come before '
  'implants, crowns and veneers — no upselling, no unnecessary procedures.',
  'Our ethical protocol: we try to keep your natural teeth. Root canal treatment, fillings and composite come before '
  'implants, crowns and veneers, and we recommend only the treatment you need.'),
 ('home-contact',
  'subtitle',
  'Wherever you are, fill in the form for a short consultation. No commitment, no pressure.',
  'Wherever you are, fill in the form for a short consultation. No commitment.')]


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
    dependencies = [("core", "0007_muayene_ucreti_yok_2026_12_05")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
