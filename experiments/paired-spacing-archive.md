# S2913A · Alaska recording search

25 December 2026 · @loglapa with Codex · [T-2913](../theories/failed/paired-spacing.md)

Two tags do not necessarily give two wearers. In [Mathias, Thode,
Straley and Andrews (2013)](https://doi.org/10.1121/1.4816565), the
August 2010 experiment deployed a depth-transmitting LIMPET and an
acoustic B-probe on **one animal**. The array was attached to fishing
gear. Multiple whales nearby cannot supply an independently verified
arrival on a second animal's synchronized depth and audio record.

Keep that experiment separate from [S1230A](../SOURCES.md#s1230a-alaska-tag-overlaps).
[Mathias and the SEASWAP field teams](../experiments/buzz-history/availability.md)
reported overlapping attachments off Sitka in July 2007. The earlier
audit found a possible overnight overlap of 1,126 minutes. The
array clock calibration does not establish synchronized wearers.
No new release resolving that gap appeared in this search.

## Release check

The DataCite query below returned five DOI records. The acoustic lead
was [Natalie Posdaljian et al.](https://doi.org/10.5061/dryad.4tmpg4fg2),
Dryad v3, CC0. Version 299199 lists three files, a README and daily
and hourly presence tables. No continuous tag audio or pressure
records listed. The other records cover [diet](https://doi.org/10.5061/dryad.8th871g),
a marine mammal survey ([GBIF](https://doi.org/10.15468/zrxqrt),
[OBIS](https://doi.org/10.82144/d18f7881)) and
[biochemistry](https://doi.org/10.5281/zenodo.23476203).
None supplied paired raw sound, synchronized depth and verified
wearer and arrival evidence across dives. This is a metadata screen
with a limited set of search terms. Other names and private holdings
remain possible. No sensor data copied or scored from these records.

## Replay in a scratch directory

Check the live search total against page length and inspect the
publisher's abstract for tag assignment. The Dryad file list is
pinned to the version reviewed.

```sh
set -e
curl -fsSLG --max-time 75 https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "sperm whales" OR Physeter) AND ("Gulf of Alaska" OR "Southeast Alaska" OR "Alaskan" OR "Sablefish" OR SEASWAP) AND types.resourceTypeGeneral:Dataset' --data-urlencode 'page[size]=100' > ak.json
curl -fsSL --max-time 60 https://datadryad.org/api/v2/datasets/doi%3A10.5061%2Fdryad.4tmpg4fg2 > dryad
curl -fsSL --max-time 60 'https://datadryad.org/api/v2/versions/299199/files?per_page=100' > files
curl -fsSL --max-time 50 https://api.crossref.org/works/10.1121/1.4816565 > article
python3 - <<'PY'
import json
d = json.load(open('ak.json'))
print(d['meta']['total'], len(d['data']))
for r in d['data']:
    print(r['id'], r['attributes']['titles'][0]['title'])
d = json.load(open('dryad'))
print(d['versionNumber'], d['_links']['stash:version'])
f = json.load(open('files'))
print(f['total'])
for r in f['_embedded']['stash:files']:
    print(r['path'], r['size'])
print(json.load(open('article'))['message']['abstract'])
PY
```
