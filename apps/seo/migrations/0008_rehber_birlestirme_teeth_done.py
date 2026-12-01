"""
Rehber birleştirme (1.12.2026, hekim "yap"): teeth-done-in-turkey → dental-care-turkey, 17 dil.
Search Console 90 gün: teeth-done gösterimlerinin %71'i başka rehberle aynı sorguda, en çok dental-care-turkey ile.
- dental-care-turkey: teeth-done bölümleri (nerede / nasıl / sigorta ve ödeme) H2 olarak eklenir, SSS birleşir.
  Gövde hâlâ eski seed metniyse birleşik metin yazılır; admin düzenlediyse teeth-done kısmı SONA eklenir.
- teeth-done'daki yanlış ödeme cümlesi (kredi kartı / taksit) düzeltilmiş hâliyle taşınır: nakit veya havale, kredi kartı yok.
- teeth-done konusu kapanır (is_active=False); eski adresler 301 (Redirect); keyword hedef URL'leri taşınır.
"""
import hashlib
import json

from django.db import migrations

TD, DC = "teeth-done-in-turkey", "dental-care-turkey"
FIELDS = ("slug", "h1", "lead", "body", "faq", "meta_title", "meta_description")  # SeoTopic.TRANSLATED_FIELDS
OLD_TD_SLUGS = {'ar': 'tarkib-al-asnan-fi-turkiya',
 'az': 'turkiyede-dis-etdirmek',
 'bg': 'zabi-v-turtsiya',
 'da': 'faa-lavet-taender-i-tyrkiet',
 'de': 'zaehne-machen-lassen-tuerkei',
 'en': 'getting-teeth-done-in-turkey',
 'es': 'arreglarse-los-dientes-en-turquia',
 'fr': 'se-faire-soigner-les-dents-en-turquie',
 'it': 'rifarsi-i-denti-in-turchia',
 'nl': 'tanden-laten-doen-in-turkije',
 'no': 'fikse-tennene-i-tyrkia',
 'pl': 'leczenie-zebow-w-turcji-poradnik',
 'ro': 'sa-iti-faci-dintii-in-turcia',
 'ru': 'sdelat-zuby-v-turcii',
 'sv': 'fixa-tanderna-i-turkiet',
 'tr': 'turkiyede-dis-yaptirmak-rehber',
 'uk': 'zrobyty-zuby-v-turechchyni'}
DC_SLUGS = {'ar': 'ilaj-al-asnan-fi-turkiya',
 'az': 'turkiyede-dis-mualicesi',
 'bg': 'dentalno-lechenie-v-turtsiya',
 'da': 'tandbehandling-tyrkiet',
 'de': 'zahnbehandlung-tuerkei',
 'en': 'dental-care-turkey',
 'es': 'tratamiento-dental-turquia',
 'fr': 'soins-dentaires-turquie',
 'it': 'cure-dentali-turchia',
 'nl': 'tandarts-turkije',
 'no': 'tannbehandling-tyrkia',
 'pl': 'leczenie-zebow-turcja',
 'ro': 'tratament-dentar-turcia',
 'ru': 'lechenie-zubov-v-turcii',
 'sv': 'tandvard-turkiet',
 'tr': 'turkiye-dis-klinigi',
 'uk': 'likuvannya-zubiv-turechchyna'}
DC_OLD_BODY = {'ar': '## لماذا يختار المرضى عيادة أسنان في تركيا\n'
       '\n'
       'تجمع تركيا بين أطباء أسنان ذوي خبرة وعيادات حديثة وعلاج بتكلفة مناسبة جداً. كثير من مرضانا يعودون إلى بلادهم '
       'بعد أسبوع تقريباً.\n'
       '\n'
       '- أطباء خبراء وتشخيص حديث ثلاثي الأبعاد\n'
       '- تكلفة مناسبة جداً دون التنازل عن جودة المواد\n'
       '- رحلات قصيرة إلى إسطنبول\n'
       '- تواصل مباشر مع طبيبك عبر واتساب\n'
       '\n'
       '## عيادة أم مركز أم مستشفى؟\n'
       '\n'
       'في تركيا عيادات صغيرة وعيادات خاصة ومراكز أسنان كبيرة وأقسام أسنان في المستشفيات. المهم ليس حجم المبنى بل من '
       'يعالجك: طبيب خبير واحد مسؤول عن خطتك كاملة.\n'
       '\n'
       '## ما الذي يميز علاجنا\n'
       '\n'
       'نحافظ على الأسنان الطبيعية أولاً، ونشرح كل خيار بوضوح، ونعطيك سعراً ثابتاً مكتوباً قبل العلاج. لا نوصي '
       'بالزرعات أو القشور أو التيجان إلا عند الحاجة الحقيقية — فعلاج الأسنان أكثر من ابتسامة هوليود.',
 'az': '## Pasiyentlər niyə Türkiyədə klinika seçir\n'
       '\n'
       'Türkiyə təcrübəli stomatoloqları, müasir klinikaları və çox münasib müalicəni birləşdirir. Pasiyentlərimizin '
       'çoxu təxminən bir həftədən sonra evə qayıdır.\n'
       '\n'
       '- Təcrübəli həkimlər və müasir 3D diaqnostika\n'
       '- Avropa ilə müqayisədə çox münasib — materiallardan qənaət etmədən\n'
       '- İstanbula qısa uçuş\n'
       '- WhatsApp-da həkimlə birbaşa əlaqə\n'
       '\n'
       '## Klinika, kabinet, yoxsa xəstəxana?\n'
       '\n'
       'Türkiyədə kiçik kabinetlər, özəl klinikalar, böyük stomatoloji mərkəzlər və xəstəxanaların diş şöbələri var. '
       'Vacib olan binanın böyüklüyü deyil, sizi kimin müalicə etməsidir: bütün plana cavabdeh olan bir təcrübəli '
       'həkim.\n'
       '\n'
       '## Müalicəmizi fərqli edən nədir\n'
       '\n'
       'Əvvəlcə öz dişlərinizi qoruyuruq, hər variantı açıq izah edirik və müalicədən əvvəl yazılı sabit qiymət '
       'veririk. İmplant, vinir və tac yalnız həqiqətən lazım olduqda — stomatologiya Hollywood təbəssümündən daha '
       'çoxdur.',
 'bg': '## Защо пациентите избират дентална клиника в Турция\n'
       '\n'
       'Турция съчетава опитни зъболекари, модерни клиники и много достъпно лечение. Много от нашите пациенти идват '
       'от Европа — включително от България — и се прибират след около седмица.\n'
       '\n'
       '- Опитни зъболекари и модерна 3D диагностика\n'
       '- Много достъпно в сравнение със Западна Европа — без компромиси с материалите\n'
       '- Кратко пътуване до Истанбул\n'
       '- Директен контакт със зъболекаря в WhatsApp\n'
       '\n'
       '## Дентална клиника, кабинет или болница?\n'
       '\n'
       'В Турция ще намерите малки дентални кабинети, частни практики, големи дентални центрове и дентални отделения '
       'в болници. Важно е не колко голяма е сградата, а кой ви лекува: един опитен зъболекар, който отговаря за '
       'целия ви план.\n'
       '\n'
       '## С какво се различава нашата дентална грижа\n'
       '\n'
       'Първо запазваме естествените зъби, обясняваме открито всяка възможност и ви даваме фиксирана писмена оферта '
       'преди лечението. Импланти, фасети и коронки препоръчваме само когато наистина имате нужда от тях — '
       'денталното лечение е повече от холивудска усмивка.',
 'da': '## Hvorfor patienter vælger en tandklinik i Tyrkiet\n'
       '\n'
       'Tyrkiet kombinerer erfarne tandlæger, moderne klinikker og meget overkommelig behandling. Mange af vores '
       'patienter tager hjem efter omkring en uge.\n'
       '\n'
       '- Erfarne tandlæger og moderne 3D-diagnostik\n'
       '- Meget overkommeligt sammenlignet med Vesteuropa – uden at spare på materialer\n'
       '- Korte fly til Istanbul\n'
       '- Direkte kontakt med din tandlæge på WhatsApp\n'
       '\n'
       '## Klinik, praksis eller hospital?\n'
       '\n'
       'I Tyrkiet findes små praksisser, private klinikker, store tandcentre og tandafdelinger på hospitaler. Det '
       'vigtige er ikke bygningens størrelse, men hvem der behandler dig: én erfaren tandlæge, der har ansvaret for '
       'hele din plan.\n'
       '\n'
       '## Det, der gør vores behandling anderledes\n'
       '\n'
       'Vi bevarer de naturlige tænder først, forklarer alle muligheder åbent og giver dig en skriftlig fast pris '
       'før behandlingen. Implantater, facader og kroner kun når du virkelig har brug for dem – tandbehandling er '
       'mere end et Hollywood-smil.',
 'de': '## Warum Patienten eine Zahnklinik in der Türkei wählen\n'
       '\n'
       'Die Türkei verbindet erfahrene Zahnärzte, moderne Kliniken und sehr günstige Behandlung. Viele unserer '
       'Patienten kommen aus Deutschland, Österreich und der Schweiz und fliegen nach etwa einer Woche wieder nach '
       'Hause.\n'
       '\n'
       '- Erfahrene Zahnärzte und moderne 3D-Diagnostik\n'
       '- Sehr günstig im Vergleich zu Westeuropa – ohne Abstriche bei den Materialien\n'
       '- Kurze Flüge nach Istanbul\n'
       '- Direkter WhatsApp-Kontakt mit Ihrem Zahnarzt\n'
       '\n'
       '## Zahnklinik, Zahnarztpraxis oder Krankenhaus?\n'
       '\n'
       'In der Türkei gibt es kleine Praxen, private Zahnarztpraxen, große Zahnzentren und Zahnabteilungen in '
       'Krankenhäusern. Entscheidend ist nicht die Größe des Gebäudes, sondern wer Sie behandelt: ein erfahrener '
       'Zahnarzt, der für Ihren gesamten Plan verantwortlich ist.\n'
       '\n'
       '## Was unsere Zahnbehandlung anders macht\n'
       '\n'
       'Wir erhalten zuerst die eigenen Zähne, erklären jede Option offen und geben Ihnen vor der Behandlung einen '
       'schriftlichen Festpreis. Implantate, Veneers und Kronen empfehlen wir nur, wenn Sie sie wirklich brauchen – '
       'Zahnmedizin ist mehr als ein Hollywood Smile.',
 'en': '## Why patients choose a dental clinic in Turkey\n'
       '\n'
       'Turkey combines experienced dentists, modern clinics and very affordable treatment. Many of our patients '
       'come from the UK, Germany and the Netherlands and fly home after about a week.\n'
       '\n'
       '- Experienced dentists and modern 3D diagnostics\n'
       '- Very affordable compared with Western Europe — without cutting corners on materials\n'
       '- Short flights and easy travel to Istanbul\n'
       '- Direct WhatsApp contact with your dentist\n'
       '\n'
       '## Dental clinic, dental office or dental hospital?\n'
       '\n'
       'In Turkey you will find small dental offices, private dental practices, large dental care centres and dental '
       'departments of hospitals. What matters is not the size of the building but who treats you: one experienced '
       'dentist who is responsible for your whole plan.\n'
       '\n'
       '## What makes our dental care different\n'
       '\n'
       'We save natural teeth first, explain every option openly and give you a fixed written quote before '
       'treatment. Implants, veneers and crowns are recommended only when you truly need them — dental work is more '
       'than a Hollywood smile.',
 'es': '## Por qué elegir una clínica dental en Turquía\n'
       '\n'
       'Turquía reúne dentistas con experiencia, clínicas modernas y un tratamiento muy asequible. Muchos de '
       'nuestros pacientes vuelven a casa tras una semana aproximadamente.\n'
       '\n'
       '- Dentistas con experiencia y diagnóstico 3D moderno\n'
       '- Muy asequible en comparación con Europa occidental, sin recortar en materiales\n'
       '- Vuelos cortos a Estambul\n'
       '- Contacto directo con tu dentista por WhatsApp\n'
       '\n'
       '## ¿Clínica, consulta u hospital?\n'
       '\n'
       'En Turquía hay consultas pequeñas, clínicas privadas, grandes centros dentales y servicios de odontología en '
       'hospitales. Lo importante no es el tamaño del edificio, sino quién te trata: un dentista con experiencia '
       'responsable de todo tu plan.\n'
       '\n'
       '## Qué hace diferente nuestro tratamiento\n'
       '\n'
       'Primero conservamos los dientes naturales, explicamos cada opción con claridad y te damos un presupuesto '
       'cerrado por escrito antes del tratamiento. Implantes, carillas y coronas solo cuando de verdad los '
       'necesitas: la odontología es más que una sonrisa de Hollywood.',
 'fr': '## Pourquoi choisir une clinique dentaire en Turquie\n'
       '\n'
       'La Turquie réunit des dentistes expérimentés, des cliniques modernes et des soins très abordables. Beaucoup '
       'de nos patients viennent de France, de Belgique et de Suisse et rentrent chez eux après environ une '
       'semaine.\n'
       '\n'
       '- Dentistes expérimentés et diagnostic 3D moderne\n'
       '- Très abordable par rapport à l’Europe de l’Ouest – sans rogner sur les matériaux\n'
       '- Vols courts vers Istanbul\n'
       '- Contact direct avec votre dentiste sur WhatsApp\n'
       '\n'
       '## Clinique, cabinet ou hôpital ?\n'
       '\n'
       'En Turquie, on trouve de petits cabinets, des cliniques privées, de grands centres dentaires et des services '
       'dentaires d’hôpitaux. Ce qui compte n’est pas la taille du bâtiment mais qui vous soigne : un dentiste '
       'expérimenté, responsable de tout votre plan.\n'
       '\n'
       '## Ce qui rend nos soins différents\n'
       '\n'
       'Nous préservons d’abord les dents naturelles, expliquons chaque option et vous remettons un devis écrit fixe '
       'avant le traitement. Implants, facettes et couronnes ne sont proposés que si vous en avez vraiment besoin – '
       'les soins dentaires ne se résument pas à un sourire hollywoodien.',
 'it': '## Perché scegliere una clinica dentale in Turchia\n'
       '\n'
       'La Turchia unisce dentisti esperti, cliniche moderne e cure molto convenienti. Molti nostri pazienti '
       'arrivano dall’Italia e dalla Svizzera e tornano a casa dopo circa una settimana.\n'
       '\n'
       '- Dentisti esperti e moderna diagnostica 3D\n'
       '- Molto conveniente rispetto all’Europa occidentale – senza risparmiare sui materiali\n'
       '- Voli brevi per Istanbul\n'
       '- Contatto diretto con il dentista su WhatsApp\n'
       '\n'
       '## Clinica, studio o ospedale?\n'
       '\n'
       'In Turchia ci sono piccoli studi, cliniche private, grandi centri odontoiatrici e reparti ospedalieri. Conta '
       'non la grandezza dell’edificio, ma chi ti cura: un dentista esperto, responsabile di tutto il tuo piano.\n'
       '\n'
       '## Cosa rende diverse le nostre cure\n'
       '\n'
       'Salviamo prima i denti naturali, spieghiamo ogni opzione e ti diamo un preventivo scritto fisso prima della '
       'cura. Impianti, faccette e corone solo se servono davvero – le cure dentali non sono solo un Hollywood '
       'smile.',
 'nl': '## Waarom patiënten kiezen voor een tandartskliniek in Turkije\n'
       '\n'
       'Turkije combineert ervaren tandartsen, moderne klinieken en een zeer betaalbare behandeling. Veel van onze '
       'patiënten komen uit Nederland en België en vliegen na ongeveer een week weer naar huis.\n'
       '\n'
       '- Ervaren tandartsen en moderne 3D-diagnostiek\n'
       '- Zeer betaalbaar vergeleken met West-Europa – zonder te bezuinigen op materialen\n'
       '- Korte vluchten naar Istanbul\n'
       '- Direct WhatsApp-contact met uw tandarts\n'
       '\n'
       '## Kliniek, praktijk of ziekenhuis?\n'
       '\n'
       'In Turkije vindt u kleine tandartspraktijken, privéklinieken, grote tandheelkundige centra en '
       'tandheelkundige afdelingen van ziekenhuizen. Het gaat niet om de grootte van het gebouw, maar om wie u '
       'behandelt: één ervaren tandarts die verantwoordelijk is voor uw hele plan.\n'
       '\n'
       '## Wat onze zorg anders maakt\n'
       '\n'
       'We behouden eerst de eigen tanden, leggen elke optie open uit en geven u vóór de behandeling een '
       'schriftelijke vaste prijs. Implantaten, facings en kronen adviseren we alleen als u ze echt nodig heeft – '
       'tandheelkunde is meer dan een Hollywood smile.',
 'no': '## Hvorfor pasienter velger en tannklinikk i Tyrkia\n'
       '\n'
       'Tyrkia kombinerer erfarne tannleger, moderne klinikker og svært rimelig behandling. Mange av pasientene våre '
       'reiser hjem etter omtrent en uke.\n'
       '\n'
       '- Erfarne tannleger og moderne 3D-diagnostikk\n'
       '- Svært rimelig sammenlignet med Vest-Europa – uten å spare på materialer\n'
       '- Korte flyreiser til Istanbul\n'
       '- Direkte kontakt med tannlegen din på WhatsApp\n'
       '\n'
       '## Klinikk, praksis eller sykehus?\n'
       '\n'
       'I Tyrkia finnes små praksiser, private klinikker, store tannsentre og tannavdelinger på sykehus. Det viktige '
       'er ikke størrelsen på bygget, men hvem som behandler deg: én erfaren tannlege som har ansvaret for hele '
       'planen din.\n'
       '\n'
       '## Det som gjør behandlingen vår annerledes\n'
       '\n'
       'Vi bevarer de naturlige tennene først, forklarer alle alternativer åpent og gir deg en skriftlig fast pris '
       'før behandlingen. Implantater, fasetter og kroner bare når du virkelig trenger dem – tannbehandling er mer '
       'enn et Hollywood-smil.',
 'pl': '## Dlaczego pacjenci wybierają klinikę w Turcji\n'
       '\n'
       'Turcja łączy doświadczonych dentystów, nowoczesne kliniki i bardzo przystępne ceny. Wielu naszych pacjentów '
       'wraca do domu po około tygodniu.\n'
       '\n'
       '- Doświadczeni dentyści i nowoczesna diagnostyka 3D\n'
       '- Bardzo przystępnie w porównaniu z Europą Zachodnią – bez oszczędzania na materiałach\n'
       '- Krótki lot do Stambułu\n'
       '- Bezpośredni kontakt z dentystą na WhatsAppie\n'
       '\n'
       '## Klinika, gabinet czy szpital?\n'
       '\n'
       'W Turcji są małe gabinety, prywatne kliniki, duże centra stomatologiczne i oddziały szpitalne. Liczy się nie '
       'wielkość budynku, ale to, kto Cię leczy: jeden doświadczony dentysta odpowiedzialny za cały plan.\n'
       '\n'
       '## Co wyróżnia nasze leczenie\n'
       '\n'
       'Najpierw ratujemy własne zęby, otwarcie wyjaśniamy każdą opcję i przed leczeniem dajemy pisemną stałą '
       'wycenę. Implanty, licówki i korony tylko wtedy, gdy naprawdę ich potrzebujesz – stomatologia to więcej niż '
       'hollywoodzki uśmiech.',
 'ro': '## De ce aleg pacienții o clinică din Turcia\n'
       '\n'
       'Turcia combină dentiști cu experiență, clinici moderne și tratament foarte accesibil. Mulți dintre pacienții '
       'noștri se întorc acasă după aproximativ o săptămână.\n'
       '\n'
       '- Dentiști cu experiență și diagnostic 3D modern\n'
       '- Foarte accesibil față de Europa de Vest – fără economie la materiale\n'
       '- Zboruri scurte spre Istanbul\n'
       '- Legătură directă cu dentistul pe WhatsApp\n'
       '\n'
       '## Clinică, cabinet sau spital?\n'
       '\n'
       'În Turcia există cabinete mici, clinici private, centre stomatologice mari și secții de stomatologie în '
       'spitale. Contează nu mărimea clădirii, ci cine te tratează: un dentist cu experiență, responsabil de '
       'întregul plan.\n'
       '\n'
       '## Ce face diferit tratamentul nostru\n'
       '\n'
       'Salvăm mai întâi dinții naturali, explicăm deschis fiecare opțiune și îți dăm un preț fix în scris înainte '
       'de tratament. Implanturi, fațete și coroane doar când ai cu adevărat nevoie – stomatologia înseamnă mai mult '
       'decât un zâmbet de Hollywood.',
 'ru': '## Почему пациенты выбирают стоматологию в Турции\n'
       '\n'
       'Турция сочетает опытных стоматологов, современные клиники и очень доступное лечение. Многие наши пациенты '
       'возвращаются домой примерно через неделю.\n'
       '\n'
       '- Опытные врачи и современная 3D-диагностика\n'
       '- Очень доступно по сравнению с Европой — без экономии на материалах\n'
       '- Короткий перелёт в Стамбул\n'
       '- Прямая связь со стоматологом в WhatsApp\n'
       '\n'
       '## Клиника, кабинет или больница?\n'
       '\n'
       'В Турции есть небольшие кабинеты, частные клиники, крупные стоматологические центры и отделения больниц. '
       'Важен не размер здания, а то, кто вас лечит: один опытный врач, отвечающий за весь план.\n'
       '\n'
       '## Чем отличается наше лечение\n'
       '\n'
       'Сначала мы сохраняем свои зубы, честно объясняем каждый вариант и даём письменную фиксированную цену до '
       'начала лечения. Импланты, виниры и коронки — только когда они действительно нужны: стоматология — это '
       'больше, чем голливудская улыбка.',
 'sv': '## Varför patienter väljer en tandklinik i Turkiet\n'
       '\n'
       'Turkiet kombinerar erfarna tandläkare, moderna kliniker och mycket prisvärd behandling. Många av våra '
       'patienter åker hem efter ungefär en vecka.\n'
       '\n'
       '- Erfarna tandläkare och modern 3D-diagnostik\n'
       '- Mycket prisvärt jämfört med Västeuropa – utan att snåla på material\n'
       '- Korta flyg till Istanbul\n'
       '- Direktkontakt med din tandläkare på WhatsApp\n'
       '\n'
       '## Klinik, mottagning eller sjukhus?\n'
       '\n'
       'I Turkiet finns små mottagningar, privata kliniker, stora tandvårdscenter och tandavdelningar på sjukhus. '
       'Det viktiga är inte byggnadens storlek utan vem som behandlar dig: en erfaren tandläkare som ansvarar för '
       'hela din plan.\n'
       '\n'
       '## Det som gör vår vård annorlunda\n'
       '\n'
       'Vi bevarar egna tänder först, förklarar varje alternativ öppet och ger dig ett skriftligt fast pris före '
       'behandlingen. Implantat, skalfasader och kronor bara när du verkligen behöver dem – tandvård är mer än ett '
       'Hollywood-leende.',
 'tr': "## Hastalar neden Türkiye'de bir diş kliniği seçiyor?\n"
       '\n'
       'Türkiye deneyimli diş hekimlerini, modern klinikleri ve oldukça uygun tedaviyi bir araya getirir. Almanya, '
       'Hollanda ve diğer Avrupa ülkelerinden gelen hastalarımızın çoğu yaklaşık bir hafta içinde evine döner.\n'
       '\n'
       '- Deneyimli hekimler ve modern 3D teşhis\n'
       "- Avrupa'ya göre oldukça uygun — malzemeden taviz vermeden\n"
       "- İstanbul'a kısa uçuş\n"
       "- Hekiminizle WhatsApp'tan doğrudan iletişim\n"
       '\n'
       '## Muayenehane, klinik mi hastane mi?\n'
       '\n'
       "Türkiye'de küçük muayenehaneler, özel klinikler, büyük ağız ve diş sağlığı merkezleri ve hastanelerin diş "
       'bölümleri vardır. Önemli olan binanın büyüklüğü değil, sizi kimin tedavi ettiğidir: planınızın tamamından '
       'sorumlu, deneyimli bir hekim.\n'
       '\n'
       '## Tedavimizi farklı kılan ne?\n'
       '\n'
       'Önce kendi dişlerinizi koruruz, her seçeneği açıkça anlatırız ve tedaviden önce yazılı sabit fiyat veririz. '
       'İmplant, lamina ve kaplamayı yalnızca gerçekten gerektiğinde öneririz — diş tedavisi bir Hollywood '
       'gülüşünden ibaret değildir.',
 'uk': '## Чому пацієнти обирають стоматологію в Туреччині\n'
       '\n'
       'Туреччина поєднує досвідчених стоматологів, сучасні клініки і дуже доступне лікування. Багато наших '
       'пацієнтів повертаються додому приблизно за тиждень.\n'
       '\n'
       '- Досвідчені лікарі і сучасна 3D-діагностика\n'
       '- Дуже доступно порівняно з Європою — без економії на матеріалах\n'
       '- Короткий переліт до Стамбула\n'
       '- Прямий зв’язок зі стоматологом у WhatsApp\n'
       '\n'
       '## Клініка, кабінет чи лікарня?\n'
       '\n'
       'У Туреччині є невеликі кабінети, приватні клініки, великі стоматологічні центри і відділення лікарень. '
       'Важливий не розмір будівлі, а те, хто вас лікує: один досвідчений лікар, що відповідає за весь план.\n'
       '\n'
       '## Чим відрізняється наше лікування\n'
       '\n'
       'Спершу ми зберігаємо власні зуби, чесно пояснюємо кожен варіант і даємо письмову фіксовану ціну до початку '
       'лікування. Імпланти, вініри і коронки — лише коли вони справді потрібні: стоматологія — це більше, ніж '
       'голлівудська усмішка.'}
MERGED_BODY = {'ar': '## لماذا يختار المرضى عيادة أسنان في تركيا\n'
       '\n'
       'تجمع تركيا بين أطباء أسنان ذوي خبرة وعيادات حديثة وعلاج بتكلفة مناسبة جداً. كثير من مرضانا يعودون إلى بلادهم '
       'بعد أسبوع تقريباً.\n'
       '\n'
       '- أطباء خبراء وتشخيص حديث ثلاثي الأبعاد\n'
       '- تكلفة مناسبة جداً دون التنازل عن جودة المواد\n'
       '- رحلات قصيرة إلى إسطنبول\n'
       '- تواصل مباشر مع طبيبك عبر واتساب\n'
       '\n'
       '## عيادة أم مركز أم مستشفى؟\n'
       '\n'
       'في تركيا عيادات صغيرة وعيادات خاصة ومراكز أسنان كبيرة وأقسام أسنان في المستشفيات. المهم ليس حجم المبنى بل من '
       'يعالجك: طبيب خبير واحد مسؤول عن خطتك كاملة.\n'
       '\n'
       '## ما الذي يميز علاجنا\n'
       '\n'
       'نحافظ على الأسنان الطبيعية أولاً، ونشرح كل خيار بوضوح، ونعطيك سعراً ثابتاً مكتوباً قبل العلاج. لا نوصي '
       'بالزرعات أو القشور أو التيجان إلا عند الحاجة الحقيقية — فعلاج الأسنان أكثر من ابتسامة هوليود.\n'
       '\n'
       '## هل يجب أن أعالج أسناني في تركيا؟\n'
       '\n'
       'نعم، إذا اخترت طبيباً خبيراً، وقبلت خطة مبنية على تشخيص حقيقي، وخصصت وقتاً كافياً. ولا، إذا اشتريت «باقة '
       'أسنان» جاهزة قبل أن يرى أحد أسنانك. علاج الأسنان أكثر من ابتسامة هوليود.\n'
       '\n'
       '## أين أعمل أسناني في تركيا؟\n'
       '\n'
       'إسطنبول وأنطاليا هما المركزان الرئيسيان. والأهم من المدينة هو الطبيب: الخبرة والشفافية والتقييمات الحقيقية.\n'
       '\n'
       '## خطوة بخطوة\n'
       '\n'
       '1. أرسل صوراً أو أشعة عبر واتساب\n'
       '2. استلم خطة شخصية وسعراً ثابتاً مكتوباً\n'
       '3. احجز رحلتك — ونرتب المواعيد حسبها\n'
       '4. الفحص والمسح ثلاثي الأبعاد في اليوم الأول، ثم العلاج\n'
       '5. المتابعة عبر واتساب بعد العودة\n'
       '\n'
       '## التأمين والدفع\n'
       '\n'
       'تأمين السفر العادي لا يغطي عادة علاج الأسنان المخطط له؛ اسأل شركة التأمين عن تغطية اختيارية للمضاعفات. نقبل '
       'الدفع نقدًا أو بالتحويل المصرفي. لا نقبل بطاقات الائتمان. وستحصل على فاتورة مقابل دفعتك.',
 'az': '## Pasiyentlər niyə Türkiyədə klinika seçir\n'
       '\n'
       'Türkiyə təcrübəli stomatoloqları, müasir klinikaları və çox münasib müalicəni birləşdirir. Pasiyentlərimizin '
       'çoxu təxminən bir həftədən sonra evə qayıdır.\n'
       '\n'
       '- Təcrübəli həkimlər və müasir 3D diaqnostika\n'
       '- Avropa ilə müqayisədə çox münasib — materiallardan qənaət etmədən\n'
       '- İstanbula qısa uçuş\n'
       '- WhatsApp-da həkimlə birbaşa əlaqə\n'
       '\n'
       '## Klinika, kabinet, yoxsa xəstəxana?\n'
       '\n'
       'Türkiyədə kiçik kabinetlər, özəl klinikalar, böyük stomatoloji mərkəzlər və xəstəxanaların diş şöbələri var. '
       'Vacib olan binanın böyüklüyü deyil, sizi kimin müalicə etməsidir: bütün plana cavabdeh olan bir təcrübəli '
       'həkim.\n'
       '\n'
       '## Müalicəmizi fərqli edən nədir\n'
       '\n'
       'Əvvəlcə öz dişlərinizi qoruyuruq, hər variantı açıq izah edirik və müalicədən əvvəl yazılı sabit qiymət '
       'veririk. İmplant, vinir və tac yalnız həqiqətən lazım olduqda — stomatologiya Hollywood təbəssümündən daha '
       'çoxdur.\n'
       '\n'
       '## Türkiyədə diş etdirməliyəmmi?\n'
       '\n'
       'Bəli, əgər təcrübəli həkim seçirsinizsə, real diaqnoza əsaslanan planı qəbul edirsinizsə və kifayət qədər '
       'vaxt ayırırsınızsa. Xeyr, əgər dişlərinizi heç kim görmədən hazır «diş paketi» alırsınızsa. Stomatologiya '
       'Hollywood təbəssümündən daha çoxdur.\n'
       '\n'
       '## Türkiyədə harada diş etdirmək olar?\n'
       '\n'
       'Əsas mərkəzlər İstanbul və Antalyadır. Şəhərdən daha vacib olan həkimdir: təcrübə, şəffaflıq və real '
       'rəylər.\n'
       '\n'
       '## Addım-addım\n'
       '\n'
       '1. WhatsApp-a şəkil və ya rentgen göndərin\n'
       '2. Şəxsi plan və yazılı sabit qiymət alın\n'
       '3. Bilet alın — görüşləri uçuşlarınıza uyğunlaşdırırıq\n'
       '4. Birinci gün müayinə və 3D skan, sonra müalicə\n'
       '5. Evdə WhatsApp-da nəzarət\n'
       '\n'
       '## Sığorta və ödəniş\n'
       '\n'
       'Adi səyahət sığortası adətən planlı diş müalicəsini əhatə etmir; sığortaçınızdan ağırlaşmalar üçün əlavə '
       'təminat barədə soruşun. Nağd pul və ya bank köçürməsi qəbul edirik. Kredit kartı qəbul etmirik. Ödənişiniz '
       'üçün qaimə alırsınız.',
 'bg': '## Защо пациентите избират дентална клиника в Турция\n'
       '\n'
       'Турция съчетава опитни зъболекари, модерни клиники и много достъпно лечение. Много от нашите пациенти идват '
       'от Европа — включително от България — и се прибират след около седмица.\n'
       '\n'
       '- Опитни зъболекари и модерна 3D диагностика\n'
       '- Много достъпно в сравнение със Западна Европа — без компромиси с материалите\n'
       '- Кратко пътуване до Истанбул\n'
       '- Директен контакт със зъболекаря в WhatsApp\n'
       '\n'
       '## Дентална клиника, кабинет или болница?\n'
       '\n'
       'В Турция ще намерите малки дентални кабинети, частни практики, големи дентални центрове и дентални отделения '
       'в болници. Важно е не колко голяма е сградата, а кой ви лекува: един опитен зъболекар, който отговаря за '
       'целия ви план.\n'
       '\n'
       '## С какво се различава нашата дентална грижа\n'
       '\n'
       'Първо запазваме естествените зъби, обясняваме открито всяка възможност и ви даваме фиксирана писмена оферта '
       'преди лечението. Импланти, фасети и коронки препоръчваме само когато наистина имате нужда от тях — '
       'денталното лечение е повече от холивудска усмивка.\n'
       '\n'
       '## Да си направя ли зъбите в Турция?\n'
       '\n'
       'Това е добър избор, ако изберете опитен зъболекар, приемете план на лечение, основан на истинска диагноза, и '
       'си оставите достатъчно време. Лош избор е, ако купите фиксиран „пакет за зъби“, преди някой да е видял '
       'зъбите ви. Денталното лечение е повече от холивудска усмивка.\n'
       '\n'
       '## Къде да си направите зъбите в Турция\n'
       '\n'
       'Истанбул и Анталия са основните центрове. По-важен от града е зъболекарят: опит, прозрачност и реални '
       'отзиви.\n'
       '\n'
       '## Как да си направя зъбите в Турция? Стъпка по стъпка\n'
       '\n'
       '1. Изпратете снимки или рентгенова снимка в WhatsApp\n'
       '2. Получете личен план и фиксирана писмена оферта\n'
       '3. Резервирайте пътуването — ние планираме часовете около него\n'
       '4. Преглед и 3D сканиране в първия ден, след това лечение\n'
       '5. Последваща грижа в WhatsApp, когато сте у дома\n'
       '\n'
       '## Застраховка и плащане\n'
       '\n'
       'Стандартната пътническа застраховка обикновено не покрива планирано дентално лечение; попитайте '
       'застрахователя си за допълнително покритие при усложнения — това предлагат полиците за „дентален туризъм“. '
       'Приемаме плащане в брой или с банков превод. Не приемаме кредитни карти. За плащането получавате фактура.',
 'da': '## Hvorfor patienter vælger en tandklinik i Tyrkiet\n'
       '\n'
       'Tyrkiet kombinerer erfarne tandlæger, moderne klinikker og meget overkommelig behandling. Mange af vores '
       'patienter tager hjem efter omkring en uge.\n'
       '\n'
       '- Erfarne tandlæger og moderne 3D-diagnostik\n'
       '- Meget overkommeligt sammenlignet med Vesteuropa – uden at spare på materialer\n'
       '- Korte fly til Istanbul\n'
       '- Direkte kontakt med din tandlæge på WhatsApp\n'
       '\n'
       '## Klinik, praksis eller hospital?\n'
       '\n'
       'I Tyrkiet findes små praksisser, private klinikker, store tandcentre og tandafdelinger på hospitaler. Det '
       'vigtige er ikke bygningens størrelse, men hvem der behandler dig: én erfaren tandlæge, der har ansvaret for '
       'hele din plan.\n'
       '\n'
       '## Det, der gør vores behandling anderledes\n'
       '\n'
       'Vi bevarer de naturlige tænder først, forklarer alle muligheder åbent og giver dig en skriftlig fast pris '
       'før behandlingen. Implantater, facader og kroner kun når du virkelig har brug for dem – tandbehandling er '
       'mere end et Hollywood-smil.\n'
       '\n'
       '## Skal jeg have lavet tænder i Tyrkiet?\n'
       '\n'
       'Det er et godt valg, hvis du vælger en erfaren tandlæge, accepterer en plan baseret på en ægte diagnose og '
       'afsætter tid nok. Det er et dårligt valg, hvis du køber en færdig "tandpakke", før nogen har set dine '
       'tænder. Tandbehandling er mere end et Hollywood-smil.\n'
       '\n'
       '## Hvor får man lavet tænder i Tyrkiet?\n'
       '\n'
       'Istanbul og Antalya er de vigtigste centre. Vigtigere end byen er tandlægen: erfaring, åbenhed og ægte '
       'anmeldelser.\n'
       '\n'
       '## Trin for trin\n'
       '\n'
       '1. Send billeder eller røntgen på WhatsApp\n'
       '2. Få en personlig plan og en skriftlig fast pris\n'
       '3. Book fly – vi planlægger tiderne efter dem\n'
       '4. Undersøgelse og 3D-scanning dag ét, derefter behandling\n'
       '5. Efterbehandling på WhatsApp hjemme\n'
       '\n'
       '## Forsikring og betaling\n'
       '\n'
       'Almindelig rejseforsikring dækker som regel ikke planlagt tandbehandling; spørg dit forsikringsselskab om en '
       'tillægsdækning for komplikationer. Vi modtager kontanter eller bankoverførsel. Vi modtager ikke kreditkort. '
       'Du får en faktura for din betaling.',
 'de': '## Warum Patienten eine Zahnklinik in der Türkei wählen\n'
       '\n'
       'Die Türkei verbindet erfahrene Zahnärzte, moderne Kliniken und sehr günstige Behandlung. Viele unserer '
       'Patienten kommen aus Deutschland, Österreich und der Schweiz und fliegen nach etwa einer Woche wieder nach '
       'Hause.\n'
       '\n'
       '- Erfahrene Zahnärzte und moderne 3D-Diagnostik\n'
       '- Sehr günstig im Vergleich zu Westeuropa – ohne Abstriche bei den Materialien\n'
       '- Kurze Flüge nach Istanbul\n'
       '- Direkter WhatsApp-Kontakt mit Ihrem Zahnarzt\n'
       '\n'
       '## Zahnklinik, Zahnarztpraxis oder Krankenhaus?\n'
       '\n'
       'In der Türkei gibt es kleine Praxen, private Zahnarztpraxen, große Zahnzentren und Zahnabteilungen in '
       'Krankenhäusern. Entscheidend ist nicht die Größe des Gebäudes, sondern wer Sie behandelt: ein erfahrener '
       'Zahnarzt, der für Ihren gesamten Plan verantwortlich ist.\n'
       '\n'
       '## Was unsere Zahnbehandlung anders macht\n'
       '\n'
       'Wir erhalten zuerst die eigenen Zähne, erklären jede Option offen und geben Ihnen vor der Behandlung einen '
       'schriftlichen Festpreis. Implantate, Veneers und Kronen empfehlen wir nur, wenn Sie sie wirklich brauchen – '
       'Zahnmedizin ist mehr als ein Hollywood Smile.\n'
       '\n'
       '## Sollte ich mir die Zähne in der Türkei machen lassen?\n'
       '\n'
       'Es ist eine gute Wahl, wenn Sie einen erfahrenen Zahnarzt wählen, einen Plan auf Basis einer echten Diagnose '
       'akzeptieren und genug Zeit einplanen. Es ist eine schlechte Wahl, wenn Sie ein festes „Zahnpaket“ kaufen, '
       'bevor jemand Ihre Zähne gesehen hat. Zahnmedizin ist mehr als ein Hollywood Smile.\n'
       '\n'
       '## Wo lässt man sich in der Türkei die Zähne machen?\n'
       '\n'
       'Istanbul und Antalya sind die wichtigsten Zentren. Wichtiger als die Stadt ist der Zahnarzt: Erfahrung, '
       'Transparenz und echte Bewertungen.\n'
       '\n'
       '## Ablauf Schritt für Schritt\n'
       '\n'
       '1. Fotos oder Röntgenbild per WhatsApp senden\n'
       '2. Persönlichen Plan und schriftlichen Festpreis erhalten\n'
       '3. Flüge buchen – wir planen die Termine danach\n'
       '4. Untersuchung und 3D-Scan am ersten Tag, dann Behandlung\n'
       '5. Nachsorge per WhatsApp zu Hause\n'
       '\n'
       '## Versicherung und Bezahlung\n'
       '\n'
       'Eine normale Reiseversicherung deckt geplante Zahnbehandlungen meist nicht ab; fragen Sie Ihre Versicherung '
       'nach einer optionalen Komplikationsdeckung. Wir akzeptieren Barzahlung oder Banküberweisung. Kreditkarten '
       'akzeptieren wir nicht. Für Ihre Zahlung erhalten Sie eine Rechnung.',
 'en': '## Why patients choose a dental clinic in Turkey\n'
       '\n'
       'Turkey combines experienced dentists, modern clinics and very affordable treatment. Many of our patients '
       'come from the UK, Germany and the Netherlands and fly home after about a week.\n'
       '\n'
       '- Experienced dentists and modern 3D diagnostics\n'
       '- Very affordable compared with Western Europe — without cutting corners on materials\n'
       '- Short flights and easy travel to Istanbul\n'
       '- Direct WhatsApp contact with your dentist\n'
       '\n'
       '## Dental clinic, dental office or dental hospital?\n'
       '\n'
       'In Turkey you will find small dental offices, private dental practices, large dental care centres and dental '
       'departments of hospitals. What matters is not the size of the building but who treats you: one experienced '
       'dentist who is responsible for your whole plan.\n'
       '\n'
       '## What makes our dental care different\n'
       '\n'
       'We save natural teeth first, explain every option openly and give you a fixed written quote before '
       'treatment. Implants, veneers and crowns are recommended only when you truly need them — dental work is more '
       'than a Hollywood smile.\n'
       '\n'
       '## Should I get my teeth done in Turkey?\n'
       '\n'
       'It is a good choice if you pick an experienced dentist, accept a treatment plan based on a real diagnosis '
       'and allow enough time. It is a bad choice if you buy a fixed "teeth package" before anyone has seen your '
       'teeth. Dental work is more than a Hollywood smile.\n'
       '\n'
       '## Where to get teeth done in Turkey\n'
       '\n'
       'Istanbul and Antalya are the main centres. More important than the city is the dentist: experience, '
       'transparency and real reviews.\n'
       '\n'
       '## How do I get my teeth done in Turkey? Step by step\n'
       '\n'
       '1. Send photos or an X-ray on WhatsApp\n'
       '2. Receive a personal plan and a fixed written quote\n'
       '3. Book flights — we plan appointments around them\n'
       '4. Examination and 3D scan on day one, then treatment\n'
       '5. Aftercare on WhatsApp when you are home\n'
       '\n'
       '## Dental travel insurance and payment\n'
       '\n'
       'Standard travel insurance usually does not cover planned dental treatment; ask your insurer about optional '
       'complication cover — this is what "dental tourism insurance" policies offer. We accept cash or bank '
       'transfer. We do not accept credit cards. You receive an invoice for your payment.',
 'es': '## Por qué elegir una clínica dental en Turquía\n'
       '\n'
       'Turquía reúne dentistas con experiencia, clínicas modernas y un tratamiento muy asequible. Muchos de '
       'nuestros pacientes vuelven a casa tras una semana aproximadamente.\n'
       '\n'
       '- Dentistas con experiencia y diagnóstico 3D moderno\n'
       '- Muy asequible en comparación con Europa occidental, sin recortar en materiales\n'
       '- Vuelos cortos a Estambul\n'
       '- Contacto directo con tu dentista por WhatsApp\n'
       '\n'
       '## ¿Clínica, consulta u hospital?\n'
       '\n'
       'En Turquía hay consultas pequeñas, clínicas privadas, grandes centros dentales y servicios de odontología en '
       'hospitales. Lo importante no es el tamaño del edificio, sino quién te trata: un dentista con experiencia '
       'responsable de todo tu plan.\n'
       '\n'
       '## Qué hace diferente nuestro tratamiento\n'
       '\n'
       'Primero conservamos los dientes naturales, explicamos cada opción con claridad y te damos un presupuesto '
       'cerrado por escrito antes del tratamiento. Implantes, carillas y coronas solo cuando de verdad los '
       'necesitas: la odontología es más que una sonrisa de Hollywood.\n'
       '\n'
       '## ¿Debo arreglarme los dientes en Turquía?\n'
       '\n'
       'Es una buena opción si eliges un dentista con experiencia, aceptas un plan basado en un diagnóstico real y '
       'te das tiempo suficiente. Es una mala opción si compras un «paquete de dientes» cerrado antes de que nadie '
       'vea tus dientes. La odontología es más que una sonrisa de Hollywood.\n'
       '\n'
       '## ¿Dónde hacerse los dientes en Turquía?\n'
       '\n'
       'Estambul y Antalya son los principales centros. Más importante que la ciudad es el dentista: experiencia, '
       'transparencia y opiniones reales.\n'
       '\n'
       '## Paso a paso\n'
       '\n'
       '1. Envía fotos o una radiografía por WhatsApp\n'
       '2. Recibe un plan personal y un presupuesto cerrado por escrito\n'
       '3. Reserva vuelos; organizamos las citas en función de ellos\n'
       '4. Exploración y escáner 3D el primer día, luego el tratamiento\n'
       '5. Seguimiento por WhatsApp en casa\n'
       '\n'
       '## Seguro y pago\n'
       '\n'
       'El seguro de viaje normal no suele cubrir tratamientos dentales programados; pregunta a tu aseguradora por '
       'una cobertura opcional de complicaciones. Aceptamos efectivo o transferencia bancaria. No aceptamos tarjetas '
       'de crédito. Recibirá una factura por su pago.',
 'fr': '## Pourquoi choisir une clinique dentaire en Turquie\n'
       '\n'
       'La Turquie réunit des dentistes expérimentés, des cliniques modernes et des soins très abordables. Beaucoup '
       'de nos patients viennent de France, de Belgique et de Suisse et rentrent chez eux après environ une '
       'semaine.\n'
       '\n'
       '- Dentistes expérimentés et diagnostic 3D moderne\n'
       '- Très abordable par rapport à l’Europe de l’Ouest – sans rogner sur les matériaux\n'
       '- Vols courts vers Istanbul\n'
       '- Contact direct avec votre dentiste sur WhatsApp\n'
       '\n'
       '## Clinique, cabinet ou hôpital ?\n'
       '\n'
       'En Turquie, on trouve de petits cabinets, des cliniques privées, de grands centres dentaires et des services '
       'dentaires d’hôpitaux. Ce qui compte n’est pas la taille du bâtiment mais qui vous soigne : un dentiste '
       'expérimenté, responsable de tout votre plan.\n'
       '\n'
       '## Ce qui rend nos soins différents\n'
       '\n'
       'Nous préservons d’abord les dents naturelles, expliquons chaque option et vous remettons un devis écrit fixe '
       'avant le traitement. Implants, facettes et couronnes ne sont proposés que si vous en avez vraiment besoin – '
       'les soins dentaires ne se résument pas à un sourire hollywoodien.\n'
       '\n'
       '## Faut-il se faire soigner les dents en Turquie ?\n'
       '\n'
       'C’est un bon choix si vous choisissez un dentiste expérimenté, acceptez un plan fondé sur un vrai diagnostic '
       'et prenez assez de temps. C’est un mauvais choix si vous achetez un « forfait dents » avant que quiconque '
       'ait vu vos dents. Les soins dentaires ne se résument pas à un sourire hollywoodien.\n'
       '\n'
       '## Où se faire soigner les dents en Turquie ?\n'
       '\n'
       'Istanbul et Antalya sont les principaux centres. Plus que la ville, c’est le dentiste qui compte : '
       'expérience, transparence et vrais avis.\n'
       '\n'
       '## Étape par étape\n'
       '\n'
       '1. Envoyez des photos ou une radio sur WhatsApp\n'
       '2. Recevez un plan personnel et un devis écrit fixe\n'
       '3. Réservez vos vols – nous organisons les rendez-vous en fonction\n'
       '4. Examen et scanner 3D le premier jour, puis traitement\n'
       '5. Suivi sur WhatsApp une fois chez vous\n'
       '\n'
       '## Assurance et paiement\n'
       '\n'
       'L’assurance voyage classique ne couvre généralement pas les soins dentaires programmés ; demandez à votre '
       'assureur une couverture optionnelle en cas de complication. Nous acceptons les espèces ou le virement '
       "bancaire. Nous n'acceptons pas les cartes bancaires. Vous recevez une facture pour votre paiement.",
 'it': '## Perché scegliere una clinica dentale in Turchia\n'
       '\n'
       'La Turchia unisce dentisti esperti, cliniche moderne e cure molto convenienti. Molti nostri pazienti '
       'arrivano dall’Italia e dalla Svizzera e tornano a casa dopo circa una settimana.\n'
       '\n'
       '- Dentisti esperti e moderna diagnostica 3D\n'
       '- Molto conveniente rispetto all’Europa occidentale – senza risparmiare sui materiali\n'
       '- Voli brevi per Istanbul\n'
       '- Contatto diretto con il dentista su WhatsApp\n'
       '\n'
       '## Clinica, studio o ospedale?\n'
       '\n'
       'In Turchia ci sono piccoli studi, cliniche private, grandi centri odontoiatrici e reparti ospedalieri. Conta '
       'non la grandezza dell’edificio, ma chi ti cura: un dentista esperto, responsabile di tutto il tuo piano.\n'
       '\n'
       '## Cosa rende diverse le nostre cure\n'
       '\n'
       'Salviamo prima i denti naturali, spieghiamo ogni opzione e ti diamo un preventivo scritto fisso prima della '
       'cura. Impianti, faccette e corone solo se servono davvero – le cure dentali non sono solo un Hollywood '
       'smile.\n'
       '\n'
       '## Conviene rifarsi i denti in Turchia?\n'
       '\n'
       'È una buona scelta se scegli un dentista esperto, accetti un piano basato su una diagnosi reale e ti prendi '
       'il tempo necessario. È una cattiva scelta se compri un «pacchetto denti» fisso prima che qualcuno abbia '
       'visto i tuoi denti. Le cure dentali non sono solo un Hollywood smile.\n'
       '\n'
       '## Dove rifarsi i denti in Turchia\n'
       '\n'
       'Istanbul e Antalya sono i centri principali. Più della città conta il dentista: esperienza, trasparenza e '
       'recensioni reali.\n'
       '\n'
       '## Passo dopo passo\n'
       '\n'
       '1. Invia foto o una radiografia su WhatsApp\n'
       '2. Ricevi un piano personale e un preventivo scritto fisso\n'
       '3. Prenota i voli – organizziamo gli appuntamenti di conseguenza\n'
       '4. Visita e scansione 3D il primo giorno, poi le cure\n'
       '5. Assistenza su WhatsApp a casa\n'
       '\n'
       '## Assicurazione e pagamento\n'
       '\n'
       'Un’assicurazione di viaggio normale di solito non copre le cure dentali programmate; chiedi alla tua '
       'assicurazione una copertura opzionale per le complicanze. Accettiamo contanti o bonifico bancario. Non '
       'accettiamo carte di credito. Per il pagamento ricevete una fattura.',
 'nl': '## Waarom patiënten kiezen voor een tandartskliniek in Turkije\n'
       '\n'
       'Turkije combineert ervaren tandartsen, moderne klinieken en een zeer betaalbare behandeling. Veel van onze '
       'patiënten komen uit Nederland en België en vliegen na ongeveer een week weer naar huis.\n'
       '\n'
       '- Ervaren tandartsen en moderne 3D-diagnostiek\n'
       '- Zeer betaalbaar vergeleken met West-Europa – zonder te bezuinigen op materialen\n'
       '- Korte vluchten naar Istanbul\n'
       '- Direct WhatsApp-contact met uw tandarts\n'
       '\n'
       '## Kliniek, praktijk of ziekenhuis?\n'
       '\n'
       'In Turkije vindt u kleine tandartspraktijken, privéklinieken, grote tandheelkundige centra en '
       'tandheelkundige afdelingen van ziekenhuizen. Het gaat niet om de grootte van het gebouw, maar om wie u '
       'behandelt: één ervaren tandarts die verantwoordelijk is voor uw hele plan.\n'
       '\n'
       '## Wat onze zorg anders maakt\n'
       '\n'
       'We behouden eerst de eigen tanden, leggen elke optie open uit en geven u vóór de behandeling een '
       'schriftelijke vaste prijs. Implantaten, facings en kronen adviseren we alleen als u ze echt nodig heeft – '
       'tandheelkunde is meer dan een Hollywood smile.\n'
       '\n'
       '## Moet ik mijn tanden laten doen in Turkije?\n'
       '\n'
       'Het is een goede keuze als u een ervaren tandarts kiest, een plan op basis van een echte diagnose accepteert '
       'en genoeg tijd neemt. Het is een slechte keuze als u een vast „tandenpakket“ koopt voordat iemand uw tanden '
       'heeft gezien. Tandheelkunde is meer dan een Hollywood smile.\n'
       '\n'
       '## Waar laat u uw tanden doen in Turkije?\n'
       '\n'
       'Istanbul en Antalya zijn de belangrijkste centra. Belangrijker dan de stad is de tandarts: ervaring, '
       'transparantie en echte reviews.\n'
       '\n'
       '## Stap voor stap\n'
       '\n'
       '1. Stuur foto’s of een röntgenfoto via WhatsApp\n'
       '2. Ontvang een persoonlijk plan en een schriftelijke vaste prijs\n'
       '3. Boek vluchten – wij plannen de afspraken daaromheen\n'
       '4. Onderzoek en 3D-scan op dag één, daarna de behandeling\n'
       '5. Nazorg via WhatsApp als u thuis bent\n'
       '\n'
       '## Verzekering en betaling\n'
       '\n'
       'Een gewone reisverzekering dekt geplande tandheelkundige behandelingen meestal niet; vraag uw verzekeraar '
       'naar een aanvullende dekking voor complicaties. We accepteren contant geld of bankoverschrijving. '
       'Creditcards accepteren we niet. U ontvangt een factuur voor uw betaling.',
 'no': '## Hvorfor pasienter velger en tannklinikk i Tyrkia\n'
       '\n'
       'Tyrkia kombinerer erfarne tannleger, moderne klinikker og svært rimelig behandling. Mange av pasientene våre '
       'reiser hjem etter omtrent en uke.\n'
       '\n'
       '- Erfarne tannleger og moderne 3D-diagnostikk\n'
       '- Svært rimelig sammenlignet med Vest-Europa – uten å spare på materialer\n'
       '- Korte flyreiser til Istanbul\n'
       '- Direkte kontakt med tannlegen din på WhatsApp\n'
       '\n'
       '## Klinikk, praksis eller sykehus?\n'
       '\n'
       'I Tyrkia finnes små praksiser, private klinikker, store tannsentre og tannavdelinger på sykehus. Det viktige '
       'er ikke størrelsen på bygget, men hvem som behandler deg: én erfaren tannlege som har ansvaret for hele '
       'planen din.\n'
       '\n'
       '## Det som gjør behandlingen vår annerledes\n'
       '\n'
       'Vi bevarer de naturlige tennene først, forklarer alle alternativer åpent og gir deg en skriftlig fast pris '
       'før behandlingen. Implantater, fasetter og kroner bare når du virkelig trenger dem – tannbehandling er mer '
       'enn et Hollywood-smil.\n'
       '\n'
       '## Bør jeg fikse tennene i Tyrkia?\n'
       '\n'
       'Det er et godt valg hvis du velger en erfaren tannlege, godtar en plan basert på en ekte diagnose og setter '
       'av nok tid. Det er et dårlig valg hvis du kjøper en ferdig «tannpakke» før noen har sett tennene dine. '
       'Tannbehandling er mer enn et Hollywood-smil.\n'
       '\n'
       '## Hvor fikser man tennene i Tyrkia?\n'
       '\n'
       'Istanbul og Antalya er de viktigste sentrene. Viktigere enn byen er tannlegen: erfaring, åpenhet og ekte '
       'omtaler.\n'
       '\n'
       '## Steg for steg\n'
       '\n'
       '1. Send bilder eller røntgen på WhatsApp\n'
       '2. Få en personlig plan og en skriftlig fast pris\n'
       '3. Bestill fly – vi planlegger timene etter dem\n'
       '4. Undersøkelse og 3D-skanning dag én, deretter behandling\n'
       '5. Oppfølging på WhatsApp hjemme\n'
       '\n'
       '## Forsikring og betaling\n'
       '\n'
       'Vanlig reiseforsikring dekker som regel ikke planlagt tannbehandling; spør forsikringsselskapet om en '
       'tilleggsdekning for komplikasjoner. Vi tar imot kontanter eller bankoverføring. Vi tar ikke imot '
       'kredittkort. Du får en faktura for betalingen.',
 'pl': '## Dlaczego pacjenci wybierają klinikę w Turcji\n'
       '\n'
       'Turcja łączy doświadczonych dentystów, nowoczesne kliniki i bardzo przystępne ceny. Wielu naszych pacjentów '
       'wraca do domu po około tygodniu.\n'
       '\n'
       '- Doświadczeni dentyści i nowoczesna diagnostyka 3D\n'
       '- Bardzo przystępnie w porównaniu z Europą Zachodnią – bez oszczędzania na materiałach\n'
       '- Krótki lot do Stambułu\n'
       '- Bezpośredni kontakt z dentystą na WhatsAppie\n'
       '\n'
       '## Klinika, gabinet czy szpital?\n'
       '\n'
       'W Turcji są małe gabinety, prywatne kliniki, duże centra stomatologiczne i oddziały szpitalne. Liczy się nie '
       'wielkość budynku, ale to, kto Cię leczy: jeden doświadczony dentysta odpowiedzialny za cały plan.\n'
       '\n'
       '## Co wyróżnia nasze leczenie\n'
       '\n'
       'Najpierw ratujemy własne zęby, otwarcie wyjaśniamy każdą opcję i przed leczeniem dajemy pisemną stałą '
       'wycenę. Implanty, licówki i korony tylko wtedy, gdy naprawdę ich potrzebujesz – stomatologia to więcej niż '
       'hollywoodzki uśmiech.\n'
       '\n'
       '## Czy warto robić zęby w Turcji?\n'
       '\n'
       'To dobry wybór, jeśli wybierzesz doświadczonego dentystę, zaakceptujesz plan oparty na prawdziwej diagnozie '
       'i dasz sobie wystarczająco dużo czasu. To zły wybór, jeśli kupisz gotowy „pakiet zębów”, zanim ktokolwiek je '
       'obejrzy. Stomatologia to więcej niż hollywoodzki uśmiech.\n'
       '\n'
       '## Gdzie robić zęby w Turcji?\n'
       '\n'
       'Główne ośrodki to Stambuł i Antalya. Ważniejszy od miasta jest dentysta: doświadczenie, przejrzystość i '
       'prawdziwe opinie.\n'
       '\n'
       '## Krok po kroku\n'
       '\n'
       '1. Wyślij zdjęcia lub RTG na WhatsAppie\n'
       '2. Otrzymaj osobisty plan i pisemną stałą wycenę\n'
       '3. Zarezerwuj loty – dopasujemy do nich wizyty\n'
       '4. Badanie i skan 3D pierwszego dnia, potem leczenie\n'
       '5. Opieka na WhatsAppie po powrocie\n'
       '\n'
       '## Ubezpieczenie i płatność\n'
       '\n'
       'Zwykłe ubezpieczenie podróżne zazwyczaj nie obejmuje planowego leczenia stomatologicznego; zapytaj '
       'ubezpieczyciela o dodatkową ochronę na wypadek powikłań. Przyjmujemy gotówkę lub przelew bankowy. Nie '
       'przyjmujemy kart kredytowych. Za płatność otrzymasz fakturę.',
 'ro': '## De ce aleg pacienții o clinică din Turcia\n'
       '\n'
       'Turcia combină dentiști cu experiență, clinici moderne și tratament foarte accesibil. Mulți dintre pacienții '
       'noștri se întorc acasă după aproximativ o săptămână.\n'
       '\n'
       '- Dentiști cu experiență și diagnostic 3D modern\n'
       '- Foarte accesibil față de Europa de Vest – fără economie la materiale\n'
       '- Zboruri scurte spre Istanbul\n'
       '- Legătură directă cu dentistul pe WhatsApp\n'
       '\n'
       '## Clinică, cabinet sau spital?\n'
       '\n'
       'În Turcia există cabinete mici, clinici private, centre stomatologice mari și secții de stomatologie în '
       'spitale. Contează nu mărimea clădirii, ci cine te tratează: un dentist cu experiență, responsabil de '
       'întregul plan.\n'
       '\n'
       '## Ce face diferit tratamentul nostru\n'
       '\n'
       'Salvăm mai întâi dinții naturali, explicăm deschis fiecare opțiune și îți dăm un preț fix în scris înainte '
       'de tratament. Implanturi, fațete și coroane doar când ai cu adevărat nevoie – stomatologia înseamnă mai mult '
       'decât un zâmbet de Hollywood.\n'
       '\n'
       '## Ar trebui să-mi fac dinții în Turcia?\n'
       '\n'
       'Este o alegere bună dacă alegi un dentist cu experiență, accepți un plan bazat pe un diagnostic real și îți '
       'acorzi suficient timp. Este o alegere proastă dacă cumperi un „pachet de dinți” gata făcut înainte ca cineva '
       'să-ți vadă dinții. Stomatologia înseamnă mai mult decât un zâmbet de Hollywood.\n'
       '\n'
       '## Unde îți faci dinții în Turcia?\n'
       '\n'
       'Istanbul și Antalya sunt principalele centre. Mai important decât orașul este dentistul: experiență, '
       'transparență și recenzii reale.\n'
       '\n'
       '## Pas cu pas\n'
       '\n'
       '1. Trimite fotografii sau o radiografie pe WhatsApp\n'
       '2. Primești un plan personal și un preț fix în scris\n'
       '3. Rezervă zborurile – programăm vizitele în funcție de ele\n'
       '4. Consult și scanare 3D în prima zi, apoi tratamentul\n'
       '5. Îngrijire pe WhatsApp acasă\n'
       '\n'
       '## Asigurare și plată\n'
       '\n'
       'Asigurarea de călătorie obișnuită nu acoperă de regulă tratamentul dentar planificat; întreabă asigurătorul '
       'despre o acoperire opțională pentru complicații. Acceptăm numerar sau transfer bancar. Nu acceptăm carduri '
       'de credit. Pentru plata efectuată primiți o factură.',
 'ru': '## Почему пациенты выбирают стоматологию в Турции\n'
       '\n'
       'Турция сочетает опытных стоматологов, современные клиники и очень доступное лечение. Многие наши пациенты '
       'возвращаются домой примерно через неделю.\n'
       '\n'
       '- Опытные врачи и современная 3D-диагностика\n'
       '- Очень доступно по сравнению с Европой — без экономии на материалах\n'
       '- Короткий перелёт в Стамбул\n'
       '- Прямая связь со стоматологом в WhatsApp\n'
       '\n'
       '## Клиника, кабинет или больница?\n'
       '\n'
       'В Турции есть небольшие кабинеты, частные клиники, крупные стоматологические центры и отделения больниц. '
       'Важен не размер здания, а то, кто вас лечит: один опытный врач, отвечающий за весь план.\n'
       '\n'
       '## Чем отличается наше лечение\n'
       '\n'
       'Сначала мы сохраняем свои зубы, честно объясняем каждый вариант и даём письменную фиксированную цену до '
       'начала лечения. Импланты, виниры и коронки — только когда они действительно нужны: стоматология — это '
       'больше, чем голливудская улыбка.\n'
       '\n'
       '## Стоит ли делать зубы в Турции?\n'
       '\n'
       'Да, если вы выбираете опытного врача, соглашаетесь на план по реальной диагностике и закладываете достаточно '
       'времени. Нет, если покупаете готовый «пакет зубов» до того, как кто-то увидел ваши зубы. Стоматология — это '
       'больше, чем голливудская улыбка.\n'
       '\n'
       '## Где делать зубы в Турции?\n'
       '\n'
       'Главные центры — Стамбул и Анталия. Важнее города — врач: опыт, прозрачность и реальные отзывы.\n'
       '\n'
       '## Шаг за шагом\n'
       '\n'
       '1. Отправьте фото или снимок в WhatsApp\n'
       '2. Получите личный план и письменную фиксированную цену\n'
       '3. Купите билеты — мы подстроим приёмы\n'
       '4. Осмотр и 3D-снимок в первый день, затем лечение\n'
       '5. Сопровождение в WhatsApp дома\n'
       '\n'
       '## Страховка и оплата\n'
       '\n'
       'Обычная туристическая страховка, как правило, не покрывает плановое лечение зубов; уточните у страховщика '
       'дополнительное покрытие осложнений. Мы принимаем наличные или банковский перевод. Кредитные карты мы не '
       'принимаем. За оплату вы получаете счёт.',
 'sv': '## Varför patienter väljer en tandklinik i Turkiet\n'
       '\n'
       'Turkiet kombinerar erfarna tandläkare, moderna kliniker och mycket prisvärd behandling. Många av våra '
       'patienter åker hem efter ungefär en vecka.\n'
       '\n'
       '- Erfarna tandläkare och modern 3D-diagnostik\n'
       '- Mycket prisvärt jämfört med Västeuropa – utan att snåla på material\n'
       '- Korta flyg till Istanbul\n'
       '- Direktkontakt med din tandläkare på WhatsApp\n'
       '\n'
       '## Klinik, mottagning eller sjukhus?\n'
       '\n'
       'I Turkiet finns små mottagningar, privata kliniker, stora tandvårdscenter och tandavdelningar på sjukhus. '
       'Det viktiga är inte byggnadens storlek utan vem som behandlar dig: en erfaren tandläkare som ansvarar för '
       'hela din plan.\n'
       '\n'
       '## Det som gör vår vård annorlunda\n'
       '\n'
       'Vi bevarar egna tänder först, förklarar varje alternativ öppet och ger dig ett skriftligt fast pris före '
       'behandlingen. Implantat, skalfasader och kronor bara när du verkligen behöver dem – tandvård är mer än ett '
       'Hollywood-leende.\n'
       '\n'
       '## Ska jag fixa tänderna i Turkiet?\n'
       '\n'
       'Det är ett bra val om du väljer en erfaren tandläkare, accepterar en plan baserad på en riktig diagnos och '
       'avsätter tillräckligt med tid. Det är ett dåligt val om du köper ett färdigt ”tandpaket” innan någon har '
       'sett dina tänder. Tandvård är mer än ett Hollywood-leende.\n'
       '\n'
       '## Var fixar man tänderna i Turkiet?\n'
       '\n'
       'Istanbul och Antalya är de viktigaste centren. Viktigare än staden är tandläkaren: erfarenhet, öppenhet och '
       'riktiga omdömen.\n'
       '\n'
       '## Steg för steg\n'
       '\n'
       '1. Skicka bilder eller röntgen på WhatsApp\n'
       '2. Få en personlig plan och ett skriftligt fast pris\n'
       '3. Boka flyg – vi planerar tiderna efter dem\n'
       '4. Undersökning och 3D-skanning dag ett, sedan behandling\n'
       '5. Eftervård på WhatsApp hemma\n'
       '\n'
       '## Försäkring och betalning\n'
       '\n'
       'En vanlig reseförsäkring täcker oftast inte planerad tandvård; fråga ditt försäkringsbolag om ett tillägg '
       'för komplikationer. Vi tar emot kontanter eller banköverföring. Vi tar inte emot kreditkort. Du får en '
       'faktura för din betalning.',
 'tr': "## Hastalar neden Türkiye'de bir diş kliniği seçiyor?\n"
       '\n'
       'Türkiye deneyimli diş hekimlerini, modern klinikleri ve oldukça uygun tedaviyi bir araya getirir. Almanya, '
       'Hollanda ve diğer Avrupa ülkelerinden gelen hastalarımızın çoğu yaklaşık bir hafta içinde evine döner.\n'
       '\n'
       '- Deneyimli hekimler ve modern 3D teşhis\n'
       "- Avrupa'ya göre oldukça uygun — malzemeden taviz vermeden\n"
       "- İstanbul'a kısa uçuş\n"
       "- Hekiminizle WhatsApp'tan doğrudan iletişim\n"
       '\n'
       '## Muayenehane, klinik mi hastane mi?\n'
       '\n'
       "Türkiye'de küçük muayenehaneler, özel klinikler, büyük ağız ve diş sağlığı merkezleri ve hastanelerin diş "
       'bölümleri vardır. Önemli olan binanın büyüklüğü değil, sizi kimin tedavi ettiğidir: planınızın tamamından '
       'sorumlu, deneyimli bir hekim.\n'
       '\n'
       '## Tedavimizi farklı kılan ne?\n'
       '\n'
       'Önce kendi dişlerinizi koruruz, her seçeneği açıkça anlatırız ve tedaviden önce yazılı sabit fiyat veririz. '
       'İmplant, lamina ve kaplamayı yalnızca gerçekten gerektiğinde öneririz — diş tedavisi bir Hollywood '
       'gülüşünden ibaret değildir.\n'
       '\n'
       "## Dişlerimi Türkiye'de yaptırmalı mıyım?\n"
       '\n'
       'Deneyimli bir hekim seçer, gerçek bir teşhise dayalı planı kabul eder ve yeterli zaman ayırırsanız iyi bir '
       'tercihtir. Dişlerinizi kimse görmeden hazır bir "diş paketi" satın alırsanız kötü bir tercihtir. Diş '
       'tedavisi bir Hollywood gülüşünden ibaret değildir.\n'
       '\n'
       "## Türkiye'de nerede diş yaptırılır?\n"
       '\n'
       "Başlıca merkezler İstanbul ve Antalya'dır. Şehirden daha önemli olan hekimdir: deneyim, şeffaflık ve gerçek "
       'yorumlar.\n'
       '\n'
       '## Adım adım\n'
       '\n'
       "1. WhatsApp'tan fotoğraf veya röntgen gönderin\n"
       '2. Kişisel plan ve yazılı sabit fiyat alın\n'
       '3. Biletinizi alın — randevuları buna göre planlarız\n'
       '4. İlk gün muayene ve 3D tomografi, ardından tedavi\n'
       "5. Döndükten sonra WhatsApp'tan takip\n"
       '\n'
       '## Sigorta ve ödeme\n'
       '\n'
       'Standart seyahat sigortası genellikle planlı diş tedavisini kapsamaz; komplikasyonlar için ek teminatı '
       'sigortacınıza sorun. Nakit veya banka havalesi kabul ediyoruz. Kredi kartı kabul etmiyoruz. Ödemeniz için '
       'fatura alırsınız.',
 'uk': '## Чому пацієнти обирають стоматологію в Туреччині\n'
       '\n'
       'Туреччина поєднує досвідчених стоматологів, сучасні клініки і дуже доступне лікування. Багато наших '
       'пацієнтів повертаються додому приблизно за тиждень.\n'
       '\n'
       '- Досвідчені лікарі і сучасна 3D-діагностика\n'
       '- Дуже доступно порівняно з Європою — без економії на матеріалах\n'
       '- Короткий переліт до Стамбула\n'
       '- Прямий зв’язок зі стоматологом у WhatsApp\n'
       '\n'
       '## Клініка, кабінет чи лікарня?\n'
       '\n'
       'У Туреччині є невеликі кабінети, приватні клініки, великі стоматологічні центри і відділення лікарень. '
       'Важливий не розмір будівлі, а те, хто вас лікує: один досвідчений лікар, що відповідає за весь план.\n'
       '\n'
       '## Чим відрізняється наше лікування\n'
       '\n'
       'Спершу ми зберігаємо власні зуби, чесно пояснюємо кожен варіант і даємо письмову фіксовану ціну до початку '
       'лікування. Імпланти, вініри і коронки — лише коли вони справді потрібні: стоматологія — це більше, ніж '
       'голлівудська усмішка.\n'
       '\n'
       '## Чи варто робити зуби в Туреччині?\n'
       '\n'
       'Так, якщо ви обираєте досвідченого лікаря, погоджуєтеся на план за реальною діагностикою і закладаєте '
       'достатньо часу. Ні, якщо купуєте готовий «пакет зубів» до того, як хтось побачив ваші зуби. Стоматологія — '
       'це більше, ніж голлівудська усмішка.\n'
       '\n'
       '## Де робити зуби в Туреччині?\n'
       '\n'
       'Головні центри — Стамбул і Анталія. Важливіший за місто — лікар: досвід, прозорість і реальні відгуки.\n'
       '\n'
       '## Крок за кроком\n'
       '\n'
       '1. Надішліть фото або знімок у WhatsApp\n'
       '2. Отримайте особистий план і письмову фіксовану ціну\n'
       '3. Купіть квитки — ми підлаштуємо прийоми\n'
       '4. Огляд і 3D-знімок у перший день, потім лікування\n'
       '5. Супровід у WhatsApp удома\n'
       '\n'
       '## Страхування й оплата\n'
       '\n'
       'Звичайне туристичне страхування, як правило, не покриває планове лікування зубів; уточніть у страховика '
       'додаткове покриття ускладнень. Ми приймаємо готівку або банківський переказ. Кредитні картки ми не '
       'приймаємо. За оплату ви отримуєте рахунок.'}
MERGED_FAQ = {'ar': [['هل علاج الأسنان في تركيا آمن؟',
         'نعم، في العيادات المرخصة الخاضعة لرقابة وزارة الصحة. اسأل قبل السفر عن مؤهلات الطبيب وأنواع المواد واطلب '
         'خطة مكتوبة.'],
        ['لماذا علاج الأسنان في تركيا بتكلفة مناسبة؟',
         'انخفاض تكاليف التشغيل وسعر الصرف يجعلان العلاج أقل تكلفة بكثير — والمواد والتقنيات هي نفسها المستخدمة في '
         'أوروبا.'],
        ['هل تستقبلون مرضى من الخليج؟', 'نعم. نرتب مواعيدك حسب رحلاتك ونتواصل معك عبر واتساب قبل السفر وبعده.'],
        ['أين أفضل مكان لعلاج الأسنان في تركيا؟',
         'إسطنبول وأنطاليا هما المركزان الرئيسيان. اختر الطبيب أولاً: الخبرة والشفافية والتقييمات الحقيقية.'],
        ['هل أحتاج إلى تأمين سفر لعلاج الأسنان في تركيا؟',
         'نعم للرحلة نفسها؛ أما العلاج المخطط له فغالباً غير مشمول، لذا اسأل عن تغطية المضاعفات.']],
 'az': [['Türkiyədə diş müalicəsi təhlükəsizdirmi?',
         'Bəli, Səhiyyə Nazirliyinin nəzarətində olan lisenziyalı klinikalarda. Səfərdən əvvəl həkimin ixtisasını, '
         'materialların markasını və yazılı planı soruşun.'],
        ['Türkiyədə diş müalicəsi niyə bu qədər münasibdir?',
         'Klinikaların aşağı xərcləri və valyuta məzənnəsi müalicəni xeyli münasib edir — materiallar və '
         'texnologiyalar Avropadakı ilə eynidir.'],
        ['Azərbaycandan pasiyent qəbul edirsiniz?',
         'Bəli. Görüşləri uçuşlarınıza uyğun planlaşdırırıq və səfərdən əvvəl və sonra WhatsApp-da əlaqədə oluruq.'],
        ['Türkiyədə dişləri harada etdirmək daha yaxşıdır?',
         'Əsas mərkəzlər İstanbul və Antalyadır. Əvvəlcə həkimi seçin: təcrübə, şəffaflıq və real rəylər.'],
        ['Türkiyədə diş müalicəsi üçün səyahət sığortası lazımdırmı?',
         'Səfərin özü üçün bəli; planlı müalicə adətən əhatə olunmur, ona görə ağırlaşmalar üçün təminatı soruşun.']],
 'bg': [['Безопасно ли е денталното лечение в Турция?',
         'Да, в лицензирани клиники, проверявани от Министерството на здравеопазването. Поискайте квалификацията на '
         'зъболекаря, марките на материалите и писмен план на лечение, преди да пътувате.'],
        ['Защо денталното лечение в Турция е толкова достъпно?',
         'По-ниските оперативни разходи и валутният курс правят лечението много по-достъпно — материалите и '
         'техниките са същите като в Западна Европа.'],
        ['Лекувате ли пациенти от България?',
         'Да. Общуваме с чуждестранни пациенти на английски и други езици и планираме часовете ви около пътуването '
         'ви.'],
        ['Къде е най-доброто място да си направя зъбите в Турция?',
         'Истанбул и Анталия са основните центрове. Първо изберете зъболекаря: опит, прозрачност и реални отзиви.'],
        ['Нужна ли ми е пътническа застраховка за дентално лечение в Турция?',
         'Пътническа застраховка се препоръчва за самото пътуване; планираното дентално лечение обикновено е '
         'изключено, затова попитайте за покритие при усложнения.']],
 'da': [['Er tandbehandling i Tyrkiet sikker?',
         'Ja, på autoriserede klinikker under tilsyn af sundhedsministeriet. Spørg om tandlægens kvalifikationer, '
         'materialemærker og en skriftlig plan før rejsen.'],
        ['Hvorfor er tandbehandling i Tyrkiet så overkommelig?',
         'Lavere driftsomkostninger og valutakursen gør behandlingen meget billigere – materialer og teknikker er de '
         'samme som i Vesteuropa.'],
        ['Behandler I patienter fra Danmark?',
         'Ja. Vi planlægger dine tider efter dine fly og holder kontakten på WhatsApp før og efter rejsen.'],
        ['Hvor er det bedst at få lavet tænder i Tyrkiet?',
         'Istanbul og Antalya er de vigtigste centre. Vælg tandlægen først: erfaring, åbenhed og ægte anmeldelser.'],
        ['Skal jeg have rejseforsikring til tandbehandling i Tyrkiet?',
         'Til selve rejsen, ja; planlagt behandling er som regel undtaget, så spørg om dækning ved komplikationer.']],
 'de': [['Ist eine Zahnbehandlung in der Türkei sicher?',
         'Ja, in zugelassenen Kliniken, die vom Gesundheitsministerium kontrolliert werden. Fragen Sie vor der Reise '
         'nach der Qualifikation des Zahnarztes, den Materialmarken und einem schriftlichen Behandlungsplan.'],
        ['Warum ist Zahnbehandlung in der Türkei so günstig?',
         'Niedrigere Betriebskosten und der Wechselkurs machen die Behandlung deutlich günstiger – Materialien und '
         'Techniken sind dieselben wie in Westeuropa.'],
        ['Behandeln Sie Patienten aus Deutschland?',
         'Ja. Viele unserer Patienten kommen aus Deutschland, Österreich und der Schweiz; wir planen Ihre Termine '
         'passend zu Ihren Flügen.'],
        ['Wo lässt man sich in der Türkei am besten die Zähne machen?',
         'Istanbul und Antalya sind die wichtigsten Zentren. Wählen Sie zuerst den Zahnarzt: Erfahrung, Transparenz '
         'und echte Bewertungen.'],
        ['Brauche ich eine Reiseversicherung für die Zahnbehandlung in der Türkei?',
         'Für die Reise selbst ja; geplante Zahnbehandlungen sind meist ausgeschlossen, fragen Sie daher nach einer '
         'Deckung für Komplikationen.']],
 'en': [['Is dental care in Turkey safe?',
         "Yes, in licensed clinics inspected by the Ministry of Health. Ask for the dentist's qualifications, the "
         'brands of materials and a written treatment plan before you travel.'],
        ['Why is dental care in Turkey so affordable?',
         'Lower operating costs and the exchange rate make treatment much more affordable — the materials and '
         'techniques are the same as in Western Europe.'],
        ['Do you treat patients from the UK?',
         'Yes. Many of our patients travel from the UK and Ireland; we communicate in English and plan your '
         'appointments around your flights.'],
        ['Where is the best place to get teeth done in Turkey?',
         'Istanbul and Antalya are the main centres. Choose the dentist first: experience, transparency and real '
         'reviews.'],
        ['Do I need travel insurance for dental treatment in Turkey?',
         'Travel insurance is recommended for the trip itself; planned dental work is usually excluded, so ask about '
         'cover for complications.']],
 'es': [['¿Es seguro el tratamiento dental en Turquía?',
         'Sí, en clínicas autorizadas e inspeccionadas por el Ministerio de Sanidad. Pide la titulación del '
         'dentista, las marcas de los materiales y un plan por escrito antes de viajar.'],
        ['¿Por qué es tan asequible el dentista en Turquía?',
         'Unos costes de funcionamiento más bajos y el tipo de cambio hacen el tratamiento mucho más asequible; los '
         'materiales y técnicas son los mismos que en Europa occidental.'],
        ['¿Atendéis a pacientes de España?',
         'Sí. Organizamos tus citas según tus vuelos y nos comunicamos por WhatsApp antes y después del viaje.'],
        ['¿Dónde es mejor hacerse los dientes en Turquía?',
         'Estambul y Antalya son los principales centros. Elige primero al dentista: experiencia, transparencia y '
         'opiniones reales.'],
        ['¿Necesito seguro de viaje para un tratamiento dental en Turquía?',
         'Sí para el viaje; el tratamiento programado suele estar excluido, así que pregunta por cobertura de '
         'complicaciones.']],
 'fr': [['Les soins dentaires en Turquie sont-ils sûrs ?',
         'Oui, dans des cliniques agréées et contrôlées par le ministère de la Santé. Demandez les qualifications du '
         'dentiste, les marques des matériaux et un plan écrit avant de partir.'],
        ['Pourquoi les soins dentaires sont-ils si abordables en Turquie ?',
         'Des coûts de fonctionnement plus bas et le taux de change rendent les soins bien plus abordables – les '
         'matériaux et techniques sont les mêmes qu’en Europe de l’Ouest.'],
        ['Soignez-vous des patients venant de France ?',
         'Oui. Beaucoup de nos patients viennent de France, de Belgique et de Suisse ; nous organisons vos '
         'rendez-vous selon vos vols.'],
        ['Où est-il préférable de se faire soigner les dents en Turquie ?',
         'Istanbul et Antalya sont les principaux centres. Choisissez d’abord le dentiste : expérience, transparence '
         'et vrais avis.'],
        ['Faut-il une assurance voyage pour des soins dentaires en Turquie ?',
         'Oui pour le voyage lui-même ; les soins programmés sont généralement exclus, renseignez-vous sur une '
         'couverture complications.']],
 'it': [['Le cure dentali in Turchia sono sicure?',
         'Sì, nelle cliniche autorizzate e controllate dal Ministero della Salute. Chiedi le qualifiche del '
         'dentista, le marche dei materiali e un piano scritto prima di partire.'],
        ['Perché le cure dentali in Turchia costano così poco?',
         'Costi di gestione più bassi e il cambio rendono le cure molto più convenienti – materiali e tecniche sono '
         'gli stessi dell’Europa occidentale.'],
        ['Curate pazienti dall’Italia?',
         'Sì. Molti nostri pazienti vengono dall’Italia; organizziamo gli appuntamenti in base ai tuoi voli.'],
        ['Dove conviene rifarsi i denti in Turchia?',
         'Istanbul e Antalya sono i centri principali. Scegli prima il dentista: esperienza, trasparenza e '
         'recensioni reali.'],
        ['Serve un’assicurazione di viaggio per le cure in Turchia?',
         'Sì per il viaggio; le cure programmate sono di solito escluse, quindi chiedi una copertura per le '
         'complicanze.']],
 'nl': [['Is een tandarts in Turkije veilig?',
         'Ja, in erkende klinieken die door het ministerie van Volksgezondheid worden gecontroleerd. Vraag vóór '
         'vertrek naar de kwalificaties van de tandarts, de merken van de materialen en een schriftelijk '
         'behandelplan.'],
        ['Waarom is de tandarts in Turkije zo betaalbaar?',
         'Lagere kosten en de wisselkoers maken de behandeling veel betaalbaarder – de materialen en technieken zijn '
         'dezelfde als in West-Europa.'],
        ['Behandelt u patiënten uit Nederland?',
         'Ja. Veel van onze patiënten komen uit Nederland en België; we plannen uw afspraken rond uw vluchten.'],
        ['Waar laat u uw tanden het beste doen in Turkije?',
         'Istanbul en Antalya zijn de belangrijkste centra. Kies eerst de tandarts: ervaring, transparantie en echte '
         'reviews.'],
        ['Heb ik een reisverzekering nodig voor de tandarts in Turkije?',
         'Voor de reis zelf wel; geplande behandeling is meestal uitgesloten, dus vraag naar dekking voor '
         'complicaties.']],
 'no': [['Er tannbehandling i Tyrkia trygt?',
         'Ja, på godkjente klinikker under tilsyn av helsedepartementet. Spør om tannlegens kvalifikasjoner, '
         'materialmerker og en skriftlig plan før reisen.'],
        ['Hvorfor er tannbehandling i Tyrkia så rimelig?',
         'Lavere driftskostnader og valutakursen gjør behandlingen mye billigere – materialer og teknikker er de '
         'samme som i Vest-Europa.'],
        ['Behandler dere pasienter fra Norge?',
         'Ja. Vi planlegger timene dine etter flyreisene og holder kontakten på WhatsApp før og etter reisen.'],
        ['Hvor er det best å fikse tennene i Tyrkia?',
         'Istanbul og Antalya er de viktigste sentrene. Velg tannlegen først: erfaring, åpenhet og ekte omtaler.'],
        ['Trenger jeg reiseforsikring for tannbehandling i Tyrkia?',
         'For selve reisen, ja; planlagt behandling er som regel unntatt, så spør om dekning ved komplikasjoner.']],
 'pl': [['Czy leczenie zębów w Turcji jest bezpieczne?',
         'Tak, w licencjonowanych klinikach kontrolowanych przez Ministerstwo Zdrowia. Przed wyjazdem zapytaj o '
         'kwalifikacje dentysty, marki materiałów i pisemny plan.'],
        ['Dlaczego leczenie w Turcji jest tak przystępne?',
         'Niższe koszty prowadzenia działalności i kurs walut sprawiają, że leczenie jest znacznie tańsze – '
         'materiały i techniki są takie same jak w Europie Zachodniej.'],
        ['Czy leczycie pacjentów z Polski?',
         'Tak. Planujemy wizyty pod Twoje loty i jesteśmy w kontakcie na WhatsAppie przed i po podróży.'],
        ['Gdzie najlepiej zrobić zęby w Turcji?',
         'Stambuł i Antalya to główne ośrodki. Najpierw wybierz dentystę: doświadczenie, przejrzystość i prawdziwe '
         'opinie.'],
        ['Czy potrzebuję ubezpieczenia na leczenie zębów w Turcji?',
         'Na samą podróż tak; planowe leczenie jest zwykle wyłączone, więc zapytaj o ochronę na wypadek powikłań.']],
 'ro': [['Este sigur tratamentul dentar în Turcia?',
         'Da, în clinici autorizate și controlate de Ministerul Sănătății. Întreabă înainte de călătorie de '
         'calificările dentistului, mărcile materialelor și un plan scris.'],
        ['De ce e atât de accesibil tratamentul dentar în Turcia?',
         'Costurile de funcționare mai mici și cursul valutar fac tratamentul mult mai accesibil – materialele și '
         'tehnicile sunt aceleași ca în Europa de Vest.'],
        ['Tratați pacienți din România?',
         'Da. Programăm vizitele în funcție de zborurile tale și păstrăm legătura pe WhatsApp înainte și după '
         'călătorie.'],
        ['Unde e cel mai bine să-ți faci dinții în Turcia?',
         'Istanbul și Antalya sunt principalele centre. Alege mai întâi dentistul: experiență, transparență și '
         'recenzii reale.'],
        ['Am nevoie de asigurare de călătorie pentru tratament dentar în Turcia?',
         'Pentru călătorie, da; tratamentul planificat este de obicei exclus, așa că întreabă de acoperirea '
         'complicațiilor.']],
 'ru': [['Безопасно ли лечить зубы в Турции?',
         'Да, в лицензированных клиниках под контролем Министерства здравоохранения. До поездки спросите о '
         'квалификации врача, марках материалов и письменном плане.'],
        ['Почему лечение зубов в Турции такое доступное?',
         'Более низкие расходы клиник и курс валют делают лечение намного доступнее — материалы и технологии те же, '
         'что в Европе.'],
        ['Вы принимаете пациентов из России?',
         'Да. Мы планируем приёмы под ваши рейсы и остаёмся на связи в WhatsApp до и после поездки.'],
        ['Где лучше делать зубы в Турции?',
         'Главные центры — Стамбул и Анталия. Сначала выбирайте врача: опыт, прозрачность и реальные отзывы.'],
        ['Нужна ли страховка для лечения зубов в Турции?',
         'Для самой поездки — да; плановое лечение обычно не покрывается, поэтому уточните покрытие осложнений.']],
 'sv': [['Är tandvård i Turkiet säkert?',
         'Ja, på legitimerade kliniker som kontrolleras av hälsoministeriet. Fråga om tandläkarens kvalifikationer, '
         'materialmärken och en skriftlig plan före resan.'],
        ['Varför är tandvård i Turkiet så prisvärd?',
         'Lägre driftskostnader och växelkursen gör behandlingen mycket billigare – material och tekniker är desamma '
         'som i Västeuropa.'],
        ['Behandlar ni patienter från Sverige?',
         'Ja. Vi planerar dina tider efter dina flyg och håller kontakten på WhatsApp före och efter resan.'],
        ['Var är det bäst att fixa tänderna i Turkiet?',
         'Istanbul och Antalya är de viktigaste centren. Välj tandläkaren först: erfarenhet, öppenhet och riktiga '
         'omdömen.'],
        ['Behöver jag reseförsäkring för tandvård i Turkiet?',
         'För själva resan, ja; planerad tandvård är oftast undantagen, så fråga om skydd vid komplikationer.']],
 'tr': [["Türkiye'de diş tedavisi güvenli mi?",
         'Evet; Sağlık Bakanlığı denetimindeki ruhsatlı kliniklerde. Seyahatten önce hekimin yetkinliğini, malzeme '
         'markalarını sorun ve yazılı plan isteyin.'],
        ["Türkiye'de diş tedavisi neden bu kadar uygun?",
         'Daha düşük işletme maliyetleri ve döviz kuru tedaviyi çok daha uygun hale getirir — malzeme ve teknikler '
         "Avrupa'dakiyle aynıdır."],
        ["Avrupa'da yaşayan hastaları kabul ediyor musunuz?",
         "Evet. Randevuları uçuşlarınıza göre planlıyor, seyahatten önce ve sonra WhatsApp'tan iletişimde "
         'kalıyoruz.'],
        ["Türkiye'de diş yaptırmak için en iyi yer neresi?",
         "Başlıca merkezler İstanbul ve Antalya'dır. Önce hekimi seçin: deneyim, şeffaflık ve gerçek yorumlar."],
        ["Türkiye'de diş tedavisi için seyahat sigortası gerekir mi?",
         'Seyahatin kendisi için evet; planlı tedavi genellikle kapsam dışıdır, komplikasyon teminatını sorun.']],
 'uk': [['Чи безпечно лікувати зуби в Туреччині?',
         'Так, у ліцензованих клініках під контролем Міністерства охорони здоров’я. До поїздки запитайте про '
         'кваліфікацію лікаря, марки матеріалів і письмовий план.'],
        ['Чому лікування зубів у Туреччині таке доступне?',
         'Нижчі витрати клінік і курс валют роблять лікування значно доступнішим — матеріали і технології ті самі, '
         'що в Європі.'],
        ['Ви приймаєте пацієнтів з України?',
         'Так. Ми плануємо прийоми під ваші рейси і залишаємося на зв’язку у WhatsApp до і після поїздки.'],
        ['Де краще робити зуби в Туреччині?',
         'Головні центри — Стамбул і Анталія. Спершу обирайте лікаря: досвід, прозорість і реальні відгуки.'],
        ['Чи потрібне страхування для лікування зубів у Туреччині?',
         'Для самої поїздки — так; планове лікування зазвичай не покривається, тож уточніть покриття ускладнень.']]}
TD_PART = {'ar': '## هل يجب أن أعالج أسناني في تركيا؟\n'
       '\n'
       'نعم، إذا اخترت طبيباً خبيراً، وقبلت خطة مبنية على تشخيص حقيقي، وخصصت وقتاً كافياً. ولا، إذا اشتريت «باقة '
       'أسنان» جاهزة قبل أن يرى أحد أسنانك. علاج الأسنان أكثر من ابتسامة هوليود.\n'
       '\n'
       '## أين أعمل أسناني في تركيا؟\n'
       '\n'
       'إسطنبول وأنطاليا هما المركزان الرئيسيان. والأهم من المدينة هو الطبيب: الخبرة والشفافية والتقييمات الحقيقية.\n'
       '\n'
       '## خطوة بخطوة\n'
       '\n'
       '1. أرسل صوراً أو أشعة عبر واتساب\n'
       '2. استلم خطة شخصية وسعراً ثابتاً مكتوباً\n'
       '3. احجز رحلتك — ونرتب المواعيد حسبها\n'
       '4. الفحص والمسح ثلاثي الأبعاد في اليوم الأول، ثم العلاج\n'
       '5. المتابعة عبر واتساب بعد العودة\n'
       '\n'
       '## التأمين والدفع\n'
       '\n'
       'تأمين السفر العادي لا يغطي عادة علاج الأسنان المخطط له؛ اسأل شركة التأمين عن تغطية اختيارية للمضاعفات. نقبل '
       'الدفع نقدًا أو بالتحويل المصرفي. لا نقبل بطاقات الائتمان. وستحصل على فاتورة مقابل دفعتك.',
 'az': '## Türkiyədə diş etdirməliyəmmi?\n'
       '\n'
       'Bəli, əgər təcrübəli həkim seçirsinizsə, real diaqnoza əsaslanan planı qəbul edirsinizsə və kifayət qədər '
       'vaxt ayırırsınızsa. Xeyr, əgər dişlərinizi heç kim görmədən hazır «diş paketi» alırsınızsa. Stomatologiya '
       'Hollywood təbəssümündən daha çoxdur.\n'
       '\n'
       '## Türkiyədə harada diş etdirmək olar?\n'
       '\n'
       'Əsas mərkəzlər İstanbul və Antalyadır. Şəhərdən daha vacib olan həkimdir: təcrübə, şəffaflıq və real '
       'rəylər.\n'
       '\n'
       '## Addım-addım\n'
       '\n'
       '1. WhatsApp-a şəkil və ya rentgen göndərin\n'
       '2. Şəxsi plan və yazılı sabit qiymət alın\n'
       '3. Bilet alın — görüşləri uçuşlarınıza uyğunlaşdırırıq\n'
       '4. Birinci gün müayinə və 3D skan, sonra müalicə\n'
       '5. Evdə WhatsApp-da nəzarət\n'
       '\n'
       '## Sığorta və ödəniş\n'
       '\n'
       'Adi səyahət sığortası adətən planlı diş müalicəsini əhatə etmir; sığortaçınızdan ağırlaşmalar üçün əlavə '
       'təminat barədə soruşun. Nağd pul və ya bank köçürməsi qəbul edirik. Kredit kartı qəbul etmirik. Ödənişiniz '
       'üçün qaimə alırsınız.',
 'bg': '## Да си направя ли зъбите в Турция?\n'
       '\n'
       'Това е добър избор, ако изберете опитен зъболекар, приемете план на лечение, основан на истинска диагноза, и '
       'си оставите достатъчно време. Лош избор е, ако купите фиксиран „пакет за зъби“, преди някой да е видял '
       'зъбите ви. Денталното лечение е повече от холивудска усмивка.\n'
       '\n'
       '## Къде да си направите зъбите в Турция\n'
       '\n'
       'Истанбул и Анталия са основните центрове. По-важен от града е зъболекарят: опит, прозрачност и реални '
       'отзиви.\n'
       '\n'
       '## Как да си направя зъбите в Турция? Стъпка по стъпка\n'
       '\n'
       '1. Изпратете снимки или рентгенова снимка в WhatsApp\n'
       '2. Получете личен план и фиксирана писмена оферта\n'
       '3. Резервирайте пътуването — ние планираме часовете около него\n'
       '4. Преглед и 3D сканиране в първия ден, след това лечение\n'
       '5. Последваща грижа в WhatsApp, когато сте у дома\n'
       '\n'
       '## Застраховка и плащане\n'
       '\n'
       'Стандартната пътническа застраховка обикновено не покрива планирано дентално лечение; попитайте '
       'застрахователя си за допълнително покритие при усложнения — това предлагат полиците за „дентален туризъм“. '
       'Приемаме плащане в брой или с банков превод. Не приемаме кредитни карти. За плащането получавате фактура.',
 'da': '## Skal jeg have lavet tænder i Tyrkiet?\n'
       '\n'
       'Det er et godt valg, hvis du vælger en erfaren tandlæge, accepterer en plan baseret på en ægte diagnose og '
       'afsætter tid nok. Det er et dårligt valg, hvis du køber en færdig "tandpakke", før nogen har set dine '
       'tænder. Tandbehandling er mere end et Hollywood-smil.\n'
       '\n'
       '## Hvor får man lavet tænder i Tyrkiet?\n'
       '\n'
       'Istanbul og Antalya er de vigtigste centre. Vigtigere end byen er tandlægen: erfaring, åbenhed og ægte '
       'anmeldelser.\n'
       '\n'
       '## Trin for trin\n'
       '\n'
       '1. Send billeder eller røntgen på WhatsApp\n'
       '2. Få en personlig plan og en skriftlig fast pris\n'
       '3. Book fly – vi planlægger tiderne efter dem\n'
       '4. Undersøgelse og 3D-scanning dag ét, derefter behandling\n'
       '5. Efterbehandling på WhatsApp hjemme\n'
       '\n'
       '## Forsikring og betaling\n'
       '\n'
       'Almindelig rejseforsikring dækker som regel ikke planlagt tandbehandling; spørg dit forsikringsselskab om en '
       'tillægsdækning for komplikationer. Vi modtager kontanter eller bankoverførsel. Vi modtager ikke kreditkort. '
       'Du får en faktura for din betaling.',
 'de': '## Sollte ich mir die Zähne in der Türkei machen lassen?\n'
       '\n'
       'Es ist eine gute Wahl, wenn Sie einen erfahrenen Zahnarzt wählen, einen Plan auf Basis einer echten Diagnose '
       'akzeptieren und genug Zeit einplanen. Es ist eine schlechte Wahl, wenn Sie ein festes „Zahnpaket“ kaufen, '
       'bevor jemand Ihre Zähne gesehen hat. Zahnmedizin ist mehr als ein Hollywood Smile.\n'
       '\n'
       '## Wo lässt man sich in der Türkei die Zähne machen?\n'
       '\n'
       'Istanbul und Antalya sind die wichtigsten Zentren. Wichtiger als die Stadt ist der Zahnarzt: Erfahrung, '
       'Transparenz und echte Bewertungen.\n'
       '\n'
       '## Ablauf Schritt für Schritt\n'
       '\n'
       '1. Fotos oder Röntgenbild per WhatsApp senden\n'
       '2. Persönlichen Plan und schriftlichen Festpreis erhalten\n'
       '3. Flüge buchen – wir planen die Termine danach\n'
       '4. Untersuchung und 3D-Scan am ersten Tag, dann Behandlung\n'
       '5. Nachsorge per WhatsApp zu Hause\n'
       '\n'
       '## Versicherung und Bezahlung\n'
       '\n'
       'Eine normale Reiseversicherung deckt geplante Zahnbehandlungen meist nicht ab; fragen Sie Ihre Versicherung '
       'nach einer optionalen Komplikationsdeckung. Wir akzeptieren Barzahlung oder Banküberweisung. Kreditkarten '
       'akzeptieren wir nicht. Für Ihre Zahlung erhalten Sie eine Rechnung.',
 'en': '## Should I get my teeth done in Turkey?\n'
       '\n'
       'It is a good choice if you pick an experienced dentist, accept a treatment plan based on a real diagnosis '
       'and allow enough time. It is a bad choice if you buy a fixed "teeth package" before anyone has seen your '
       'teeth. Dental work is more than a Hollywood smile.\n'
       '\n'
       '## Where to get teeth done in Turkey\n'
       '\n'
       'Istanbul and Antalya are the main centres. More important than the city is the dentist: experience, '
       'transparency and real reviews.\n'
       '\n'
       '## How do I get my teeth done in Turkey? Step by step\n'
       '\n'
       '1. Send photos or an X-ray on WhatsApp\n'
       '2. Receive a personal plan and a fixed written quote\n'
       '3. Book flights — we plan appointments around them\n'
       '4. Examination and 3D scan on day one, then treatment\n'
       '5. Aftercare on WhatsApp when you are home\n'
       '\n'
       '## Dental travel insurance and payment\n'
       '\n'
       'Standard travel insurance usually does not cover planned dental treatment; ask your insurer about optional '
       'complication cover — this is what "dental tourism insurance" policies offer. We accept cash or bank '
       'transfer. We do not accept credit cards. You receive an invoice for your payment.',
 'es': '## ¿Debo arreglarme los dientes en Turquía?\n'
       '\n'
       'Es una buena opción si eliges un dentista con experiencia, aceptas un plan basado en un diagnóstico real y '
       'te das tiempo suficiente. Es una mala opción si compras un «paquete de dientes» cerrado antes de que nadie '
       'vea tus dientes. La odontología es más que una sonrisa de Hollywood.\n'
       '\n'
       '## ¿Dónde hacerse los dientes en Turquía?\n'
       '\n'
       'Estambul y Antalya son los principales centros. Más importante que la ciudad es el dentista: experiencia, '
       'transparencia y opiniones reales.\n'
       '\n'
       '## Paso a paso\n'
       '\n'
       '1. Envía fotos o una radiografía por WhatsApp\n'
       '2. Recibe un plan personal y un presupuesto cerrado por escrito\n'
       '3. Reserva vuelos; organizamos las citas en función de ellos\n'
       '4. Exploración y escáner 3D el primer día, luego el tratamiento\n'
       '5. Seguimiento por WhatsApp en casa\n'
       '\n'
       '## Seguro y pago\n'
       '\n'
       'El seguro de viaje normal no suele cubrir tratamientos dentales programados; pregunta a tu aseguradora por '
       'una cobertura opcional de complicaciones. Aceptamos efectivo o transferencia bancaria. No aceptamos tarjetas '
       'de crédito. Recibirá una factura por su pago.',
 'fr': '## Faut-il se faire soigner les dents en Turquie ?\n'
       '\n'
       'C’est un bon choix si vous choisissez un dentiste expérimenté, acceptez un plan fondé sur un vrai diagnostic '
       'et prenez assez de temps. C’est un mauvais choix si vous achetez un « forfait dents » avant que quiconque '
       'ait vu vos dents. Les soins dentaires ne se résument pas à un sourire hollywoodien.\n'
       '\n'
       '## Où se faire soigner les dents en Turquie ?\n'
       '\n'
       'Istanbul et Antalya sont les principaux centres. Plus que la ville, c’est le dentiste qui compte : '
       'expérience, transparence et vrais avis.\n'
       '\n'
       '## Étape par étape\n'
       '\n'
       '1. Envoyez des photos ou une radio sur WhatsApp\n'
       '2. Recevez un plan personnel et un devis écrit fixe\n'
       '3. Réservez vos vols – nous organisons les rendez-vous en fonction\n'
       '4. Examen et scanner 3D le premier jour, puis traitement\n'
       '5. Suivi sur WhatsApp une fois chez vous\n'
       '\n'
       '## Assurance et paiement\n'
       '\n'
       'L’assurance voyage classique ne couvre généralement pas les soins dentaires programmés ; demandez à votre '
       'assureur une couverture optionnelle en cas de complication. Nous acceptons les espèces ou le virement '
       "bancaire. Nous n'acceptons pas les cartes bancaires. Vous recevez une facture pour votre paiement.",
 'it': '## Conviene rifarsi i denti in Turchia?\n'
       '\n'
       'È una buona scelta se scegli un dentista esperto, accetti un piano basato su una diagnosi reale e ti prendi '
       'il tempo necessario. È una cattiva scelta se compri un «pacchetto denti» fisso prima che qualcuno abbia '
       'visto i tuoi denti. Le cure dentali non sono solo un Hollywood smile.\n'
       '\n'
       '## Dove rifarsi i denti in Turchia\n'
       '\n'
       'Istanbul e Antalya sono i centri principali. Più della città conta il dentista: esperienza, trasparenza e '
       'recensioni reali.\n'
       '\n'
       '## Passo dopo passo\n'
       '\n'
       '1. Invia foto o una radiografia su WhatsApp\n'
       '2. Ricevi un piano personale e un preventivo scritto fisso\n'
       '3. Prenota i voli – organizziamo gli appuntamenti di conseguenza\n'
       '4. Visita e scansione 3D il primo giorno, poi le cure\n'
       '5. Assistenza su WhatsApp a casa\n'
       '\n'
       '## Assicurazione e pagamento\n'
       '\n'
       'Un’assicurazione di viaggio normale di solito non copre le cure dentali programmate; chiedi alla tua '
       'assicurazione una copertura opzionale per le complicanze. Accettiamo contanti o bonifico bancario. Non '
       'accettiamo carte di credito. Per il pagamento ricevete una fattura.',
 'nl': '## Moet ik mijn tanden laten doen in Turkije?\n'
       '\n'
       'Het is een goede keuze als u een ervaren tandarts kiest, een plan op basis van een echte diagnose accepteert '
       'en genoeg tijd neemt. Het is een slechte keuze als u een vast „tandenpakket“ koopt voordat iemand uw tanden '
       'heeft gezien. Tandheelkunde is meer dan een Hollywood smile.\n'
       '\n'
       '## Waar laat u uw tanden doen in Turkije?\n'
       '\n'
       'Istanbul en Antalya zijn de belangrijkste centra. Belangrijker dan de stad is de tandarts: ervaring, '
       'transparantie en echte reviews.\n'
       '\n'
       '## Stap voor stap\n'
       '\n'
       '1. Stuur foto’s of een röntgenfoto via WhatsApp\n'
       '2. Ontvang een persoonlijk plan en een schriftelijke vaste prijs\n'
       '3. Boek vluchten – wij plannen de afspraken daaromheen\n'
       '4. Onderzoek en 3D-scan op dag één, daarna de behandeling\n'
       '5. Nazorg via WhatsApp als u thuis bent\n'
       '\n'
       '## Verzekering en betaling\n'
       '\n'
       'Een gewone reisverzekering dekt geplande tandheelkundige behandelingen meestal niet; vraag uw verzekeraar '
       'naar een aanvullende dekking voor complicaties. We accepteren contant geld of bankoverschrijving. '
       'Creditcards accepteren we niet. U ontvangt een factuur voor uw betaling.',
 'no': '## Bør jeg fikse tennene i Tyrkia?\n'
       '\n'
       'Det er et godt valg hvis du velger en erfaren tannlege, godtar en plan basert på en ekte diagnose og setter '
       'av nok tid. Det er et dårlig valg hvis du kjøper en ferdig «tannpakke» før noen har sett tennene dine. '
       'Tannbehandling er mer enn et Hollywood-smil.\n'
       '\n'
       '## Hvor fikser man tennene i Tyrkia?\n'
       '\n'
       'Istanbul og Antalya er de viktigste sentrene. Viktigere enn byen er tannlegen: erfaring, åpenhet og ekte '
       'omtaler.\n'
       '\n'
       '## Steg for steg\n'
       '\n'
       '1. Send bilder eller røntgen på WhatsApp\n'
       '2. Få en personlig plan og en skriftlig fast pris\n'
       '3. Bestill fly – vi planlegger timene etter dem\n'
       '4. Undersøkelse og 3D-skanning dag én, deretter behandling\n'
       '5. Oppfølging på WhatsApp hjemme\n'
       '\n'
       '## Forsikring og betaling\n'
       '\n'
       'Vanlig reiseforsikring dekker som regel ikke planlagt tannbehandling; spør forsikringsselskapet om en '
       'tilleggsdekning for komplikasjoner. Vi tar imot kontanter eller bankoverføring. Vi tar ikke imot '
       'kredittkort. Du får en faktura for betalingen.',
 'pl': '## Czy warto robić zęby w Turcji?\n'
       '\n'
       'To dobry wybór, jeśli wybierzesz doświadczonego dentystę, zaakceptujesz plan oparty na prawdziwej diagnozie '
       'i dasz sobie wystarczająco dużo czasu. To zły wybór, jeśli kupisz gotowy „pakiet zębów”, zanim ktokolwiek je '
       'obejrzy. Stomatologia to więcej niż hollywoodzki uśmiech.\n'
       '\n'
       '## Gdzie robić zęby w Turcji?\n'
       '\n'
       'Główne ośrodki to Stambuł i Antalya. Ważniejszy od miasta jest dentysta: doświadczenie, przejrzystość i '
       'prawdziwe opinie.\n'
       '\n'
       '## Krok po kroku\n'
       '\n'
       '1. Wyślij zdjęcia lub RTG na WhatsAppie\n'
       '2. Otrzymaj osobisty plan i pisemną stałą wycenę\n'
       '3. Zarezerwuj loty – dopasujemy do nich wizyty\n'
       '4. Badanie i skan 3D pierwszego dnia, potem leczenie\n'
       '5. Opieka na WhatsAppie po powrocie\n'
       '\n'
       '## Ubezpieczenie i płatność\n'
       '\n'
       'Zwykłe ubezpieczenie podróżne zazwyczaj nie obejmuje planowego leczenia stomatologicznego; zapytaj '
       'ubezpieczyciela o dodatkową ochronę na wypadek powikłań. Przyjmujemy gotówkę lub przelew bankowy. Nie '
       'przyjmujemy kart kredytowych. Za płatność otrzymasz fakturę.',
 'ro': '## Ar trebui să-mi fac dinții în Turcia?\n'
       '\n'
       'Este o alegere bună dacă alegi un dentist cu experiență, accepți un plan bazat pe un diagnostic real și îți '
       'acorzi suficient timp. Este o alegere proastă dacă cumperi un „pachet de dinți” gata făcut înainte ca cineva '
       'să-ți vadă dinții. Stomatologia înseamnă mai mult decât un zâmbet de Hollywood.\n'
       '\n'
       '## Unde îți faci dinții în Turcia?\n'
       '\n'
       'Istanbul și Antalya sunt principalele centre. Mai important decât orașul este dentistul: experiență, '
       'transparență și recenzii reale.\n'
       '\n'
       '## Pas cu pas\n'
       '\n'
       '1. Trimite fotografii sau o radiografie pe WhatsApp\n'
       '2. Primești un plan personal și un preț fix în scris\n'
       '3. Rezervă zborurile – programăm vizitele în funcție de ele\n'
       '4. Consult și scanare 3D în prima zi, apoi tratamentul\n'
       '5. Îngrijire pe WhatsApp acasă\n'
       '\n'
       '## Asigurare și plată\n'
       '\n'
       'Asigurarea de călătorie obișnuită nu acoperă de regulă tratamentul dentar planificat; întreabă asigurătorul '
       'despre o acoperire opțională pentru complicații. Acceptăm numerar sau transfer bancar. Nu acceptăm carduri '
       'de credit. Pentru plata efectuată primiți o factură.',
 'ru': '## Стоит ли делать зубы в Турции?\n'
       '\n'
       'Да, если вы выбираете опытного врача, соглашаетесь на план по реальной диагностике и закладываете достаточно '
       'времени. Нет, если покупаете готовый «пакет зубов» до того, как кто-то увидел ваши зубы. Стоматология — это '
       'больше, чем голливудская улыбка.\n'
       '\n'
       '## Где делать зубы в Турции?\n'
       '\n'
       'Главные центры — Стамбул и Анталия. Важнее города — врач: опыт, прозрачность и реальные отзывы.\n'
       '\n'
       '## Шаг за шагом\n'
       '\n'
       '1. Отправьте фото или снимок в WhatsApp\n'
       '2. Получите личный план и письменную фиксированную цену\n'
       '3. Купите билеты — мы подстроим приёмы\n'
       '4. Осмотр и 3D-снимок в первый день, затем лечение\n'
       '5. Сопровождение в WhatsApp дома\n'
       '\n'
       '## Страховка и оплата\n'
       '\n'
       'Обычная туристическая страховка, как правило, не покрывает плановое лечение зубов; уточните у страховщика '
       'дополнительное покрытие осложнений. Мы принимаем наличные или банковский перевод. Кредитные карты мы не '
       'принимаем. За оплату вы получаете счёт.',
 'sv': '## Ska jag fixa tänderna i Turkiet?\n'
       '\n'
       'Det är ett bra val om du väljer en erfaren tandläkare, accepterar en plan baserad på en riktig diagnos och '
       'avsätter tillräckligt med tid. Det är ett dåligt val om du köper ett färdigt ”tandpaket” innan någon har '
       'sett dina tänder. Tandvård är mer än ett Hollywood-leende.\n'
       '\n'
       '## Var fixar man tänderna i Turkiet?\n'
       '\n'
       'Istanbul och Antalya är de viktigaste centren. Viktigare än staden är tandläkaren: erfarenhet, öppenhet och '
       'riktiga omdömen.\n'
       '\n'
       '## Steg för steg\n'
       '\n'
       '1. Skicka bilder eller röntgen på WhatsApp\n'
       '2. Få en personlig plan och ett skriftligt fast pris\n'
       '3. Boka flyg – vi planerar tiderna efter dem\n'
       '4. Undersökning och 3D-skanning dag ett, sedan behandling\n'
       '5. Eftervård på WhatsApp hemma\n'
       '\n'
       '## Försäkring och betalning\n'
       '\n'
       'En vanlig reseförsäkring täcker oftast inte planerad tandvård; fråga ditt försäkringsbolag om ett tillägg '
       'för komplikationer. Vi tar emot kontanter eller banköverföring. Vi tar inte emot kreditkort. Du får en '
       'faktura för din betalning.',
 'tr': "## Dişlerimi Türkiye'de yaptırmalı mıyım?\n"
       '\n'
       'Deneyimli bir hekim seçer, gerçek bir teşhise dayalı planı kabul eder ve yeterli zaman ayırırsanız iyi bir '
       'tercihtir. Dişlerinizi kimse görmeden hazır bir "diş paketi" satın alırsanız kötü bir tercihtir. Diş '
       'tedavisi bir Hollywood gülüşünden ibaret değildir.\n'
       '\n'
       "## Türkiye'de nerede diş yaptırılır?\n"
       '\n'
       "Başlıca merkezler İstanbul ve Antalya'dır. Şehirden daha önemli olan hekimdir: deneyim, şeffaflık ve gerçek "
       'yorumlar.\n'
       '\n'
       '## Adım adım\n'
       '\n'
       "1. WhatsApp'tan fotoğraf veya röntgen gönderin\n"
       '2. Kişisel plan ve yazılı sabit fiyat alın\n'
       '3. Biletinizi alın — randevuları buna göre planlarız\n'
       '4. İlk gün muayene ve 3D tomografi, ardından tedavi\n'
       "5. Döndükten sonra WhatsApp'tan takip\n"
       '\n'
       '## Sigorta ve ödeme\n'
       '\n'
       'Standart seyahat sigortası genellikle planlı diş tedavisini kapsamaz; komplikasyonlar için ek teminatı '
       'sigortacınıza sorun. Nakit veya banka havalesi kabul ediyoruz. Kredi kartı kabul etmiyoruz. Ödemeniz için '
       'fatura alırsınız.',
 'uk': '## Чи варто робити зуби в Туреччині?\n'
       '\n'
       'Так, якщо ви обираєте досвідченого лікаря, погоджуєтеся на план за реальною діагностикою і закладаєте '
       'достатньо часу. Ні, якщо купуєте готовий «пакет зубів» до того, як хтось побачив ваші зуби. Стоматологія — '
       'це більше, ніж голлівудська усмішка.\n'
       '\n'
       '## Де робити зуби в Туреччині?\n'
       '\n'
       'Головні центри — Стамбул і Анталія. Важливіший за місто — лікар: досвід, прозорість і реальні відгуки.\n'
       '\n'
       '## Крок за кроком\n'
       '\n'
       '1. Надішліть фото або знімок у WhatsApp\n'
       '2. Отримайте особистий план і письмову фіксовану ціну\n'
       '3. Купіть квитки — ми підлаштуємо прийоми\n'
       '4. Огляд і 3D-знімок у перший день, потім лікування\n'
       '5. Супровід у WhatsApp удома\n'
       '\n'
       '## Страхування й оплата\n'
       '\n'
       'Звичайне туристичне страхування, як правило, не покриває планове лікування зубів; уточніть у страховика '
       'додаткове покриття ускладнень. Ми приймаємо готівку або банківський переказ. Кредитні картки ми не '
       'приймаємо. За оплату ви отримуєте рахунок.'}
TD_FAQ = {'ar': [['أين أفضل مكان لعلاج الأسنان في تركيا؟',
         'إسطنبول وأنطاليا هما المركزان الرئيسيان. اختر الطبيب أولاً: الخبرة والشفافية والتقييمات الحقيقية.'],
        ['هل أحتاج إلى تأمين سفر لعلاج الأسنان في تركيا؟',
         'نعم للرحلة نفسها؛ أما العلاج المخطط له فغالباً غير مشمول، لذا اسأل عن تغطية المضاعفات.']],
 'az': [['Türkiyədə dişləri harada etdirmək daha yaxşıdır?',
         'Əsas mərkəzlər İstanbul və Antalyadır. Əvvəlcə həkimi seçin: təcrübə, şəffaflıq və real rəylər.'],
        ['Türkiyədə diş müalicəsi üçün səyahət sığortası lazımdırmı?',
         'Səfərin özü üçün bəli; planlı müalicə adətən əhatə olunmur, ona görə ağırlaşmalar üçün təminatı soruşun.']],
 'bg': [['Къде е най-доброто място да си направя зъбите в Турция?',
         'Истанбул и Анталия са основните центрове. Първо изберете зъболекаря: опит, прозрачност и реални отзиви.'],
        ['Нужна ли ми е пътническа застраховка за дентално лечение в Турция?',
         'Пътническа застраховка се препоръчва за самото пътуване; планираното дентално лечение обикновено е '
         'изключено, затова попитайте за покритие при усложнения.']],
 'da': [['Hvor er det bedst at få lavet tænder i Tyrkiet?',
         'Istanbul og Antalya er de vigtigste centre. Vælg tandlægen først: erfaring, åbenhed og ægte anmeldelser.'],
        ['Skal jeg have rejseforsikring til tandbehandling i Tyrkiet?',
         'Til selve rejsen, ja; planlagt behandling er som regel undtaget, så spørg om dækning ved komplikationer.']],
 'de': [['Wo lässt man sich in der Türkei am besten die Zähne machen?',
         'Istanbul und Antalya sind die wichtigsten Zentren. Wählen Sie zuerst den Zahnarzt: Erfahrung, Transparenz '
         'und echte Bewertungen.'],
        ['Brauche ich eine Reiseversicherung für die Zahnbehandlung in der Türkei?',
         'Für die Reise selbst ja; geplante Zahnbehandlungen sind meist ausgeschlossen, fragen Sie daher nach einer '
         'Deckung für Komplikationen.']],
 'en': [['Where is the best place to get teeth done in Turkey?',
         'Istanbul and Antalya are the main centres. Choose the dentist first: experience, transparency and real '
         'reviews.'],
        ['Do I need travel insurance for dental treatment in Turkey?',
         'Travel insurance is recommended for the trip itself; planned dental work is usually excluded, so ask about '
         'cover for complications.']],
 'es': [['¿Dónde es mejor hacerse los dientes en Turquía?',
         'Estambul y Antalya son los principales centros. Elige primero al dentista: experiencia, transparencia y '
         'opiniones reales.'],
        ['¿Necesito seguro de viaje para un tratamiento dental en Turquía?',
         'Sí para el viaje; el tratamiento programado suele estar excluido, así que pregunta por cobertura de '
         'complicaciones.']],
 'fr': [['Où est-il préférable de se faire soigner les dents en Turquie ?',
         'Istanbul et Antalya sont les principaux centres. Choisissez d’abord le dentiste : expérience, transparence '
         'et vrais avis.'],
        ['Faut-il une assurance voyage pour des soins dentaires en Turquie ?',
         'Oui pour le voyage lui-même ; les soins programmés sont généralement exclus, renseignez-vous sur une '
         'couverture complications.']],
 'it': [['Dove conviene rifarsi i denti in Turchia?',
         'Istanbul e Antalya sono i centri principali. Scegli prima il dentista: esperienza, trasparenza e '
         'recensioni reali.'],
        ['Serve un’assicurazione di viaggio per le cure in Turchia?',
         'Sì per il viaggio; le cure programmate sono di solito escluse, quindi chiedi una copertura per le '
         'complicanze.']],
 'nl': [['Waar laat u uw tanden het beste doen in Turkije?',
         'Istanbul en Antalya zijn de belangrijkste centra. Kies eerst de tandarts: ervaring, transparantie en echte '
         'reviews.'],
        ['Heb ik een reisverzekering nodig voor de tandarts in Turkije?',
         'Voor de reis zelf wel; geplande behandeling is meestal uitgesloten, dus vraag naar dekking voor '
         'complicaties.']],
 'no': [['Hvor er det best å fikse tennene i Tyrkia?',
         'Istanbul og Antalya er de viktigste sentrene. Velg tannlegen først: erfaring, åpenhet og ekte omtaler.'],
        ['Trenger jeg reiseforsikring for tannbehandling i Tyrkia?',
         'For selve reisen, ja; planlagt behandling er som regel unntatt, så spør om dekning ved komplikasjoner.']],
 'pl': [['Gdzie najlepiej zrobić zęby w Turcji?',
         'Stambuł i Antalya to główne ośrodki. Najpierw wybierz dentystę: doświadczenie, przejrzystość i prawdziwe '
         'opinie.'],
        ['Czy potrzebuję ubezpieczenia na leczenie zębów w Turcji?',
         'Na samą podróż tak; planowe leczenie jest zwykle wyłączone, więc zapytaj o ochronę na wypadek powikłań.']],
 'ro': [['Unde e cel mai bine să-ți faci dinții în Turcia?',
         'Istanbul și Antalya sunt principalele centre. Alege mai întâi dentistul: experiență, transparență și '
         'recenzii reale.'],
        ['Am nevoie de asigurare de călătorie pentru tratament dentar în Turcia?',
         'Pentru călătorie, da; tratamentul planificat este de obicei exclus, așa că întreabă de acoperirea '
         'complicațiilor.']],
 'ru': [['Где лучше делать зубы в Турции?',
         'Главные центры — Стамбул и Анталия. Сначала выбирайте врача: опыт, прозрачность и реальные отзывы.'],
        ['Нужна ли страховка для лечения зубов в Турции?',
         'Для самой поездки — да; плановое лечение обычно не покрывается, поэтому уточните покрытие осложнений.']],
 'sv': [['Var är det bäst att fixa tänderna i Turkiet?',
         'Istanbul och Antalya är de viktigaste centren. Välj tandläkaren först: erfarenhet, öppenhet och riktiga '
         'omdömen.'],
        ['Behöver jag reseförsäkring för tandvård i Turkiet?',
         'För själva resan, ja; planerad tandvård är oftast undantagen, så fråga om skydd vid komplikationer.']],
 'tr': [["Türkiye'de diş yaptırmak için en iyi yer neresi?",
         "Başlıca merkezler İstanbul ve Antalya'dır. Önce hekimi seçin: deneyim, şeffaflık ve gerçek yorumlar."],
        ["Türkiye'de diş tedavisi için seyahat sigortası gerekir mi?",
         'Seyahatin kendisi için evet; planlı tedavi genellikle kapsam dışıdır, komplikasyon teminatını sorun.']],
 'uk': [['Де краще робити зуби в Туреччині?',
         'Головні центри — Стамбул і Анталія. Спершу обирайте лікаря: досвід, прозорість і реальні відгуки.'],
        ['Чи потрібне страхування для лікування зубів у Туреччині?',
         'Для самої поїздки — так; планове лікування зазвичай не покривається, тож уточніть покриття ускладнень.']]}


def _hash(obj):
    raw = json.dumps({f: getattr(obj, f) for f in FIELDS}, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(raw.encode()).hexdigest()


def _faq(items):
    return [{"question": q, "answer": a} for q, a in items]


def _path(lang, slug):
    from django.urls import reverse
    from django.utils import translation

    with translation.override(lang):
        return reverse("guides:detail", kwargs={"slug": slug})


def _merge(body, faq, lang):
    if body.strip() == DC_OLD_BODY[lang].strip():
        return MERGED_BODY[lang], _faq(MERGED_FAQ[lang])
    if TD_PART[lang].strip()[:60] in body:  # zaten eklenmiş
        return body, faq
    qs = {f.get("question") for f in faq or []}
    return body.rstrip() + "\n\n" + TD_PART[lang].strip(), list(faq or []) + [f for f in _faq(TD_FAQ[lang]) if f["question"] not in qs]


def forwards(apps, schema_editor):
    SeoTopic = apps.get_model("seo", "SeoTopic")
    SeoTopicTranslation = apps.get_model("seo", "SeoTopicTranslation")
    Redirect = apps.get_model("seo", "Redirect")
    Keyword = apps.get_model("seo", "Keyword")
    moves = {}
    for lang, old in OLD_TD_SLUGS.items():
        new = DC_SLUGS.get(lang)
        if not new:
            continue
        a, b = _path(lang, old), _path(lang, new)
        moves[a] = b
        Redirect.objects.update_or_create(old_path=a, defaults={"new_path": b, "permanent": True})
    for a, b in moves.items():
        Keyword.objects.filter(target_url=a).update(target_url=b, is_primary=False)
    SeoTopic.objects.filter(key=TD).update(is_active=False, noindex=True)
    dc = SeoTopic.objects.filter(key=DC).first()
    if dc is None:
        return
    old_hash = _hash(dc)
    dc.body, dc.faq = _merge(dc.body, dc.faq, "en")
    dc.save(update_fields=["body", "faq"])
    new_hash = _hash(dc)
    for tr in SeoTopicTranslation.objects.filter(topic=dc):
        if tr.language_code not in DC_OLD_BODY:
            continue
        tr.body, tr.faq = _merge(tr.body, tr.faq, tr.language_code)
        fields = ["body", "faq"]
        if tr.source_hash == old_hash:
            tr.source_hash = new_hash
            fields.append("source_hash")
        tr.save(update_fields=fields)


class Migration(migrations.Migration):
    dependencies = [("seo", "0007_s2_baslik_kisa")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
