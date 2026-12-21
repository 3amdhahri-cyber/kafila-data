# kafila-data

Offline mosque data for the Kafila app, one file per country (`mosques/CC.json`, rows `[lat, lon, name, address]`) and `mosques/index.json`.
Built from OpenStreetMap by `tool/generate.py` (job on days 1 to 10 of each month; every country is refreshed once a month).

Data © OpenStreetMap contributors, licensed under the [ODbL](https://opendatacommons.org/licenses/odbl/).

`quran/` : Arabic text (Tanzil) and translations in 16 languages (en de fr tr id ru zh vi bn it pt es nl pl da fa), built by `tool/quran.py`. `ur.json` and `ms.json` are no longer updated.
