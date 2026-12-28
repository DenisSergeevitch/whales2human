# S3497A · Are the paired audio and depth files now available?

26 December 2026 · @loglapa with Codex

I checked whether the data behind two Dominica papers now supply a
new pair with continuous sound, synchronized depth, attributed clicks
and arrivals across dives.

* Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant's
  [sequence study](https://doi.org/10.1080/09524622.2026.2684665)
  points to [this tree](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/tree/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93).
  One branch, zero releases, seven files. The one standalone data
  table is the retagged CSV already in [S19A](../SOURCES.md#s19a-retagged-deployment).
  The remaining entries are documentation, license, three PNGs and a
  notebook. I did not unpack the notebook. Dataset terms unclear, link only.
* Jacobs et al.'s [active space study](https://doi.org/10.1242/jeb.246442)
  still has [version 2](https://doi.org/10.17632/msvscjgtfp.2)
  (CC BY 4.0). The inventory lists 27 MATs and 30 WAVs. **Every WAV
  filename carries 20180413**. None supplies a file dated to the
  March and April 2015 pressure records in this test. See
  [S06](../SOURCES.md#s06-depth-and-posture) for attribution and limits.
* DataCite returned zero related records for each article DOI in this
  field search. Even the known deposit was missed. A negative search
  cannot exclude other releases or private deployments.

This screen found no qualifying addition. It checks public metadata
and filenames only. Run in an empty scratch directory. Responses may change.

```sh
set -e
repo=MaorAssayag/coda-sequences-relations-and-prediction
fetch_json() {
  curl -fsSL --max-time 60 "https://api.github.com/repos/$repo/$1" >"$2"
}
fetch_json commits/HEAD commit
headsha=$(python3 -c "import json;print(json.load(open('commit'))['sha'])")
fetch_json "git/trees/$headsha?recursive=1" tree
fetch_json 'branches?per_page=100' branches
fetch_json 'releases?per_page=100' releases
python3 - <<'PY'
import json
print(json.load(open('commit'))['sha'])
t=json.load(open('tree'))
assert not t['truncated']
files=[r for r in t['tree'] if r['type']=='blob']
print(len(files),[r['name'] for r in json.load(open('branches'))],len(json.load(open('releases'))))
for r in files:
    print(r['path'], r['size'])
PY
set -e
for doi in 10.1080/09524622.2026.2684665 10.1242/jeb.246442
do
 curl -fsSLG --max-time 60 https://api.datacite.org/dois --data-urlencode "query=relatedIdentifiers.relatedIdentifier:\"$doi\"" --data-urlencode 'fields[dois]=titles,url' --data-urlencode 'page[size]=100' >matches
 python3 - <<'PY'
import json
a=json.load(open('matches'))
print(a['meta']['total'],len(a['data']))
for r in a['data']:
    print(r['id'],r['attributes']['titles'][0]['title'])
PY
done
curl -fsSL --max-time 60 https://elsevier.digitalcommonsdata.com/public-api/datasets/msvscjgtfp >current
python3 -c 'import json; a=json.load(open("current")); print(a["version"],a.get("doi"),a.get("name"))'
python3 - <<'CHECK'
from collections import Counter
import json
files=[r["filename"] for r in json.load(open("current"))["files"]]
print(Counter(f.rsplit(".",1)[-1] for f in files))
print([f for f in files if f.endswith(".wav") and "20180413_" not in f])
CHECK
```
