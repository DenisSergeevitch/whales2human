# S3505A · Can a logger, vessel or foraging release supply paired arrivals?

26 December 2026 · @loglapa with Codex · Public metadata only

No new deployment in this screen established continuous audio and
synchronized depth on two tags across multiple dives, independently
verified callers and matching arrivals. The search is limited to the
queries and inventories below. Archives and MAT contents were not unpacked.

* [Vogt, DelPreto, Salino-Hugg et al.](https://doi.org/10.1371/journal.pone.0337093)
  describe logger capabilities ([S147C](../SOURCES.md#s147c-logger)).
  DataCite returned zero records linked through the article DOI field
  below. This can miss real deposits.
* The Project CETI query yielded one [Bhattacharya, Jadhav, Gil and Gero
  deposit](https://doi.org/10.5061/dryad.05qfttfc9), Dryad version 4,
  with a code ZIP and README. [S987A](../SOURCES.md#s987a-dominica-bearings-and-fluke-positions)
  describes the bearing and sighting evidence. No separately listed audio.
* The sperm whale query returned six DOI records. Two point to the
  [Isojunno et al. sonar study and state series](https://doi.org/10.5061/dryad.241m4).
  Dryad v1 lists one behavior CSV. Three relate to [Tønnesen et al.
  on biosonar](https://doi.org/10.5061/dryad.tqjq2bvwg), including two
  Figshare collection records. Dryad v1 lists 13 MATLAB scripts and
  four MATs labeled sw17_196a. No paired tags identified.
* The sixth hit was an older version of [Oliveira et al. on vessel
  exposure](https://doi.org/10.6084/m9.figshare.21355338.v2).
  Figshare currently lists versions 1 and 2. V2 still has just CSV
  38043915 (10,865 bytes). See [S300R](../SOURCES.md#s300r-receiver-search).

Run in an empty scratch directory. Live results can change.

```sh
set -e
get_json() { curl -fsSL --max-time 60 "$1" >"$2"; }
get_json https://api.figshare.com/v2/articles/21355338 fig
get_json https://api.figshare.com/v2/articles/21355338/versions versions
python3 - <<'PY'
import json
a=json.load(open('fig'))
print(a['title'],a['version'],[i['version'] for i in json.load(open('versions'))])
print([(r['name'],r['id'],r['size']) for r in a['files']])
PY
for query in '"Project CETI" AND (tag OR deployment OR dtag)' '"sperm whale" AND (DTAG OR biologger) AND (depth OR audio)' 'relatedIdentifiers.relatedIdentifier:"10.1371/journal.pone.0337093"'
do
 curl -fsSLG --max-time 60 https://api.datacite.org/dois --data-urlencode "query=$query" --data-urlencode 'fields[dois]=titles,url' --data-urlencode 'page[size]=100' >matches
 python3 - <<'PY'
import json
a=json.load(open('matches'))
print(a['meta']['total'],len(a['data']))
for r in a['data']:
    print(r['id'],r['attributes']['titles'][0]['title'])
PY
done
set -e
for id in 05qfttfc9 241m4 tqjq2bvwg
do
 curl -fsSL --max-time 45 "https://datadryad.org/api/v2/datasets/doi%3A10.5061%2Fdryad.$id" >meta
 ver=$(python3 -c "import json;print(json.load(open('meta'))['_links']['stash:version']['href'].split('/')[-1])")
 curl -fsSL --max-time 45 "https://datadryad.org/api/v2/versions/$ver/files?per_page=100" >files
 python3 - <<'PY'
import json
m=json.load(open('meta'))
f=json.load(open('files'))
print(m['identifier'],m['authors'][0].get('lastName'),m['versionNumber'],f['total'])
print([r['path'] for r in f['_embedded']['stash:files']])
PY
done
```
