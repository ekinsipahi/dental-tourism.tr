"""Konumlandırma rehberleri (EN): hedef kelimeler başlık/H2/SSS'ye birebir, açıklamalar ana kelimeyle başlar (1.12.2026).
Canlı denetim: "turkey teeth shaved/filed down", "turkey teeth meaning", "difference between veneers and crowns",
"veneers without shaving teeth", "no-prep veneers" sayfada birebir yoktu. Yeni klinik iddia YOK — yalnız hekimin
verdiği bilgiler yeniden ifade edildi. Alan hâlâ eski metinse değişir; senkron çevirilerin source_hash'i taşınır."""
import hashlib
import json

from django.db import migrations

FIELDS = ("slug", "h1", "lead", "body", "faq", "meta_title", "meta_description")
OLD = {'composite-bonding-vs-veneers': {'body': '*Written by Dr. Dt. Devrim Biriken Sipahi (35 years in practice) and Dt. '
                                          'Ekin Sipahi, Istanbul. Updated December 2026.*\n'
                                          '\n'
                                          '## The short answer\n'
                                          '\n'
                                          'When composite bonding can do the job, we choose bonding. It is done '
                                          'without cutting the teeth.\n'
                                          '\n'
                                          '## Bonding, edge bonding and composite lamina\n'
                                          '\n'
                                          '- **Bonding:** composite material shaped directly on the tooth, without '
                                          'cutting it.\n'
                                          '- **Edge bonding:** rebuilds worn or chipped edges and brings back the '
                                          'natural shape.\n'
                                          '- **Composite lamina:** composite veneers over the front of the teeth, '
                                          'also without cutting.\n'
                                          '\n'
                                          '## When porcelain or e.max veneers make sense\n'
                                          '\n'
                                          'Porcelain and e.max veneers need a minimal reduction: about 0.5 mm, less '
                                          'than 1 mm of the tooth surface. Whether they suit you depends on your '
                                          'teeth and on habits such as grinding or clenching.\n'
                                          '\n'
                                          '## A natural result\n'
                                          '\n'
                                          'We match colour and shape to your face, not the whitest shade on the '
                                          'chart. Before and after photos of our own patients are further down this '
                                          'page.\n'
                                          '\n'
                                          'Read more: [composite veneers without cutting the '
                                          'teeth](/treatments/composite-veneers/) · [veneers vs '
                                          'crowns](/guide/veneers-vs-crowns/)',
                                  'faq': [['Is composite bonding done without cutting the teeth?',
                                           'Yes. In our clinic bonding, edge bonding and composite lamina are done '
                                           'without cutting the teeth.'],
                                          ['What is edge bonding?',
                                           'Composite is added to worn or chipped edges to rebuild them and bring '
                                           'back the natural shape, without cutting the tooth.'],
                                          ['Do porcelain veneers need my teeth to be shaved?',
                                           'A minimal reduction: about 0.5 mm, less than 1 mm of the tooth '
                                           'surface.']],
                                  'meta_description': 'Bonding, edge bonding and composite lamina without cutting '
                                                      'the teeth, or porcelain and e.max veneers with about 0.5 mm '
                                                      'reduction: how we choose.'},
 'save-your-natural-teeth': {'body': '*Dr. Dt. Devrim Biriken Sipahi (35 years in practice) and Dt. Ekin Sipahi, '
                                     'Istanbul.*\n'
                                     '\n'
                                     '## Four principles\n'
                                     '\n'
                                     '### 1. Your natural tooth comes first\n'
                                     '\n'
                                     'We treat and keep your own tooth whenever we can. Hazan came to us with a '
                                     'front tooth that had turned pink after a trauma; we made it look better than '
                                     'before without spoiling the aesthetics of her teeth.\n'
                                     '\n'
                                     '### 2. Aesthetics made for you\n'
                                     '\n'
                                     "Shade and shape are matched to your face: natural, not bright white. Sanem's "
                                     'teeth were made more beautiful with composite only, without cutting them.\n'
                                     '\n'
                                     '### 3. Dentist-led care\n'
                                     '\n'
                                     'You are examined and treated by the dentist personally, and your questions are '
                                     'answered by the dentist, not a call centre.\n'
                                     '\n'
                                     '### 4. Treatment based on clinical need\n'
                                     '\n'
                                     'We recommend a treatment only when the examination shows it is needed. Veneers '
                                     'or crowns, composite or porcelain: the choice depends on your teeth and on '
                                     'habits such as grinding or clenching.\n'
                                     '\n'
                                     '## Guides\n'
                                     '\n'
                                     '- [What are Turkey teeth, and why do healthy teeth get shaved '
                                     'down?](/guide/what-are-turkey-teeth/)\n'
                                     '- [Turkey teeth gone wrong: what can be '
                                     'fixed](/guide/turkey-teeth-gone-wrong/)\n'
                                     '- [Veneers vs crowns: how a dentist decides](/guide/veneers-vs-crowns/)\n'
                                     '- [Composite bonding vs veneers](/guide/composite-bonding-vs-veneers/)\n'
                                     '- [Composite veneers without cutting the '
                                     'teeth](/treatments/composite-veneers/)\n'
                                     '- [Aftercare and payment](/guide/dental-aftercare-payment-turkey/)\n'
                                     '\n'
                                     '## Who we are\n'
                                     '\n'
                                     'Dr. Dt. Devrim Biriken Sipahi has been practising for 35 years; Dt. Ekin '
                                     'Sipahi is the second generation of the family in dentistry. The clinic is in '
                                     'Şişli, Istanbul, open every day from 05:00 to midnight. Patient reviews and '
                                     'videos are on [Instagram](https://www.instagram.com/drdevrimbirikensipahi/).',
                             'faq': [['Do you cut healthy teeth for veneers?',
                                      'Composite lamina, bonding and edge bonding are done without cutting the '
                                      'teeth. Porcelain or e.max veneers need about 0.5 mm, less than 1 mm of the '
                                      'tooth surface.'],
                                     ['How do I know which treatment I need?',
                                      'Send us photos or an X-ray on WhatsApp. The dentist answers personally and '
                                      'suggests only what is needed.']],
                             'meta_description': 'A family dental clinic in Istanbul that keeps your own teeth '
                                                 'first: no cutting for composite, natural shades, and only the '
                                                 'treatment you need.'},
 'turkey-teeth-gone-wrong': {'body': '*Written by Dr. Dt. Devrim Biriken Sipahi (35 years in practice) and Dt. Ekin '
                                     'Sipahi, Istanbul. Updated December 2026.*\n'
                                     '\n'
                                     '## What "Turkey teeth gone wrong" usually looks like\n'
                                     '\n'
                                     '- Healthy teeth cut down to make room for crowns or veneers, often only to '
                                     'look better\n'
                                     '- Crowns whose edges do not fit the gum line\n'
                                     '- Gums that stay red, swollen and painful around those crowns\n'
                                     '- A flat, very white shade that does not match the face\n'
                                     '\n'
                                     '## A case from our clinic: Şebnem, from Germany\n'
                                     '\n'
                                     'Şebnem came to us in a lot of pain. The crowns from her earlier treatment did '
                                     'not fit her gums: they were oversized at the edges, and the gum inflammation '
                                     'around them had become severe.\n'
                                     '\n'
                                     'We removed the old crowns and took a digital impression. A gingivectomy '
                                     'brought back a healthy gum line after the damage that had built up over time. '
                                     'Her new crowns were made in e.max and on zirconia frameworks. The whole '
                                     'treatment took one week in Istanbul.\n'
                                     '\n'
                                     'In [her video on Instagram](https://www.instagram.com/p/De126fAoJGH/) she '
                                     'tells the story in her own words, with English subtitles. Her before and after '
                                     'photos are further down this page.\n'
                                     '\n'
                                     "## What can be fixed, and what can't\n"
                                     '\n'
                                     '| Problem | Can it be fixed? |\n'
                                     '|---|---|\n'
                                     "| Crowns that don't fit the gums | Yes. They are removed and new ones are made "
                                     'on a digital impression. |\n'
                                     '| Inflamed gums around the crowns | Yes. The gums are treated and the gum line '
                                     'can be reshaped (gingivectomy). |\n'
                                     '| A shade that is too white | Yes. New restorations are made in a natural '
                                     'shade matched to the face. |\n'
                                     '| Tooth that was cut away | No. Enamel does not grow back. |\n'
                                     '\n'
                                     '## How to avoid it\n'
                                     '\n'
                                     '- Ask how much of each tooth will be cut, before anything starts\n'
                                     '- Ask whether composite lamina or bonding would be enough: in our clinic these '
                                     'are done without cutting the teeth\n'
                                     '- With porcelain or e.max veneers we remove only about 0.5 mm, less than 1 mm '
                                     'of the tooth surface\n'
                                     '- Ask for a natural shade matched to your face, not the whitest one\n'
                                     '- Ask how follow-up works after you fly home\n'
                                     '\n'
                                     '## Follow-up after you fly home\n'
                                     '\n'
                                     'We follow up on WhatsApp. We plan treatment so that problems do not arise '
                                     'after you leave; if one does, we fix it when you are back in Turkey.\n'
                                     '\n'
                                     '## How we work\n'
                                     '\n'
                                     '- Only the treatment you need\n'
                                     '- Natural shades and shapes, not bright-white teeth\n'
                                     '- [Composite veneers without cutting the '
                                     'teeth](/treatments/composite-veneers/) whenever they are enough\n'
                                     '- A family clinic in Şişli, Istanbul, with 35 years of experience\n'
                                     '- Patient reviews and videos on '
                                     '[Instagram](https://www.instagram.com/drdevrimbirikensipahi/)',
                             'faq': [['Can Turkey teeth be fixed?',
                                      "Many problems can. Crowns that don't fit can be removed and remade, and "
                                      "inflamed gums can be treated, as in Şebnem's case. Enamel that has been cut "
                                      'away does not grow back.'],
                                     ['How long does it take to fix Turkey teeth?',
                                      "It depends on the case. Şebnem's treatment took one week in Istanbul. We plan "
                                      'each case after seeing your photos or X-ray.'],
                                     ['Do you cut healthy teeth?',
                                      'Composite lamina and bonding are done without cutting the teeth. Porcelain '
                                      'and e.max veneers need about 0.5 mm, less than 1 mm of the tooth surface. '
                                      'Which one suits you depends on your teeth and on habits such as grinding.'],
                                     ['What if a problem appears after I go home?',
                                      'We follow up on WhatsApp. If a problem appears, we fix it when you are back '
                                      'in Turkey.']],
                             'meta_description': 'Ill-fitting crowns, inflamed gums, shaved-down teeth: what can be '
                                                 'repaired after Turkey teeth and how to avoid it. A real case from '
                                                 'our Istanbul clinic.'},
 'veneers-vs-crowns': {'body': '*Written by Dr. Dt. Devrim Biriken Sipahi (35 years in practice) and Dt. Ekin '
                               'Sipahi, Istanbul. Updated December 2026.*\n'
                               '\n'
                               '## The short answer\n'
                               '\n'
                               'For healthy front teeth we usually choose veneers rather than crowns. We decide case '
                               'by case, and habits such as grinding or clenching (parafunctional habits) are part '
                               'of that decision.\n'
                               '\n'
                               '## The difference\n'
                               '\n'
                               '- A crown covers the whole tooth.\n'
                               '- A veneer covers the front surface. With porcelain or e.max veneers we remove only '
                               'about 0.5 mm, less than 1 mm of the tooth surface.\n'
                               '- Composite lamina covers the front surface too, and we do it without cutting the '
                               'tooth at all.\n'
                               '\n'
                               '## Why grinding and clenching matter\n'
                               '\n'
                               'Grinding and clenching put extra load on the teeth and on whatever is bonded to '
                               'them. We look for these habits before choosing between veneers and crowns.\n'
                               '\n'
                               '## Before you agree to crowns\n'
                               '\n'
                               'If you are offered crowns on healthy front teeth, ask why veneers or composite '
                               'lamina would not be enough. Enamel that has been cut away does not grow back. See '
                               '[what Turkey teeth are and why teeth get shaved '
                               'down](/guide/what-are-turkey-teeth/).',
                       'faq': [['Are veneers better than crowns?',
                                'For healthy front teeth, usually yes: a veneer needs much less of the tooth. We '
                                'still decide case by case and check for grinding or clenching.'],
                               ['How much tooth is removed for a veneer?',
                                'With porcelain or e.max veneers about 0.5 mm, less than 1 mm of the tooth surface. '
                                'Composite lamina needs no cutting.']],
                       'meta_description': 'Veneers or crowns? How much of the tooth each one needs, why grinding '
                                           'and clenching matter, and when no cutting is needed at all.'},
 'what-are-turkey-teeth': {'body': '*Written by Dr. Dt. Devrim Biriken Sipahi (35 years in practice) and Dt. Ekin '
                                   'Sipahi, Istanbul. Updated December 2026.*\n'
                                   '\n'
                                   '## What "Turkey teeth" means\n'
                                   '\n'
                                   '"Turkey teeth" is a nickname, used mostly in the UK, for crowns or veneers done '
                                   'in Turkey. The typical picture is a full row of very white teeth, placed after '
                                   'the natural teeth were cut down to make room for them.\n'
                                   '\n'
                                   '## Why healthy teeth get shaved down\n'
                                   '\n'
                                   'Teeth are shaved or filed down mainly to look better, quickly: crowns and thick '
                                   'veneers need space, so the healthy tooth is made smaller to fit them. Enamel '
                                   'that has been cut away does not grow back.\n'
                                   '\n'
                                   '## The same goal without cutting\n'
                                   '\n'
                                   'With composite lamina and bonding we shape and lengthen teeth without cutting '
                                   'them, and the result looks more natural. When porcelain or e.max veneers are the '
                                   'better choice, we remove only about 0.5 mm, less than 1 mm of the tooth '
                                   'surface.\n'
                                   '\n'
                                   '## A natural shade, not the whitest one\n'
                                   '\n'
                                   'We match colour and shape to your face. The aim is teeth that look like your '
                                   'own, not bright-white teeth.\n'
                                   '\n'
                                   '## If you already have Turkey teeth\n'
                                   '\n'
                                   "Problems such as crowns that don't fit the gums or inflamed gums can often be "
                                   'treated. See [Turkey teeth gone wrong: what can be '
                                   'fixed](/guide/turkey-teeth-gone-wrong/).',
                           'faq': [['Do Turkey teeth ruin your real teeth?',
                                    'When healthy teeth are cut down for crowns or veneers, the enamel that was '
                                    'removed does not grow back. That is why we avoid cutting whenever composite '
                                    'lamina or bonding is enough.'],
                                   ['Can I get a nicer smile without shaving my teeth?',
                                    'Often, yes. Composite lamina and bonding are done without cutting the teeth. '
                                    'Porcelain or e.max veneers need about 0.5 mm, less than 1 mm of the surface.'],
                                   ['Why are Turkey teeth so white?',
                                    'Many people choose, or are offered, the whitest shade. We match the shade to '
                                    'your face so the teeth look natural.']],
                           'meta_description': 'What Turkey teeth are, why healthy teeth get shaved or filed down, '
                                               'and how composite lamina and bonding give a natural result without '
                                               'cutting.'}}

NEW = {'composite-bonding-vs-veneers': {'body': '*Written by Dr. Dt. Devrim Biriken Sipahi (35 years in practice) and Dt. '
                                          'Ekin Sipahi, Istanbul. Updated December 2026.*\n'
                                          '\n'
                                          '## The short answer\n'
                                          '\n'
                                          'When composite bonding can do the job, we choose bonding. It is done '
                                          'without cutting the teeth.\n'
                                          '\n'
                                          '## Veneers without shaving teeth: bonding, edge bonding and composite '
                                          'lamina\n'
                                          '\n'
                                          '- **Bonding:** composite material shaped directly on the tooth, without '
                                          'cutting it.\n'
                                          '- **Edge bonding:** rebuilds worn or chipped edges and brings back the '
                                          'natural shape.\n'
                                          '- **Composite lamina:** composite veneers over the front of the teeth, '
                                          'also without cutting.\n'
                                          '\n'
                                          '## No-prep veneers? Porcelain and e.max need a minimal reduction\n'
                                          '\n'
                                          'Porcelain and e.max veneers need a minimal reduction: about 0.5 mm, less '
                                          'than 1 mm of the tooth surface. Whether they suit you depends on your '
                                          'teeth and on habits such as grinding or clenching.\n'
                                          '\n'
                                          '## A natural result\n'
                                          '\n'
                                          'We match colour and shape to your face, not the whitest shade on the '
                                          'chart. Before and after photos of our own patients are further down this '
                                          'page.\n'
                                          '\n'
                                          'Read more: [composite veneers without cutting the '
                                          'teeth](/treatments/composite-veneers/) · [veneers vs '
                                          'crowns](/guide/veneers-vs-crowns/)',
                                  'faq': [['Is composite bonding done without cutting the teeth?',
                                           'Yes. In our clinic bonding, edge bonding and composite lamina are done '
                                           'without cutting the teeth.'],
                                          ['What is edge bonding?',
                                           'Composite is added to worn or chipped edges to rebuild them and bring '
                                           'back the natural shape, without cutting the tooth.'],
                                          ['Do they shave your teeth for veneers?',
                                           'For composite lamina and bonding, no. For porcelain or e.max veneers we '
                                           'remove only about 0.5 mm, less than 1 mm of the tooth surface.']],
                                  'meta_description': 'Composite bonding vs veneers: bonding, edge bonding and '
                                                      'composite lamina without cutting, or porcelain and e.max '
                                                      'veneers with about 0.5 mm reduction.'},
 'save-your-natural-teeth': {'body': '*Dr. Dt. Devrim Biriken Sipahi (35 years in practice) and Dt. Ekin Sipahi, '
                                     'Istanbul.*\n'
                                     '\n'
                                     'Looking for an alternative to Turkey teeth? We practise conservative, '
                                     'minimally invasive dentistry with an ethical approach: your natural teeth come '
                                     'first.\n'
                                     '\n'
                                     '## Four principles\n'
                                     '\n'
                                     '### 1. Your natural tooth comes first\n'
                                     '\n'
                                     'We treat and keep your own tooth whenever we can. Hazan came to us with a '
                                     'front tooth that had turned pink after a trauma; we made it look better than '
                                     'before without spoiling the aesthetics of her teeth.\n'
                                     '\n'
                                     '### 2. Aesthetics made for you\n'
                                     '\n'
                                     "Shade and shape are matched to your face: natural, not bright white. Sanem's "
                                     'teeth were made more beautiful with composite only, without cutting them.\n'
                                     '\n'
                                     '### 3. Dentist-led care\n'
                                     '\n'
                                     'You are examined and treated by the dentist personally, and your questions are '
                                     'answered by the dentist, not a call centre.\n'
                                     '\n'
                                     '### 4. Treatment based on clinical need\n'
                                     '\n'
                                     'We recommend a treatment only when the examination shows it is needed. Veneers '
                                     'or crowns, composite or porcelain: the choice depends on your teeth and on '
                                     'habits such as grinding or clenching.\n'
                                     '\n'
                                     '## Guides\n'
                                     '\n'
                                     '- [What are Turkey teeth, and why do healthy teeth get shaved '
                                     'down?](/guide/what-are-turkey-teeth/)\n'
                                     '- [Turkey teeth gone wrong: what can be '
                                     'fixed](/guide/turkey-teeth-gone-wrong/)\n'
                                     '- [Veneers vs crowns: how a dentist decides](/guide/veneers-vs-crowns/)\n'
                                     '- [Composite bonding vs veneers](/guide/composite-bonding-vs-veneers/)\n'
                                     '- [Composite veneers without cutting the '
                                     'teeth](/treatments/composite-veneers/)\n'
                                     '- [Aftercare and payment](/guide/dental-aftercare-payment-turkey/)\n'
                                     '\n'
                                     '## Who we are\n'
                                     '\n'
                                     'Dr. Dt. Devrim Biriken Sipahi has been practising for 35 years; Dt. Ekin '
                                     'Sipahi is the second generation of the family in dentistry. The clinic is in '
                                     'Şişli, Istanbul, open every day from 05:00 to midnight. Patient reviews and '
                                     'videos are on [Instagram](https://www.instagram.com/drdevrimbirikensipahi/).',
                             'faq': [['Do you cut healthy teeth for veneers?',
                                      'Composite lamina, bonding and edge bonding are done without cutting the '
                                      'teeth. Porcelain or e.max veneers need about 0.5 mm, less than 1 mm of the '
                                      'tooth surface.'],
                                     ['How do I know which treatment I need?',
                                      'Send us photos or an X-ray on WhatsApp. The dentist answers personally and '
                                      'suggests only what is needed.']],
                             'meta_description': 'An alternative to Turkey teeth: a family dental clinic in Istanbul '
                                                 'that keeps your own teeth first, with no cutting for composite and '
                                                 'natural shades.'},
 'turkey-teeth-gone-wrong': {'body': '*Written by Dr. Dt. Devrim Biriken Sipahi (35 years in practice) and Dt. Ekin '
                                     'Sipahi, Istanbul. Updated December 2026.*\n'
                                     '\n'
                                     '## What "Turkey teeth gone wrong" usually looks like\n'
                                     '\n'
                                     '- Healthy teeth cut down to make room for crowns or veneers, often only to '
                                     'look better\n'
                                     '- Crowns whose edges do not fit the gum line\n'
                                     '- Gums that stay red, swollen and painful around those crowns\n'
                                     '- A flat, very white shade that does not match the face\n'
                                     '\n'
                                     '## A case from our clinic: Şebnem, from Germany\n'
                                     '\n'
                                     'Şebnem came to us in a lot of pain. The crowns from her earlier treatment did '
                                     'not fit her gums: they were oversized at the edges, and the gum inflammation '
                                     'around them had become severe.\n'
                                     '\n'
                                     'We removed the old crowns and took a digital impression. A gingivectomy '
                                     'brought back a healthy gum line after the damage that had built up over time. '
                                     'Her new crowns were made in e.max and on zirconia frameworks. The whole '
                                     'treatment took one week in Istanbul.\n'
                                     '\n'
                                     'In [her video on Instagram](https://www.instagram.com/p/De126fAoJGH/) she '
                                     'tells the story in her own words, with English subtitles. Her Turkey teeth '
                                     'before and after pictures are further down this page.\n'
                                     '\n'
                                     "## What can be fixed, and what can't\n"
                                     '\n'
                                     'If you regret your Turkey teeth, it helps to know what Turkey teeth repair can '
                                     'and cannot do.\n'
                                     '\n'
                                     '| Problem | Can it be fixed? |\n'
                                     '|---|---|\n'
                                     "| Crowns that don't fit the gums | Yes. They are removed and new ones are made "
                                     'on a digital impression. |\n'
                                     '| Inflamed gums around the crowns | Yes. The gums are treated and the gum line '
                                     'can be reshaped (gingivectomy). |\n'
                                     '| A shade that is too white | Yes. New restorations are made in a natural '
                                     'shade matched to the face. |\n'
                                     '| Tooth that was cut away | No. Enamel does not grow back. |\n'
                                     '\n'
                                     '## How to avoid it\n'
                                     '\n'
                                     '- Ask how much of each tooth will be cut, before anything starts\n'
                                     '- Ask whether composite lamina or bonding would be enough: in our clinic these '
                                     'are done without cutting the teeth\n'
                                     '- With porcelain or e.max veneers we remove only about 0.5 mm, less than 1 mm '
                                     'of the tooth surface\n'
                                     '- Ask for a natural shade matched to your face, not the whitest one\n'
                                     '- Ask how follow-up works after you fly home\n'
                                     '\n'
                                     '## Follow-up after you fly home\n'
                                     '\n'
                                     'We follow up on WhatsApp. We plan treatment so that problems do not arise '
                                     'after you leave; if one does, we fix it when you are back in Turkey.\n'
                                     '\n'
                                     '## How we work\n'
                                     '\n'
                                     '- Only the treatment you need\n'
                                     '- Natural shades and shapes, not bright-white teeth\n'
                                     '- [Composite veneers without cutting the '
                                     'teeth](/treatments/composite-veneers/) whenever they are enough\n'
                                     '- A family clinic in Şişli, Istanbul, with 35 years of experience\n'
                                     '- Patient reviews and videos on '
                                     '[Instagram](https://www.instagram.com/drdevrimbirikensipahi/)',
                             'faq': [['Can Turkey teeth be fixed?',
                                      "Many problems can. Crowns that don't fit can be removed and remade, and "
                                      "inflamed gums can be treated, as in Şebnem's case. Enamel that has been cut "
                                      'away does not grow back.'],
                                     ['How long does it take to fix Turkey teeth?',
                                      "It depends on the case. Şebnem's treatment took one week in Istanbul. We plan "
                                      'each case after seeing your photos or X-ray.'],
                                     ['Do you cut healthy teeth?',
                                      'Composite lamina and bonding are done without cutting the teeth. Porcelain '
                                      'and e.max veneers need about 0.5 mm, less than 1 mm of the tooth surface. '
                                      'Which one suits you depends on your teeth and on habits such as grinding.'],
                                     ['What if a problem appears after I go home?',
                                      'We follow up on WhatsApp. If a problem appears, we fix it when you are back '
                                      'in Turkey.']],
                             'meta_description': 'Turkey teeth gone wrong? Ill-fitting crowns, inflamed gums, '
                                                 'shaved-down teeth: what can be repaired and how to avoid it. A '
                                                 'real case from our Istanbul clinic.'},
 'veneers-vs-crowns': {'body': '*Written by Dr. Dt. Devrim Biriken Sipahi (35 years in practice) and Dt. Ekin '
                               'Sipahi, Istanbul. Updated December 2026.*\n'
                               '\n'
                               '## The short answer\n'
                               '\n'
                               'For healthy front teeth we usually choose veneers rather than crowns. We decide case '
                               'by case, and habits such as grinding or clenching (parafunctional habits) are part '
                               'of that decision.\n'
                               '\n'
                               '## The difference between veneers and crowns\n'
                               '\n'
                               '- A crown covers the whole tooth.\n'
                               '- A veneer covers the front surface. With porcelain or e.max veneers we remove only '
                               'about 0.5 mm, less than 1 mm of the tooth surface.\n'
                               '- Composite lamina covers the front surface too, and we do it without cutting the '
                               'tooth at all.\n'
                               '\n'
                               '## Why grinding and clenching matter\n'
                               '\n'
                               'Grinding and clenching put extra load on the teeth and on whatever is bonded to '
                               'them. We look for these habits before choosing between veneers and crowns.\n'
                               '\n'
                               '## Before you agree to crowns\n'
                               '\n'
                               'If you are offered crowns on healthy front teeth, ask why veneers or composite '
                               'lamina would not be enough. Enamel that has been cut away does not grow back. See '
                               '[what Turkey teeth are and why teeth get shaved '
                               'down](/guide/what-are-turkey-teeth/).',
                       'faq': [['Are veneers better than crowns?',
                                'For healthy front teeth, usually yes: a veneer needs much less of the tooth. We '
                                'still decide case by case and check for grinding or clenching.'],
                               ['Veneer or crown: which should I choose?',
                                'For healthy front teeth, usually a veneer. We decide case by case after the '
                                'examination, also looking at habits such as grinding or clenching.'],
                               ['How much tooth is removed for a veneer?',
                                'With porcelain or e.max veneers about 0.5 mm, less than 1 mm of the tooth surface. '
                                'Composite lamina needs no cutting.']],
                       'meta_description': 'Veneers vs crowns: how much of the tooth each one needs, why grinding '
                                           'and clenching matter, and when no cutting is needed at all.'},
 'what-are-turkey-teeth': {'body': '*Written by Dr. Dt. Devrim Biriken Sipahi (35 years in practice) and Dt. Ekin '
                                   'Sipahi, Istanbul. Updated December 2026.*\n'
                                   '\n'
                                   '## Turkey teeth meaning\n'
                                   '\n'
                                   '"Turkey teeth" is a nickname, used mostly in the UK, for crowns or veneers done '
                                   'in Turkey. The typical picture is a full row of very white teeth, placed after '
                                   'the natural teeth were cut down to make room for them.\n'
                                   '\n'
                                   '## Turkey teeth shaved down or filed down: why it happens\n'
                                   '\n'
                                   'Teeth are shaved or filed down mainly to look better, quickly: crowns and thick '
                                   'veneers need space, so the healthy tooth is made smaller to fit them. Enamel '
                                   'that has been cut away does not grow back.\n'
                                   '\n'
                                   '## The same goal without cutting\n'
                                   '\n'
                                   'With composite lamina and bonding we shape and lengthen teeth without cutting '
                                   'them, and the result looks more natural. When porcelain or e.max veneers are the '
                                   'better choice, we remove only about 0.5 mm, less than 1 mm of the tooth '
                                   'surface.\n'
                                   '\n'
                                   '## A natural shade, not the whitest one\n'
                                   '\n'
                                   'We match colour and shape to your face. The aim is teeth that look like your '
                                   'own, not bright-white teeth.\n'
                                   '\n'
                                   '## If you already have Turkey teeth\n'
                                   '\n'
                                   "Problems such as crowns that don't fit the gums or inflamed gums can often be "
                                   'treated. See [Turkey teeth gone wrong: what can be '
                                   'fixed](/guide/turkey-teeth-gone-wrong/).',
                           'faq': [['What is Turkey teeth?',
                                    'A nickname, used mostly in the UK, for crowns or veneers done in Turkey, often '
                                    'very white and placed after the natural teeth were cut down.'],
                                   ['Do Turkey teeth ruin your real teeth?',
                                    'When healthy teeth are cut down for crowns or veneers, the enamel that was '
                                    'removed does not grow back. That is why we avoid cutting whenever composite '
                                    'lamina or bonding is enough.'],
                                   ['Can I get a nicer smile without shaving my teeth?',
                                    'Often, yes. Composite lamina and bonding are done without cutting the teeth. '
                                    'Porcelain or e.max veneers need about 0.5 mm, less than 1 mm of the surface.'],
                                   ['Why are Turkey teeth so white?',
                                    'Many people choose, or are offered, the whitest shade. We match the shade to '
                                    'your face so the teeth look natural.']],
                           'meta_description': 'What are Turkey teeth? Why healthy teeth get shaved or filed down, '
                                               'and how composite lamina and bonding give a natural result without '
                                               'cutting.'}}


def _hash(obj):
    raw = json.dumps({f: getattr(obj, f) for f in FIELDS}, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(raw.encode()).hexdigest()


def _faq(items):
    return [{"question": q, "answer": a} for q, a in items]


def forwards(apps, schema_editor):
    SeoTopic = apps.get_model("seo", "SeoTopic")
    SeoTopicTranslation = apps.get_model("seo", "SeoTopicTranslation")
    for key, new in NEW.items():
        t = SeoTopic.objects.filter(key=key).first()
        if t is None:
            continue
        old_hash = _hash(t)
        changed = []
        if t.meta_description == OLD[key]["meta_description"][:170]:
            t.meta_description = new["meta_description"][:170]
            changed.append("meta_description")
        if t.body.strip() == OLD[key]["body"].strip():
            t.body = new["body"]
            changed.append("body")
        if [[f.get("question"), f.get("answer")] for f in (t.faq or [])] == OLD[key]["faq"]:
            t.faq = _faq(new["faq"])
            changed.append("faq")
        if not changed:
            continue
        t.save(update_fields=changed)
        new_hash = _hash(t)
        SeoTopicTranslation.objects.filter(topic=t, source_hash=old_hash).update(source_hash=new_hash)


# Lehçe yorumlar rehberi: "zęby w turcji opinie" (880/ay, SD 14) hiçbir sayfada yoktu → ilk H2'ye (yeni iddia yok).
PL_KEY = "best-dental-clinic-turkey"
PL_OLD = '## Jak rozpoznać dobrą klinikę stomatologiczną w Turcji\n\n- Dentysta z imienia i nazwiska, który Cię bada i odpowiada za cały plan\n- Pisemny plan leczenia przed wyjazdem – z markami materiałów\n- Prawdziwe opinie w Google i na Trustpilot, nie tylko na stronie kliniki\n- Opieka po powrocie do domu\n\n## Sygnały ostrzegawcze najgorszych klinik\n\n- Stała liczba licówek lub koron sprzedana, zanim ktokolwiek zobaczy Twoje zęby\n- Zdrowe zęby szlifowane pod „hollywoodzki uśmiech”\n- Brak nazwiska dentysty – tylko koordynator sprzedaży\n- Presja, by decydować natychmiast\n\n## Luksusowe i VIP kliniki\n\nLuksusowa poczekalnia nie czyni dentysty lepszym. Od kliniki premium oczekuj czasu: starannej diagnozy, dentysty, który tłumaczy, i trwałych efektów. Jakość nie musi być droga – nasze leczenie jest bardzo przystępne, a stałą wycenę otrzymasz telefonicznie lub na WhatsAppie.'
PL_NEW = '## Zęby w Turcji – opinie: jak rozpoznać dobrą klinikę stomatologiczną\n\n- Dentysta z imienia i nazwiska, który Cię bada i odpowiada za cały plan\n- Pisemny plan leczenia przed wyjazdem – z markami materiałów\n- Prawdziwe opinie w Google i na Trustpilot, nie tylko na stronie kliniki\n- Opieka po powrocie do domu\n\n## Sygnały ostrzegawcze najgorszych klinik\n\n- Stała liczba licówek lub koron sprzedana, zanim ktokolwiek zobaczy Twoje zęby\n- Zdrowe zęby szlifowane pod „hollywoodzki uśmiech”\n- Brak nazwiska dentysty – tylko koordynator sprzedaży\n- Presja, by decydować natychmiast\n\n## Luksusowe i VIP kliniki\n\nLuksusowa poczekalnia nie czyni dentysty lepszym. Od kliniki premium oczekuj czasu: starannej diagnozy, dentysty, który tłumaczy, i trwałych efektów. Jakość nie musi być droga – nasze leczenie jest bardzo przystępne, a stałą wycenę otrzymasz telefonicznie lub na WhatsAppie.'


def forwards_pl(apps, schema_editor):
    SeoTopicTranslation = apps.get_model("seo", "SeoTopicTranslation")
    tr = SeoTopicTranslation.objects.filter(topic__key=PL_KEY, language_code="pl").first()
    if tr and tr.body.strip() == PL_OLD.strip():
        tr.body = PL_NEW
        tr.save(update_fields=["body"])


class Migration(migrations.Migration):
    dependencies = [("seo", "0008_rehber_birlestirme_teeth_done")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop),
                  migrations.RunPython(forwards_pl, migrations.RunPython.noop)]
