"""Dizin dışı (noindex,follow) semt ve ülke sayfaları.

Search Console 31.08–28.11.2026 (90 gün): bu dil/sayfa çiftleri hiç gösterim almadı (semt 194/221, ülke
28/38). Karar 1.12.2026 (hekim: "sen bilirsin"): sayfalar sitede kalır, bağlantıları izlenir;
Google dizininden ve site haritasından çıkar, hreflang listelerinde yer almaz. Gösterim alan sayfalara
dokunulmadı. Geri almak için ilgili anahtarı sil.
"""

NOINDEX_AREA = {
    "ar": {'4-levent', 'besiktas', 'gayrettepe', 'kagithane', 'levent', 'maslak', 'mecidiyekoy', 'nisantasi', 'ortakoy', 'osmanbey', 'sisli'},
    "az": {'4-levent', 'besiktas', 'etiler', 'gayrettepe', 'levent', 'mecidiyekoy', 'nisantasi', 'ortakoy', 'osmanbey', 'sisli'},
    "bg": {'4-levent', 'besiktas', 'etiler', 'gayrettepe', 'kagithane', 'levent', 'maslak', 'mecidiyekoy', 'nisantasi', 'ortakoy', 'osmanbey', 'sisli', 'taksim'},
    "da": {'4-levent', 'besiktas', 'gayrettepe', 'kagithane', 'levent', 'maslak', 'mecidiyekoy', 'nisantasi', 'ortakoy', 'taksim'},
    "de": {'4-levent', 'besiktas', 'etiler', 'gayrettepe', 'kagithane', 'levent', 'maslak', 'mecidiyekoy', 'nisantasi', 'ortakoy', 'osmanbey', 'sisli'},
    "en": {'4-levent', 'besiktas', 'gayrettepe', 'kagithane', 'levent', 'maslak', 'mecidiyekoy', 'nisantasi', 'sisli', 'taksim'},
    "es": {'4-levent', 'etiler', 'kagithane', 'levent', 'maslak', 'mecidiyekoy', 'ortakoy', 'sisli', 'taksim'},
    "fr": {'4-levent', 'besiktas', 'etiler', 'gayrettepe', 'kagithane', 'levent', 'maslak', 'mecidiyekoy', 'nisantasi', 'ortakoy', 'osmanbey', 'sisli', 'taksim'},
    "it": {'4-levent', 'besiktas', 'etiler', 'gayrettepe', 'kagithane', 'levent', 'maslak', 'mecidiyekoy', 'nisantasi', 'ortakoy', 'osmanbey', 'sisli', 'taksim'},
    "nl": {'4-levent', 'besiktas', 'etiler', 'gayrettepe', 'kagithane', 'levent', 'maslak', 'mecidiyekoy', 'nisantasi', 'ortakoy', 'osmanbey', 'sisli', 'taksim'},
    "no": {'4-levent', 'besiktas', 'etiler', 'gayrettepe', 'kagithane', 'levent', 'maslak', 'mecidiyekoy', 'nisantasi', 'ortakoy', 'osmanbey', 'sisli', 'taksim'},
    "pl": {'4-levent', 'besiktas', 'etiler', 'gayrettepe', 'kagithane', 'levent', 'maslak', 'mecidiyekoy', 'nisantasi', 'ortakoy', 'osmanbey', 'sisli', 'taksim'},
    "ro": {'4-levent', 'besiktas', 'etiler', 'gayrettepe', 'kagithane', 'levent', 'maslak', 'mecidiyekoy', 'ortakoy', 'osmanbey', 'sisli', 'taksim'},
    "ru": {'4-levent', 'besiktas', 'etiler', 'gayrettepe', 'kagithane', 'levent', 'maslak', 'mecidiyekoy', 'nisantasi', 'ortakoy', 'osmanbey', 'sisli', 'taksim'},
    "sv": {'4-levent', 'besiktas', 'etiler', 'gayrettepe', 'kagithane', 'levent', 'maslak', 'mecidiyekoy', 'nisantasi', 'ortakoy', 'osmanbey', 'sisli', 'taksim'},
    "tr": {'4-levent', 'gayrettepe', 'kagithane'},
    "uk": {'4-levent', 'besiktas', 'etiler', 'gayrettepe', 'kagithane', 'levent', 'maslak', 'mecidiyekoy', 'nisantasi', 'ortakoy', 'osmanbey', 'sisli', 'taksim'},
}

NOINDEX_ORIGIN = {
    "ar": {'AE', 'BH', 'IQ', 'KW', 'OM', 'QA', 'SA'},
    "az": {'AZ'},
    "bg": {'BG'},
    "da": {'DK'},
    "en": {'NZ'},
    "es": {'ES'},
    "fr": {'BE', 'CH', 'FR'},
    "it": {'CH', 'IT'},
    "nl": {'BE'},
    "no": {'NO'},
    "ro": {'MD', 'RO'},
    "ru": {'BY', 'KZ', 'RU'},
    "sv": {'SE'},
    "tr": {'DE', 'NL'},
    "uk": {'UA'},
}


def area_indexable(lang, key):
    return key not in NOINDEX_AREA.get(lang, ())


def origin_indexable(lang, code):
    return code not in NOINDEX_ORIGIN.get(lang, ())
