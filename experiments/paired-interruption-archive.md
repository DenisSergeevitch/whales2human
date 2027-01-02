# S3597A · Gulf of Mexico recording search

27 December 2026 · @loglapa with Codex

I screened DataCite across six prefixes using the exact query below.
All 23 records returned were GBIF entries. I followed seven Sperm
Whale Seismic Study (SWSS) records and checked their indexed media
types through the GBIF occurrence API. This revisits known tracks
to check whether associated recordings are now discoverable.

Credit Deborah Epperson, the Bureau of Ocean Energy Management,
Texas A&M University, Oregon State University, Scripps Institution
of Oceanography and the contributing teams listed in each record.

| SWSS listing | Occurrence records |
|---|---:|
| [MPS tracking 2004–05](https://doi.org/10.15468/vqvz8u) | 1,143 |
| [MPS sightings 2002–04](https://doi.org/10.15468/x6xj83) | 38 |
| [S-Tag sightings 2002–04](https://doi.org/10.15468/b2vx8v) | 211 |
| [Photo identification](https://doi.org/10.15468/38tafg) | 749 |
| [S-Tag tracking 2002–04](https://doi.org/10.15468/wpjy3j) | 2,068 |
| [S-Tag sightings 2005](https://doi.org/10.15468/qckvwu) | 708 |
| [S-Tag Argos telemetry](https://doi.org/10.15468/7pe9cx) | 3,166 |

Each media type list was empty. These 8,083 indexed occurrences can
overlap and include repeated locations. I found no link here to two
continuous tag audio streams with synchronized depth, verified callers
and direct arrivals across dives. The screen cannot exclude unindexed
or external files. No individual positions or recordings downloaded.

## Repeat in an empty directory

Counts can change. The query and filters are intentionally narrow.

```sh
set -e
curl -fsSL --max-time 70 -G https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "sperm whales" OR "Physeter macrocephalus") AND (prefix:10.5285 OR prefix:10.26066 OR prefix:10.26179 OR prefix:10.4225 OR prefix:10.7910 OR prefix:10.15468 AND titles.title:"sperm whale")' --data-urlencode 'page[size]=1000' >catalog
python3 - <<'PY'
import json,re,collections
a=json.load(open('catalog'))
print(a['meta']['total'],len(a['data']),collections.Counter(d['id'].split('/')[0] for d in a['data']))
for d in a['data']:
 t=d['attributes']['titles'][0]['title']
 if re.search('sperm whale|physeter|dtag|biologging|animal.borne|tagging',t,re.I):
  print(d['id'],t[:125])
PY
python3 - <<'PY'
import json,subprocess
for d in json.load(open('catalog'))['data']:
 a=d['attributes']
 if 'SWSS' not in a['titles'][0]['title']:continue
 key=a['url'].split('/')[-1]
 url='https://api.gbif.org/v1/occurrence/search?datasetKey='+key+'&limit=0&facet=mediaType'
 p=subprocess.run(['curl','-fsSL','--max-time','45',url],capture_output=True)
 if p.returncode: print(d['id'],'unresolved',p.stderr.decode()[:90]);continue
 r=json.loads(p.stdout)
 print(d['id'],key,r['count'],r['facets'],flush=True)
PY
```
