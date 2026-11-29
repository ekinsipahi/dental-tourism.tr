from decimal import Decimal

from django.db import migrations

# Google İşletme Profili ile birebir (hekim onayı, 29.11.2026). Kardeş siteler (devrimbirikensipahi.com.tr,
# drdevrim.com) yapılandırılmış veride aynı değerleri kullanır; değişirse üçü birlikte değişmeli.
SLUG = "dr-devrim-sipahi"
STREET = "Merkez, Abide-i Hürriyet Cd No:148 D:11 kat 4"          # profildeki sokak adresi yazımı
LAT, LNG = Decimal("41.066152"), Decimal("28.986969")              # profildeki iğne
MAP = "https://www.google.com/maps?cid=1419264768655628024"        # profilin kalıcı adresi
ESKI_LNG = Decimal("28.982098")                                    # gömülü haritanın görünüm merkeziydi, iğne değil


def forwards(apps, schema_editor):
    """Ana kliniğin şemaya giden kimliği profildekiyle eşitlenir. Sayfada GÖRÜNEN adres (address) ve saat değişmez:
    sokak adresi yalnızca schema.org için ayrı alana yazılır. Boylam ve harita bağlantısı yalnızca eski bilinen
    değerdeyse güncellenir; admin'den değiştirilmişse dokunulmaz."""
    Clinic = apps.get_model("clinics", "Clinic")
    for c in Clinic.objects.filter(slug=SLUG):
        alanlar = []
        if not c.street_address:
            c.street_address = STREET; alanlar.append("street_address")
        if c.longitude == ESKI_LNG and c.latitude == LAT:
            c.longitude = LNG; alanlar.append("longitude")
        if "maps.app.goo.gl" in (c.maps_url or "") or not c.maps_url:
            c.maps_url = MAP; alanlar.append("maps_url")
        if alanlar:
            c.save(update_fields=alanlar)


class Migration(migrations.Migration):

    dependencies = [
        ("clinics", "0012_clinic_street_address"),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
