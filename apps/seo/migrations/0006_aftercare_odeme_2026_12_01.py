"""
"Garanti" rehberi → tedavi sonrası takip ve ödeme (1.12.2026, hekimin bilgisiyle), 17 dil.

Hekim: takip WhatsApp'ta; tedavi sorun çıkmayacak şekilde planlanır, çıkarsa hasta Türkiye'ye döndüğünde düzeltilir
(implant dahil); ödeme nakit veya banka havalesi, kredi kartı kabul edilmez, fatura kesilir. "Garanti" ifadesi
kullanılmaz. Eski metindeki yazılı garanti / kredi kartı / taksit / yerel hekimle koordinasyon hekimden gelmemişti.

- SeoTopic(key=dental-guarantee-aftercare) ve 16 çevirisi: slug + h1 + lead + body + faq + meta yenilenir, çevirilerin
  source_hash'i yeni kaynağa taşınır (eskimiş sayılmaz).
- Eski adresler (17 dil) → yeni adres: Redirect (301). Konu kaydı yoksa da yazılır (adresler sözlükten hesaplanır).
- Klinik SSS'si "What payment methods do you accept?" (sıra 8): cevap tüm dillerde düzelir, çeviri hash'i taşınır.
"""
import hashlib
import json

from django.db import migrations

KEY = "dental-guarantee-aftercare"
PAYMENT_Q = "What payment methods do you accept?"
TOPIC_FIELDS = ("slug", "h1", "lead", "body", "faq", "meta_title", "meta_description")       # SeoTopic.TRANSLATED_FIELDS
CLINIC_FIELDS = ("tagline", "short_description", "description", "faq", "meta_title", "meta_description")  # Clinic

OLD_SLUGS = {'ar': 'daman-wa-mutabaat-ilaj-al-asnan',
 'az': 'dis-mualicesi-zemanet',
 'bg': 'garantsiya-dentalno-lechenie-turtsiya',
 'da': 'garanti-efterbehandling-tyrkiet',
 'de': 'garantie-nachsorge-zahnbehandlung-tuerkei',
 'en': 'dental-guarantee-aftercare-turkey',
 'es': 'garantia-seguimiento-dental-turquia',
 'fr': 'garantie-suivi-soins-dentaires-turquie',
 'it': 'garanzia-assistenza-dentista-turchia',
 'nl': 'garantie-nazorg-tandarts-turkije',
 'no': 'garanti-oppfolging-tannbehandling-tyrkia',
 'pl': 'gwarancja-opieka-leczenie-zebow-turcja',
 'ro': 'garantie-tratament-dentar-turcia',
 'ru': 'garantiya-lechenie-zubov-turciya',
 'sv': 'garanti-eftervard-tandvard-turkiet',
 'tr': 'dis-tedavisi-garanti-takip',
 'uk': 'garantiya-likuvannya-zubiv-turechchyna'}

NEW = {'ar': {'body': '## المتابعة عبر WhatsApp\n'
                '\n'
                'بعد علاجك نبقى على تواصل معك عبر WhatsApp. أرسل لنا رسالة أو صورة كلما كان لديك سؤال.\n'
                '\n'
                '## إذا ظهرت مشكلة\n'
                '\n'
                'نخطط لكل علاج وننهيه بحيث لا تظهر مشكلات بعد مغادرتك. وإذا ظهرت مشكلة، فإننا نعالجها عند عودتك إلى '
                'تركيا. وينطبق ذلك على الزرعات وعلى العلاجات الأخرى.\n'
                '\n'
                '## الدفع\n'
                '\n'
                'نقبل الدفع نقدًا أو بالتحويل المصرفي. لا نقبل بطاقات الائتمان. وستحصل على فاتورة مقابل دفعتك.',
        'faq': [['ماذا لو حدث خطأ ما بعد عودتي إلى بلدي؟',
                 'راسلنا عبر WhatsApp مع إرفاق صور. إذا لزم علاج، فإننا نعالج الأمر عند عودتك إلى تركيا.'],
                ['هل يمكنني الدفع ببطاقة الائتمان؟', 'لا. نقبل الدفع نقدًا أو بالتحويل المصرفي، وستحصل على فاتورة.']],
        'h1': 'المتابعة بعد العلاج والدفع لعلاج الأسنان في تركيا',
        'lead': 'ما يحدث بعد عودتك إلى بلدك لا يقل أهمية عن العلاج نفسه. إليك كيف تعمل المتابعة والدفع في عيادتنا في '
                'إسطنبول.',
        'meta_description': 'كيف تتم المتابعة بعد عودتك إلى بلدك، وماذا يحدث إذا ظهرت مشكلة، وكيف تدفع: نقدًا أو '
                            'بتحويل مصرفي، مع فاتورة.',
        'meta_title': 'علاج الأسنان في تركيا: المتابعة بعد العلاج وطريقة الدفع',
        'slug': 'mutabaat-wa-dafa-ilaj-asnan-turkiya'},
 'az': {'body': '## WhatsApp ilə izləmə\n'
                '\n'
                'Müalicədən sonra WhatsApp vasitəsilə əlaqədə qalırıq. Sualınız olanda bizə mesaj və ya şəkil '
                'göndərin.\n'
                '\n'
                '## Problem yaranarsa\n'
                '\n'
                'Hər müalicəni elə planlaşdırır və tamamlayırıq ki, siz ayrıldıqdan sonra problem yaranmasın. Yenə '
                'də problem yaranarsa, Türkiyəyə qayıdanda onu aradan qaldırırıq. Bu, implantlara da, digər '
                'müalicələrə də aiddir.\n'
                '\n'
                '## Ödəniş\n'
                '\n'
                'Nağd pul və ya bank köçürməsi qəbul edirik. Kredit kartı qəbul etmirik. Ödənişiniz üçün qaimə '
                'alırsınız.',
        'faq': [['Evə qayıtdıqdan sonra nəsə düz getməsə, nə etməliyəm?',
                 'Bizə WhatsApp-da şəkillərlə yazın. Müalicə lazım olsa, Türkiyəyə qayıdanda onu aradan qaldırırıq.'],
                ['Kredit kartı ilə ödəmək olar?',
                 'Xeyr. Nağd pul və ya bank köçürməsi qəbul edirik və qaimə alırsınız.']],
        'h1': 'Türkiyədə diş müalicəsindən sonra izləmə və ödəniş',
        'lead': 'Evə qayıtdıqdan sonra baş verənlər müalicənin özü qədər vacibdir. İstanbuldakı klinikamızda izləmə '
                'və ödəniş belə işləyir.',
        'meta_description': 'Evə qayıtdıqdan sonra izləmə necə aparılır, problem yarananda nə baş verir və necə '
                            'ödəmək olar: nağd və ya bank köçürməsi, qaimə ilə.',
        'meta_title': 'Türkiyədə diş müalicəsi: müalicədən sonra izləmə və ödəniş',
        'slug': 'turkiyede-dis-mualicesi-sonrasi-izleme-ve-odenis'},
 'bg': {'body': '## Проследяване във WhatsApp\n'
                '\n'
                'След лечението поддържаме връзка във WhatsApp. Пишете ни или изпращайте снимка, когато имате '
                'въпрос.\n'
                '\n'
                '## Ако възникне проблем\n'
                '\n'
                'Планираме и завършваме всяко лечение така, че след заминаването ви да не възникват проблеми. Ако '
                'все пак възникне, ще го отстраним, когато отново сте в Турция. Това важи както за импланти, така и '
                'за други лечения.\n'
                '\n'
                '## Плащане\n'
                '\n'
                'Приемаме плащане в брой или с банков превод. Не приемаме кредитни карти. За плащането получавате '
                'фактура.',
        'faq': [['Какво да направя, ако нещо се обърка, след като се върна у дома?',
                 'Пишете ни във WhatsApp със снимки. Ако е необходимо лечение, ще го уредим, когато отново сте в '
                 'Турция.'],
                ['Мога ли да платя с кредитна карта?',
                 'Не. Приемаме плащане в брой или с банков превод и получавате фактура.']],
        'h1': 'Проследяване след лечението и плащане за дентално лечение в Турция',
        'lead': 'Онова, което се случва след прибирането у дома, е също толкова важно, колкото самото лечение. Ето '
                'как работят проследяването и плащането в нашата клиника в Истанбул.',
        'meta_description': 'Как протича проследяването след прибирането у дома, какво става, ако възникне проблем, '
                            'и как се плаща: в брой или с банков превод, с фактура.',
        'meta_title': 'Лечение на зъби в Турция: проследяване след лечението и плащане',
        'slug': 'nablyudenie-i-plashtane-lechenie-na-zubi-turtsiya'},
 'da': {'body': '## Opfølgning på WhatsApp\n'
                '\n'
                'Efter din behandling holder vi kontakten på WhatsApp. Send os en besked eller et billede, når du '
                'har et spørgsmål.\n'
                '\n'
                '## Hvis der opstår et problem\n'
                '\n'
                'Vi planlægger og afslutter hver behandling, så der ikke opstår problemer, efter du er rejst hjem. '
                'Hvis der alligevel opstår et problem, retter vi det, når du er tilbage i Tyrkiet. Det gælder både '
                'implantater og andre behandlinger.\n'
                '\n'
                '## Betaling\n'
                '\n'
                'Vi modtager kontanter eller bankoverførsel. Vi modtager ikke kreditkort. Du får en faktura for din '
                'betaling.',
        'faq': [['Hvad hvis noget går galt, efter jeg er kommet hjem?',
                 'Skriv til os på WhatsApp med billeder. Hvis der er brug for behandling, retter vi det, når du er '
                 'tilbage i Tyrkiet.'],
                ['Kan jeg betale med kreditkort?',
                 'Nej. Vi modtager kontanter eller bankoverførsel, og du får en faktura.']],
        'h1': 'Opfølgning og betaling ved tandbehandling i Tyrkiet',
        'lead': 'Det, der sker efter hjemrejsen, er lige så vigtigt som selve behandlingen. Sådan fungerer '
                'opfølgning og betaling på vores klinik i Istanbul.',
        'meta_description': 'Hvordan opfølgningen foregår, når du er hjemme, hvad der sker, hvis der opstår et '
                            'problem, og hvordan du betaler: kontant eller bankoverførsel, med faktura.',
        'meta_title': 'Tandbehandling i Tyrkiet: opfølgning og betaling forklaret',
        'slug': 'efterbehandling-og-betaling-tandbehandling-tyrkiet'},
 'de': {'body': '## Nachsorge per WhatsApp\n'
                '\n'
                'Nach Ihrer Behandlung bleiben wir per WhatsApp in Kontakt. Schreiben Sie uns oder senden Sie ein '
                'Foto, wann immer Sie eine Frage haben.\n'
                '\n'
                '## Wenn ein Problem auftritt\n'
                '\n'
                'Wir planen und beenden jede Behandlung so, dass nach Ihrer Abreise keine Probleme entstehen. Falls '
                'doch eines auftritt, beheben wir es, wenn Sie wieder in der Türkei sind. Das gilt für Implantate '
                'ebenso wie für andere Behandlungen.\n'
                '\n'
                '## Bezahlung\n'
                '\n'
                'Wir akzeptieren Barzahlung oder Banküberweisung. Kreditkarten akzeptieren wir nicht. Für Ihre '
                'Zahlung erhalten Sie eine Rechnung.',
        'faq': [['Was ist, wenn nach meiner Rückkehr etwas schiefgeht?',
                 'Schreiben Sie uns per WhatsApp und schicken Sie Fotos. Falls eine Behandlung nötig ist, beheben '
                 'wir das, wenn Sie wieder in der Türkei sind.'],
                ['Kann ich mit Kreditkarte bezahlen?',
                 'Nein. Wir akzeptieren Barzahlung oder Banküberweisung, und Sie erhalten eine Rechnung.']],
        'h1': 'Nachsorge und Bezahlung bei Zahnbehandlungen in der Türkei',
        'lead': 'Was nach dem Rückflug passiert, ist genauso wichtig wie die Behandlung selbst. So funktionieren '
                'Nachsorge und Bezahlung in unserer Klinik in Istanbul.',
        'meta_description': 'Wie die Nachsorge zu Hause abläuft, was bei einem Problem passiert und wie Sie '
                            'bezahlen: bar oder per Überweisung, mit Rechnung.',
        'meta_title': 'Zahnbehandlung in der Türkei: Nachsorge und Bezahlung',
        'slug': 'nachsorge-und-zahlung-zahnbehandlung-tuerkei'},
 'en': {'body': '## Follow-up on WhatsApp\n'
                '\n'
                'After your treatment we stay in touch on WhatsApp. Send us a message or a photo whenever you have a '
                'question.\n'
                '\n'
                '## If a problem appears\n'
                '\n'
                'We plan and finish every treatment so that problems do not arise after you leave. If one does, we '
                'fix it when you are back in Turkey. This applies to implants as well as other treatments.\n'
                '\n'
                '## Payment\n'
                '\n'
                'We accept cash or bank transfer. We do not accept credit cards. You receive an invoice for your '
                'payment.',
        'faq': [['What if something goes wrong after I return home?',
                 'Message us on WhatsApp with photos. If treatment is needed, we fix it when you are back in '
                 'Turkey.'],
                ['Can I pay by credit card?', 'No. We accept cash or bank transfer, and you receive an invoice.']],
        'h1': 'Aftercare and payment for dental treatment in Turkey',
        'lead': 'What happens after you fly home matters as much as the treatment itself. Here is how follow-up and '
                'payment work at our clinic in Istanbul.',
        'meta_description': 'How follow-up works once you are home, what happens if a problem appears, and how to '
                            'pay: cash or bank transfer, with an invoice.',
        'meta_title': 'Dental Treatment in Turkey: Aftercare & Payment Explained',
        'slug': 'dental-aftercare-payment-turkey'},
 'es': {'body': '## Seguimiento por WhatsApp\n'
                '\n'
                'Tras su tratamiento seguimos en contacto por WhatsApp. Envíenos un mensaje o una foto cuando tenga '
                'cualquier duda.\n'
                '\n'
                '## Si aparece un problema\n'
                '\n'
                'Planificamos y terminamos cada tratamiento para que no surjan problemas después de su marcha. Si '
                'surge alguno, lo resolvemos cuando vuelva a Turquía. Esto se aplica tanto a los implantes como a '
                'otros tratamientos.\n'
                '\n'
                '## Pago\n'
                '\n'
                'Aceptamos efectivo o transferencia bancaria. No aceptamos tarjetas de crédito. Recibirá una factura '
                'por su pago.',
        'faq': [['¿Qué pasa si algo sale mal después de volver a casa?',
                 'Escríbanos por WhatsApp con fotos. Si hace falta tratamiento, lo resolvemos cuando vuelva a '
                 'Turquía.'],
                ['¿Puedo pagar con tarjeta de crédito?',
                 'No. Aceptamos efectivo o transferencia bancaria, y recibirá una factura.']],
        'h1': 'Seguimiento y pago del tratamiento dental en Turquía',
        'lead': 'Lo que ocurre después de volver a casa importa tanto como el tratamiento. Así funcionan el '
                'seguimiento y el pago en nuestra clínica de Estambul.',
        'meta_description': 'Cómo funciona el seguimiento una vez en casa, qué ocurre si aparece un problema y cómo '
                            'pagar: efectivo o transferencia bancaria, con factura.',
        'meta_title': 'Tratamiento dental en Turquía: seguimiento y pago explicados',
        'slug': 'seguimiento-y-pago-tratamiento-dental-turquia'},
 'fr': {'body': '## Suivi sur WhatsApp\n'
                '\n'
                'Après votre traitement, nous restons en contact sur WhatsApp. Envoyez-nous un message ou une photo '
                'dès que vous avez une question.\n'
                '\n'
                '## En cas de problème\n'
                '\n'
                'Nous planifions et terminons chaque traitement de façon à éviter les problèmes après votre départ. '
                "Si l'un d'eux survient malgré tout, nous le corrigeons lorsque vous revenez en Turquie. Cela "
                'concerne les implants comme les autres traitements.\n'
                '\n'
                '## Paiement\n'
                '\n'
                "Nous acceptons les espèces ou le virement bancaire. Nous n'acceptons pas les cartes bancaires. Vous "
                'recevez une facture pour votre paiement.',
        'faq': [['Que faire si un problème survient après mon retour ?',
                 'Écrivez-nous sur WhatsApp en joignant des photos. Si un traitement est nécessaire, nous le '
                 'réalisons lorsque vous revenez en Turquie.'],
                ['Puis-je payer par carte bancaire ?',
                 'Non. Nous acceptons les espèces ou le virement bancaire, et vous recevez une facture.']],
        'h1': 'Suivi et paiement des soins dentaires en Turquie',
        'lead': 'Ce qui se passe après votre retour est aussi important que le traitement lui-même. Voici comment '
                "fonctionnent le suivi et le paiement dans notre clinique d'Istanbul.",
        'meta_description': 'Comment se déroule le suivi une fois chez vous, ce qui se passe en cas de problème et '
                            'comment payer : espèces ou virement, avec facture.',
        'meta_title': 'Soins dentaires en Turquie : suivi et paiement expliqués',
        'slug': 'suivi-et-paiement-soins-dentaires-turquie'},
 'it': {'body': '## Follow-up su WhatsApp\n'
                '\n'
                'Dopo il trattamento restiamo in contatto su WhatsApp. Scriveteci o inviateci una foto ogni volta '
                'che avete una domanda.\n'
                '\n'
                '## Se compare un problema\n'
                '\n'
                'Pianifichiamo e concludiamo ogni trattamento in modo che dopo la vostra partenza non sorgano '
                'problemi. Se ne compare uno, lo risolviamo quando tornate in Turchia. Vale per gli impianti come '
                'per gli altri trattamenti.\n'
                '\n'
                '## Pagamento\n'
                '\n'
                'Accettiamo contanti o bonifico bancario. Non accettiamo carte di credito. Per il pagamento ricevete '
                'una fattura.',
        'faq': [['Cosa succede se qualcosa va storto dopo il mio ritorno a casa?',
                 'Scriveteci su WhatsApp allegando delle foto. Se serve un trattamento, lo risolviamo quando tornate '
                 'in Turchia.'],
                ['Posso pagare con carta di credito?',
                 'No. Accettiamo contanti o bonifico bancario e ricevete una fattura.']],
        'h1': 'Assistenza dopo le cure e pagamento per i trattamenti dentali in Turchia',
        'lead': 'Ciò che accade dopo il ritorno a casa conta quanto il trattamento stesso. Ecco come funzionano il '
                'follow-up e il pagamento nella nostra clinica a Istanbul.',
        'meta_description': 'Come funziona il follow-up una volta a casa, cosa succede se compare un problema e come '
                            'pagare: contanti o bonifico, con fattura.',
        'meta_title': 'Cure dentali in Turchia: follow-up e pagamento spiegati',
        'slug': 'assistenza-post-cura-e-pagamento-dentista-turchia'},
 'nl': {'body': '## Nazorg via WhatsApp\n'
                '\n'
                'Na uw behandeling blijven we via WhatsApp in contact. Stuur ons een bericht of foto wanneer u een '
                'vraag heeft.\n'
                '\n'
                '## Als er een probleem optreedt\n'
                '\n'
                'We plannen en voltooien elke behandeling zo, dat er na uw vertrek geen problemen ontstaan. Mocht er '
                'toch een probleem optreden, dan lossen we dat op wanneer u weer in Turkije bent. Dat geldt voor '
                'implantaten en voor andere behandelingen.\n'
                '\n'
                '## Betaling\n'
                '\n'
                'We accepteren contant geld of bankoverschrijving. Creditcards accepteren we niet. U ontvangt een '
                'factuur voor uw betaling.',
        'faq': [['Wat als er iets misgaat nadat ik thuis ben?',
                 "Stuur ons een bericht via WhatsApp met foto's. Als behandeling nodig is, lossen we het op wanneer "
                 'u weer in Turkije bent.'],
                ['Kan ik met een creditcard betalen?',
                 'Nee. We accepteren contant geld of bankoverschrijving, en u ontvangt een factuur.']],
        'h1': 'Nazorg en betaling bij tandheelkundige behandeling in Turkije',
        'lead': 'Wat er gebeurt nadat u naar huis vliegt, is net zo belangrijk als de behandeling zelf. Zo werken '
                'nazorg en betaling bij onze kliniek in Istanbul.',
        'meta_description': 'Hoe de nazorg thuis werkt, wat er gebeurt als er een probleem optreedt en hoe u '
                            'betaalt: contant of per bankoverschrijving, met factuur.',
        'meta_title': 'Tandbehandeling in Turkije: nazorg en betaling uitgelegd',
        'slug': 'nazorg-en-betaling-tandbehandeling-turkije'},
 'no': {'body': '## Oppfølging på WhatsApp\n'
                '\n'
                'Etter behandlingen holder vi kontakten på WhatsApp. Send oss en melding eller et bilde når du har '
                'et spørsmål.\n'
                '\n'
                '## Hvis det oppstår et problem\n'
                '\n'
                'Vi planlegger og avslutter hver behandling slik at det ikke oppstår problemer etter at du har reist '
                'hjem. Hvis det likevel skjer, ordner vi det når du er tilbake i Tyrkia. Dette gjelder både '
                'implantater og andre behandlinger.\n'
                '\n'
                '## Betaling\n'
                '\n'
                'Vi tar imot kontanter eller bankoverføring. Vi tar ikke imot kredittkort. Du får en faktura for '
                'betalingen.',
        'faq': [['Hva skjer hvis noe går galt etter at jeg har kommet hjem?',
                 'Skriv til oss på WhatsApp og legg ved bilder. Hvis det trengs behandling, ordner vi det når du er '
                 'tilbake i Tyrkia.'],
                ['Kan jeg betale med kredittkort?',
                 'Nei. Vi tar imot kontanter eller bankoverføring, og du får en faktura.']],
        'h1': 'Oppfølging og betaling ved tannbehandling i Tyrkia',
        'lead': 'Det som skjer etter hjemreisen, er like viktig som selve behandlingen. Slik fungerer oppfølging og '
                'betaling ved klinikken vår i Istanbul.',
        'meta_description': 'Hvordan oppfølgingen fungerer når du er hjemme, hva som skjer hvis det oppstår et '
                            'problem, og hvordan du betaler: kontant eller bankoverføring, med faktura.',
        'meta_title': 'Tannbehandling i Tyrkia: oppfølging og betaling forklart',
        'slug': 'oppfolging-og-betaling-tannbehandling-tyrkia'},
 'pl': {'body': '## Kontakt po leczeniu przez WhatsApp\n'
                '\n'
                'Po zakończeniu leczenia pozostajemy w kontakcie przez WhatsApp. Napisz do nas lub wyślij zdjęcie, '
                'gdy tylko masz pytanie.\n'
                '\n'
                '## Jeśli pojawi się problem\n'
                '\n'
                'Planujemy i kończymy każde leczenie tak, aby po Twoim wyjeździe nie pojawiały się problemy. Jeśli '
                'jednak jakiś wystąpi, usuniemy go, gdy znów będziesz w Turcji. Dotyczy to zarówno implantów, jak i '
                'innych zabiegów.\n'
                '\n'
                '## Płatność\n'
                '\n'
                'Przyjmujemy gotówkę lub przelew bankowy. Nie przyjmujemy kart kredytowych. Za płatność otrzymasz '
                'fakturę.',
        'faq': [['Co jeśli po powrocie do domu coś pójdzie nie tak?',
                 'Napisz do nas na WhatsApp i dołącz zdjęcia. Jeśli potrzebne jest leczenie, zajmiemy się tym, gdy '
                 'wrócisz do Turcji.'],
                ['Czy mogę zapłacić kartą kredytową?',
                 'Nie. Przyjmujemy gotówkę lub przelew bankowy, a Ty otrzymujesz fakturę.']],
        'h1': 'Opieka po leczeniu i płatność za leczenie stomatologiczne w Turcji',
        'lead': 'To, co dzieje się po powrocie do domu, jest równie ważne jak samo leczenie. Oto jak wygląda opieka '
                'po leczeniu i płatność w naszej klinice w Stambule.',
        'meta_description': 'Jak wygląda opieka po powrocie do domu, co się dzieje, gdy pojawi się problem, i jak '
                            'zapłacić: gotówką lub przelewem, z fakturą.',
        'meta_title': 'Leczenie zębów w Turcji: opieka po leczeniu i płatność',
        'slug': 'opieka-po-leczeniu-i-platnosc-stomatolog-turcja'},
 'ro': {'body': '## Monitorizare pe WhatsApp\n'
                '\n'
                'După tratament rămânem în legătură pe WhatsApp. Trimiteți-ne un mesaj sau o fotografie ori de câte '
                'ori aveți o întrebare.\n'
                '\n'
                '## Dacă apare o problemă\n'
                '\n'
                'Planificăm și finalizăm fiecare tratament astfel încât să nu apară probleme după plecarea '
                'dumneavoastră. Dacă totuși apare una, o rezolvăm când vă întoarceți în Turcia. Acest lucru este '
                'valabil pentru implanturi, ca și pentru alte tratamente.\n'
                '\n'
                '## Plata\n'
                '\n'
                'Acceptăm numerar sau transfer bancar. Nu acceptăm carduri de credit. Pentru plata efectuată primiți '
                'o factură.',
        'faq': [['Ce se întâmplă dacă apare o problemă după ce mă întorc acasă?',
                 'Scrieți-ne pe WhatsApp, cu fotografii. Dacă este nevoie de tratament, îl rezolvăm când vă '
                 'întoarceți în Turcia.'],
                ['Pot plăti cu cardul de credit?', 'Nu. Acceptăm numerar sau transfer bancar și primiți o factură.']],
        'h1': 'Îngrijirea ulterioară și plata tratamentului dentar în Turcia',
        'lead': 'Ce se întâmplă după ce vă întoarceți acasă contează la fel de mult ca tratamentul în sine. Iată cum '
                'funcționează monitorizarea și plata la clinica noastră din Istanbul.',
        'meta_description': 'Cum funcționează monitorizarea după întoarcerea acasă, ce se întâmplă dacă apare o '
                            'problemă și cum se plătește: numerar sau transfer bancar, cu factură.',
        'meta_title': 'Tratament dentar în Turcia: îngrijire ulterioară și plată',
        'slug': 'ingrijire-ulterioara-plata-tratament-dentar-turcia'},
 'ru': {'body': '## Наблюдение в WhatsApp\n'
                '\n'
                'После лечения мы остаёмся на связи в WhatsApp. Напишите нам или пришлите фото, когда у вас появится '
                'вопрос.\n'
                '\n'
                '## Если возникнет проблема\n'
                '\n'
                'Мы планируем и завершаем каждое лечение так, чтобы после вашего отъезда проблем не возникало. Если '
                'же проблема появится, мы устраним её, когда вы снова приедете в Турцию. Это относится и к '
                'имплантам, и к другим видам лечения.\n'
                '\n'
                '## Оплата\n'
                '\n'
                'Мы принимаем наличные или банковский перевод. Кредитные карты мы не принимаем. За оплату вы '
                'получаете счёт.',
        'faq': [['Что делать, если после возвращения домой что-то пойдёт не так?',
                 'Напишите нам в WhatsApp и приложите фото. Если потребуется лечение, мы всё исправим, когда вы '
                 'вернётесь в Турцию.'],
                ['Можно ли оплатить кредитной картой?',
                 'Нет. Мы принимаем наличные или банковский перевод, и вы получаете счёт.']],
        'h1': 'Наблюдение после лечения и оплата стоматологических услуг в Турции',
        'lead': 'То, что происходит после возвращения домой, не менее важно, чем само лечение. Вот как устроены '
                'наблюдение после лечения и оплата в нашей клинике в Стамбуле.',
        'meta_description': 'Как проходит наблюдение после возвращения домой, что делать при возникновении проблемы '
                            'и как платить: наличными или переводом, со счётом-фактурой.',
        'meta_title': 'Лечение зубов в Турции: наблюдение после лечения и оплата',
        'slug': 'posleduyushchee-nablyudenie-i-oplata-lechenie-zubov-turtsiya'},
 'sv': {'body': '## Uppföljning via WhatsApp\n'
                '\n'
                'Efter din behandling håller vi kontakten via WhatsApp. Skicka ett meddelande eller ett foto när du '
                'har en fråga.\n'
                '\n'
                '## Om ett problem uppstår\n'
                '\n'
                'Vi planerar och avslutar varje behandling så att problem inte uppstår efter att du rest hem. Om ett '
                'problem ändå uppstår åtgärdar vi det när du är tillbaka i Turkiet. Detta gäller både implantat och '
                'andra behandlingar.\n'
                '\n'
                '## Betalning\n'
                '\n'
                'Vi tar emot kontanter eller banköverföring. Vi tar inte emot kreditkort. Du får en faktura för din '
                'betalning.',
        'faq': [['Vad händer om något går fel efter att jag kommit hem?',
                 'Skriv till oss på WhatsApp och bifoga foton. Om behandling behövs åtgärdar vi det när du är '
                 'tillbaka i Turkiet.'],
                ['Kan jag betala med kreditkort?',
                 'Nej. Vi tar emot kontanter eller banköverföring, och du får en faktura.']],
        'h1': 'Eftervård och betalning vid tandbehandling i Turkiet',
        'lead': 'Det som händer efter hemresan är lika viktigt som själva behandlingen. Så fungerar uppföljning och '
                'betalning på vår klinik i Istanbul.',
        'meta_description': 'Hur uppföljningen fungerar när du är hemma, vad som händer om ett problem uppstår och '
                            'hur du betalar: kontant eller banköverföring, med faktura.',
        'meta_title': 'Tandbehandling i Turkiet: eftervård och betalning förklaras',
        'slug': 'eftervard-och-betalning-tandbehandling-turkiet'},
 'tr': {'body': "## WhatsApp'ta takip\n"
                '\n'
                'Tedavinizden sonra WhatsApp üzerinden iletişimde kalırız. Aklınıza bir soru geldiğinde bize mesaj '
                'veya fotoğraf gönderin.\n'
                '\n'
                '## Bir sorun çıkarsa\n'
                '\n'
                'Her tedaviyi, siz ayrıldıktan sonra sorun çıkmayacak şekilde planlar ve tamamlarız. Yine de bir '
                "sorun çıkarsa, Türkiye'ye döndüğünüzde gideririz. Bu, implantlar için de diğer tedaviler için de "
                'geçerlidir.\n'
                '\n'
                '## Ödeme\n'
                '\n'
                'Nakit veya banka havalesi kabul ediyoruz. Kredi kartı kabul etmiyoruz. Ödemeniz için fatura '
                'alırsınız.',
        'faq': [['Eve döndükten sonra bir sorun çıkarsa ne olur?',
                 "Bize WhatsApp'tan fotoğraflarla yazın. Tedavi gerekirse, Türkiye'ye döndüğünüzde gideririz."],
                ['Kredi kartıyla ödeme yapabilir miyim?',
                 'Hayır. Nakit veya banka havalesi kabul ediyoruz ve fatura alırsınız.']],
        'h1': "Türkiye'de diş tedavisi sonrası takip ve ödeme",
        'lead': "Eve döndükten sonra olanlar, tedavinin kendisi kadar önemlidir. İstanbul'daki kliniğimizde takip ve "
                'ödeme şöyle işler.',
        'meta_description': 'Eve döndükten sonra takip nasıl yapılır, bir sorun çıkarsa ne olur ve nasıl ödeme '
                            'yapılır: nakit veya banka havalesi, faturalı.',
        'meta_title': "Türkiye'de Diş Tedavisi: Tedavi Sonrası Takip ve Ödeme",
        'slug': 'turkiyede-dis-tedavisi-sonrasi-takip-ve-odeme'},
 'uk': {'body': '## Спостереження у WhatsApp\n'
                '\n'
                "Після лікування ми залишаємося на зв'язку у WhatsApp. Напишіть нам або надішліть фото, коли у вас "
                'виникне запитання.\n'
                '\n'
                '## Якщо виникне проблема\n'
                '\n'
                "Ми плануємо й завершуємо кожне лікування так, щоб після вашого від'їзду проблем не виникало. Якщо ж "
                "проблема з'явиться, ми усунемо її, коли ви знову приїдете до Туреччини. Це стосується і імплантів, "
                'і інших видів лікування.\n'
                '\n'
                '## Оплата\n'
                '\n'
                'Ми приймаємо готівку або банківський переказ. Кредитні картки ми не приймаємо. За оплату ви '
                'отримуєте рахунок.',
        'faq': [['Що робити, якщо після повернення додому щось піде не так?',
                 'Напишіть нам у WhatsApp і додайте фото. Якщо знадобиться лікування, ми все виправимо, коли ви '
                 'повернетеся до Туреччини.'],
                ['Чи можна заплатити кредитною карткою?',
                 'Ні. Ми приймаємо готівку або банківський переказ, і ви отримуєте рахунок.']],
        'h1': 'Спостереження після лікування та оплата стоматологічних послуг у Туреччині',
        'lead': 'Те, що відбувається після повернення додому, не менш важливе, ніж саме лікування. Ось як працюють '
                'спостереження після лікування та оплата в нашій клініці в Стамбулі.',
        'meta_description': 'Як відбувається спостереження після повернення додому, що робити, якщо виникне '
                            'проблема, і як платити: готівкою чи переказом, з рахунком-фактурою.',
        'meta_title': 'Лікування зубів у Туреччині: спостереження після лікування й оплата',
        'slug': 'pislya-likuvannya-ta-oplata-likuvannya-zubiv-turechchyna'}}

PAYMENT = {'ar': 'نقبل الدفع نقدًا أو بالتحويل المصرفي. لا نقبل بطاقات الائتمان. وستحصل على فاتورة مقابل دفعتك.',
 'az': 'Nağd pul və ya bank köçürməsi qəbul edirik. Kredit kartı qəbul etmirik. Ödənişiniz üçün qaimə alırsınız.',
 'bg': 'Приемаме плащане в брой или с банков превод. Не приемаме кредитни карти. За плащането получавате фактура.',
 'da': 'Vi modtager kontanter eller bankoverførsel. Vi modtager ikke kreditkort. Du får en faktura for din betaling.',
 'de': 'Wir akzeptieren Barzahlung oder Banküberweisung. Kreditkarten akzeptieren wir nicht. Für Ihre Zahlung '
       'erhalten Sie eine Rechnung.',
 'en': 'We accept cash or bank transfer. We do not accept credit cards. You receive an invoice for your payment.',
 'es': 'Aceptamos efectivo o transferencia bancaria. No aceptamos tarjetas de crédito. Recibirá una factura por su '
       'pago.',
 'fr': "Nous acceptons les espèces ou le virement bancaire. Nous n'acceptons pas les cartes bancaires. Vous recevez "
       'une facture pour votre paiement.',
 'it': 'Accettiamo contanti o bonifico bancario. Non accettiamo carte di credito. Per il pagamento ricevete una '
       'fattura.',
 'nl': 'We accepteren contant geld of bankoverschrijving. Creditcards accepteren we niet. U ontvangt een factuur '
       'voor uw betaling.',
 'no': 'Vi tar imot kontanter eller bankoverføring. Vi tar ikke imot kredittkort. Du får en faktura for betalingen.',
 'pl': 'Przyjmujemy gotówkę lub przelew bankowy. Nie przyjmujemy kart kredytowych. Za płatność otrzymasz fakturę.',
 'ro': 'Acceptăm numerar sau transfer bancar. Nu acceptăm carduri de credit. Pentru plata efectuată primiți o '
       'factură.',
 'ru': 'Мы принимаем наличные или банковский перевод. Кредитные карты мы не принимаем. За оплату вы получаете счёт.',
 'sv': 'Vi tar emot kontanter eller banköverföring. Vi tar inte emot kreditkort. Du får en faktura för din '
       'betalning.',
 'tr': 'Nakit veya banka havalesi kabul ediyoruz. Kredi kartı kabul etmiyoruz. Ödemeniz için fatura alırsınız.',
 'uk': 'Ми приймаємо готівку або банківський переказ. Кредитні картки ми не приймаємо. За оплату ви отримуєте '
       'рахунок.'}


def _hash(obj, fields):
    raw = json.dumps({f: getattr(obj, f) for f in fields}, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(raw.encode()).hexdigest()


def _faq(items):
    return [{"question": q, "answer": a} for q, a in items]


def _guide_path(lang, slug):
    from django.urls import reverse
    from django.utils import translation

    with translation.override(lang):
        return reverse("guides:detail", kwargs={"slug": slug})


def forwards(apps, schema_editor):
    SeoTopic = apps.get_model("seo", "SeoTopic")
    SeoTopicTranslation = apps.get_model("seo", "SeoTopicTranslation")
    Redirect = apps.get_model("seo", "Redirect")
    Clinic = apps.get_model("clinics", "Clinic")
    ClinicTranslation = apps.get_model("clinics", "ClinicTranslation")

    for lang, old_slug in OLD_SLUGS.items():
        new_slug = NEW[lang]["slug"]
        old_path, new_path = _guide_path(lang, old_slug), _guide_path(lang, new_slug)
        if old_path != new_path:
            Redirect.objects.update_or_create(old_path=old_path, defaults={"new_path": new_path, "permanent": True})

    topic = SeoTopic.objects.filter(key=KEY).first()
    if topic is not None:
        en = NEW["en"]
        for f in TOPIC_FIELDS:
            setattr(topic, f, _faq(en["faq"]) if f == "faq" else en[f])
        topic.save(update_fields=list(TOPIC_FIELDS))
        new_hash = _hash(topic, TOPIC_FIELDS)
        for tr in SeoTopicTranslation.objects.filter(topic=topic):
            data = NEW.get(tr.language_code)
            if not data:
                continue
            for f in TOPIC_FIELDS:
                setattr(tr, f, _faq(data["faq"]) if f == "faq" else data[f])
            tr.source_hash = new_hash
            tr.save(update_fields=list(TOPIC_FIELDS) + ["source_hash"])

    for clinic in Clinic.objects.all():
        faq = list(clinic.faq or [])
        if len(faq) <= 8 or faq[8].get("question") != PAYMENT_Q:
            continue
        old_hash = _hash(clinic, CLINIC_FIELDS)
        faq[8] = {**faq[8], "answer": PAYMENT["en"]}
        clinic.faq = faq
        clinic.save(update_fields=["faq"])
        new_hash = _hash(clinic, CLINIC_FIELDS)
        for tr in ClinicTranslation.objects.filter(clinic=clinic):
            tfaq = list(tr.faq or [])
            fields = []
            if len(tfaq) > 8 and tr.language_code in PAYMENT:
                tfaq[8] = {**tfaq[8], "answer": PAYMENT[tr.language_code]}
                tr.faq = tfaq
                fields.append("faq")
            if tr.source_hash == old_hash:
                tr.source_hash = new_hash
                fields.append("source_hash")
            if fields:
                tr.save(update_fields=fields)


class Migration(migrations.Migration):
    dependencies = [("seo", "0005_language_choices_bg"), ("clinics", "0014_clinic_google_puani_2026_11_30")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
