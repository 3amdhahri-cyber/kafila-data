# kafila-data

Offline mosque data for the Kafila app, one file per country (`mosques/CC.json`, rows `[lat, lon, name, address]`) and `mosques/index.json`.
Built from OpenStreetMap by `tool/generate.py` (job on days 1 to 10 of each month; every country is refreshed once a month).

Data © OpenStreetMap contributors, licensed under the [ODbL](https://opendatacommons.org/licenses/odbl/).

## Quran

`quran/ar.json`: Tanzil Quran Text (Uthmani), tanzil.net, verbatim copy.
`quran/<lang>.json`: translations from [QuranEnc.com](https://quranenc.com) in 12 languages (en de fr tr zh pt es nl vi bn id fa),
republished unchanged under its terms. Publisher and version of each translation are in `quran/index.json`.
Footnotes follow the verse after U+001F. No translation with a clear permission is known yet for it, pl, ru and da.
