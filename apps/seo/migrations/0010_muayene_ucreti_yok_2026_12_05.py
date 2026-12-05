"""Muayene ücreti hiçbir yerde belirtilmez (hekim 5.12.2026: "hiçbir yerde muayenemiz ücretsizdir deme, muayene
ücretiyle ilgili hiçbir şey belirtme").

Rehber sayfalarının açıklamalarındaki "Free assessment / ücretsiz değerlendirme" cümleleri (17 dil) kalkar.
Yalnız alan hâlâ eski metinse değişir (admin düzenlemesi korunur); senkron çevirilerin source_hash'i taşınır.
DEGISIM: {slug/anahtar: {dil: {alan: [eski, yeni]}}} — "faq" alanında eski/yeni, yanıt metnidir."""
import hashlib
import json

from django.db import migrations

FIELDS = ("slug", "h1", "lead", "body", "faq", "meta_title", "meta_description")  # SeoTopic.TRANSLATED_FIELDS

DEGISIM = {'dental-care-turkey': {'ar': {'meta_description': ['علاج أسنان في تركيا بلا فريق مبيعات: الفحص يجريه الطبيب، خطة '
                                                    'مكتوبة وعرض سعر ثابت، مفتوحة 7 أيام في إسطنبول. تقييم مجاني عبر '
                                                    'واتساب.',
                                                    'علاج أسنان في تركيا بلا فريق مبيعات: الفحص يجريه الطبيب، خطة '
                                                    'مكتوبة وعرض سعر ثابت، مفتوحة 7 أيام في إسطنبول. تقييم عبر '
                                                    'واتساب.']},
                        'az': {'meta_description': ['Satış komandası olmadan diş müalicəsi: müayinəni həkim aparır, '
                                                    'yazılı plan və sabit təklif, İstanbulda 7 gün açıq. WhatsApp-da '
                                                    'pulsuz qiymətləndirmə.',
                                                    'Satış komandası olmadan diş müalicəsi: müayinəni həkim aparır, '
                                                    'yazılı plan və sabit təklif, İstanbulda 7 gün açıq. WhatsApp-da '
                                                    'qiymətləndirmə.']},
                        'bg': {'meta_description': ['Дентално лечение в Турция без търговски екип: преглед от '
                                                    'зъболекаря, писмен план и фиксирана оферта, 7 дни в Истанбул. '
                                                    'Безплатна оценка в WhatsApp.',
                                                    'Дентално лечение в Турция без търговски екип: преглед от '
                                                    'зъболекаря, писмен план и фиксирана оферта, 7 дни в Истанбул. '
                                                    'Оценка в WhatsApp.']},
                        'da': {'meta_description': ['Tandbehandling i Tyrkiet uden salgsteam: undersøgelse ved '
                                                    'tandlægen, skriftlig plan og fast tilbud, åbent 7 dage i '
                                                    'Istanbul. Gratis vurdering på WhatsApp.',
                                                    'Tandbehandling i Tyrkiet uden salgsteam: undersøgelse ved '
                                                    'tandlægen, skriftlig plan og fast tilbud, åbent 7 dage i '
                                                    'Istanbul. Vurdering på WhatsApp.']},
                        'de': {'meta_description': ['Zahnbehandlung in der Türkei ohne Verkaufsteam: Untersuchung '
                                                    'durch den Zahnarzt, schriftlicher Plan und Festpreis, 7 Tage '
                                                    'geöffnet in Istanbul. Gratis-Einschätzung.',
                                                    'Zahnbehandlung in der Türkei ohne Verkaufsteam: Untersuchung '
                                                    'durch den Zahnarzt, schriftlicher Plan und Festpreis, 7 Tage '
                                                    'geöffnet in Istanbul.']},
                        'en': {'meta_description': ['Dental treatment in Turkey without the sales team: examination '
                                                    'by the dentist, a written plan and fixed quote, open 7 days in '
                                                    'Istanbul. Free WhatsApp assessment.',
                                                    'Dental treatment in Turkey without the sales team: examination '
                                                    'by the dentist, a written plan and fixed quote, open 7 days in '
                                                    'Istanbul. WhatsApp assessment.']},
                        'es': {'meta_description': ['Tratamiento dental en Turquía sin equipo comercial: revisión '
                                                    'por el dentista, plan escrito y presupuesto fijo, abierta 7 '
                                                    'días en Estambul. Valoración gratis.',
                                                    'Tratamiento dental en Turquía sin equipo comercial: revisión '
                                                    'por el dentista, plan escrito y presupuesto fijo, abierta 7 '
                                                    'días en Estambul.']},
                        'fr': {'meta_description': ['Soins dentaires en Turquie sans équipe commerciale : examen par '
                                                    'le dentiste, plan écrit et devis fixe, ouvert 7 j/7 à Istanbul. '
                                                    'Évaluation gratuite sur WhatsApp.',
                                                    'Soins dentaires en Turquie sans équipe commerciale : examen par '
                                                    'le dentiste, plan écrit et devis fixe, ouvert 7 j/7 à Istanbul. '
                                                    'Évaluation sur WhatsApp.']},
                        'it': {'meta_description': ['Cure dentali in Turchia senza team di vendita: visita del '
                                                    'dentista, piano scritto e preventivo fisso, aperto 7/7 a '
                                                    'Istanbul. Valutazione gratuita su WhatsApp.',
                                                    'Cure dentali in Turchia senza team di vendita: visita del '
                                                    'dentista, piano scritto e preventivo fisso, aperto 7/7 a '
                                                    'Istanbul. Valutazione su WhatsApp.']},
                        'nl': {'meta_description': ['Tandheelkundige zorg in Turkije zonder verkoopteam: onderzoek '
                                                    'door de tandarts, schriftelijk plan en vaste offerte, 7 dagen '
                                                    'open in Istanbul. Gratis beoordeling.',
                                                    'Tandheelkundige zorg in Turkije zonder verkoopteam: onderzoek '
                                                    'door de tandarts, schriftelijk plan en vaste offerte, 7 dagen '
                                                    'open in Istanbul.']},
                        'no': {'meta_description': ['Tannbehandling i Tyrkia uten salgsteam: undersøkelse av '
                                                    'tannlegen, skriftlig plan og fast tilbud, åpent 7 dager i '
                                                    'Istanbul. Gratis vurdering på WhatsApp.',
                                                    'Tannbehandling i Tyrkia uten salgsteam: undersøkelse av '
                                                    'tannlegen, skriftlig plan og fast tilbud, åpent 7 dager i '
                                                    'Istanbul. Vurdering på WhatsApp.']},
                        'pl': {'meta_description': ['Leczenie zębów w Turcji bez działu sprzedaży: badanie przez '
                                                    'dentystę, pisemny plan i stała wycena, otwarte 7 dni w '
                                                    'Stambule. Bezpłatna ocena na WhatsApp.',
                                                    'Leczenie zębów w Turcji bez działu sprzedaży: badanie przez '
                                                    'dentystę, pisemny plan i stała wycena, otwarte 7 dni w '
                                                    'Stambule. Ocena na WhatsApp.']},
                        'ro': {'meta_description': ['Tratament dentar în Turcia fără echipă de vânzări: consult '
                                                    'făcut de medic, plan scris și ofertă fixă, deschis 7 zile în '
                                                    'Istanbul. Evaluare gratuită pe WhatsApp.',
                                                    'Tratament dentar în Turcia fără echipă de vânzări: consult '
                                                    'făcut de medic, plan scris și ofertă fixă, deschis 7 zile în '
                                                    'Istanbul. Evaluare pe WhatsApp.']},
                        'ru': {'meta_description': ['Лечение зубов в Турции без отдела продаж: осмотр проводит врач, '
                                                    'письменный план и фиксированная смета, Стамбул, 7 дней в '
                                                    'неделю. Бесплатная оценка в WhatsApp.',
                                                    'Лечение зубов в Турции без отдела продаж: осмотр проводит врач, '
                                                    'письменный план и фиксированная смета, Стамбул, 7 дней в '
                                                    'неделю. Оценка в WhatsApp.']},
                        'sv': {'meta_description': ['Tandvård i Turkiet utan säljteam: undersökning av tandläkaren, '
                                                    'skriftlig plan och fast offert, öppet 7 dagar i Istanbul. '
                                                    'Gratis bedömning via WhatsApp.',
                                                    'Tandvård i Turkiet utan säljteam: undersökning av tandläkaren, '
                                                    'skriftlig plan och fast offert, öppet 7 dagar i Istanbul. '
                                                    'Bedömning via WhatsApp.']},
                        'tr': {'meta_description': ['Satış ekibi olmadan diş tedavisi: muayeneyi diş hekimi yapar, '
                                                    "yazılı plan ve sabit teklif verilir, İstanbul'da 7 gün açık. "
                                                    "WhatsApp'tan ücretsiz değerlendirme.",
                                                    'Satış ekibi olmadan diş tedavisi: muayeneyi diş hekimi yapar, '
                                                    "yazılı plan ve sabit teklif verilir, İstanbul'da 7 gün açık. "
                                                    "WhatsApp'tan değerlendirme."]},
                        'uk': {'meta_description': ['Лікування зубів у Туреччині без відділу продажів: огляд '
                                                    'проводить лікар, письмовий план і фіксований кошторис, Стамбул, '
                                                    '7 днів. Безкоштовна оцінка у WhatsApp.',
                                                    'Лікування зубів у Туреччині без відділу продажів: огляд '
                                                    'проводить лікар, письмовий план і фіксований кошторис, Стамбул, '
                                                    '7 днів. Оцінка у WhatsApp.']}},
 'dental-clinic-istanbul': {'ar': {'meta_description': ['عيادة أسنان عائلية في وسط شيشلي، على بعد محطتي مترو من '
                                                        'تقسيم، مفتوحة 7 أيام. خبرة 35+ عامًا وعرض سعر ثابت مكتوب. '
                                                        'تقييم مجاني عبر واتساب.',
                                                        'عيادة أسنان عائلية في وسط شيشلي، على بعد محطتي مترو من '
                                                        'تقسيم، مفتوحة 7 أيام. خبرة 35+ عامًا وعرض سعر ثابت مكتوب. '
                                                        'تقييم عبر واتساب.']},
                            'az': {'meta_description': ['Şişlinin mərkəzində ailə diş klinikası, Taksimdən iki metro '
                                                        'dayanacağı, həftənin 7 günü açıq. 35+ il təcrübə, yazılı '
                                                        'sabit təklif. WhatsApp-da pulsuz qiymətləndirmə.',
                                                        'Şişlinin mərkəzində ailə diş klinikası, Taksimdən iki metro '
                                                        'dayanacağı, həftənin 7 günü açıq. 35+ il təcrübə, yazılı '
                                                        'sabit təklif. WhatsApp-da qiymətləndirmə.']},
                            'bg': {'meta_description': ['Семейна дентална клиника в центъра на Шишли, на две '
                                                        'метроспирки от Таксим, работи 7 дни в седмицата. 35+ години '
                                                        'опит, фиксирана оферта. Безплатна оценка в WhatsApp.',
                                                        'Семейна дентална клиника в центъра на Шишли, на две '
                                                        'метроспирки от Таксим, работи 7 дни в седмицата. 35+ години '
                                                        'опит, фиксирана оферта. Оценка в WhatsApp.']},
                            'da': {'meta_description': ['Familietandklinik i centrale Şişli, to metrostationer fra '
                                                        'Taksim, åbent 7 dage om ugen. 35+ års erfaring, fast '
                                                        'skriftligt tilbud. Gratis vurdering på WhatsApp.',
                                                        'Familietandklinik i centrale Şişli, to metrostationer fra '
                                                        'Taksim, åbent 7 dage om ugen. 35+ års erfaring, fast '
                                                        'skriftligt tilbud. Vurdering på WhatsApp.']},
                            'de': {'meta_description': ['Familienpraxis im Zentrum von Şişli, zwei Metrostationen '
                                                        'von Taksim, 7 Tage geöffnet. 35+ Jahre Erfahrung, '
                                                        'schriftlicher Festpreis. Gratis-Einschätzung.',
                                                        'Familienpraxis im Zentrum von Şişli, zwei Metrostationen '
                                                        'von Taksim, 7 Tage geöffnet. 35+ Jahre Erfahrung, '
                                                        'schriftlicher Festpreis.']},
                            'en': {'meta_description': ['Family dental clinic in central Şişli, two metro stops from '
                                                        "Taksim, open 7 days a week. 35+ years' experience, fixed "
                                                        'written quotes. Free assessment on WhatsApp.',
                                                        'Family dental clinic in central Şişli, two metro stops from '
                                                        "Taksim, open 7 days a week. 35+ years' experience, fixed "
                                                        'written quotes. Assessment on WhatsApp.']},
                            'es': {'meta_description': ['Clínica familiar en el centro de Şişli, a dos paradas de '
                                                        'metro de Taksim, abierta 7 días. 35+ años de experiencia, '
                                                        'presupuesto fijo. Valoración gratis.',
                                                        'Clínica familiar en el centro de Şişli, a dos paradas de '
                                                        'metro de Taksim, abierta 7 días. 35+ años de experiencia, '
                                                        'presupuesto fijo.']},
                            'fr': {'meta_description': ['Cabinet dentaire familial au cœur de Şişli, à deux stations '
                                                        "de métro de Taksim, ouvert 7 j/7. 35 ans d'expérience, "
                                                        'devis écrit fixe. Évaluation gratuite sur WhatsApp.',
                                                        'Cabinet dentaire familial au cœur de Şişli, à deux stations '
                                                        "de métro de Taksim, ouvert 7 j/7. 35 ans d'expérience, "
                                                        'devis écrit fixe. Évaluation sur WhatsApp.']},
                            'it': {'meta_description': ['Studio di famiglia nel centro di Şişli, a due fermate di '
                                                        'metro da Taksim, aperto 7/7. 35+ anni di esperienza, '
                                                        'preventivo scritto fisso. Valutazione gratuita.',
                                                        'Studio di famiglia nel centro di Şişli, a due fermate di '
                                                        'metro da Taksim, aperto 7/7. 35+ anni di esperienza, '
                                                        'preventivo scritto fisso.']},
                            'nl': {'meta_description': ['Familiepraktijk in hartje Şişli, twee metrohaltes van '
                                                        'Taksim, 7 dagen open. 35+ jaar ervaring, vaste '
                                                        'schriftelijke offerte. Gratis beoordeling via WhatsApp.',
                                                        'Familiepraktijk in hartje Şişli, twee metrohaltes van '
                                                        'Taksim, 7 dagen open. 35+ jaar ervaring, vaste '
                                                        'schriftelijke offerte. Beoordeling via WhatsApp.']},
                            'no': {'meta_description': ['Familietannklinikk i sentrale Şişli, to T-banestasjoner fra '
                                                        'Taksim, åpent 7 dager i uken. 35+ års erfaring, fast '
                                                        'skriftlig tilbud. Gratis vurdering på WhatsApp.',
                                                        'Familietannklinikk i sentrale Şişli, to T-banestasjoner fra '
                                                        'Taksim, åpent 7 dager i uken. 35+ års erfaring, fast '
                                                        'skriftlig tilbud. Vurdering på WhatsApp.']},
                            'pl': {'meta_description': ['Rodzinny gabinet w centrum Şişli, dwie stacje metra od '
                                                        'Taksim, otwarty 7 dni w tygodniu. 35+ lat doświadczenia, '
                                                        'stała pisemna wycena. Bezpłatna ocena na WhatsApp.',
                                                        'Rodzinny gabinet w centrum Şişli, dwie stacje metra od '
                                                        'Taksim, otwarty 7 dni w tygodniu. 35+ lat doświadczenia, '
                                                        'stała pisemna wycena. Ocena na WhatsApp.']},
                            'ro': {'meta_description': ['Clinică de familie în centrul Şişli, la două stații de '
                                                        'metrou de Taksim, deschisă 7 zile. 35+ ani de experiență, '
                                                        'ofertă fixă scrisă. Evaluare gratuită.',
                                                        'Clinică de familie în centrul Şişli, la două stații de '
                                                        'metrou de Taksim, deschisă 7 zile. 35+ ani de experiență, '
                                                        'ofertă fixă scrisă.']},
                            'ru': {'meta_description': ['Семейная стоматология в центре Шишли, две станции метро от '
                                                        'Таксима, работаем 7 дней в неделю. Опыт 35+ лет, '
                                                        'фиксированная смета. Бесплатная оценка в WhatsApp.',
                                                        'Семейная стоматология в центре Шишли, две станции метро от '
                                                        'Таксима, работаем 7 дней в неделю. Опыт 35+ лет, '
                                                        'фиксированная смета. Оценка в WhatsApp.']},
                            'sv': {'meta_description': ['Familjetandklinik i centrala Şişli, två tunnelbanestationer '
                                                        'från Taksim, öppet 7 dagar i veckan. 35+ års erfarenhet, '
                                                        'fast skriftlig offert. Gratis bedömning via WhatsApp.',
                                                        'Familjetandklinik i centrala Şişli, två tunnelbanestationer '
                                                        'från Taksim, öppet 7 dagar i veckan. 35+ års erfarenhet, '
                                                        'fast skriftlig offert. Bedömning via WhatsApp.']},
                            'tr': {'meta_description': ["Şişli'nin merkezinde aile diş kliniği: Taksim'e M2 ile iki "
                                                        'durak, haftanın 7 günü açık. 35+ yıllık deneyim, yazılı '
                                                        "sabit teklif. WhatsApp'tan ücretsiz değerlendirme.",
                                                        "Şişli'nin merkezinde aile diş kliniği: Taksim'e M2 ile iki "
                                                        'durak, haftanın 7 günü açık. 35+ yıllık deneyim, yazılı '
                                                        "sabit teklif. WhatsApp'tan değerlendirme."]},
                            'uk': {'meta_description': ['Сімейна стоматологія в центрі Шишлі, дві станції метро від '
                                                        'Таксима, працюємо 7 днів на тиждень. Досвід 35+ років, '
                                                        'фіксований кошторис. Безкоштовна оцінка у WhatsApp.',
                                                        'Сімейна стоматологія в центрі Шишлі, дві станції метро від '
                                                        'Таксима, працюємо 7 днів на тиждень. Досвід 35+ років, '
                                                        'фіксований кошторис. Оцінка у WhatsApp.']}},
 'dental-surgery-turkey': {'ar': {'meta_description': ['زراعة الأسنان والخلع وأضراس العقل في إسطنبول، بتخطيط ثلاثي '
                                                       'الأبعاد من طبيبة متخصصة في أشعة الفم والوجه والفكين. تقييم '
                                                       'مجاني.',
                                                       'زراعة الأسنان والخلع وأضراس العقل في إسطنبول، بتخطيط ثلاثي '
                                                       'الأبعاد من طبيبة متخصصة في أشعة الفم والوجه والفكين.']},
                           'az': {'meta_description': ['İstanbulda implant, diş çəkimi və ağıl dişləri; ağız-çənə '
                                                       'radiologiyası üzrə təhsilli diş həkimi tərəfindən 3D görüntü '
                                                       'ilə planlanır. Pulsuz qiymətləndirmə.',
                                                       'İstanbulda implant, diş çəkimi və ağıl dişləri; ağız-çənə '
                                                       'radiologiyası üzrə təhsilli diş həkimi tərəfindən 3D görüntü '
                                                       'ilə planlanır.']},
                           'bg': {'meta_description': ['Импланти, екстракции и мъдреци в Истанбул, планирани с 3D '
                                                       'образ от зъболекар със специализация по лицево-челюстна '
                                                       'рентгенология. Безплатна оценка.',
                                                       'Импланти, екстракции и мъдреци в Истанбул, планирани с 3D '
                                                       'образ от зъболекар със специализация по лицево-челюстна '
                                                       'рентгенология.']},
                           'da': {'meta_description': ['Implantater, tandudtrækninger og visdomstænder i Istanbul, '
                                                       '3D-planlagt af en tandlæge uddannet i oral og maxillofacial '
                                                       'radiologi. Gratis vurdering.',
                                                       'Implantater, tandudtrækninger og visdomstænder i Istanbul, '
                                                       '3D-planlagt af en tandlæge uddannet i oral og maxillofacial '
                                                       'radiologi.']},
                           'de': {'meta_description': ['Implantate, Extraktionen und Weisheitszähne in Istanbul, '
                                                       '3D-geplant von einer Zahnärztin mit Ausbildung in '
                                                       'Mund-Kiefer-Radiologie. Kostenlose Einschätzung.',
                                                       'Implantate, Extraktionen und Weisheitszähne in Istanbul, '
                                                       '3D-geplant von einer Zahnärztin mit Ausbildung in '
                                                       'Mund-Kiefer-Radiologie.']},
                           'en': {'meta_description': ['Implant placement, extractions and wisdom teeth in Istanbul, '
                                                       'planned with 3D imaging by a dentist trained in oral and '
                                                       'maxillofacial radiology. Free assessment.',
                                                       'Implant placement, extractions and wisdom teeth in Istanbul, '
                                                       'planned with 3D imaging by a dentist trained in oral and '
                                                       'maxillofacial radiology.']},
                           'es': {'meta_description': ['Implantes, extracciones y muelas del juicio en Estambul, '
                                                       'planificados con imagen 3D por una dentista formada en '
                                                       'radiología oral y maxilofacial. Valoración gratis.',
                                                       'Implantes, extracciones y muelas del juicio en Estambul, '
                                                       'planificados con imagen 3D por una dentista formada en '
                                                       'radiología oral y maxilofacial.']},
                           'fr': {'meta_description': ["Pose d'implants, extractions et dents de sagesse à Istanbul, "
                                                       'planifiées en imagerie 3D par une dentiste formée en '
                                                       'radiologie bucco-maxillo-faciale. Évaluation gratuite.',
                                                       "Pose d'implants, extractions et dents de sagesse à Istanbul, "
                                                       'planifiées en imagerie 3D par une dentiste formée en '
                                                       'radiologie bucco-maxillo-faciale.']},
                           'it': {'meta_description': ['Impianti, estrazioni e denti del giudizio a Istanbul, '
                                                       'pianificati in 3D da una dentista formata in radiologia '
                                                       'odontostomatologica. Valutazione gratuita.',
                                                       'Impianti, estrazioni e denti del giudizio a Istanbul, '
                                                       'pianificati in 3D da una dentista formata in radiologia '
                                                       'odontostomatologica.']},
                           'nl': {'meta_description': ['Implantaten, extracties en verstandskiezen in Istanbul, met '
                                                       '3D-beeldvorming gepland door een tandarts opgeleid in '
                                                       'kaakradiologie. Gratis beoordeling.',
                                                       'Implantaten, extracties en verstandskiezen in Istanbul, met '
                                                       '3D-beeldvorming gepland door een tandarts opgeleid in '
                                                       'kaakradiologie.']},
                           'no': {'meta_description': ['Implantater, tanntrekking og visdomstenner i Istanbul, '
                                                       '3D-planlagt av en tannlege utdannet i oral og maxillofacial '
                                                       'radiologi. Gratis vurdering.',
                                                       'Implantater, tanntrekking og visdomstenner i Istanbul, '
                                                       '3D-planlagt av en tannlege utdannet i oral og maxillofacial '
                                                       'radiologi.']},
                           'pl': {'meta_description': ['Implanty, ekstrakcje i ósemki w Stambule, planowane w 3D '
                                                       'przez dentystkę z wykształceniem w radiologii '
                                                       'szczękowo-twarzowej. Bezpłatna ocena.',
                                                       'Implanty, ekstrakcje i ósemki w Stambule, planowane w 3D '
                                                       'przez dentystkę z wykształceniem w radiologii '
                                                       'szczękowo-twarzowej.']},
                           'ro': {'meta_description': ['Implanturi, extracții și măsele de minte în Istanbul, '
                                                       'planificate 3D de un medic format în radiologie '
                                                       'oro-maxilo-facială. Evaluare gratuită.',
                                                       'Implanturi, extracții și măsele de minte în Istanbul, '
                                                       'planificate 3D de un medic format în radiologie '
                                                       'oro-maxilo-facială.']},
                           'ru': {'meta_description': ['Импланты, удаления и зубы мудрости в Стамбуле: планирование '
                                                       'по 3D-снимку врачом со специализацией в челюстно-лицевой '
                                                       'радиологии. Бесплатная оценка.',
                                                       'Импланты, удаления и зубы мудрости в Стамбуле: планирование '
                                                       'по 3D-снимку врачом со специализацией в челюстно-лицевой '
                                                       'радиологии.']},
                           'sv': {'meta_description': ['Implantat, extraktioner och visdomständer i Istanbul, '
                                                       '3D-planerade av en tandläkare utbildad i oral och '
                                                       'maxillofacial radiologi. Gratis bedömning.',
                                                       'Implantat, extraktioner och visdomständer i Istanbul, '
                                                       '3D-planerade av en tandläkare utbildad i oral och '
                                                       'maxillofacial radiologi.']},
                           'tr': {'meta_description': ["İstanbul'da implant, diş çekimi ve yirmilik dişler; ağız, "
                                                       'diş ve çene radyolojisi eğitimli diş hekimi tarafından 3D '
                                                       'görüntülemeyle planlanır. Ücretsiz değerlendirme.',
                                                       "İstanbul'da implant, diş çekimi ve yirmilik dişler; ağız, "
                                                       'diş ve çene radyolojisi eğitimli diş hekimi tarafından 3D '
                                                       'görüntülemeyle planlanır.']},
                           'uk': {'meta_description': ['Імпланти, видалення і зуби мудрості в Стамбулі: планування '
                                                       'за 3D-знімком лікарем зі спеціалізацією в щелепно-лицевій '
                                                       'радіології. Безкоштовна оцінка.',
                                                       'Імпланти, видалення і зуби мудрості в Стамбулі: планування '
                                                       'за 3D-знімком лікарем зі спеціалізацією в щелепно-лицевій '
                                                       'радіології.']}}}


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
    Model = apps.get_model('seo', 'SeoTopic')
    Translation = apps.get_model('seo', 'SeoTopicTranslation')
    for anahtar, diller in DEGISIM.items():
        obj = Model.objects.filter(**{'key': anahtar}).first()
        if obj is None:
            continue
        old_hash = _hash(obj)
        fields = _uygula(obj, diller.get("en", {}))
        if fields:
            obj.save(update_fields=fields)
        new_hash = _hash(obj)
        for tr in Translation.objects.filter(**{'topic': obj}):
            fields = _uygula(tr, diller.get(tr.language_code, {}))
            if new_hash != old_hash and tr.source_hash == old_hash:
                tr.source_hash = new_hash
                fields.append("source_hash")
            if fields:
                tr.save(update_fields=fields)


class Migration(migrations.Migration):
    dependencies = [('seo', '0009_konumlandirma_kelime_kapsami')]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
