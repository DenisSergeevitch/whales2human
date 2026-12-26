# Paired sound and movement availability check

26 December 2026 · @loglapa with Codex · S3488A

We looked for continuous raw audio and synchronized depth on both
sperm whales across dives, with verified callers and arrivals.
The focused DataCite query below returned eight identifiers for six
studies. None of the checked listings established that combination.

| Record | What was checked | Why it falls short |
| --- | --- | --- |
| [Martín López et al.](https://doi.org/10.5061/dryad.ns1rn8prc) | Dryad 144413, one ZIP, usage notes | The authors describe ten selected blocks of ten strokes per animal, with pressure, acceleration and magnetic readings. No continuous sound listed. |
| [Tønnesen](https://doi.org/10.5061/dryad.tqjq2bvwg) | Dryad 72320, 17 files | The four MATs concern one deployment, sw17_196a. Detections and echoes cannot establish arrivals on a second tag. |
| [Isojunno et al.](https://doi.org/10.5061/dryad.241m4) | Dryad 25758 | One CSV of behavioural states. |
| [Oliveira et al.](https://doi.org/10.6084/m9.figshare.21355338.v2) | Base DOI and v1 and v2 in search, v2 listing checked | One CSV for the whale watching study. Versions count once. |
| [Pérez-Jorge et al.](https://doi.org/10.1594/PANGAEA.964726) and [Silva et al.](https://doi.org/10.1594/PANGAEA.968456) | Two Azores records, cross-checked against the [deployment inventory](../SOURCES.md#s-pair-records-deployment-inventories) and [overlap audit](paired-context-archive.md) | Dive metrics and foraging estimates cannot verify two audio streams. |

This checks availability through metadata, including previously
catalogued deployments. It is narrower than the [multi-species
search](https://github.com/DenisSergeevitch/whales2human/pull/3474).
Unindexed recordings and private holdings remain unresolved. No
media downloaded for this screen. No data redistributed or requests sent.

## Replay in a scratch directory

Live versions can change. Inspect the linked records alongside
the printed file lists and Dryad usage notes.

```sh
set -e
curl -fsSLG --max-time 90 https://api.datacite.org/dois \
 --data-urlencode 'query=("sperm whales" OR "sperm whale" OR Physeter) AND (DTAG OR DTAGs OR "bio-logger" OR "animal-borne" OR "multi-sensor" OR "multisensor" OR "suction cup") AND types.resourceTypeGeneral:Dataset' \
 --data-urlencode 'page[size]=100' --data-urlencode 'fields[dois]=titles,url' >titles
python3 - <<'PY'
import json
a=json.load(open('titles'))
print(a['meta']['total'],len(a['data']))
for r in a['data']:
 print(r['id'],r['attributes']['titles'][0]['title'])
PY
for id in ns1rn8prc tqjq2bvwg 241m4
do
  curl -fsSL --max-time 60 "https://datadryad.org/api/v2/datasets/doi%3A10.5061%2Fdryad.$id" >"$id"
  pathpart=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["_links"]["stash:version"]["href"])' "$id")
  curl -fsSL --max-time 60 "https://datadryad.org$pathpart/files" >"$id.files"
done
curl -fsSL --max-time 60 https://api.figshare.com/v2/articles/21355338/versions/2 >fig
python3 - <<'PY'
import json
for id in ['ns1rn8prc','tqjq2bvwg','241m4']:
    a=json.load(open(id))
    f=json.load(open(id+'.files'))
    print(id,a['authors'][0]['lastName'],a['_links']['stash:version']['href'],f['total'],[v['path'] for v in f['_embedded']['stash:files']])
    print(a.get("usageNotes"))
f=json.load(open('fig'))
print(f['authors'][0]['full_name'],f['doi'],len(f['files']),[v['name'] for v in f['files']])
PY
```
