"""
12.12.2026 — hekim: "dentaltourism'deki karalama kampanyası gibi dili değiştir, dbs'deki dile yakınlaştır".
Rehber sayfalarındaki karşılaştırmalı cümleler (satış ekibi, fabrika, reklam bütçesi, ucuz gülüş, çağrı merkezi)
yalnızca ne yaptığımızı söyleyen hâle getirilir — İngilizce kaynak + 16 çeviri.
DEGISIM: {anahtar: {dil: {alan: [eski parça, yeni parça]}}}. Parça alanın içinde hâlâ duruyorsa değiştirilir
(admin düzenlemesi korunur); senkron çevirilerin source_hash'i yeni kaynağa taşınır.
"""
import hashlib
import json

from django.db import migrations

FIELDS = ("slug", "h1", "lead", "body", "faq", "meta_title", "meta_description")  # SeoTopic.TRANSLATED_FIELDS

DEGISIM = {'best-dental-clinic-istanbul': {'ar': {'body': ['أفضل عيادة أسنان في إسطنبول ليست صاحبة أكبر ميزانية إعلانية، بل '
                                                 'التي يفحصك فيها طبيب خبير، ويشرح لك الخيارات، ويحافظ على أسنانك '
                                                 'السليمة.',
                                                 'أفضل عيادة أسنان في إسطنبول لك هي التي يفحصك فيها طبيب خبير، ويشرح '
                                                 'لك الخيارات، ويحافظ على أسنانك السليمة.'],
                                        'lead': ['تبحث عن أفضل عيادة أسنان في إسطنبول؟ اقرأ التقييمات — واطرح '
                                                 'الأسئلة التي تميز الطبيب الجيد عن فريق المبيعات.',
                                                 'تبحث عن أفضل عيادة أسنان في إسطنبول؟ اقرأ التقييمات، واطرح الأسئلة '
                                                 'التي تساعدك على اختيار الطبيب.']},
                                 'az': {'body': ['İstanbulun ən yaxşı diş klinikası ən böyük reklam büdcəsi olan '
                                                 'deyil, təcrübəli həkimin sizi müayinə etdiyi, variantları izah '
                                                 'etdiyi və sağlam dişləri sağlam saxladığı klinikadır.',
                                                 'İstanbulda sizin üçün ən yaxşı diş klinikası təcrübəli həkimin '
                                                 'sizi müayinə etdiyi, variantları izah etdiyi və sağlam dişləri '
                                                 'sağlam saxladığı klinikadır.'],
                                        'lead': ['İstanbulda ən yaxşı diş klinikasını axtarırsınız? Rəyləri oxuyun — '
                                                 'və yaxşı həkimi satış komandasından ayıran sualları verin.',
                                                 'İstanbulda ən yaxşı diş klinikasını axtarırsınız? Rəyləri oxuyun — '
                                                 'və həkim seçməyə kömək edən sualları verin.']},
                                 'bg': {'body': ['Най-добрата дентална клиника в Истанбул не е тази с най-голям '
                                                 'рекламен бюджет. А тази, в която опитен зъболекар ви преглежда, '
                                                 'обяснява възможностите ви и запазва здравите зъби здрави.',
                                                 'Най-добрата дентална клиника в Истанбул за вас е тази, в която '
                                                 'опитен зъболекар ви преглежда, обяснява възможностите ви и запазва '
                                                 'здравите зъби здрави.'],
                                        'lead': ['Търсите най-добрата дентална клиника в Истанбул, Турция? Прочетете '
                                                 'отзивите — и задайте въпросите, които отличават добрия зъболекар '
                                                 'от търговския екип.',
                                                 'Търсите най-добрата дентална клиника в Истанбул, Турция? Прочетете '
                                                 'отзивите — и задайте въпросите, които помагат да изберете '
                                                 'зъболекар.']},
                                 'da': {'body': ['Den bedste tandklinik i Istanbul er ikke den med det største '
                                                 'reklamebudget, men den hvor en erfaren tandlæge undersøger dig, '
                                                 'forklarer mulighederne og lader sunde tænder forblive sunde.',
                                                 'Den bedste tandklinik i Istanbul for dig er en, hvor en erfaren '
                                                 'tandlæge undersøger dig, forklarer mulighederne og lader sunde '
                                                 'tænder forblive sunde.'],
                                        'lead': ['Leder du efter den bedste tandklinik i Istanbul? Læs anmeldelserne '
                                                 '– og stil de spørgsmål, der adskiller en god tandlæge fra et '
                                                 'salgsteam.',
                                                 'Leder du efter den bedste tandklinik i Istanbul? Læs anmeldelserne '
                                                 '– og stil de spørgsmål, der hjælper dig med at vælge en '
                                                 'tandlæge.']},
                                 'de': {'body': ['Die beste Zahnklinik in Istanbul ist nicht die mit dem größten '
                                                 'Werbebudget, sondern die, in der ein erfahrener Zahnarzt Sie '
                                                 'untersucht, Ihnen die Optionen erklärt und gesunde Zähne gesund '
                                                 'lässt.',
                                                 'Die beste Zahnklinik in Istanbul für Sie ist die, in der ein '
                                                 'erfahrener Zahnarzt Sie untersucht, Ihnen die Optionen erklärt und '
                                                 'gesunde Zähne gesund lässt.'],
                                        'lead': ['Sie suchen die beste Zahnklinik in Istanbul? Lesen Sie die '
                                                 'Bewertungen – und stellen Sie die Fragen, die einen guten Zahnarzt '
                                                 'von einem Verkaufsteam unterscheiden.',
                                                 'Sie suchen die beste Zahnklinik in Istanbul? Lesen Sie die '
                                                 'Bewertungen – und stellen Sie die Fragen, die Ihnen bei der Wahl '
                                                 'eines Zahnarztes helfen.']},
                                 'en': {'body': ['The best dentist clinic in Istanbul is not the one with the '
                                                 'biggest advertising budget. It is the one where an experienced '
                                                 'dentist examines you, explains your options and keeps healthy '
                                                 'teeth healthy.',
                                                 'The best dentist clinic in Istanbul for you is one where an '
                                                 'experienced dentist examines you, explains your options and keeps '
                                                 'healthy teeth healthy.'],
                                        'lead': ['Searching for the best dental clinic in Istanbul, Turkey? Read the '
                                                 'reviews — and ask the questions that separate a good dentist from '
                                                 'a sales team.',
                                                 'Searching for the best dental clinic in Istanbul, Turkey? Read the '
                                                 'reviews, and ask the questions that help you choose a dentist.']},
                                 'es': {'body': ['La mejor clínica dental de Estambul no es la que tiene el mayor '
                                                 'presupuesto publicitario, sino aquella en la que un dentista con '
                                                 'experiencia te examina, te explica las opciones y mantiene sanos '
                                                 'los dientes sanos.',
                                                 'La mejor clínica dental de Estambul para ti es aquella en la que '
                                                 'un dentista con experiencia te examina, te explica las opciones y '
                                                 'mantiene sanos los dientes sanos.'],
                                        'lead': ['¿Buscas la mejor clínica dental de Estambul? Lee las opiniones y '
                                                 'haz las preguntas que distinguen a un buen dentista de un equipo '
                                                 'comercial.',
                                                 '¿Buscas la mejor clínica dental de Estambul? Lee las opiniones y '
                                                 'haz las preguntas que te ayudan a elegir dentista.']},
                                 'fr': {'body': ['La meilleure clinique dentaire d’Istanbul n’est pas celle qui a le '
                                                 'plus gros budget publicitaire, mais celle où un dentiste '
                                                 'expérimenté vous examine, vous explique les options et garde vos '
                                                 'dents saines en bonne santé.',
                                                 'La meilleure clinique dentaire d’Istanbul pour vous est celle où '
                                                 'un dentiste expérimenté vous examine, vous explique les options et '
                                                 'garde vos dents saines en bonne santé.'],
                                        'lead': ['Vous cherchez la meilleure clinique dentaire d’Istanbul ? Lisez '
                                                 'les avis – et posez les questions qui distinguent un bon dentiste '
                                                 'd’une équipe commerciale.',
                                                 'Vous cherchez la meilleure clinique dentaire d’Istanbul ? Lisez '
                                                 'les avis – et posez les questions qui aident à choisir un '
                                                 'dentiste.']},
                                 'it': {'body': ['La migliore clinica dentale di Istanbul non è quella con il budget '
                                                 'pubblicitario più alto, ma quella dove un dentista esperto ti '
                                                 'visita, ti spiega le opzioni e mantiene sani i denti sani.',
                                                 'La migliore clinica dentale di Istanbul per te è quella dove un '
                                                 'dentista esperto ti visita, ti spiega le opzioni e mantiene sani i '
                                                 'denti sani.'],
                                        'lead': ['Cerchi la migliore clinica dentale di Istanbul? Leggi le '
                                                 'recensioni – e fai le domande che distinguono un buon dentista da '
                                                 'un team di vendita.',
                                                 'Cerchi la migliore clinica dentale di Istanbul? Leggi le '
                                                 'recensioni – e fai le domande che aiutano a scegliere un '
                                                 'dentista.']},
                                 'nl': {'body': ['De beste tandartskliniek in Istanbul is niet die met het grootste '
                                                 'reclamebudget, maar die waar een ervaren tandarts u onderzoekt, uw '
                                                 'opties uitlegt en gezonde tanden gezond houdt.',
                                                 'De beste tandartskliniek in Istanbul voor u is die waar een '
                                                 'ervaren tandarts u onderzoekt, uw opties uitlegt en gezonde tanden '
                                                 'gezond houdt.'],
                                        'lead': ['Op zoek naar de beste tandarts in Istanbul? Lees de reviews – en '
                                                 'stel de vragen die een goede tandarts onderscheiden van een '
                                                 'verkoopteam.',
                                                 'Op zoek naar de beste tandarts in Istanbul? Lees de reviews – en '
                                                 'stel de vragen die u helpen een tandarts te kiezen.']},
                                 'no': {'body': ['Den beste tannklinikken i Istanbul er ikke den med størst '
                                                 'reklamebudsjett, men den der en erfaren tannlege undersøker deg, '
                                                 'forklarer alternativene og lar friske tenner forbli friske.',
                                                 'Den beste tannklinikken i Istanbul for deg er en der en erfaren '
                                                 'tannlege undersøker deg, forklarer alternativene og lar friske '
                                                 'tenner forbli friske.'],
                                        'lead': ['Leter du etter den beste tannklinikken i Istanbul? Les omtalene – '
                                                 'og still spørsmålene som skiller en god tannlege fra et salgsteam.',
                                                 'Leter du etter den beste tannklinikken i Istanbul? Les omtalene – '
                                                 'og still spørsmålene som hjelper deg å velge tannlege.']},
                                 'pl': {'body': ['Najlepsza klinika w Stambule to nie ta z największym budżetem '
                                                 'reklamowym, ale ta, w której doświadczony dentysta Cię bada, '
                                                 'wyjaśnia opcje i pozostawia zdrowe zęby zdrowymi.',
                                                 'Najlepsza dla Ciebie klinika w Stambule to ta, w której '
                                                 'doświadczony dentysta Cię bada, wyjaśnia opcje i pozostawia zdrowe '
                                                 'zęby zdrowymi.'],
                                        'lead': ['Szukasz najlepszej kliniki stomatologicznej w Stambule? Przeczytaj '
                                                 'opinie – i zadaj pytania, które odróżniają dobrego dentystę od '
                                                 'zespołu sprzedaży.',
                                                 'Szukasz najlepszej kliniki stomatologicznej w Stambule? Przeczytaj '
                                                 'opinie – i zadaj pytania, które pomogą Ci wybrać dentystę.']},
                                 'ro': {'body': ['Cea mai bună clinică din Istanbul nu este cea cu cel mai mare '
                                                 'buget de publicitate, ci cea în care un dentist cu experiență te '
                                                 'consultă, îți explică opțiunile și păstrează sănătoși dinții '
                                                 'sănătoși.',
                                                 'Cea mai bună clinică din Istanbul pentru tine este cea în care un '
                                                 'dentist cu experiență te consultă, îți explică opțiunile și '
                                                 'păstrează sănătoși dinții sănătoși.'],
                                        'lead': ['Cauți cea mai bună clinică stomatologică din Istanbul? Citește '
                                                 'recenziile – și pune întrebările care deosebesc un dentist bun de '
                                                 'o echipă de vânzări.',
                                                 'Cauți cea mai bună clinică stomatologică din Istanbul? Citește '
                                                 'recenziile – și pune întrebările care te ajută să alegi un '
                                                 'dentist.']},
                                 'ru': {'body': ['Лучшая стоматология Стамбула — не та, у которой самый большой '
                                                 'рекламный бюджет, а та, где опытный врач вас осматривает, '
                                                 'объясняет варианты и сохраняет здоровые зубы здоровыми.',
                                                 'Лучшая для вас стоматология Стамбула — та, где опытный врач вас '
                                                 'осматривает, объясняет варианты и сохраняет здоровые зубы '
                                                 'здоровыми.'],
                                        'lead': ['Ищете лучшую стоматологическую клинику в Стамбуле? Читайте отзывы '
                                                 '— и задавайте вопросы, которые отличают хорошего врача от отдела '
                                                 'продаж.',
                                                 'Ищете лучшую стоматологическую клинику в Стамбуле? Читайте отзывы '
                                                 '— и задавайте вопросы, которые помогут выбрать врача.']},
                                 'sv': {'body': ['Den bästa tandkliniken i Istanbul är inte den med störst '
                                                 'reklambudget, utan den där en erfaren tandläkare undersöker dig, '
                                                 'förklarar alternativen och låter friska tänder förbli friska.',
                                                 'Den bästa tandkliniken i Istanbul för dig är den där en erfaren '
                                                 'tandläkare undersöker dig, förklarar alternativen och låter friska '
                                                 'tänder förbli friska.'],
                                        'lead': ['Letar du efter den bästa tandkliniken i Istanbul? Läs omdömena – '
                                                 'och ställ frågorna som skiljer en bra tandläkare från ett '
                                                 'säljteam.',
                                                 'Letar du efter den bästa tandkliniken i Istanbul? Läs omdömena – '
                                                 'och ställ frågorna som hjälper dig att välja tandläkare.']},
                                 'tr': {'body': ["İstanbul'un en iyi diş kliniği en büyük reklam bütçesine sahip "
                                                 'olan değil; deneyimli bir hekimin sizi muayene ettiği, seçenekleri '
                                                 'anlattığı ve sağlıklı dişleri sağlıklı bıraktığı kliniktir.',
                                                 "İstanbul'da sizin için en iyi diş kliniği, deneyimli bir hekimin "
                                                 'sizi muayene ettiği, seçenekleri anlattığı ve sağlıklı dişleri '
                                                 'sağlıklı bıraktığı kliniktir.'],
                                        'lead': ["İstanbul'da en iyi diş kliniğini mi arıyorsunuz? Yorumları okuyun "
                                                 '— ve iyi bir hekimi satış ekibinden ayıran soruları sorun.',
                                                 "İstanbul'da en iyi diş kliniğini mi arıyorsunuz? Yorumları okuyun "
                                                 've hekim seçerken işinize yarayacak soruları sorun.']},
                                 'uk': {'body': ['Найкраща стоматологія Стамбула — не та, що має найбільший '
                                                 'рекламний бюджет, а та, де досвідчений лікар вас оглядає, пояснює '
                                                 'варіанти і зберігає здорові зуби здоровими.',
                                                 'Найкраща для вас стоматологія Стамбула — та, де досвідчений лікар '
                                                 'вас оглядає, пояснює варіанти і зберігає здорові зуби здоровими.'],
                                        'lead': ['Шукаєте найкращу стоматологічну клініку в Стамбулі? Читайте '
                                                 'відгуки — і ставте запитання, які відрізняють хорошого лікаря від '
                                                 'відділу продажів.',
                                                 'Шукаєте найкращу стоматологічну клініку в Стамбулі? Читайте '
                                                 'відгуки — і ставте запитання, які допоможуть обрати лікаря.']}},
 'dental-care-turkey': {'ar': {'lead': ['السياحة العلاجية للأسنان في تركيا أكثر من ابتسامة رخيصة. في عيادتنا في '
                                        'إسطنبول تحصل على طبيب أسنان خبير وتشخيص حقيقي وخطة علاج مصممة لك وحدك.',
                                        'في عيادتنا في إسطنبول تحصل على طبيب أسنان خبير وتشخيص حقيقي وخطة علاج مصممة '
                                        'لك وحدك.'],
                               'meta_description': ['علاج أسنان في تركيا بلا فريق مبيعات: الفحص يجريه الطبيب، خطة '
                                                    'مكتوبة وعرض سعر ثابت، مفتوحة 7 أيام في إسطنبول. تقييم عبر '
                                                    'واتساب.',
                                                    'علاج أسنان في تركيا: الفحص يجريه الطبيب، خطة مكتوبة وعرض سعر '
                                                    'ثابت، مفتوحة 7 أيام في إسطنبول. تقييم عبر واتساب.']},
                        'az': {'lead': ['Türkiyədə diş turizmi ucuz təbəssümdən daha çoxdur. İstanbuldakı '
                                        'klinikamızda təcrübəli stomatoloq, real diaqnoz və yalnız sizin üçün '
                                        'hazırlanmış müalicə planı sizi gözləyir.',
                                        'İstanbuldakı klinikamızda təcrübəli stomatoloq, real diaqnoz və yalnız '
                                        'sizin üçün hazırlanmış müalicə planı sizi gözləyir.'],
                               'meta_description': ['Satış komandası olmadan diş müalicəsi: müayinəni həkim aparır, '
                                                    'yazılı plan və sabit təklif, İstanbulda 7 gün açıq. WhatsApp-da '
                                                    'qiymətləndirmə.',
                                                    'Türkiyədə diş müalicəsi: müayinəni həkim aparır, yazılı plan və '
                                                    'sabit təklif, İstanbulda 7 gün açıq. WhatsApp-da '
                                                    'qiymətləndirmə.']},
                        'bg': {'lead': ['Денталният туризъм в Турция е повече от евтина усмивка. В нашата клиника в '
                                        'Истанбул получавате опитен зъболекар, истинска диагноза и план на лечение, '
                                        'създаден само за вас.',
                                        'В нашата клиника в Истанбул получавате опитен зъболекар, истинска диагноза '
                                        'и план на лечение, създаден само за вас.'],
                               'meta_description': ['Дентално лечение в Турция без търговски екип: преглед от '
                                                    'зъболекаря, писмен план и фиксирана оферта, 7 дни в Истанбул. '
                                                    'Оценка в WhatsApp.',
                                                    'Дентално лечение в Турция: преглед от зъболекаря, писмен план и '
                                                    'фиксирана оферта, 7 дни в Истанбул. Оценка в WhatsApp.']},
                        'da': {'lead': ['Tandturisme i Tyrkiet er mere end et billigt smil. På vores tandklinik i '
                                        'Istanbul får du en erfaren tandlæge, en ægte diagnose og en behandlingsplan '
                                        'lavet kun til dig.',
                                        'På vores tandklinik i Istanbul får du en erfaren tandlæge, en ægte diagnose '
                                        'og en behandlingsplan lavet kun til dig.'],
                               'meta_description': ['Tandbehandling i Tyrkiet uden salgsteam: undersøgelse ved '
                                                    'tandlægen, skriftlig plan og fast tilbud, åbent 7 dage i '
                                                    'Istanbul. Vurdering på WhatsApp.',
                                                    'Tandbehandling i Tyrkiet: undersøgelse ved tandlægen, skriftlig '
                                                    'plan og fast tilbud, åbent 7 dage i Istanbul. Vurdering på '
                                                    'WhatsApp.']},
                        'de': {'lead': ['Zahntourismus in der Türkei ist mehr als ein billiges Lächeln. In unserer '
                                        'Zahnklinik in Istanbul bekommen Sie einen erfahrenen Zahnarzt, eine echte '
                                        'Diagnose und einen Behandlungsplan nur für Sie.',
                                        'In unserer Zahnklinik in Istanbul bekommen Sie einen erfahrenen Zahnarzt, '
                                        'eine echte Diagnose und einen Behandlungsplan nur für Sie.'],
                               'meta_description': ['Zahnbehandlung in der Türkei ohne Verkaufsteam: Untersuchung '
                                                    'durch den Zahnarzt, schriftlicher Plan und Festpreis, 7 Tage '
                                                    'geöffnet in Istanbul.',
                                                    'Zahnbehandlung in der Türkei: Untersuchung durch den Zahnarzt, '
                                                    'schriftlicher Plan und Festpreis, 7 Tage geöffnet in '
                                                    'Istanbul.']},
                        'en': {'lead': ['Dental tourism in Turkey is more than a cheap smile. At our dental clinic '
                                        'in Istanbul you get an experienced dentist, a real diagnosis and a '
                                        'treatment plan made only for you.',
                                        'At our dental clinic in Istanbul you get an experienced dentist, a real '
                                        'diagnosis and a treatment plan made only for you.'],
                               'meta_description': ['Dental treatment in Turkey without the sales team: examination '
                                                    'by the dentist, a written plan and fixed quote, open 7 days in '
                                                    'Istanbul. WhatsApp assessment.',
                                                    'Dental treatment in Turkey: examination by the dentist, a '
                                                    'written plan and fixed quote, open 7 days in Istanbul. WhatsApp '
                                                    'assessment.']},
                        'es': {'lead': ['El turismo dental en Turquía es más que una sonrisa barata. En nuestra '
                                        'clínica dental de Estambul tienes un dentista con experiencia, un '
                                        'diagnóstico real y un plan de tratamiento hecho solo para ti.',
                                        'En nuestra clínica dental de Estambul tienes un dentista con experiencia, '
                                        'un diagnóstico real y un plan de tratamiento hecho solo para ti.'],
                               'meta_description': ['Tratamiento dental en Turquía sin equipo comercial: revisión '
                                                    'por el dentista, plan escrito y presupuesto fijo, abierta 7 '
                                                    'días en Estambul.',
                                                    'Tratamiento dental en Turquía: revisión por el dentista, plan '
                                                    'escrito y presupuesto fijo, abierta 7 días en Estambul.']},
                        'fr': {'lead': ['Le tourisme dentaire en Turquie, c’est plus qu’un sourire bon marché. Dans '
                                        'notre clinique dentaire à Istanbul, vous avez un dentiste expérimenté, un '
                                        'vrai diagnostic et un plan de traitement fait pour vous seul.',
                                        'Dans notre clinique dentaire à Istanbul, vous avez un dentiste expérimenté, '
                                        'un vrai diagnostic et un plan de traitement fait pour vous seul.'],
                               'meta_description': ['Soins dentaires en Turquie sans équipe commerciale : examen par '
                                                    'le dentiste, plan écrit et devis fixe, ouvert 7 j/7 à Istanbul. '
                                                    'Évaluation sur WhatsApp.',
                                                    'Soins dentaires en Turquie : examen par le dentiste, plan écrit '
                                                    'et devis fixe, ouvert 7 j/7 à Istanbul. Évaluation sur '
                                                    'WhatsApp.']},
                        'it': {'lead': ['Il turismo dentale in Turchia è più di un sorriso economico. Nella nostra '
                                        'clinica dentale a Istanbul trovi un dentista esperto, una diagnosi reale e '
                                        'un piano di cura fatto solo per te.',
                                        'Nella nostra clinica dentale a Istanbul trovi un dentista esperto, una '
                                        'diagnosi reale e un piano di cura fatto solo per te.'],
                               'meta_description': ['Cure dentali in Turchia senza team di vendita: visita del '
                                                    'dentista, piano scritto e preventivo fisso, aperto 7/7 a '
                                                    'Istanbul. Valutazione su WhatsApp.',
                                                    'Cure dentali in Turchia: visita del dentista, piano scritto e '
                                                    'preventivo fisso, aperto 7/7 a Istanbul. Valutazione su '
                                                    'WhatsApp.']},
                        'nl': {'lead': ['Tandheelkundig toerisme in Turkije is meer dan een goedkope glimlach. In '
                                        'onze tandartskliniek in Istanbul krijgt u een ervaren tandarts, een echte '
                                        'diagnose en een behandelplan alleen voor u.',
                                        'In onze tandartskliniek in Istanbul krijgt u een ervaren tandarts, een '
                                        'echte diagnose en een behandelplan alleen voor u.'],
                               'meta_description': ['Tandheelkundige zorg in Turkije zonder verkoopteam: onderzoek '
                                                    'door de tandarts, schriftelijk plan en vaste offerte, 7 dagen '
                                                    'open in Istanbul.',
                                                    'Tandheelkundige zorg in Turkije: onderzoek door de tandarts, '
                                                    'schriftelijk plan en vaste offerte, 7 dagen open in Istanbul.']},
                        'no': {'lead': ['Tannturisme i Tyrkia er mer enn et billig smil. På tannklinikken vår i '
                                        'Istanbul får du en erfaren tannlege, en ekte diagnose og en behandlingsplan '
                                        'laget bare for deg.',
                                        'På tannklinikken vår i Istanbul får du en erfaren tannlege, en ekte '
                                        'diagnose og en behandlingsplan laget bare for deg.'],
                               'meta_description': ['Tannbehandling i Tyrkia uten salgsteam: undersøkelse av '
                                                    'tannlegen, skriftlig plan og fast tilbud, åpent 7 dager i '
                                                    'Istanbul. Vurdering på WhatsApp.',
                                                    'Tannbehandling i Tyrkia: undersøkelse av tannlegen, skriftlig '
                                                    'plan og fast tilbud, åpent 7 dager i Istanbul. Vurdering på '
                                                    'WhatsApp.']},
                        'pl': {'lead': ['Turystyka dentystyczna w Turcji to więcej niż tani uśmiech. W naszej '
                                        'klinice w Stambule masz doświadczonego dentystę, prawdziwą diagnozę i plan '
                                        'leczenia stworzony tylko dla Ciebie.',
                                        'W naszej klinice w Stambule masz doświadczonego dentystę, prawdziwą '
                                        'diagnozę i plan leczenia stworzony tylko dla Ciebie.'],
                               'meta_description': ['Leczenie zębów w Turcji bez działu sprzedaży: badanie przez '
                                                    'dentystę, pisemny plan i stała wycena, otwarte 7 dni w '
                                                    'Stambule. Ocena na WhatsApp.',
                                                    'Leczenie zębów w Turcji: badanie przez dentystę, pisemny plan i '
                                                    'stała wycena, otwarte 7 dni w Stambule. Ocena na WhatsApp.']},
                        'ro': {'lead': ['Turismul dentar în Turcia înseamnă mai mult decât un zâmbet ieftin. În '
                                        'clinica noastră din Istanbul ai un dentist cu experiență, un diagnostic '
                                        'real și un plan de tratament făcut doar pentru tine.',
                                        'În clinica noastră din Istanbul ai un dentist cu experiență, un diagnostic '
                                        'real și un plan de tratament făcut doar pentru tine.'],
                               'meta_description': ['Tratament dentar în Turcia fără echipă de vânzări: consult '
                                                    'făcut de medic, plan scris și ofertă fixă, deschis 7 zile în '
                                                    'Istanbul. Evaluare pe WhatsApp.',
                                                    'Tratament dentar în Turcia: consult făcut de medic, plan scris '
                                                    'și ofertă fixă, deschis 7 zile în Istanbul. Evaluare pe '
                                                    'WhatsApp.']},
                        'ru': {'lead': ['Стоматологический туризм в Турции — это больше, чем дешёвая улыбка. В нашей '
                                        'клинике в Стамбуле вас ждёт опытный стоматолог, настоящая диагностика и '
                                        'план лечения только для вас.',
                                        'В нашей клинике в Стамбуле вас ждёт опытный стоматолог, настоящая '
                                        'диагностика и план лечения только для вас.'],
                               'meta_description': ['Лечение зубов в Турции без отдела продаж: осмотр проводит врач, '
                                                    'письменный план и фиксированная смета, Стамбул, 7 дней в '
                                                    'неделю. Оценка в WhatsApp.',
                                                    'Лечение зубов в Турции: осмотр проводит врач, письменный план и '
                                                    'фиксированная смета, Стамбул, 7 дней в неделю. Оценка в '
                                                    'WhatsApp.']},
                        'sv': {'lead': ['Tandturism i Turkiet är mer än ett billigt leende. På vår tandklinik i '
                                        'Istanbul får du en erfaren tandläkare, en riktig diagnos och en '
                                        'behandlingsplan gjord bara för dig.',
                                        'På vår tandklinik i Istanbul får du en erfaren tandläkare, en riktig '
                                        'diagnos och en behandlingsplan gjord bara för dig.'],
                               'meta_description': ['Tandvård i Turkiet utan säljteam: undersökning av tandläkaren, '
                                                    'skriftlig plan och fast offert, öppet 7 dagar i Istanbul. '
                                                    'Bedömning via WhatsApp.',
                                                    'Tandvård i Turkiet: undersökning av tandläkaren, skriftlig plan '
                                                    'och fast offert, öppet 7 dagar i Istanbul. Bedömning via '
                                                    'WhatsApp.']},
                        'tr': {'lead': ["Türkiye'de diş turizmi ucuz bir gülüşten fazlasıdır. İstanbul'daki "
                                        'kliniğimizde deneyimli bir diş hekimi, gerçek bir teşhis ve yalnızca size '
                                        'özel bir tedavi planı sizi bekliyor.',
                                        "İstanbul'daki kliniğimizde deneyimli bir diş hekimi, gerçek bir teşhis ve "
                                        'yalnızca size özel bir tedavi planı sizi bekliyor.'],
                               'meta_description': ['Satış ekibi olmadan diş tedavisi: muayeneyi diş hekimi yapar, '
                                                    "yazılı plan ve sabit teklif verilir, İstanbul'da 7 gün açık. "
                                                    "WhatsApp'tan değerlendirme.",
                                                    "Türkiye'de diş tedavisi: muayeneyi diş hekimi yapar, yazılı "
                                                    "plan ve sabit teklif verilir, İstanbul'da 7 gün açık. "
                                                    "WhatsApp'tan değerlendirme."]},
                        'uk': {'lead': ['Стоматологічний туризм у Туреччині — це більше, ніж дешева усмішка. У нашій '
                                        'клініці в Стамбулі на вас чекає досвідчений стоматолог, справжня '
                                        'діагностика і план лікування лише для вас.',
                                        'У нашій клініці в Стамбулі на вас чекає досвідчений стоматолог, справжня '
                                        'діагностика і план лікування лише для вас.'],
                               'meta_description': ['Лікування зубів у Туреччині без відділу продажів: огляд '
                                                    'проводить лікар, письмовий план і фіксований кошторис, Стамбул, '
                                                    '7 днів. Оцінка у WhatsApp.',
                                                    'Лікування зубів у Туреччині: огляд проводить лікар, письмовий '
                                                    'план і фіксований кошторис, Стамбул, 7 днів. Оцінка у '
                                                    'WhatsApp.']}},
 'dental-clinic-istanbul': {'ar': {'body': ['## طبيب، لا مصنع', '## يعالجك الطبيب بنفسه']},
                            'az': {'body': ['## Həkim, fabrik deyil', '## Sizi həkim özü müalicə edir']},
                            'bg': {'body': ['## Зъболекар, а не фабрика', '## Лекува ви лично зъболекарят']},
                            'da': {'body': ['## En tandlæge, ikke en fabrik',
                                            '## Du behandles af tandlægen personligt']},
                            'de': {'body': ['## Ein Zahnarzt, keine Fabrik',
                                            '## Sie werden persönlich vom Zahnarzt behandelt']},
                            'en': {'body': ['## A dentist, not a factory', '## Treated by the dentist personally']},
                            'es': {'body': ['## Un dentista, no una fábrica',
                                            '## Te trata el dentista personalmente']},
                            'fr': {'body': ['## Un dentiste, pas une usine',
                                            '## Vous êtes soigné par le dentiste lui-même']},
                            'it': {'body': ['## Un dentista, non una fabbrica', '## Ti cura il dentista in persona']},
                            'nl': {'body': ['## Een tandarts, geen fabriek',
                                            '## U wordt persoonlijk door de tandarts behandeld']},
                            'no': {'body': ['## En tannlege, ikke en fabrikk',
                                            '## Du behandles av tannlegen personlig']},
                            'pl': {'body': ['## Dentysta, nie fabryka', '## Leczy Cię osobiście dentysta']},
                            'ro': {'body': ['## Un dentist, nu o fabrică', '## Ești tratat personal de dentist']},
                            'ru': {'body': ['## Врач, а не конвейер', '## Вас лечит сам врач']},
                            'sv': {'body': ['## En tandläkare, inte en fabrik',
                                            '## Du behandlas av tandläkaren personligen']},
                            'tr': {'body': ['## Fabrika değil, hekim', '## Sizi hekim kendisi tedavi eder']},
                            'uk': {'body': ['## Лікар, а не конвеєр', '## Вас лікує сам лікар']}},
 'save-your-natural-teeth': {'en': {'body': ['You are examined and treated by the dentist personally, and your '
                                             'questions are answered by the dentist, not a call centre.',
                                             'You are examined and treated by the dentist personally, and your '
                                             'questions are answered by the dentist.']}},
 'smile-gallery': {'ar': {'lead': ['نتائج حقيقية من عيادتنا، منشورة بموافقة المرضى — وكيف نختار لوناً طبيعياً بدلاً '
                                   'من بياض ساطع واحد للجميع.',
                                   'نتائج حقيقية من عيادتنا، منشورة بموافقة المرضى — وكيف نختار لوناً طبيعياً لكل '
                                   'مريض.']},
                   'az': {'lead': ['Klinikamızdan real nəticələr, pasiyentlərin razılığı ilə dərc edilib — və hamı '
                                   'üçün eyni parlaq ağ əvəzinə təbii rəngi necə seçdiyimiz.',
                                   'Klinikamızdan real nəticələr, pasiyentlərin razılığı ilə dərc edilib — və hər '
                                   'pasiyent üçün təbii rəngi necə seçdiyimiz.']},
                   'bg': {'lead': ['Истински резултати от нашата клиника, публикувани със съгласието на пациентите — '
                                   'и как избираме естествен цвят на зъбите вместо еднакво ярко бяло за всички.',
                                   'Истински резултати от нашата клиника, публикувани със съгласието на пациентите — '
                                   'и как избираме естествен цвят на зъбите за всеки пациент.']},
                   'da': {'lead': ['Ægte resultater fra vores klinik, offentliggjort med patienternes samtykke – og '
                                   'hvordan vi vælger en naturlig farve i stedet for samme skarpe hvide til alle.',
                                   'Ægte resultater fra vores klinik, offentliggjort med patienternes samtykke – og '
                                   'hvordan vi vælger en naturlig farve til hver patient.']},
                   'de': {'lead': ['Echte Ergebnisse aus unserer Klinik, veröffentlicht mit Einverständnis der '
                                   'Patienten – und wie wir eine natürliche Zahnfarbe wählen statt eines '
                                   'einheitlichen grellen Weiß.',
                                   'Echte Ergebnisse aus unserer Klinik, veröffentlicht mit Einverständnis der '
                                   'Patienten – und wie wir für jeden Patienten eine natürliche Zahnfarbe wählen.']},
                   'en': {'lead': ['Real results from our clinic, published with patient consent — and how we choose '
                                   'a natural tooth shade instead of a one-size-fits-all bright white.',
                                   'Real results from our clinic, published with patient consent — and how we choose '
                                   'a natural tooth shade for each patient.']},
                   'es': {'lead': ['Resultados reales de nuestra clínica, publicados con el consentimiento de los '
                                   'pacientes, y cómo elegimos un color natural en lugar de un blanco brillante '
                                   'igual para todos.',
                                   'Resultados reales de nuestra clínica, publicados con el consentimiento de los '
                                   'pacientes, y cómo elegimos un color natural para cada paciente.']},
                   'fr': {'lead': ['De vrais résultats de notre clinique, publiés avec l’accord des patients – et '
                                   'comment nous choisissons une teinte naturelle plutôt qu’un blanc éclatant '
                                   'identique pour tous.',
                                   'De vrais résultats de notre clinique, publiés avec l’accord des patients – et '
                                   'comment nous choisissons une teinte naturelle pour chaque patient.']},
                   'it': {'lead': ['Risultati reali della nostra clinica, pubblicati con il consenso dei pazienti – '
                                   'e come scegliamo un colore naturale invece di un bianco abbagliante uguale per '
                                   'tutti.',
                                   'Risultati reali della nostra clinica, pubblicati con il consenso dei pazienti – '
                                   'e come scegliamo un colore naturale per ogni paziente.']},
                   'nl': {'lead': ['Echte resultaten uit onze kliniek, gepubliceerd met toestemming van patiënten – '
                                   'en hoe we een natuurlijke tandkleur kiezen in plaats van één fel wit voor '
                                   'iedereen.',
                                   'Echte resultaten uit onze kliniek, gepubliceerd met toestemming van patiënten – '
                                   'en hoe we voor elke patiënt een natuurlijke tandkleur kiezen.']},
                   'no': {'lead': ['Ekte resultater fra klinikken vår, publisert med pasientenes samtykke – og '
                                   'hvordan vi velger en naturlig farge i stedet for samme skarpe hvite for alle.',
                                   'Ekte resultater fra klinikken vår, publisert med pasientenes samtykke – og '
                                   'hvordan vi velger en naturlig farge for hver pasient.']},
                   'pl': {'lead': ['Prawdziwe efekty z naszej kliniki, opublikowane za zgodą pacjentów – i jak '
                                   'dobieramy naturalny kolor zamiast jednej jaskrawej bieli dla wszystkich.',
                                   'Prawdziwe efekty z naszej kliniki, opublikowane za zgodą pacjentów – i jak '
                                   'dobieramy naturalny kolor dla każdego pacjenta.']},
                   'ro': {'lead': ['Rezultate reale din clinica noastră, publicate cu acordul pacienților – și cum '
                                   'alegem o nuanță naturală în loc de același alb strălucitor pentru toți.',
                                   'Rezultate reale din clinica noastră, publicate cu acordul pacienților – și cum '
                                   'alegem o nuanță naturală pentru fiecare pacient.']},
                   'ru': {'lead': ['Реальные результаты нашей клиники, опубликованные с согласия пациентов, — и как '
                                   'мы подбираем естественный цвет вместо одинаково яркого белого для всех.',
                                   'Реальные результаты нашей клиники, опубликованные с согласия пациентов, — и как '
                                   'мы подбираем естественный цвет для каждого пациента.']},
                   'sv': {'lead': ['Riktiga resultat från vår klinik, publicerade med patienternas samtycke – och '
                                   'hur vi väljer en naturlig färg i stället för samma skarpa vita för alla.',
                                   'Riktiga resultat från vår klinik, publicerade med patienternas samtycke – och '
                                   'hur vi väljer en naturlig färg för varje patient.']},
                   'tr': {'lead': ['Kliniğimizden gerçek sonuçlar, hasta onayıyla yayınlandı — ve herkese aynı '
                                   'parlak beyaz yerine doğal bir rengi nasıl seçtiğimiz.',
                                   'Kliniğimizden gerçek sonuçlar, hasta onayıyla yayınlandı — ve her hasta için '
                                   'doğal bir diş rengini nasıl seçtiğimiz.']},
                   'uk': {'lead': ['Реальні результати нашої клініки, опубліковані за згодою пацієнтів, — і як ми '
                                   'підбираємо природний колір замість однаково яскравого білого для всіх.',
                                   'Реальні результати нашої клініки, опубліковані за згодою пацієнтів, — і як ми '
                                   'підбираємо природний колір для кожного пацієнта.']}}}


def _hash(obj):
    raw = json.dumps({f: getattr(obj, f) for f in FIELDS}, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(raw.encode()).hexdigest()


def _uygula(obj, degisim):
    """Dönüş: değişen alan adları."""
    fields = []
    for alan, (eski, yeni) in degisim.items():
        metin = getattr(obj, alan) or ""
        if eski in metin:
            setattr(obj, alan, metin.replace(eski, yeni))
            fields.append(alan)
    return fields


def forwards(apps, schema_editor):
    Model = apps.get_model("seo", "SeoTopic")
    Translation = apps.get_model("seo", "SeoTopicTranslation")
    for anahtar, diller in DEGISIM.items():
        obj = Model.objects.filter(key=anahtar).first()
        if obj is None:
            continue
        old_hash = _hash(obj)
        fields = _uygula(obj, diller.get("en", {}))
        if fields:
            obj.save(update_fields=fields)
        new_hash = _hash(obj)
        for tr in Translation.objects.filter(topic=obj):
            fields = _uygula(tr, diller.get(tr.language_code, {}))
            if new_hash != old_hash and tr.source_hash == old_hash:
                tr.source_hash = new_hash
                fields.append("source_hash")
            if fields:
                tr.save(update_fields=fields)


class Migration(migrations.Migration):
    dependencies = [("seo", "0010_muayene_ucreti_yok_2026_12_05")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
