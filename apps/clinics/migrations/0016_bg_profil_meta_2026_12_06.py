"""Bulgarca klinik + hekim meta başlık / açıklamaları (kaynak: apps/clinics/profile_meta.json, bg).

Ubersuggest denetimi 6.12.2026: /bg/zabolekari/ekin-sipahi/ İngilizce başlık ve açıklamayla çıkıyordu. Bulgarca satırda
meta alanları boştu ve alan bazında İngilizce kaynağa düşüyordu. Diğer 16 dilde dosya ile veritabanı eşit; Bulgarcada
rewrite_meta hiç uygulanmamıştı (klinik ve Dr. Devrim satırlarında tohumun yazdığı eski metin duruyordu).

Bir alan yalnızca boşsa ya da tohumun yazdığı eski metni taşıyorsa değişir; admin'den yazılmış metin ezilmez."""
from django.db import migrations

DIL = "bg"
# (model, üst nesnenin alanı, slug) → {alan: (eski, yeni)}
DEGISIM = {
    ("ClinicTranslation", "clinic", "dr-devrim-sipahi"): {
        "meta_title": ("Dr. Devrim Biriken Sipahi – 35 години опит | Шишли",
                       "Дентална клиника д-р Devrim Sipahi, Шишли ★{rating} — 35+ години"),
        "meta_description": (
            "Зъболекар в центъра на Шишли, Истанбул, с над 35 години опит. Отворено през уикенда, спешни часове. "
            "Импланти, естетика, кореново лечение.",
            "Семейна дентална клиника в Шишли, Истанбул: д-р Devrim Biriken Sipahi и Ekin Sipahi. 35+ години, "
            "7 дни в седмицата, ★ {rating} от {count} отзива в Google."),
    },
    ("DoctorTranslation", "doctor", "devrim-biriken-sipahi"): {
        "meta_title": ("Dr. Dt. Devrim Biriken Sipahi – зъболекар в Шишли, Истанбул",
                       "Д-р Devrim Biriken Sipahi — зъболекар в Шишли, 35+ години"),
        "meta_description": (
            "Dr. Devrim е зъболекар с над 35 години опит в Шишли, Истанбул, специализирана в естетичното дентално "
            "лечение и имплантите.",
            "Зъболекар в Истанбул повече от 35 години: завършила Университета в Анкара, специализация по "
            "лицево-челюстна рентгенология в Университета Мармара."),
    },
    ("DoctorTranslation", "doctor", "ekin-sipahi"): {
        "meta_title": ("", "Ekin Sipahi — зъболекар в Шишли, Истанбул (семейна клиника)"),
        "meta_description": (
            "",
            "Зъболекарят Ekin Sipahi работи с майка си, д-р Devrim Biriken Sipahi, в семейната им клиника в Шишли, "
            "Истанбул — първо диагноза, само нужното лечение."),
    },
}


def ileri(apps, schema_editor):
    for (model, ust, slug), alanlar in DEGISIM.items():
        Model = apps.get_model("clinics", model)
        for tr in Model.objects.filter(**{f"{ust}__slug": slug, "language_code": DIL}):
            degisen = []
            for alan, (eski, yeni) in alanlar.items():
                simdiki = (getattr(tr, alan) or "").strip()
                if simdiki in ("", eski) and simdiki != yeni:
                    setattr(tr, alan, yeni)
                    degisen.append(alan)
            if degisen:
                tr.save(update_fields=degisen)


class Migration(migrations.Migration):
    dependencies = [("clinics", "0015_saatler_07_23_2026_12_05")]
    operations = [migrations.RunPython(ileri, migrations.RunPython.noop)]
