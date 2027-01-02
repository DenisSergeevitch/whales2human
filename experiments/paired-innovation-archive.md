# S3525A · Can the Azores drone and tag files identify new paired recordings?

26 December 2026 · @loglapa with Codex

I checked the [OSF supplement](https://doi.org/10.17605/OSF.IO/BUH2X)
to [Burslem, Isojunno, Prieto, Silva and Miller (2025)](https://doi.org/10.1002/ece3.72472).
Credit the original tagging, field and drone teams. CC BY 4.0.
See [the deployment inventory](../SOURCES.md#s-pair-records-deployment-inventories).

The project listed no child nodes and one storage provider. Following
folder links and pagination returned 9 folders and 64 distinct files
(19 R scripts, 16 CSV, 16 RD, 6 PNG, 6 PDF, 1 TIFF). No separate
continuous audio files surfaced. Of four files under Data Products /
Field, two CSVs contain individual labels. I checked their schemas
and literal identifier overlap, excluding empty strings and NA.

| File | Rows | Distinct labels | SHA-256 |
| --- | ---: | ---: | --- |
| Body_condition_23.csv, ind | 90 | 51 | b2742cf305aa49796b034ee647483aca43044b53ebe3648ae8e6d8bc0d75eebb |
| Gliding-model_Estimates_individual.csv, ID | 47 | 47 | 1ffaca4bbd94d88796414657ec0657bd4296fe02b27715fd2d9aab2a0a0b27f3 |

45 labels occur in both tables. A shared label links summaries and
cannot establish simultaneous wear by two whales. Neither CSV supplies
a synchronized pressure series or click arrivals. I did not unpack
the RD files or examine private collections. No eligible new pair
verified. No source rows redistributed.

Replay in an empty directory. The live inventory can change.

```sh
set -e
for item in children files
do
  curl -fsSL "https://api.osf.io/v2/nodes/buh2x/$item/" >list
  python3 -c 'import json;d=json.load(open("list"));print([r["id"] for r in d["data"]], d["links"]["next"])'
done
set -e
python3 - >files <<'PY'
import json,subprocess
queue=['https://api.osf.io/v2/nodes/buh2x/files/osfstorage/?page[size]=100']
seen=set()
while queue:
 u=queue.pop()
 if u in seen:continue
 seen.add(u)
 assert u.startswith('https://api.osf.io/')
 data=json.loads(subprocess.check_output(['curl','-gfsSL','--max-time','45',u]))
 for row in data['data']:
    f=row['attributes']
    print(row['id'],f['kind'],f['materialized_path'],f.get('size'),flush=True)
    if f['kind']=='folder':
        queue.append(row['relationships']['files']['links']['related']['href'])
 if data['links']['next']:queue.append(data['links']['next'])
PY
python3 - <<'PY'
from collections import Counter
from pathlib import Path
rows=Path('files').read_text().splitlines()
paths=[l.split(' file ',1)[1].rsplit(' ',1)[0] for l in rows if ' file ' in l]
print(len(rows),len(paths),len(set(paths)),Counter(Path(p).suffix.lower() for p in paths))
print(sorted(p for p in paths if '/Field/' in p))
PY
set -e
for id in m2s4z 956fs
do
 curl -fsSL --max-time 60 "https://api.osf.io/v2/files/$id/" >metadata
 url=$(python3 -c 'import json; r=json.load(open("metadata"))["data"]; print(r["links"]["download"])')
 curl -fsSL --max-time 60 "$url" >"$id.csv"
 head -1 "$id.csv"
done
python3 - <<'PY'
import csv,hashlib
ids=[]
for file,key in [('m2s4z.csv','ind'),('956fs.csv','ID')]:
 a=list(csv.DictReader(open(file)))
 ids.append(set(r[key] for r in a)-{'','NA'})
 print(file,len(a),len(ids[-1]),hashlib.sha256(open(file,'rb').read()).hexdigest())
print(len(ids[0]&ids[1]))
PY
```
