# S3501A · Can we pair the foraging tracks or coda clips?

26 December 2026 · @loglapa with Codex · Metadata only

**No eligible new pair identified.** Continuous raw sound and synchronized
depth must cover both animals across multiple dives. Verifying source
identity and matching direct arrivals would then be separate steps.

* Lorenzo Zaffina, Corrado Monti, Simone Poetto et al. describe 34 deployments
  in their [foraging preprint](https://doi.org/10.64898/2026.07.29.741536).
  The [public release policy](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/DATA_POLICY.md)
  excludes raw records. The current tree still matches [S1010Z](../SOURCES.md#s1010z-anonymous-dive-clocks)
  at 8ae26d84773c1748a65d23e0a3a6799161f6f79e. One main branch,
  431 files, one v1.0.0 release with no attached assets. The 258 NPZ
  files cannot be assumed to provide full audio or a common absolute clock.
* The Hugging Face dataset search returned three entries for DSWP and
  zero each for sperm-whale, sperm_whale, physeter and dtag.
  [Orr Paradise et al. and the Dominica Sperm Whale Project](../SOURCES.md#s07-wham-clips)
  have [1,501 coda WAVs](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be).
  A [second listing](https://huggingface.co/datasets/MoralityEQ/DSWP/tree/67e6eca484cf7a56518506e293f75bc1aafdba08)
  reports the same description and count. Each lists only those clips,
  a README and Git attributes. Neither lists synchronized depth. Count
  neither as a new encounter. No byte identity check. The third hit
  (a33587184edeeebc883b75b1c33a9a6407a2afc7) lists a single Parquet
  file plus Git attributes and no description. Its contents are unresolved.

No recordings downloaded for this search. A name search misses other
spellings, private archives and datasets with unrelated titles. Run in
an empty scratch directory. Live results may change.

```sh
set -e
for term in DSWP sperm-whale sperm_whale physeter dtag
do
 curl -fsSLG --max-time 45 https://huggingface.co/api/datasets --data-urlencode "search=$term" --data-urlencode 'limit=100' >"$term.json"
done
python3 - <<'PY'
import json
seen=set()
for term in ('DSWP','sperm-whale','sperm_whale','physeter','dtag'):
 rows=json.load(open(term+'.json'))
 print(term,len(rows))
 for r in rows:
    if r['id'] not in seen:
        print(r['id'])
        seen.add(r['id'])
PY
set -e
for id in orrp/DSWP MoralityEQ/DSWP yrewhtwejhtw/ds_wpxvvffj2z
do
 curl -fsSL --max-time 60 "https://huggingface.co/api/datasets/$id" >info
 python3 - <<'PY'
import json,collections
r=json.load(open('info'))
f=[s['rfilename'] for s in r['siblings']]
print(r['id'],r['sha'],len(f),collections.Counter(s.split('.')[-1] for s in f).most_common(10),f[:3])
print(str(r.get('description'))[:200])
PY
done
set -e
repo=nplresearch/sperm-whale-foraging-tactics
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
import collections
print(collections.Counter(r["path"].rsplit(".",1)[-1] for r in files).most_common(15))
for r in files[:5]:
    print(r['path'], r['size'])
PY
python3 - <<'PY'
import json
for r in json.load(open("releases")):
 print(r["tag_name"], [a["name"] for a in r["assets"]])
PY
curl -fsSL "https://raw.githubusercontent.com/$repo/$headsha/DATA_POLICY.md" >policy
grep -iE 'raw|audio|clock|time|synchron|anonym' policy
```
