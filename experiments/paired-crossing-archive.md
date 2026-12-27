# S2935A · Do the two Peruvian listings give two tag records?

25 December 2026 · @loglapa with Codex · [T-2935](../theories/failed/paired-crossing.md)

**They describe the same survey.** Ignacio García-Godos and the
Instituto del Mar del Perú (IMARPE) provided the 1995–2002 sightings
off Peru in [OBIS-SEAMAP](https://doi.org/10.82144/e303ee62)
and [GBIF](https://doi.org/10.15468/txahj5). The GBIF record credits
OBIS-SEAMAP as distributor. Count this as one lead. The GBIF occurrence
endpoint returned all 38 rows as human observations of Physeter
macrocephalus. None listed media. The records carry
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
Only availability checked. No occurrence rows, coordinates or audio
copied into the repository.

The live DataCite query below returned 79 distinct DOI strings, including
47 occurrence downloads. The other 32 include the two survey listings,
a Patagonian museum collection and fossil or anatomical material,
including versions. The initial full metadata response returned only
65 of the reported 79. Requesting title and URL fields recovered all
79. The replay checks for incomplete coverage.

No listing in this search supplied two continuous animal-borne audio
streams with synchronized depth and verified caller and click arrivals
across dives. This is a title and metadata screen with a follow-up on
the survey, not a search of every occurrence download or private collection.

## Replay in a scratch directory

```sh
set -e
curl -fsSLG --max-time 75 https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "sperm whales" OR Physeter OR cachalote) AND (Chile OR Chilean OR Patagonia OR Peru OR Peruvian OR "Humboldt Current") AND types.resourceTypeGeneral:Dataset' --data-urlencode 'page[size]=100' --data-urlencode 'fields[dois]=titles,url' > titles.json
curl -fsSL --max-time 60 'https://api.gbif.org/v1/occurrence/search?datasetKey=655150a1-87a4-4e07-b51b-536d52187fb3&limit=300' > occ.json
python3 - <<'PY'
import json
from collections import Counter
d = json.load(open('titles.json'))
rows = d['data']
assert d['meta']['total'] == len(rows) == len({r['id'] for r in rows})
print(len(rows), sum('/dl.' in r['id'] for r in rows))
for r in rows:
    a = r['attributes']
    print(r['id'], a['titles'][0]['title'], a['url'])
d = json.load(open('occ.json'))
r = d['results']
assert d['endOfRecords'] and len(r) == d['count']
print(Counter((x.get('species'), x.get('basisOfRecord'), bool(x.get('media'))) for x in r))
print(min(x['year'] for x in r), max(x['year'] for x in r), {x['license'] for x in r})
PY
```
