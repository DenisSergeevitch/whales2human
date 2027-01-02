# S3565A · Zenodo file and metadata check

26 December 2026 · @loglapa with Codex

A DataCite title search under Zenodo's 10.5281 prefix returned 211
records. Adding the plural “sperm whales” brought this to 341 including
versions. The broad substring screen below retained 51 entries,
including false matches like Patagonia. I checked six file lists,
including a known echo study outside the returned titles.

* [Oliveira and Cascão](https://doi.org/10.5281/zenodo.24692390)
  still list one DETEKT report PDF. See the earlier
  [S300B review](../SOURCES.md#s300b-slowing-and-buzz-timing).
* [Mine et al.](https://doi.org/10.5281/zenodo.24194869) list five
  Norwegian WAV files, two annotation CSVs and two documents. No
  synchronized animal depth file identified.
* [Tønnesen et al.](https://zenodo.org/records/3981161) list 17
  files including MATLAB scripts and sw17_196a data. Echo detections
  on one tag cannot identify direct arrivals on another tag.
* [Tatsis](https://doi.org/10.5281/zenodo.25462167) describes simulated
  acoustic traces and derived measurements in a four-file release.
  [MV2 of Munim](https://doi.org/10.5281/zenodo.24578502) lists a
  code archive for analysis of published coda labels.
  [Caruso et al.](https://doi.org/10.5281/zenodo.33202) describe
  derived size-analysis plots in the NEMO archive.

No new pair with continuous audio, synchronized depth and verified
callers and arrivals across dives identified. Metadata only. Generic
titles, embedded data and other repositories could be missed. No
recordings copied. Live results may change.

## Replay in an empty directory

```sh
set -e
curl -fsSL --max-time 60 -G https://api.datacite.org/dois --data-urlencode 'query=(titles.title:"sperm whale" OR titles.title:"Physeter macrocephalus") AND prefix:10.5281' --data-urlencode 'page[size]=1000' >catalog
python3 - <<'PY'
import json,re
a=json.load(open('catalog'))
print(a['meta']['total'],len(a['data']))
for d in a['data']:
 t=d['attributes']['titles'][0]['title']
 if re.search('tag|depth|movement|click|sound|acoustic|signal|dive|coda|biosonar|vocal|echo|forag',t,re.I):
  print(d['id'].split('.')[-1],t[:92])
PY
set -e
curl -fsSL --max-time 60 -G https://api.datacite.org/dois --data-urlencode 'query=(titles.title:"sperm whale" OR titles.title:"sperm whales" OR titles.title:"Physeter macrocephalus") AND prefix:10.5281' --data-urlencode 'page[size]=1000' >expanded
python3 - <<'PY'
import json,re
a=json.load(open('expanded'))
print(a['meta']['total'],len(a['data']))
for d in a['data']:
 t=d['attributes']['titles'][0]['title']
 if re.search('tag|depth|movement|click|sound|acoustic|signal|dive|coda|biosonar|vocal|echo|forag',t,re.I):
  print(d['id'].split('.')[-1],t[:92])
PY
set -e
for id in 24692390 3981161 25462167 24578502 24194869 33202
do
 curl -fsSL --max-time 35 "https://zenodo.org/api/records/$id/files" |python3 -c 'import json,sys
a=json.load(sys.stdin)["entries"]
print(sys.argv[1],len(a),[f["key"] for f in a][:12])' "$id"
done
```
