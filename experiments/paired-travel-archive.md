# S3509A · Can the two Azores releases be paired by date?

26 December 2026 · @loglapa with Codex

**Six date labels recur across the two releases.** Within either table,
no calendar date has two distinct specimen IDs. The IDs are local to
each table. A common day could reflect reuse of the same deployment.
Neither table provides continuous tag audio, paired pressure traces or
attributed arrivals. This prevents verification even if two deployments
overlapped. I counted the first ten characters of Date/Time exactly as
released, without inferring dive boundaries or converting time zones.

| PANGAEA table (CC BY 4.0) | Rows | IDs | Dates | ID and date combinations |
| --- | ---: | ---: | ---: | ---: |
| [Pérez-Jorge, Oliveira, Prieto, Cascão, Miller and Silva, dive metrics](https://doi.org/10.1594/PANGAEA.964726) | 17,089 | 12 | 15 | 15 |
| [Silva, Oliveira, Prieto, Cascão, Silva and Pérez-Jorge, foraging estimates](https://doi.org/10.1594/PANGAEA.968456) | 84 | 11 | 11 | 11 |

Credit the Azores DTAG teams. See [S340A](../SOURCES.md#s340a-azores-dive-segments)
and the [prediction study](https://doi.org/10.1186/s40462-023-00393-2).
Full file SHA-256 in table order on this check

```text
48c17b4e8dc413f1158f98934f13f17986e67b4586e1002bf1a426cf0bfbbd54
44dfa866ecdd77b6a4950803b492249a4eb265b5ade59953bea306b8eb55bac8
```

DataCite returned 1, 9 and 5 records respectively for the three queries
below, including version duplicates. The first query missed the dive
metrics table. I also checked [Martín López et al.](https://doi.org/10.5061/dryad.ns1rn8prc)
on Dryad (v5, CC0). One ZIP is listed, no separate audio. I did not
unpack it or audit every hit. These checks yielded no eligible new pair.
They cannot exclude other holdings. No location or source rows reproduced.

Run in an empty scratch directory. Metadata may change.

```sh
set -e
for query in 'prefix:10.1594 AND ("sperm whale" OR "Physeter macrocephalus") AND (tag OR DTAG OR biologging)' '"sperm whales" AND Azores AND (tag OR DTAG OR biologging)' '"Physeter macrocephalus" AND (DTAG OR "multi-sensor" OR "animal-borne")'
do
 curl -fsSLG --max-time 45 https://api.datacite.org/dois --data-urlencode "query=$query" --data-urlencode 'fields[dois]=titles,url' --data-urlencode 'page[size]=100' >matches
 python3 - <<'PY'
import json
a=json.load(open('matches'))
print(a['meta']['total'],len(a['data']))
for r in a['data']:
    print(r['id'],r['attributes']['titles'][0]['title'])
PY
done
set -e
for id in 964726 968456
do
 curl -fsSL --max-time 50 "https://doi.pangaea.de/10.1594/PANGAEA.$id?format=textfile" >"$id.tsv"
 python3 - "$id.tsv" <<'PY'
import sys,hashlib
b=open(sys.argv[1],'rb').read()
s=b.decode().split('*/',1)[1].strip().splitlines()
print(sys.argv[1],hashlib.sha256(b).hexdigest(),len(s)-1,s[0])
PY
done
python3 - <<'PY'
from collections import defaultdict
import csv
sets=[]
for fn in ('964726.tsv','968456.tsv'):
 d=defaultdict(set)
 for r in csv.DictReader(open(fn).read().split('*/',1)[1].strip().splitlines(),delimiter='\t'):
  d[r['Spec ID']].add(r['Date/Time'][:10])
 sets.append(set.union(*d.values()))
 print(fn,len(d),sum(map(len,d.values())),len(set.union(*d.values())))
 print({x:sum(x in v for v in d.values()) for x in set.union(*d.values()) if sum(x in v for v in d.values())>1})
print("Common date labels",len(sets[0]&sets[1]))
PY
set -e
for id in ns1rn8prc
do
 curl -fsSL --max-time 45 "https://datadryad.org/api/v2/datasets/doi%3A10.5061%2Fdryad.$id" >meta
 ver=$(python3 -c "import json;print(json.load(open('meta'))['_links']['stash:version']['href'].split('/')[-1])")
 curl -fsSL --max-time 45 "https://datadryad.org/api/v2/versions/$ver/files?per_page=100" >files
 python3 - <<'PY'
import json
m=json.load(open('meta'))
f=json.load(open('files'))
print(m['identifier'],m['authors'][0].get('lastName'),m['versionNumber'],f['total'])
print([r['path'] for r in f['_embedded']['stash:files']][:12])
PY
done
```
