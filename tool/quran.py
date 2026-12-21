"""Builds Kafila's Quran files (run by .github/workflows/quran.yml).

quran/ar.json           Arabic text (Tanzil, Uthmani), list of 114 surahs, each a list of ayahs
quran/<lang>.json       one translation per app language, same shape
quran/index.json        surah names and ayah counts, translations with author/source

Sources: Arabic text from Tanzil.net (verbatim, with attribution); translations
from QuranEnc.com (verbatim, with version); surah info from
github.com/fawazahmed0/quran-api.
"""
import json, os, sys, time, urllib.request

OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'quran')
API = 'https://cdn.jsdelivr.net/gh/fawazahmed0/quran-api@1'
TANZIL = ('https://tanzil.net/pub/download/index.php?marks=true&sajdah=true&rub=false&tatweel=false'
          '&quranType=uthmani&outType=txt-2&agree=true')
QURANENC = 'https://quranenc.com/api/v1'
# app language -> QuranEnc translation key. QuranEnc allows republication if the
# text is not changed, and publisher, source and version are named (see the
# terms on quranenc.com). No permitted translation known for it, pl, ru, da.
LANGS = {
    'en': 'english_rwwad', 'de': 'german_rwwad', 'fr': 'french_rashid', 'tr': 'turkish_rwwad',
    'zh': 'chinese_suliman', 'pt': 'portuguese_nasr', 'es': 'spanish_garcia', 'nl': 'dutch_center',
    'vi': 'vietnamese_rwwad', 'bn': 'bengali_rwwad', 'id': 'indonesian_affairs', 'fa': 'persian_ih',
}


def get(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'kafila-data/1.0'})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read().decode('utf-8')
        except Exception as e:  # noqa
            print('retry', url, e)
            time.sleep(5 * (i + 1))
    raise RuntimeError(url)


def dump(name, obj):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
    return round(os.path.getsize(os.path.join(OUT, name)) / 1024)


def shape(verses):
    out = [[] for _ in range(114)]
    for v in verses:
        out[v['chapter'] - 1].append(v['text'])
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    info = json.loads(get(f'{API}/info.json'))
    chapters = info['chapters']
    surahs = [{'n': c['chapter'], 'ar': c.get('arabicname', ''), 'tr': c.get('name', ''),
               'en': c.get('translation', c.get('englishname', '')), 'ayahs': len(c['verses']),
               'type': c.get('revelation', '')} for c in chapters]

    # Arabic: Tanzil first, fawazahmed0 as fallback.
    try:
        rows = [l.split('|', 2) for l in get(TANZIL).splitlines() if l and l[0].isdigit()]
        ar = [[] for _ in range(114)]
        for s, a, t in rows:
            ar[int(s) - 1].append(t)
        assert sum(len(x) for x in ar) == 6236
        ar_src = 'Tanzil Quran Text (Uthmani), tanzil.net — verbatim copy, CC BY-ND 3.0'
    except Exception as e:  # noqa
        print('tanzil failed, fallback', e)
        ar = shape(json.loads(get(f'{API}/editions/ara-quranuthmanihaf.json'))['quran'])
        ar_src = 'Quran text via fawazahmed0/quran-api (ara-quranuthmanihaf)'
    kb = dump('ar.json', ar)
    translations = {}
    meta = {t['key']: t for t in json.loads(get(f'{QURANENC}/translations/list'))['translations']}
    counts = [len(x) for x in ar]
    failed = []
    for lang, key in LANGS.items():
        try:
            data = []
            for n in range(1, 115):
                rows = json.loads(get(f'{QURANENC}/translation/sura/{key}/{n}'))['result']
                rows.sort(key=lambda r: int(r['aya']))
                assert [int(r['aya']) for r in rows] == list(range(1, counts[n - 1] + 1)), n
                assert all(r['translation'].strip() for r in rows), f'empty {n}'
                # text unchanged; footnotes (if any) follow after U+001F
                data.append([r['translation'] + ('\x1f' + r['footnotes'] if (r.get('footnotes') or '').strip() else '')
                             for r in rows])
                time.sleep(0.15)
        except Exception as e:  # noqa
            print(lang, 'failed', repr(e)); failed.append(lang); continue
        t = meta[key]
        translations[lang] = {'author': t['title'], 'edition': key, 'version': t['version'],
                              'about': t['description'], 'kb': dump(f'{lang}.json', data), 'source': 'QuranEnc.com'}
        print(lang, key, t['version'], sum('\x1f' in v for x in data for v in x), 'footnotes')
    assert not failed, failed
    for f in os.listdir(OUT):
        if f.endswith('.json') and f[:-5] not in {*LANGS, 'ar', 'index'}:
            os.remove(os.path.join(OUT, f))
    dump('index.json', {'v': 2, 'updated': time.strftime('%Y-%m-%d'), 'surahs': surahs,
                        'arabic': {'kb': kb, 'source': ar_src}, 'translations': translations})
    print('done', len(translations), 'translations')


if __name__ == '__main__':
    main()
