# S3533A · NPLab recordings check

26 December 2026 · @loglapa with Codex

[Zaffina et al.](https://doi.org/10.64898/2026.07.29.741536)
used synchronized acoustics and trajectories in a foraging study.
I checked for subsequent releases with continuous paired raw audio,
synchronized depth, speaker identification and direct arrivals across
dives. The [public organization](https://github.com/nplresearch)
listed 16 repositories. I inspected the foraging project and a second
project on social learning. Each had one public branch, main, and
neither recursive file list was truncated.

* [Foraging](https://github.com/nplresearch/sperm-whale-foraging-tactics/tree/8ae26d84773c1748a65d23e0a3a6799161f6f79e)
  still matches [S590Z](../SOURCES.md#s590z-dominica-feeding-buzzes).
  Its 431 files include 258 NPZ and 45 CSV files. The authors explicitly
  exclude raw audio and raw sensor streams in the README. Release
  v1.0.0 had no attached assets. Credit DSWP, Project CETI and the
  processing team. Derived-data terms do not extend to raw records.
* [Leitão et al.](https://github.com/nplresearch/social-learning-nonhuman-communications/tree/7befe71e97594743fe3309b2661bdb7b8036df1c)
  had 35 files, including nine DSWP WAV examples under example-codas,
  four CSV files on codas and clan overlap and no separate releases.
  No matching continuous depth and audio identified.

No raw files copied. This metadata screen cannot exclude embedded or
unlisted data. Repeat in an empty directory. Live branches may change.

```sh
set -e
curl -fsSL --max-time 60 'https://api.github.com/orgs/nplresearch/repos?type=public&per_page=100' >repos
python3 -c 'import json; print([r["name"] for r in json.load(open("repos"))])'
for repo in sperm-whale-foraging-tactics social-learning-nonhuman-communications
do
  api="https://api.github.com/repos/nplresearch/$repo"
  curl -fsSL "$api/branches?per_page=100" >branches
  curl -fsSL "$api/releases?per_page=100" >releases
  python3 - <<'PY'
import collections,json,subprocess
from pathlib import Path
for r in json.load(open("releases")):
 print(r["tag_name"],[a["name"] for a in r["assets"]])
for b in json.load(open("branches")):
 url=b['commit']['url'].replace('/commits/','/git/trees/')
 tree=json.loads(subprocess.check_output(['curl','-fsSL',url+'?recursive=1']))
 paths=[Path(f['path']) for f in tree['tree'] if f['type']=='blob']
 print(b['name'],b['commit']['sha'],tree['truncated'],len(paths))
 print(collections.Counter(p.suffix.lower() for p in paths))
 print([str(p) for p in paths if any(k in p.name.lower() for k in ('click','depth','acoust','whale','audio','pressure'))][:25])
PY
done
sha=7befe71e97594743fe3309b2661bdb7b8036df1c
curl -fsSL "$api/git/trees/$sha?recursive=1" | python3 -c 'import json,sys
for f in json.load(sys.stdin)["tree"]:
 if f["path"].lower().endswith((".wav",".csv")): print(f["size"],f["path"])'
curl -fsSL "https://raw.githubusercontent.com/nplresearch/$repo/$sha/README.md" >social.md
curl -fsSL https://raw.githubusercontent.com/nplresearch/sperm-whale-foraging-tactics/8ae26d84773c1748a65d23e0a3a6799161f6f79e/README.md >foraging
grep -i -A2 'raw' foraging
```
