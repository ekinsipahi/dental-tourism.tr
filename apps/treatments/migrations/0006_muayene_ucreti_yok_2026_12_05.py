"""Muayene ücreti hiçbir yerde belirtilmez (hekim 5.12.2026: "hiçbir yerde muayenemiz ücretsizdir deme, muayene
ücretiyle ilgili hiçbir şey belirtme").

Tedavi sayfalarının açıklamalarındaki "Free assessment / ücretsiz değerlendirme" cümleleri (17 dil) ve kanal
tedavisi SSS'indeki "İlk muayene ücretsizdir" cümlesi kalkar.
Yalnız alan hâlâ eski metinse değişir (admin düzenlemesi korunur); senkron çevirilerin source_hash'i taşınır.
DEGISIM: {slug/anahtar: {dil: {alan: [eski, yeni]}}} — "faq" alanında eski/yeni, yanıt metnidir."""
import hashlib
import json

from django.db import migrations

FIELDS = ("name", "slug", "short_description", "body", "faq", "meta_title", "meta_description", "focus_keyword",
          "price_factors", "program", "refusals")  # Treatment.TRANSLATED_FIELDS

DEGISIM = {'all-on-4-implants': {'ar': {'meta_description': ['All-on-4 وAll-on-6 في إسطنبول: أسنان ثابتة لكامل الفك بدل الطقم، '
                                                   'جسر مؤقت خلال أيام وتخطيط ثلاثي الأبعاد. خطة علاج مجانية عبر '
                                                   'واتساب.',
                                                   'All-on-4 وAll-on-6 في إسطنبول: أسنان ثابتة لكامل الفك بدل الطقم، '
                                                   'جسر مؤقت خلال أيام وتخطيط ثلاثي الأبعاد. خطة علاج عبر واتساب.']},
                       'az': {'meta_description': ['İstanbulda All-on-4 və All-on-6: çıxan protez yerinə sabit '
                                                   'dişlər, bir neçə gündə müvəqqəti körpü və 3D plan. WhatsApp-da '
                                                   'pulsuz müalicə planı.',
                                                   'İstanbulda All-on-4 və All-on-6: çıxan protez yerinə sabit '
                                                   'dişlər, bir neçə gündə müvəqqəti körpü və 3D plan. WhatsApp-da '
                                                   'müalicə planı.']},
                       'da': {'meta_description': ['All-on-4 og All-on-6 i Istanbul: faste tænder i stedet for '
                                                   'protese, midlertidig bro inden for få dage og 3D-planlægning. '
                                                   'Gratis behandlingsplan på WhatsApp.',
                                                   'All-on-4 og All-on-6 i Istanbul: faste tænder i stedet for '
                                                   'protese, midlertidig bro inden for få dage og 3D-planlægning. '
                                                   'Behandlingsplan på WhatsApp.']},
                       'de': {'meta_description': ['All-on-4 und All-on-6 in Istanbul: feste Zähne statt Prothese, '
                                                   'provisorische Brücke innerhalb weniger Tage, 3D-Planung. '
                                                   'Kostenloser Behandlungsplan per WhatsApp.',
                                                   'All-on-4 und All-on-6 in Istanbul: feste Zähne statt Prothese, '
                                                   'provisorische Brücke innerhalb weniger Tage, 3D-Planung. '
                                                   'Behandlungsplan per WhatsApp.']},
                       'en': {'meta_description': ['All-on-4 and All-on-6 in Istanbul: fixed full-arch teeth instead '
                                                   'of dentures, a temporary bridge within days and 3D planning. '
                                                   'Free treatment plan on WhatsApp.',
                                                   'All-on-4 and All-on-6 in Istanbul: fixed full-arch teeth instead '
                                                   'of dentures, a temporary bridge within days and 3D planning. '
                                                   'Treatment plan on WhatsApp.']},
                       'es': {'meta_description': ['All-on-4 y All-on-6 en Estambul: dientes fijos en lugar de '
                                                   'dentadura postiza, puente provisional en días y planificación '
                                                   '3D. Plan de tratamiento gratis por WhatsApp.',
                                                   'All-on-4 y All-on-6 en Estambul: dientes fijos en lugar de '
                                                   'dentadura postiza, puente provisional en días y planificación '
                                                   '3D. Plan de tratamiento por WhatsApp.']},
                       'fr': {'meta_description': ["All-on-4 et All-on-6 à Istanbul : dents fixes au lieu d'un "
                                                   'dentier, bridge provisoire en quelques jours, planification 3D. '
                                                   'Plan de traitement gratuit sur WhatsApp.',
                                                   "All-on-4 et All-on-6 à Istanbul : dents fixes au lieu d'un "
                                                   'dentier, bridge provisoire en quelques jours, planification 3D. '
                                                   'Plan de traitement sur WhatsApp.']},
                       'it': {'meta_description': ['All-on-4 e All-on-6 a Istanbul: denti fissi al posto della '
                                                   'dentiera, ponte provvisorio in pochi giorni, pianificazione 3D. '
                                                   'Piano di cura gratuito su WhatsApp.',
                                                   'All-on-4 e All-on-6 a Istanbul: denti fissi al posto della '
                                                   'dentiera, ponte provvisorio in pochi giorni, pianificazione 3D. '
                                                   'Piano di cura su WhatsApp.']},
                       'nl': {'meta_description': ['All-on-4 en All-on-6 in Istanbul: vaste tanden in plaats van een '
                                                   'kunstgebit, tijdelijke brug binnen enkele dagen, 3D-planning. '
                                                   'Gratis behandelplan via WhatsApp.',
                                                   'All-on-4 en All-on-6 in Istanbul: vaste tanden in plaats van een '
                                                   'kunstgebit, tijdelijke brug binnen enkele dagen, 3D-planning. '
                                                   'Behandelplan via WhatsApp.']},
                       'no': {'meta_description': ['All-on-4 og All-on-6 i Istanbul: faste tenner i stedet for '
                                                   'protese, midlertidig bro i løpet av få dager og 3D-planlegging. '
                                                   'Gratis behandlingsplan på WhatsApp.',
                                                   'All-on-4 og All-on-6 i Istanbul: faste tenner i stedet for '
                                                   'protese, midlertidig bro i løpet av få dager og 3D-planlegging. '
                                                   'Behandlingsplan på WhatsApp.']},
                       'pl': {'meta_description': ['All-on-4 i All-on-6 w Stambule: stałe zęby zamiast protezy, '
                                                   'tymczasowy most w kilka dni i planowanie 3D. Bezpłatny plan '
                                                   'leczenia na WhatsApp.',
                                                   'All-on-4 i All-on-6 w Stambule: stałe zęby zamiast protezy, '
                                                   'tymczasowy most w kilka dni i planowanie 3D. Plan leczenia na '
                                                   'WhatsApp.']},
                       'ro': {'meta_description': ['All-on-4 și All-on-6 în Istanbul: dinți ficși în loc de proteză '
                                                   'mobilă, punte provizorie în câteva zile și planificare 3D. Plan '
                                                   'de tratament gratuit pe WhatsApp.',
                                                   'All-on-4 și All-on-6 în Istanbul: dinți ficși în loc de proteză '
                                                   'mobilă, punte provizorie în câteva zile și planificare 3D. Plan '
                                                   'de tratament pe WhatsApp.']},
                       'ru': {'meta_description': ['All-on-4 и All-on-6 в Стамбуле: несъёмные зубы вместо съёмного '
                                                   'протеза, временный мост за несколько дней, 3D-планирование. '
                                                   'Бесплатный план лечения в WhatsApp.',
                                                   'All-on-4 и All-on-6 в Стамбуле: несъёмные зубы вместо съёмного '
                                                   'протеза, временный мост за несколько дней, 3D-планирование. План '
                                                   'лечения в WhatsApp.']},
                       'sv': {'meta_description': ['All-on-4 och All-on-6 i Istanbul: fasta tänder i stället för '
                                                   'protes, provisorisk bro inom några dagar och 3D-planering. '
                                                   'Gratis behandlingsplan via WhatsApp.',
                                                   'All-on-4 och All-on-6 i Istanbul: fasta tänder i stället för '
                                                   'protes, provisorisk bro inom några dagar och 3D-planering. '
                                                   'Behandlingsplan via WhatsApp.']},
                       'tr': {'meta_description': ["İstanbul'da All-on-4 ve All-on-6: hareketli protez yerine sabit "
                                                   'tam çene dişler, birkaç gün içinde geçici köprü ve 3D planlama. '
                                                   "WhatsApp'tan ücretsiz tedavi planı.",
                                                   "İstanbul'da All-on-4 ve All-on-6: hareketli protez yerine sabit "
                                                   'tam çene dişler, birkaç gün içinde geçici köprü ve 3D planlama. '
                                                   "WhatsApp'tan tedavi planı."]},
                       'uk': {'meta_description': ['All-on-4 і All-on-6 у Стамбулі: незнімні зуби замість знімного '
                                                   'протеза, тимчасовий міст за кілька днів, 3D-планування. '
                                                   'Безкоштовний план лікування у WhatsApp.',
                                                   'All-on-4 і All-on-6 у Стамбулі: незнімні зуби замість знімного '
                                                   'протеза, тимчасовий міст за кілька днів, 3D-планування. План '
                                                   'лікування у WhatsApp.']}},
 'composite-veneers': {'ar': {'meta_description': ['فينير الكومبوزيت في إسطنبول: غيّر شكل أسنانك ولونها دون برد، '
                                                   'غالبًا في جلسة واحدة. ★ {rating} على Google. تقييم مجاني '
                                                   'للابتسامة عبر واتساب.',
                                                   'فينير الكومبوزيت في إسطنبول: غيّر شكل أسنانك ولونها دون برد، '
                                                   'غالبًا في جلسة واحدة. ★ {rating} على Google. تقييم للابتسامة عبر '
                                                   'واتساب.']},
                       'az': {'meta_description': ['Kompozit vinirlər: dişləri yonmadan formalaşdırın və ağardın, '
                                                   'çox vaxt bir seansda. Google-da ★ {rating}. WhatsApp-da pulsuz '
                                                   'təbəssüm qiymətləndirməsi.',
                                                   'Kompozit vinirlər: dişləri yonmadan formalaşdırın və ağardın, '
                                                   'çox vaxt bir seansda. Google-da ★ {rating}. WhatsApp-da təbəssüm '
                                                   'qiymətləndirməsi.']},
                       'bg': {'meta_description': ['Композитни фасети в Истанбул: форма и цвят на зъбите без '
                                                   'изпиляване, често за едно посещение. ★ {rating} в Google. '
                                                   'Безплатна оценка на усмивката.',
                                                   'Композитни фасети в Истанбул: форма и цвят на зъбите без '
                                                   'изпиляване, често за едно посещение. ★ {rating} в Google. Оценка '
                                                   'на усмивката.']},
                       'da': {'meta_description': ['Kompositfacader i Istanbul: ændr form og farve på tænderne uden '
                                                   'slibning, ofte på ét besøg. ★ {rating} på Google. Gratis '
                                                   'smilvurdering på WhatsApp.',
                                                   'Kompositfacader i Istanbul: ændr form og farve på tænderne uden '
                                                   'slibning, ofte på ét besøg. ★ {rating} på Google. Smilvurdering '
                                                   'på WhatsApp.']},
                       'de': {'meta_description': ['Komposit-Veneers in Istanbul: Form und Farbe Ihrer Zähne ohne '
                                                   'Beschleifen verändern, oft in einer Sitzung. ★ {rating} bei '
                                                   'Google. Gratis Lächeln-Check per WhatsApp.',
                                                   'Komposit-Veneers in Istanbul: Form und Farbe Ihrer Zähne ohne '
                                                   'Beschleifen verändern, oft in einer Sitzung. ★ {rating} bei '
                                                   'Google. Lächeln-Check per WhatsApp.']},
                       'en': {'meta_description': ['Composite veneers in Istanbul: reshape and brighten your teeth '
                                                   'without grinding, often in a single session. ★ {rating} on '
                                                   'Google. Free smile assessment on WhatsApp.',
                                                   'Composite veneers in Istanbul: reshape and brighten your teeth '
                                                   'without grinding, often in a single session. ★ {rating} on '
                                                   'Google. Smile assessment on WhatsApp.']},
                       'es': {'meta_description': ['Carillas de composite en Estambul: cambie forma y color de sus '
                                                   'dientes sin tallar, a menudo en una sola sesión. ★ {rating} en '
                                                   'Google. Valoración de sonrisa gratis.',
                                                   'Carillas de composite en Estambul: cambie forma y color de sus '
                                                   'dientes sin tallar, a menudo en una sola sesión. ★ {rating} en '
                                                   'Google. Valoración de sonrisa.']},
                       'fr': {'meta_description': ['Facettes en composite à Istanbul : remodelez et éclaircissez vos '
                                                   'dents sans meulage, souvent en une seule séance. ★ {rating} sur '
                                                   'Google. Bilan sourire gratuit.',
                                                   'Facettes en composite à Istanbul : remodelez et éclaircissez vos '
                                                   'dents sans meulage, souvent en une seule séance. ★ {rating} sur '
                                                   'Google. Bilan sourire.']},
                       'it': {'meta_description': ['Faccette in composito a Istanbul: forma e colore dei denti senza '
                                                   'limare, spesso in una sola seduta. ★ {rating} su Google. '
                                                   'Valutazione del sorriso gratuita su WhatsApp.',
                                                   'Faccette in composito a Istanbul: forma e colore dei denti senza '
                                                   'limare, spesso in una sola seduta. ★ {rating} su Google. '
                                                   'Valutazione del sorriso su WhatsApp.']},
                       'nl': {'meta_description': ['Composiet facings in Istanbul: vorm en kleur van uw tanden '
                                                   'aanpassen zonder slijpen, vaak in één sessie. ★ {rating} op '
                                                   'Google. Gratis glimlachcheck via WhatsApp.',
                                                   'Composiet facings in Istanbul: vorm en kleur van uw tanden '
                                                   'aanpassen zonder slijpen, vaak in één sessie. ★ {rating} op '
                                                   'Google. Glimlachcheck via WhatsApp.']},
                       'no': {'meta_description': ['Komposittfasetter i Istanbul: endre form og farge på tennene '
                                                   'uten sliping, ofte på ett besøk. ★ {rating} på Google. Gratis '
                                                   'smilvurdering på WhatsApp.',
                                                   'Komposittfasetter i Istanbul: endre form og farge på tennene '
                                                   'uten sliping, ofte på ett besøk. ★ {rating} på Google. '
                                                   'Smilvurdering på WhatsApp.']},
                       'pl': {'meta_description': ['Licówki kompozytowe w Stambule: zmiana kształtu i koloru zębów '
                                                   'bez szlifowania, często w jedną wizytę. ★ {rating} w Google. '
                                                   'Bezpłatna ocena uśmiechu.',
                                                   'Licówki kompozytowe w Stambule: zmiana kształtu i koloru zębów '
                                                   'bez szlifowania, często w jedną wizytę. ★ {rating} w Google. '
                                                   'Ocena uśmiechu.']},
                       'ro': {'meta_description': ['Fațete din compozit în Istanbul: schimbați forma și culoarea '
                                                   'dinților fără șlefuire, adesea într-o singură ședință. ★ '
                                                   '{rating} pe Google. Evaluare gratuită.',
                                                   'Fațete din compozit în Istanbul: schimbați forma și culoarea '
                                                   'dinților fără șlefuire, adesea într-o singură ședință. ★ '
                                                   '{rating} pe Google.']},
                       'ru': {'meta_description': ['Композитные виниры в Стамбуле: форма и цвет зубов без обточки, '
                                                   'часто за один визит. ★ {rating} в Google. Бесплатная оценка '
                                                   'улыбки в WhatsApp.',
                                                   'Композитные виниры в Стамбуле: форма и цвет зубов без обточки, '
                                                   'часто за один визит. ★ {rating} в Google. Оценка улыбки в '
                                                   'WhatsApp.']},
                       'sv': {'meta_description': ['Kompositfasader i Istanbul: ändra form och färg på tänderna utan '
                                                   'slipning, ofta på ett besök. ★ {rating} på Google. Gratis '
                                                   'leendebedömning via WhatsApp.',
                                                   'Kompositfasader i Istanbul: ändra form och färg på tänderna utan '
                                                   'slipning, ofta på ett besök. ★ {rating} på Google. '
                                                   'Leendebedömning via WhatsApp.']},
                       'tr': {'meta_description': ['Kompozit lamina: dişlerinizi kesmeden şekillendirin ve '
                                                   "aydınlatın, çoğu zaman tek seansta. Google'da ★ {rating}. "
                                                   "WhatsApp'tan ücretsiz gülüş değerlendirmesi.",
                                                   'Kompozit lamina: dişlerinizi kesmeden şekillendirin ve '
                                                   "aydınlatın, çoğu zaman tek seansta. Google'da ★ {rating}. "
                                                   "WhatsApp'tan gülüş değerlendirmesi."]},
                       'uk': {'meta_description': ['Композитні вініри в Стамбулі: форма і колір зубів без '
                                                   'препарування, часто за один візит. ★ {rating} у Google. '
                                                   'Безкоштовна оцінка усмішки у WhatsApp.',
                                                   'Композитні вініри в Стамбулі: форма і колір зубів без '
                                                   'препарування, часто за один візит. ★ {rating} у Google. Оцінка '
                                                   'усмішки у WhatsApp.']}},
 'dental-implants': {'ar': {'meta_description': ['زراعة الأسنان في إسطنبول بعلامات حاصلة على شهادة CE وتخطيط ثلاثي '
                                                 'الأبعاد وعرض سعر ثابت. زيارتان قصيرتان، خبرة 35+ عامًا. تقييم '
                                                 'مجاني عبر واتساب.',
                                                 'زراعة الأسنان في إسطنبول بعلامات حاصلة على شهادة CE وتخطيط ثلاثي '
                                                 'الأبعاد وعرض سعر ثابت. زيارتان قصيرتان، خبرة 35+ عامًا. تقييم عبر '
                                                 'واتساب.']},
                     'az': {'meta_description': ['İstanbulda CE sertifikatlı markalarla, 3D planlı implantlar və '
                                                 'yazılı sabit təklif. İki qısa səfər, 35+ il təcrübə. WhatsApp-da '
                                                 'pulsuz qiymətləndirmə.',
                                                 'İstanbulda CE sertifikatlı markalarla, 3D planlı implantlar və '
                                                 'yazılı sabit təklif. İki qısa səfər, 35+ il təcrübə. WhatsApp-da '
                                                 'qiymətləndirmə.']},
                     'bg': {'meta_description': ['Зъбни импланти в Истанбул със CE-сертифицирани марки, 3D планиране '
                                                 'и фиксирана оферта. Две кратки посещения, 35+ години опит. '
                                                 'Безплатна оценка в WhatsApp.',
                                                 'Зъбни импланти в Истанбул със CE-сертифицирани марки, 3D планиране '
                                                 'и фиксирана оферта. Две кратки посещения, 35+ години опит. Оценка '
                                                 'в WhatsApp.']},
                     'da': {'meta_description': ['Tandimplantater i Istanbul med CE-mærkede brands, 3D-planlægning '
                                                 'og fast skriftligt tilbud. To korte besøg, 35+ års erfaring. '
                                                 'Gratis vurdering på WhatsApp.',
                                                 'Tandimplantater i Istanbul med CE-mærkede brands, 3D-planlægning '
                                                 'og fast skriftligt tilbud. To korte besøg, 35+ års erfaring. '
                                                 'Vurdering på WhatsApp.']},
                     'de': {'meta_description': ['Zahnimplantate in Istanbul mit CE-zertifizierten Marken, '
                                                 '3D-Planung und schriftlichem Festpreis. Zwei kurze Aufenthalte, '
                                                 '35+ Jahre Erfahrung. Gratis-Einschätzung.',
                                                 'Zahnimplantate in Istanbul mit CE-zertifizierten Marken, '
                                                 '3D-Planung und schriftlichem Festpreis. Zwei kurze Aufenthalte, '
                                                 '35+ Jahre Erfahrung.']},
                     'en': {'meta_description': ['Dental implants in Istanbul with CE-certified brands, 3D planning '
                                                 "and a fixed written quote. Two short visits, 35+ years' "
                                                 'experience. Free WhatsApp assessment.',
                                                 'Dental implants in Istanbul with CE-certified brands, 3D planning '
                                                 "and a fixed written quote. Two short visits, 35+ years' "
                                                 'experience. WhatsApp assessment.']},
                     'es': {'meta_description': ['Implantes dentales en Estambul con marcas con certificado CE, '
                                                 'planificación 3D y presupuesto fijo. Dos visitas cortas, 35+ años '
                                                 'de experiencia. Valoración gratis.',
                                                 'Implantes dentales en Estambul con marcas con certificado CE, '
                                                 'planificación 3D y presupuesto fijo. Dos visitas cortas, 35+ años '
                                                 'de experiencia.']},
                     'fr': {'meta_description': ['Implants dentaires à Istanbul : marques certifiées CE, '
                                                 'planification 3D et devis écrit fixe. Deux courts séjours, 35 ans '
                                                 "d'expérience. Évaluation gratuite sur WhatsApp.",
                                                 'Implants dentaires à Istanbul : marques certifiées CE, '
                                                 'planification 3D et devis écrit fixe. Deux courts séjours, 35 ans '
                                                 "d'expérience. Évaluation sur WhatsApp."]},
                     'it': {'meta_description': ['Impianti dentali a Istanbul con marchi certificati CE, '
                                                 'pianificazione 3D e preventivo scritto fisso. Due brevi visite, '
                                                 '35+ anni di esperienza. Valutazione gratuita.',
                                                 'Impianti dentali a Istanbul con marchi certificati CE, '
                                                 'pianificazione 3D e preventivo scritto fisso. Due brevi visite, '
                                                 '35+ anni di esperienza.']},
                     'nl': {'meta_description': ['Tandimplantaten in Istanbul met CE-gecertificeerde merken, '
                                                 '3D-planning en vaste schriftelijke offerte. Twee korte bezoeken, '
                                                 '35+ jaar ervaring. Gratis beoordeling.',
                                                 'Tandimplantaten in Istanbul met CE-gecertificeerde merken, '
                                                 '3D-planning en vaste schriftelijke offerte. Twee korte bezoeken, '
                                                 '35+ jaar ervaring.']},
                     'no': {'meta_description': ['Tannimplantater i Istanbul med CE-merkede merker, 3D-planlegging '
                                                 'og fast skriftlig tilbud. To korte besøk, 35+ års erfaring. Gratis '
                                                 'vurdering på WhatsApp.',
                                                 'Tannimplantater i Istanbul med CE-merkede merker, 3D-planlegging '
                                                 'og fast skriftlig tilbud. To korte besøk, 35+ års erfaring. '
                                                 'Vurdering på WhatsApp.']},
                     'pl': {'meta_description': ['Implanty w Stambule: marki z certyfikatem CE, planowanie 3D i '
                                                 'stała pisemna wycena. Dwie krótkie wizyty, 35+ lat doświadczenia. '
                                                 'Bezpłatna ocena na WhatsApp.',
                                                 'Implanty w Stambule: marki z certyfikatem CE, planowanie 3D i '
                                                 'stała pisemna wycena. Dwie krótkie wizyty, 35+ lat doświadczenia. '
                                                 'Ocena na WhatsApp.']},
                     'ro': {'meta_description': ['Implanturi dentare în Istanbul cu mărci certificate CE, '
                                                 'planificare 3D și ofertă fixă scrisă. Două vizite scurte, 35+ ani '
                                                 'de experiență. Evaluare gratuită pe WhatsApp.',
                                                 'Implanturi dentare în Istanbul cu mărci certificate CE, '
                                                 'planificare 3D și ofertă fixă scrisă. Două vizite scurte, 35+ ani '
                                                 'de experiență. Evaluare pe WhatsApp.']},
                     'ru': {'meta_description': ['Импланты в Стамбуле: бренды с сертификатом CE, 3D-планирование и '
                                                 'фиксированная смета. Две короткие поездки, опыт 35+ лет. '
                                                 'Бесплатная оценка в WhatsApp.',
                                                 'Импланты в Стамбуле: бренды с сертификатом CE, 3D-планирование и '
                                                 'фиксированная смета. Две короткие поездки, опыт 35+ лет. Оценка в '
                                                 'WhatsApp.']},
                     'sv': {'meta_description': ['Tandimplantat i Istanbul med CE-märkta varumärken, 3D-planering '
                                                 'och fast skriftlig offert. Två korta besök, 35+ års erfarenhet. '
                                                 'Gratis bedömning via WhatsApp.',
                                                 'Tandimplantat i Istanbul med CE-märkta varumärken, 3D-planering '
                                                 'och fast skriftlig offert. Två korta besök, 35+ års erfarenhet. '
                                                 'Bedömning via WhatsApp.']},
                     'tr': {'meta_description': ["İstanbul'da CE sertifikalı markalarla, 3D planlı implant tedavisi "
                                                 've yazılı sabit teklif. İki kısa seans, 35+ yıllık deneyim. '
                                                 "WhatsApp'tan ücretsiz değerlendirme.",
                                                 "İstanbul'da CE sertifikalı markalarla, 3D planlı implant tedavisi "
                                                 've yazılı sabit teklif. İki kısa seans, 35+ yıllık deneyim. '
                                                 "WhatsApp'tan değerlendirme."]},
                     'uk': {'meta_description': ['Імпланти в Стамбулі: бренди із сертифікатом CE, 3D-планування і '
                                                 'фіксований кошторис. Дві короткі поїздки, досвід 35+ років. '
                                                 'Безкоштовна оцінка у WhatsApp.',
                                                 'Імпланти в Стамбулі: бренди із сертифікатом CE, 3D-планування і '
                                                 'фіксований кошторис. Дві короткі поїздки, досвід 35+ років. Оцінка '
                                                 'у WhatsApp.']}},
 'porcelain-veneers': {'ar': {'meta_description': ['قشور بورسلين في إسطنبول مصممة لوجهك: تحضير بسيط، لون طبيعي، '
                                                   'جاهزة خلال أسبوع تقريبًا. ★ {rating} على Google. تقييم مجاني '
                                                   'للابتسامة.',
                                                   'قشور بورسلين في إسطنبول مصممة لوجهك: تحضير بسيط، لون طبيعي، '
                                                   'جاهزة خلال أسبوع تقريبًا. ★ {rating} على Google.']},
                       'az': {'meta_description': ['Üzünüzə uyğun çini vinirlər: minimal yonma, təbii rəng, təxminən '
                                                   'bir həftəyə hazır. Google-da ★ {rating}. Pulsuz təbəssüm '
                                                   'qiymətləndirməsi.',
                                                   'Üzünüzə uyğun çini vinirlər: minimal yonma, təbii rəng, təxminən '
                                                   'bir həftəyə hazır. Google-da ★ {rating}.']},
                       'bg': {'meta_description': ['Порцеланови фасети в Истанбул според лицето ви: минимално '
                                                   'изпиляване, естествен цвят, готови за около седмица. ★ {rating} '
                                                   'в Google. Безплатна оценка на усмивката.',
                                                   'Порцеланови фасети в Истанбул според лицето ви: минимално '
                                                   'изпиляване, естествен цвят, готови за около седмица. ★ {rating} '
                                                   'в Google.']},
                       'da': {'meta_description': ['Porcelænsfacader i Istanbul tilpasset dit ansigt: minimal '
                                                   'slibning, naturlig farve, klar på cirka en uge. ★ {rating} på '
                                                   'Google. Gratis smilvurdering.',
                                                   'Porcelænsfacader i Istanbul tilpasset dit ansigt: minimal '
                                                   'slibning, naturlig farve, klar på cirka en uge. ★ {rating} på '
                                                   'Google.']},
                       'de': {'meta_description': ['Keramik-Veneers in Istanbul, passend zu Ihrem Gesicht: minimale '
                                                   'Präparation, natürliche Farbe, in etwa einer Woche fertig. ★ '
                                                   '{rating} bei Google. Gratis Lächeln-Check.',
                                                   'Keramik-Veneers in Istanbul, passend zu Ihrem Gesicht: minimale '
                                                   'Präparation, natürliche Farbe, in etwa einer Woche fertig. ★ '
                                                   '{rating} bei Google.']},
                       'en': {'meta_description': ['Porcelain veneers in Istanbul designed for your face: minimal '
                                                   'preparation, natural shade, ready in about a week. ★ {rating} on '
                                                   'Google. Free smile assessment.',
                                                   'Porcelain veneers in Istanbul designed for your face: minimal '
                                                   'preparation, natural shade, ready in about a week. ★ {rating} on '
                                                   'Google.']},
                       'es': {'meta_description': ['Carillas de porcelana en Estambul diseñadas para su cara: '
                                                   'tallado mínimo, color natural, listas en una semana aprox. ★ '
                                                   '{rating} en Google. Valoración de sonrisa gratis.',
                                                   'Carillas de porcelana en Estambul diseñadas para su cara: '
                                                   'tallado mínimo, color natural, listas en una semana aprox. ★ '
                                                   '{rating} en Google.']},
                       'fr': {'meta_description': ['Facettes en céramique à Istanbul adaptées à votre visage : '
                                                   'préparation minimale, teinte naturelle, prêtes en une semaine '
                                                   'environ. ★ {rating} sur Google. Bilan gratuit.',
                                                   'Facettes en céramique à Istanbul adaptées à votre visage : '
                                                   'préparation minimale, teinte naturelle, prêtes en une semaine '
                                                   'environ. ★ {rating} sur Google.']},
                       'it': {'meta_description': ['Faccette in ceramica a Istanbul per il vostro viso: preparazione '
                                                   'minima, colore naturale, pronte in circa una settimana. ★ '
                                                   '{rating} su Google. Valutazione gratuita.',
                                                   'Faccette in ceramica a Istanbul per il vostro viso: preparazione '
                                                   'minima, colore naturale, pronte in circa una settimana. ★ '
                                                   '{rating} su Google.']},
                       'nl': {'meta_description': ['Porseleinen facings in Istanbul passend bij uw gezicht: minimaal '
                                                   'slijpen, natuurlijke kleur, klaar in ongeveer een week. ★ '
                                                   '{rating} op Google. Gratis glimlachcheck.',
                                                   'Porseleinen facings in Istanbul passend bij uw gezicht: minimaal '
                                                   'slijpen, natuurlijke kleur, klaar in ongeveer een week. ★ '
                                                   '{rating} op Google.']},
                       'no': {'meta_description': ['Porselensfasetter i Istanbul tilpasset ansiktet ditt: minimal '
                                                   'sliping, naturlig farge, klare på omtrent en uke. ★ {rating} på '
                                                   'Google. Gratis smilvurdering.',
                                                   'Porselensfasetter i Istanbul tilpasset ansiktet ditt: minimal '
                                                   'sliping, naturlig farge, klare på omtrent en uke. ★ {rating} på '
                                                   'Google.']},
                       'pl': {'meta_description': ['Licówki porcelanowe w Stambule dopasowane do twarzy: minimalne '
                                                   'szlifowanie, naturalny kolor, gotowe w około tydzień. ★ {rating} '
                                                   'w Google. Bezpłatna ocena uśmiechu.',
                                                   'Licówki porcelanowe w Stambule dopasowane do twarzy: minimalne '
                                                   'szlifowanie, naturalny kolor, gotowe w około tydzień. ★ {rating} '
                                                   'w Google.']},
                       'ru': {'meta_description': ['Керамические виниры в Стамбуле под ваше лицо: минимальная '
                                                   'обточка, естественный цвет, готовы примерно за неделю. ★ '
                                                   '{rating} в Google. Бесплатная оценка улыбки.',
                                                   'Керамические виниры в Стамбуле под ваше лицо: минимальная '
                                                   'обточка, естественный цвет, готовы примерно за неделю. ★ '
                                                   '{rating} в Google.']},
                       'sv': {'meta_description': ['Porslinsfasader i Istanbul anpassade efter ditt ansikte: minimal '
                                                   'slipning, naturlig färg, klara på ungefär en vecka. ★ {rating} '
                                                   'på Google. Gratis leendebedömning.',
                                                   'Porslinsfasader i Istanbul anpassade efter ditt ansikte: minimal '
                                                   'slipning, naturlig färg, klara på ungefär en vecka. ★ {rating} '
                                                   'på Google.']},
                       'tr': {'meta_description': ['Yüzünüze göre tasarlanan porselen lamina: minimal kesim, doğal '
                                                   "renk, yaklaşık bir haftada hazır. Google'da ★ {rating}. Ücretsiz "
                                                   'gülüş değerlendirmesi.',
                                                   'Yüzünüze göre tasarlanan porselen lamina: minimal kesim, doğal '
                                                   "renk, yaklaşık bir haftada hazır. Google'da ★ {rating}."]},
                       'uk': {'meta_description': ['Керамічні вініри в Стамбулі під ваше обличчя: мінімальне '
                                                   'препарування, природний колір, готові приблизно за тиждень. ★ '
                                                   '{rating} у Google. Безкоштовна оцінка.',
                                                   'Керамічні вініри в Стамбулі під ваше обличчя: мінімальне '
                                                   'препарування, природний колір, готові приблизно за тиждень. ★ '
                                                   '{rating} у Google.']}},
 'root-canal-treatment': {'ar': {'faq': ['نعم، كثيراً ما ننقذ السن بعلاج العصب. الفحص الأول مجاني.',
                                         'نعم، كثيراً ما ننقذ السن بعلاج العصب.'],
                                 'meta_description': ['أنقذ سنّك الطبيعي بدل خلعه: علاج عصب دقيق ومريح في إسطنبول '
                                                      'خلال 1–2 جلسة. مفتوحون 7 أيام. تقييم مجاني.',
                                                      'أنقذ سنّك الطبيعي بدل خلعه: علاج عصب دقيق ومريح في إسطنبول '
                                                      'خلال 1–2 جلسة. مفتوحون 7 أيام.']},
                          'az': {'faq': ['Bəli, kanal müalicəsi ilə dişi çox vaxt xilas edirik. İlk müayinə '
                                         'pulsuzdur.',
                                         'Bəli, kanal müalicəsi ilə dişi çox vaxt xilas edirik.'],
                                 'meta_description': ['Çəkmək yerinə öz dişinizi xilas edin: İstanbulda dəqiq və '
                                                      'rahat kanal müalicəsi, 1–2 seansda. Həftənin 7 günü açıq. '
                                                      'Pulsuz qiymətləndirmə.',
                                                      'Çəkmək yerinə öz dişinizi xilas edin: İstanbulda dəqiq və '
                                                      'rahat kanal müalicəsi, 1–2 seansda. Həftənin 7 günü açıq.']},
                          'bg': {'meta_description': ['Запазете собствения си зъб вместо да го вадите: прецизно и '
                                                      'щадящо кореново лечение в Истанбул за 1–2 посещения. Работим '
                                                      '7 дни. Безплатна оценка.',
                                                      'Запазете собствения си зъб вместо да го вадите: прецизно и '
                                                      'щадящо кореново лечение в Истанбул за 1–2 посещения. Работим '
                                                      '7 дни.']},
                          'da': {'faq': ['Ja, med rodbehandling kan vi meget ofte redde tanden. Første undersøgelse '
                                         'er gratis.',
                                         'Ja, med rodbehandling kan vi meget ofte redde tanden.'],
                                 'meta_description': ['Red din egen tand i stedet for at trække den ud: præcis, '
                                                      'skånsom rodbehandling i Istanbul på 1–2 besøg. Åbent 7 dage. '
                                                      'Gratis vurdering.',
                                                      'Red din egen tand i stedet for at trække den ud: præcis, '
                                                      'skånsom rodbehandling i Istanbul på 1–2 besøg. Åbent 7 '
                                                      'dage.']},
                          'de': {'faq': ['Ja, mit einer Wurzelbehandlung können wir den Zahn sehr oft retten. Die '
                                         'erste Untersuchung ist kostenlos.',
                                         'Ja, mit einer Wurzelbehandlung können wir den Zahn sehr oft retten.'],
                                 'meta_description': ['Den eigenen Zahn retten statt ziehen: präzise, schonende '
                                                      'Wurzelbehandlung in Istanbul in 1–2 Terminen. 7 Tage '
                                                      'geöffnet. Kostenlose Einschätzung.',
                                                      'Den eigenen Zahn retten statt ziehen: präzise, schonende '
                                                      'Wurzelbehandlung in Istanbul in 1–2 Terminen. 7 Tage '
                                                      'geöffnet.']},
                          'en': {'faq': ['Yes, we have a high chance of saving the tooth with root canal treatment. '
                                         'The first examination is free',
                                         'Yes, we have a high chance of saving the tooth with root canal treatment.'],
                                 'meta_description': ['Save your natural tooth instead of extracting it: precise, '
                                                      'comfortable root canal treatment in Istanbul in 1–2 '
                                                      'appointments. Open 7 days. Free assessment.',
                                                      'Save your natural tooth instead of extracting it: precise, '
                                                      'comfortable root canal treatment in Istanbul in 1–2 '
                                                      'appointments. Open 7 days.']},
                          'es': {'faq': ['Sí, con una endodoncia podemos salvar el diente en muchísimos casos. La '
                                         'primera revisión es gratuita.',
                                         'Sí, con una endodoncia podemos salvar el diente en muchísimos casos.'],
                                 'meta_description': ['Salve su diente natural en lugar de extraerlo: endodoncia '
                                                      'precisa y cómoda en Estambul en 1–2 citas. Abierta 7 días. '
                                                      'Valoración gratis.',
                                                      'Salve su diente natural en lugar de extraerlo: endodoncia '
                                                      'precisa y cómoda en Estambul en 1–2 citas. Abierta 7 días.']},
                          'fr': {'faq': ['Oui, nous pouvons très souvent sauver la dent par un traitement de canal. '
                                         'Le premier examen est gratuit.',
                                         'Oui, nous pouvons très souvent sauver la dent par un traitement de canal.'],
                                 'meta_description': ["Sauvez votre dent naturelle au lieu de l'extraire : "
                                                      'traitement de canal précis et confortable à Istanbul en 1 à 2 '
                                                      'rendez-vous. Ouvert 7 j/7. Évaluation gratuite.',
                                                      "Sauvez votre dent naturelle au lieu de l'extraire : "
                                                      'traitement de canal précis et confortable à Istanbul en 1 à 2 '
                                                      'rendez-vous. Ouvert 7 j/7.']},
                          'it': {'faq': ['Sì, con la devitalizzazione possiamo salvare il dente molto spesso. La '
                                         'prima visita è gratuita.',
                                         'Sì, con la devitalizzazione possiamo salvare il dente molto spesso.'],
                                 'meta_description': ['Salvate il vostro dente invece di estrarlo: devitalizzazione '
                                                      'precisa e confortevole a Istanbul in 1–2 appuntamenti. Aperto '
                                                      '7/7. Valutazione gratuita.',
                                                      'Salvate il vostro dente invece di estrarlo: devitalizzazione '
                                                      'precisa e confortevole a Istanbul in 1–2 appuntamenti. Aperto '
                                                      '7/7.']},
                          'nl': {'faq': ['Ja, met een wortelkanaalbehandeling kunnen we de tand heel vaak redden. '
                                         'Het eerste onderzoek is gratis.',
                                         'Ja, met een wortelkanaalbehandeling kunnen we de tand heel vaak redden.'],
                                 'meta_description': ['Uw eigen tand redden in plaats van trekken: precieze, '
                                                      'comfortabele wortelkanaalbehandeling in Istanbul in 1–2 '
                                                      'afspraken. 7 dagen open. Gratis beoordeling.',
                                                      'Uw eigen tand redden in plaats van trekken: precieze, '
                                                      'comfortabele wortelkanaalbehandeling in Istanbul in 1–2 '
                                                      'afspraken. 7 dagen open.']},
                          'no': {'faq': ['Ja, med rotfylling kan vi svært ofte redde tannen. Første undersøkelse er '
                                         'gratis.',
                                         'Ja, med rotfylling kan vi svært ofte redde tannen.'],
                                 'meta_description': ['Redd din egen tann i stedet for å trekke den: presis, skånsom '
                                                      'rotfylling i Istanbul på 1–2 besøk. Åpent 7 dager. Gratis '
                                                      'vurdering.',
                                                      'Redd din egen tann i stedet for å trekke den: presis, skånsom '
                                                      'rotfylling i Istanbul på 1–2 besøk. Åpent 7 dager.']},
                          'pl': {'faq': ['Tak, leczeniem kanałowym bardzo często ratujemy ząb. Pierwsze badanie jest '
                                         'bezpłatne.',
                                         'Tak, leczeniem kanałowym bardzo często ratujemy ząb.'],
                                 'meta_description': ['Uratuj własny ząb zamiast go usuwać: precyzyjne, komfortowe '
                                                      'leczenie kanałowe w Stambule w 1–2 wizyty. Otwarte 7 dni. '
                                                      'Bezpłatna ocena.',
                                                      'Uratuj własny ząb zamiast go usuwać: precyzyjne, komfortowe '
                                                      'leczenie kanałowe w Stambule w 1–2 wizyty. Otwarte 7 dni.']},
                          'ro': {'faq': ['Da, cu tratament de canal putem salva dintele foarte des. Primul consult '
                                         'este gratuit.',
                                         'Da, cu tratament de canal putem salva dintele foarte des.'],
                                 'meta_description': ['Salvați dintele natural în loc să-l extrageți: tratament de '
                                                      'canal precis și confortabil în Istanbul, în 1–2 ședințe. '
                                                      'Deschis 7 zile. Evaluare gratuită.',
                                                      'Salvați dintele natural în loc să-l extrageți: tratament de '
                                                      'canal precis și confortabil în Istanbul, în 1–2 ședințe. '
                                                      'Deschis 7 zile.']},
                          'ru': {'faq': ['Да, лечением каналов мы очень часто сохраняем зуб. Первичный осмотр '
                                         'бесплатный.',
                                         'Да, лечением каналов мы очень часто сохраняем зуб.'],
                                 'meta_description': ['Сохраните свой зуб вместо удаления: точное и комфортное '
                                                      'лечение каналов в Стамбуле за 1–2 визита. Работаем 7 дней. '
                                                      'Бесплатная оценка.',
                                                      'Сохраните свой зуб вместо удаления: точное и комфортное '
                                                      'лечение каналов в Стамбуле за 1–2 визита. Работаем 7 дней.']},
                          'sv': {'faq': ['Ja, med rotfyllning kan vi mycket ofta rädda tanden. Första undersökningen '
                                         'är kostnadsfri.',
                                         'Ja, med rotfyllning kan vi mycket ofta rädda tanden.'],
                                 'meta_description': ['Rädda din egen tand i stället för att dra ut den: noggrann, '
                                                      'skonsam rotfyllning i Istanbul på 1–2 besök. Öppet 7 dagar. '
                                                      'Gratis bedömning.',
                                                      'Rädda din egen tand i stället för att dra ut den: noggrann, '
                                                      'skonsam rotfyllning i Istanbul på 1–2 besök. Öppet 7 dagar.']},
                          'tr': {'faq': ['Evet, kanal tedavisiyle dişi kurtarma şansımız yüksek. İlk muayene '
                                         'ücretsizdir.',
                                         'Evet, kanal tedavisiyle dişi kurtarma şansımız yüksek.'],
                                 'meta_description': ["Çekim yerine doğal dişinizi kurtarın: İstanbul'da hassas ve "
                                                      'konforlu kanal tedavisi, 1–2 seansta. Haftanın 7 günü açık. '
                                                      'Ücretsiz değerlendirme.',
                                                      "Çekim yerine doğal dişinizi kurtarın: İstanbul'da hassas ve "
                                                      'konforlu kanal tedavisi, 1–2 seansta. Haftanın 7 günü açık.']},
                          'uk': {'faq': ['Так, лікуванням каналів ми дуже часто зберігаємо зуб. Первинний огляд '
                                         'безкоштовний.',
                                         'Так, лікуванням каналів ми дуже часто зберігаємо зуб.'],
                                 'meta_description': ['Збережіть свій зуб замість видалення: точне й комфортне '
                                                      'лікування каналів у Стамбулі за 1–2 візити. Працюємо 7 днів. '
                                                      'Безкоштовна оцінка.',
                                                      'Збережіть свій зуб замість видалення: точне й комфортне '
                                                      'лікування каналів у Стамбулі за 1–2 візити. Працюємо 7 '
                                                      'днів.']}},
 'teeth-whitening': {'ar': {'meta_description': ['تبييض احترافي في العيادة بإسطنبول تحت إشراف الطبيب: أفتح بعدة '
                                                 'درجات في جلسة واحدة وبأمان. تقييم مجاني عبر واتساب.',
                                                 'تبييض احترافي في العيادة بإسطنبول تحت إشراف الطبيب: أفتح بعدة '
                                                 'درجات في جلسة واحدة وبأمان. تقييم عبر واتساب.']},
                     'az': {'meta_description': ['Həkim nəzarətində klinikada peşəkar diş ağartma: təhlükəsiz '
                                                 'şəkildə bir seansda bir neçə ton açıq. WhatsApp-da pulsuz '
                                                 'qiymətləndirmə.',
                                                 'Həkim nəzarətində klinikada peşəkar diş ağartma: təhlükəsiz '
                                                 'şəkildə bir seansda bir neçə ton açıq. WhatsApp-da '
                                                 'qiymətləndirmə.']},
                     'bg': {'meta_description': ['Професионално избелване в клиника в Истанбул под контрола на '
                                                 'зъболекар: безопасно с няколко тона по-светли за едно посещение. '
                                                 'Безплатна оценка в WhatsApp.',
                                                 'Професионално избелване в клиника в Истанбул под контрола на '
                                                 'зъболекар: безопасно с няколко тона по-светли за едно посещение. '
                                                 'Оценка в WhatsApp.']},
                     'da': {'meta_description': ['Professionel tandblegning på klinik i Istanbul under tandlægens '
                                                 'kontrol: flere nuancer lysere på ét besøg, sikkert. Gratis '
                                                 'vurdering på WhatsApp.',
                                                 'Professionel tandblegning på klinik i Istanbul under tandlægens '
                                                 'kontrol: flere nuancer lysere på ét besøg, sikkert. Vurdering på '
                                                 'WhatsApp.']},
                     'de': {'meta_description': ['Professionelles Bleaching in der Praxis in Istanbul, zahnärztlich '
                                                 'überwacht: sicher mehrere Nuancen heller in einer Sitzung. '
                                                 'Kostenlose Einschätzung per WhatsApp.',
                                                 'Professionelles Bleaching in der Praxis in Istanbul, zahnärztlich '
                                                 'überwacht: sicher mehrere Nuancen heller in einer Sitzung. '
                                                 'Einschätzung per WhatsApp.']},
                     'en': {'meta_description': ['Professional in-office teeth whitening in Istanbul, supervised by '
                                                 'a dentist: several shades lighter in one session, safely. Free '
                                                 'assessment on WhatsApp.',
                                                 'Professional in-office teeth whitening in Istanbul, supervised by '
                                                 'a dentist: several shades lighter in one session, safely. '
                                                 'Assessment on WhatsApp.']},
                     'es': {'meta_description': ['Blanqueamiento dental profesional en clínica en Estambul, '
                                                 'supervisado por el dentista: varios tonos más claro en una sesión, '
                                                 'con seguridad. Valoración gratis.',
                                                 'Blanqueamiento dental profesional en clínica en Estambul, '
                                                 'supervisado por el dentista: varios tonos más claro en una sesión, '
                                                 'con seguridad.']},
                     'fr': {'meta_description': ['Blanchiment dentaire professionnel au cabinet à Istanbul, sous '
                                                 'contrôle du dentiste : plusieurs teintes plus clair en une séance, '
                                                 'en toute sécurité. Évaluation gratuite.',
                                                 'Blanchiment dentaire professionnel au cabinet à Istanbul, sous '
                                                 'contrôle du dentiste : plusieurs teintes plus clair en une séance, '
                                                 'en toute sécurité.']},
                     'it': {'meta_description': ['Sbiancamento professionale in studio a Istanbul, sotto controllo '
                                                 'del dentista: diverse tonalità più chiaro in una seduta, in '
                                                 'sicurezza. Valutazione gratuita su WhatsApp.',
                                                 'Sbiancamento professionale in studio a Istanbul, sotto controllo '
                                                 'del dentista: diverse tonalità più chiaro in una seduta, in '
                                                 'sicurezza. Valutazione su WhatsApp.']},
                     'nl': {'meta_description': ['Professioneel tanden bleken in de praktijk in Istanbul, onder '
                                                 'toezicht van de tandarts: veilig meerdere tinten lichter in één '
                                                 'sessie. Gratis beoordeling via WhatsApp.',
                                                 'Professioneel tanden bleken in de praktijk in Istanbul, onder '
                                                 'toezicht van de tandarts: veilig meerdere tinten lichter in één '
                                                 'sessie. Beoordeling via WhatsApp.']},
                     'no': {'meta_description': ['Profesjonell tannbleking på klinikk i Istanbul under tannlegens '
                                                 'kontroll: flere nyanser lysere på ett besøk, trygt. Gratis '
                                                 'vurdering på WhatsApp.',
                                                 'Profesjonell tannbleking på klinikk i Istanbul under tannlegens '
                                                 'kontroll: flere nyanser lysere på ett besøk, trygt. Vurdering på '
                                                 'WhatsApp.']},
                     'pl': {'meta_description': ['Profesjonalne wybielanie w gabinecie w Stambule pod kontrolą '
                                                 'dentysty: bezpiecznie kilka odcieni jaśniej w jedną wizytę. '
                                                 'Bezpłatna ocena na WhatsApp.',
                                                 'Profesjonalne wybielanie w gabinecie w Stambule pod kontrolą '
                                                 'dentysty: bezpiecznie kilka odcieni jaśniej w jedną wizytę. Ocena '
                                                 'na WhatsApp.']},
                     'ro': {'meta_description': ['Albire dentară profesională în cabinet în Istanbul, sub controlul '
                                                 'medicului: câteva nuanțe mai deschis într-o ședință, în siguranță. '
                                                 'Evaluare gratuită pe WhatsApp.',
                                                 'Albire dentară profesională în cabinet în Istanbul, sub controlul '
                                                 'medicului: câteva nuanțe mai deschis într-o ședință, în siguranță. '
                                                 'Evaluare pe WhatsApp.']},
                     'ru': {'meta_description': ['Профессиональное отбеливание в клинике в Стамбуле под контролем '
                                                 'врача: безопасно на несколько тонов светлее за один визит. '
                                                 'Бесплатная оценка в WhatsApp.',
                                                 'Профессиональное отбеливание в клинике в Стамбуле под контролем '
                                                 'врача: безопасно на несколько тонов светлее за один визит. Оценка '
                                                 'в WhatsApp.']},
                     'sv': {'meta_description': ['Professionell tandblekning på klinik i Istanbul under tandläkarens '
                                                 'kontroll: flera nyanser ljusare på ett besök, säkert. Gratis '
                                                 'bedömning via WhatsApp.',
                                                 'Professionell tandblekning på klinik i Istanbul under tandläkarens '
                                                 'kontroll: flera nyanser ljusare på ett besök, säkert. Bedömning '
                                                 'via WhatsApp.']},
                     'tr': {'meta_description': ['Diş hekimi kontrolünde klinikte profesyonel diş beyazlatma: '
                                                 "güvenli şekilde, tek seansta birkaç ton daha açık. WhatsApp'tan "
                                                 'ücretsiz değerlendirme.',
                                                 'Diş hekimi kontrolünde klinikte profesyonel diş beyazlatma: '
                                                 "güvenli şekilde, tek seansta birkaç ton daha açık. WhatsApp'tan "
                                                 'değerlendirme.']},
                     'uk': {'meta_description': ['Професійне відбілювання в клініці в Стамбулі під контролем лікаря: '
                                                 'безпечно на кілька тонів світліше за один візит. Безкоштовна '
                                                 'оцінка у WhatsApp.',
                                                 'Професійне відбілювання в клініці в Стамбулі під контролем лікаря: '
                                                 'безпечно на кілька тонів світліше за один візит. Оцінка у '
                                                 'WhatsApp.']}},
 'tooth-fillings': {'ar': {'meta_description': ['حشوات كومبوزيت بلون السن في إسطنبول: علاج دقيق وغير مؤلم يحافظ على '
                                                'أكبر قدر من السن الطبيعي. مفتوحون 7 أيام. تقييم مجاني.',
                                                'حشوات كومبوزيت بلون السن في إسطنبول: علاج دقيق وغير مؤلم يحافظ على '
                                                'أكبر قدر من السن الطبيعي. مفتوحون 7 أيام.']},
                    'az': {'meta_description': ['Diş rəngində kompozit plomblar: təbii dişi maksimum qoruyan '
                                                'diqqətli və ağrısız müalicə. Həftənin 7 günü açıq. Pulsuz '
                                                'qiymətləndirmə.',
                                                'Diş rəngində kompozit plomblar: təbii dişi maksimum qoruyan '
                                                'diqqətli və ağrısız müalicə. Həftənin 7 günü açıq.']},
                    'bg': {'meta_description': ['Композитни пломби в цвета на зъба в Истанбул: внимателно, '
                                                'безболезнено лечение, което запазва максимално естествения зъб. '
                                                'Работим 7 дни. Безплатна оценка.',
                                                'Композитни пломби в цвета на зъба в Истанбул: внимателно, '
                                                'безболезнено лечение, което запазва максимално естествения зъб. '
                                                'Работим 7 дни.']},
                    'da': {'meta_description': ['Tandfarvede kompositfyldninger i Istanbul: omhyggelig, smertefri '
                                                'behandling, der bevarer mest mulig naturlig tand. Åbent 7 dage. '
                                                'Gratis vurdering.',
                                                'Tandfarvede kompositfyldninger i Istanbul: omhyggelig, smertefri '
                                                'behandling, der bevarer mest mulig naturlig tand. Åbent 7 dage.']},
                    'de': {'meta_description': ['Zahnfarbene Kompositfüllungen in Istanbul: sorgfältige, '
                                                'schmerzfreie Behandlung, die möglichst viel natürlichen Zahn '
                                                'erhält. 7 Tage geöffnet. Kostenlose Einschätzung.',
                                                'Zahnfarbene Kompositfüllungen in Istanbul: sorgfältige, '
                                                'schmerzfreie Behandlung, die möglichst viel natürlichen Zahn '
                                                'erhält. 7 Tage geöffnet.']},
                    'en': {'meta_description': ['Tooth-coloured composite fillings in Istanbul: careful, painless '
                                                'treatment that keeps as much natural tooth as possible. Open 7 '
                                                'days. Free assessment.',
                                                'Tooth-coloured composite fillings in Istanbul: careful, painless '
                                                'treatment that keeps as much natural tooth as possible. Open 7 '
                                                'days.']},
                    'es': {'meta_description': ['Empastes de composite del color del diente en Estambul: tratamiento '
                                                'cuidadoso e indoloro que conserva el máximo de diente natural. '
                                                'Abierta 7 días. Valoración gratis.',
                                                'Empastes de composite del color del diente en Estambul: tratamiento '
                                                'cuidadoso e indoloro que conserva el máximo de diente natural. '
                                                'Abierta 7 días.']},
                    'fr': {'meta_description': ['Plombages en composite couleur dent à Istanbul : soin minutieux et '
                                                'indolore qui préserve un maximum de dent naturelle. Ouvert 7 j/7. '
                                                'Évaluation gratuite.',
                                                'Plombages en composite couleur dent à Istanbul : soin minutieux et '
                                                'indolore qui préserve un maximum de dent naturelle. Ouvert 7 j/7.']},
                    'it': {'meta_description': ['Otturazioni in composito color dente a Istanbul: trattamento '
                                                'accurato e indolore che conserva più dente naturale possibile. '
                                                'Aperto 7/7. Valutazione gratuita.',
                                                'Otturazioni in composito color dente a Istanbul: trattamento '
                                                'accurato e indolore che conserva più dente naturale possibile. '
                                                'Aperto 7/7.']},
                    'nl': {'meta_description': ['Tandkleurige composietvullingen in Istanbul: zorgvuldige, pijnloze '
                                                'behandeling die zoveel mogelijk eigen tand behoudt. 7 dagen open. '
                                                'Gratis beoordeling.',
                                                'Tandkleurige composietvullingen in Istanbul: zorgvuldige, pijnloze '
                                                'behandeling die zoveel mogelijk eigen tand behoudt. 7 dagen open.']},
                    'no': {'meta_description': ['Tannfargede komposittfyllinger i Istanbul: nøye, smertefri '
                                                'behandling som bevarer mest mulig av tannen. Åpent 7 dager. Gratis '
                                                'vurdering.',
                                                'Tannfargede komposittfyllinger i Istanbul: nøye, smertefri '
                                                'behandling som bevarer mest mulig av tannen. Åpent 7 dager.']},
                    'pl': {'meta_description': ['Wypełnienia kompozytowe w kolorze zęba w Stambule: staranne, '
                                                'bezbolesne leczenie, które zachowuje jak najwięcej naturalnego '
                                                'zęba. Otwarte 7 dni. Bezpłatna ocena.',
                                                'Wypełnienia kompozytowe w kolorze zęba w Stambule: staranne, '
                                                'bezbolesne leczenie, które zachowuje jak najwięcej naturalnego '
                                                'zęba. Otwarte 7 dni.']},
                    'ro': {'meta_description': ['Plombe din compozit de culoarea dintelui în Istanbul: tratament '
                                                'atent și nedureros care păstrează cât mai mult din dintele natural. '
                                                'Deschis 7 zile. Evaluare gratuită.',
                                                'Plombe din compozit de culoarea dintelui în Istanbul: tratament '
                                                'atent și nedureros care păstrează cât mai mult din dintele natural. '
                                                'Deschis 7 zile.']},
                    'ru': {'meta_description': ['Композитные пломбы в цвет зуба в Стамбуле: аккуратное '
                                                'безболезненное лечение с максимальным сохранением своего зуба. '
                                                'Работаем 7 дней. Бесплатная оценка.',
                                                'Композитные пломбы в цвет зуба в Стамбуле: аккуратное '
                                                'безболезненное лечение с максимальным сохранением своего зуба. '
                                                'Работаем 7 дней.']},
                    'sv': {'meta_description': ['Tandfärgade kompositfyllningar i Istanbul: noggrann, smärtfri '
                                                'behandling som bevarar så mycket av tanden som möjligt. Öppet 7 '
                                                'dagar. Gratis bedömning.',
                                                'Tandfärgade kompositfyllningar i Istanbul: noggrann, smärtfri '
                                                'behandling som bevarar så mycket av tanden som möjligt. Öppet 7 '
                                                'dagar.']},
                    'tr': {'meta_description': ['Diş renginde kompozit dolgu: doğal dişi olabildiğince koruyan, '
                                                'özenli ve ağrısız tedavi. Haftanın 7 günü açık. Ücretsiz '
                                                'değerlendirme.',
                                                'Diş renginde kompozit dolgu: doğal dişi olabildiğince koruyan, '
                                                'özenli ve ağrısız tedavi. Haftanın 7 günü açık.']},
                    'uk': {'meta_description': ['Композитні пломби в колір зуба в Стамбулі: акуратне безболісне '
                                                'лікування з максимальним збереженням власного зуба. Працюємо 7 '
                                                'днів. Безкоштовна оцінка.',
                                                'Композитні пломби в колір зуба в Стамбулі: акуратне безболісне '
                                                'лікування з максимальним збереженням власного зуба. Працюємо 7 '
                                                'днів.']}},
 'zirconia-crowns': {'ar': {'meta_description': ['تيجان زيركون خالية من المعدن في إسطنبول: طبيعية، قوية ومخططة '
                                                 'للحفاظ على أكبر قدر من السن. نحو أسبوع في إسطنبول. تقييم مجاني.',
                                                 'تيجان زيركون خالية من المعدن في إسطنبول: طبيعية، قوية ومخططة '
                                                 'للحفاظ على أكبر قدر من السن. نحو أسبوع في إسطنبول.']},
                     'az': {'meta_description': ['Metalsız sirkonium taclar: təbii görünüşlü, möhkəm və dişinizi '
                                                 'maksimum qoruyacaq şəkildə planlanır. İstanbulda təxminən bir '
                                                 'həftə. Pulsuz qiymətləndirmə.',
                                                 'Metalsız sirkonium taclar: təbii görünüşlü, möhkəm və dişinizi '
                                                 'maksimum qoruyacaq şəkildə planlanır. İstanbulda təxminən bir '
                                                 'həftə.']},
                     'bg': {'meta_description': ['Безметални циркониеви коронки в Истанбул: естествени, здрави и '
                                                 'планирани да запазят максимално зъба. Около седмица в Истанбул. '
                                                 'Безплатна оценка.',
                                                 'Безметални циркониеви коронки в Истанбул: естествени, здрави и '
                                                 'планирани да запазят максимално зъба. Около седмица в Истанбул.']},
                     'da': {'meta_description': ['Metalfri zirkoniakroner i Istanbul: naturlige, stærke og planlagt '
                                                 'til at bevare mest mulig tand. Cirka en uge i Istanbul. Gratis '
                                                 'vurdering.',
                                                 'Metalfri zirkoniakroner i Istanbul: naturlige, stærke og planlagt '
                                                 'til at bevare mest mulig tand. Cirka en uge i Istanbul.']},
                     'de': {'meta_description': ['Metallfreie Zirkonkronen in Istanbul: natürlich, stabil und so '
                                                 'geplant, dass möglichst viel Zahn erhalten bleibt. Etwa eine Woche '
                                                 'in Istanbul. Kostenlose Einschätzung.',
                                                 'Metallfreie Zirkonkronen in Istanbul: natürlich, stabil und so '
                                                 'geplant, dass möglichst viel Zahn erhalten bleibt. Etwa eine Woche '
                                                 'in Istanbul.']},
                     'en': {'meta_description': ['Metal-free zirconia crowns in Istanbul: natural-looking, strong '
                                                 'and planned to keep as much of your tooth as possible. About one '
                                                 'week in Istanbul. Free assessment.',
                                                 'Metal-free zirconia crowns in Istanbul: natural-looking, strong '
                                                 'and planned to keep as much of your tooth as possible. About one '
                                                 'week in Istanbul.']},
                     'es': {'meta_description': ['Coronas de zirconio sin metal en Estambul: naturales, resistentes '
                                                 'y planificadas para conservar el máximo de diente. Una semana '
                                                 'aprox. en Estambul. Valoración gratis.',
                                                 'Coronas de zirconio sin metal en Estambul: naturales, resistentes '
                                                 'y planificadas para conservar el máximo de diente. Una semana '
                                                 'aprox. en Estambul.']},
                     'fr': {'meta_description': ['Couronnes en zircone sans métal à Istanbul : naturelles, solides '
                                                 'et planifiées pour préserver un maximum de dent. Environ une '
                                                 'semaine à Istanbul. Évaluation gratuite.',
                                                 'Couronnes en zircone sans métal à Istanbul : naturelles, solides '
                                                 'et planifiées pour préserver un maximum de dent. Environ une '
                                                 'semaine à Istanbul.']},
                     'it': {'meta_description': ['Corone in zirconia senza metallo a Istanbul: naturali, resistenti '
                                                 'e pianificate per conservare più dente possibile. Circa una '
                                                 'settimana a Istanbul. Valutazione gratuita.',
                                                 'Corone in zirconia senza metallo a Istanbul: naturali, resistenti '
                                                 'e pianificate per conservare più dente possibile. Circa una '
                                                 'settimana a Istanbul.']},
                     'nl': {'meta_description': ['Metaalvrije zirkonia kronen in Istanbul: natuurlijk, sterk en zo '
                                                 'gepland dat zoveel mogelijk tand behouden blijft. Ongeveer een '
                                                 'week in Istanbul. Gratis beoordeling.',
                                                 'Metaalvrije zirkonia kronen in Istanbul: natuurlijk, sterk en zo '
                                                 'gepland dat zoveel mogelijk tand behouden blijft. Ongeveer een '
                                                 'week in Istanbul.']},
                     'no': {'meta_description': ['Metallfrie zirkoniakroner i Istanbul: naturlige, sterke og '
                                                 'planlagt for å bevare mest mulig tann. Omtrent en uke i Istanbul. '
                                                 'Gratis vurdering.',
                                                 'Metallfrie zirkoniakroner i Istanbul: naturlige, sterke og '
                                                 'planlagt for å bevare mest mulig tann. Omtrent en uke i '
                                                 'Istanbul.']},
                     'pl': {'meta_description': ['Korony cyrkonowe bez metalu w Stambule: naturalne, mocne i '
                                                 'planowane tak, by zachować jak najwięcej zęba. Około tygodnia w '
                                                 'Stambule. Bezpłatna ocena.',
                                                 'Korony cyrkonowe bez metalu w Stambule: naturalne, mocne i '
                                                 'planowane tak, by zachować jak najwięcej zęba. Około tygodnia w '
                                                 'Stambule.']},
                     'ro': {'meta_description': ['Coroane din zirconiu fără metal în Istanbul: naturale, rezistente '
                                                 'și planificate să păstreze cât mai mult din dinte. Cam o săptămână '
                                                 'în Istanbul. Evaluare gratuită.',
                                                 'Coroane din zirconiu fără metal în Istanbul: naturale, rezistente '
                                                 'și planificate să păstreze cât mai mult din dinte. Cam o săptămână '
                                                 'în Istanbul.']},
                     'ru': {'meta_description': ['Безметалловые циркониевые коронки в Стамбуле: естественные, '
                                                 'прочные, с максимальным сохранением зуба. Около недели в Стамбуле. '
                                                 'Бесплатная оценка.',
                                                 'Безметалловые циркониевые коронки в Стамбуле: естественные, '
                                                 'прочные, с максимальным сохранением зуба. Около недели в '
                                                 'Стамбуле.']},
                     'sv': {'meta_description': ['Metallfria zirkoniakronor i Istanbul: naturliga, starka och '
                                                 'planerade för att bevara så mycket tand som möjligt. Ungefär en '
                                                 'vecka i Istanbul. Gratis bedömning.',
                                                 'Metallfria zirkoniakronor i Istanbul: naturliga, starka och '
                                                 'planerade för att bevara så mycket tand som möjligt. Ungefär en '
                                                 'vecka i Istanbul.']},
                     'tr': {'meta_description': ['Metalsiz zirkonyum kaplama: doğal görünümlü, sağlam ve dişinizi '
                                                 "olabildiğince koruyacak şekilde planlanır. İstanbul'da yaklaşık "
                                                 'bir hafta. Ücretsiz değerlendirme.',
                                                 'Metalsiz zirkonyum kaplama: doğal görünümlü, sağlam ve dişinizi '
                                                 "olabildiğince koruyacak şekilde planlanır. İstanbul'da yaklaşık "
                                                 'bir hafta.']},
                     'uk': {'meta_description': ['Безметалеві цирконієві коронки в Стамбулі: природні, міцні, з '
                                                 'максимальним збереженням зуба. Близько тижня в Стамбулі. '
                                                 'Безкоштовна оцінка.',
                                                 'Безметалеві цирконієві коронки в Стамбулі: природні, міцні, з '
                                                 'максимальним збереженням зуба. Близько тижня в Стамбулі.']}}}


def _hash(obj):
    raw = json.dumps({f: getattr(obj, f) for f in FIELDS}, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(raw.encode()).hexdigest()


def _uygula(obj, degisim):
    """Dönüş: değişen alan adları."""
    fields = []
    for alan, (eski, yeni) in degisim.items():
        if alan == "faq":
            faq, degisti = [], False
            for qa in obj.faq or []:
                if isinstance(qa, dict) and (qa.get("answer") or "").strip() == eski.strip():
                    qa = {**qa, "answer": yeni}
                    degisti = True
                faq.append(qa)
            if degisti:
                obj.faq = faq
                fields.append("faq")
        elif (getattr(obj, alan) or "").strip() == eski.strip():
            setattr(obj, alan, yeni)
            fields.append(alan)
    return fields


def forwards(apps, schema_editor):
    Model = apps.get_model('treatments', 'Treatment')
    Translation = apps.get_model('treatments', 'TreatmentTranslation')
    for anahtar, diller in DEGISIM.items():
        obj = Model.objects.filter(**{'slug': anahtar}).first()
        if obj is None:
            continue
        old_hash = _hash(obj)
        fields = _uygula(obj, diller.get("en", {}))
        if fields:
            obj.save(update_fields=fields)
        new_hash = _hash(obj)
        for tr in Translation.objects.filter(**{'treatment': obj}):
            fields = _uygula(tr, diller.get(tr.language_code, {}))
            if new_hash != old_hash and tr.source_hash == old_hash:
                tr.source_hash = new_hash
                fields.append("source_hash")
            if fields:
                tr.save(update_fields=fields)


class Migration(migrations.Migration):
    dependencies = [('treatments', '0005_kompozit_kesmeden_2026_12_01')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
