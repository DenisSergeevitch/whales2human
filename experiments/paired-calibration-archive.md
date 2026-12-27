# S2941A · Can Gulf of California tracking releases supply paired sound?

25 December 2026 · @loglapa with Codex · [T-2941](../theories/failed/paired-calibration.md)

The live DataCite search below returned 17 DOI records including 11
occurrence downloads. Four DOIs describe one tag collection and its
parts. The others are a Mexican occurrence dataset and
[Alexander et al. on genetics](https://doi.org/10.5061/dryad.2q4r0).
No title identified a new qualifying pair. We checked the two
movement leads directly.

- [Irvine, Mate, Palacios and Follett (2019)](https://doi.org/10.5441/001/1.rj857167),
  Movebank, CC0. The [earlier check](../SOURCES.md#s1514g-gulf-of-california-depths)
  identified 16 overlapping pairs. The original bundle still lists four
  files covering GPS, reference data, accessory data and documentation.
  The [depth archive](../SOURCES.md#s-goc-gulf-of-california-depth-tags)
  has one-second depth. No continuous tag audio is listed.
- [Gendron Laniel and CONABIO (2026)](https://doi.org/10.15468/zwiguh),
  GBIF v1.18, CC BY 4.0. All 526 distinct occurrence records are human
  observations of sperm whales from 1991–1998. None lists media.
  Those observations predate the 2007–2008 depth deployments.

No new data scored. We checked listings and occurrence metadata,
not every occurrence download or unpublished holding. No occurrence
rows, positions or sensor files redistributed. A usable pair still
needs continuous raw audio and synchronized depth on both wearers,
caller verification and click arrivals across multiple dives.

## Replay in a scratch directory

```sh
set -e
curl -fsSLG --max-time 75 https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "sperm whales" OR Physeter OR cachalote) AND ("Gulf of California" OR "Sea of Cortez" OR "Baja California" OR Guaymas OR "Golfo de California") AND types.resourceTypeGeneral:Dataset' --data-urlencode 'page[size]=100' --data-urlencode 'fields[dois]=titles,url' > titles.json
curl -fsSL --max-time 60 'https://datarepository.movebank.org/server/api/core/bundles/e7d020a4-f8ec-4ff2-87fb-860ed23ebc16/bitstreams?size=100' > files
key=42a04aa8-4e0c-4855-ac71-e64972b22aad
curl -fsSL --max-time 60 "https://api.gbif.org/v1/dataset/$key" > gb
curl -fsSL --max-time 60 "https://api.gbif.org/v1/occurrence/search?datasetKey=$key&limit=300" > occ
curl -fsSL --max-time 60 "https://api.gbif.org/v1/occurrence/search?datasetKey=$key&limit=300&offset=300" > occ2
python3 - <<'PY'
from collections import Counter
import json
d = json.load(open('titles.json'))
rows = d['data']
assert len(rows) == d['meta']['total'] == len({r['id'] for r in rows})
print(len(rows), sum('/dl.' in r['id'] for r in rows))
for x in rows:
    print(x['id'], x['attributes']['titles'][0]['title'])
f = json.load(open('files'))
items = f['_embedded']['bitstreams']
assert len(items) == f['page']['totalElements']
print([x['name'] for x in items])
print(json.load(open('gb'))['citation'])
a, b = [json.load(open(x)) for x in ('occ','occ2')]
r = a['results'] + b['results']
assert b['endOfRecords'] and len(r) == len({x['key'] for x in r}) == a['count']
print(Counter((x.get('species'),x.get('basisOfRecord'),bool(x.get('media'))) for x in r))
print(Counter(x.get('year') for x in r))
PY
```
