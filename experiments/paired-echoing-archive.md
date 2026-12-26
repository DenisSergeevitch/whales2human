# S3530A · Project CETI public repository inventory

26 December 2026 · @loglapa with Codex

Following [Gubnitsky et al.](https://www.nature.com/articles/s41598-025-97009-z)
and [Sharma et al.](https://www.nature.com/articles/s41467-024-47221-8),
screened [Project CETI](https://github.com/Project-CETI) for continuous
raw audio and synchronized depth from two tags across multiple dives
with verified caller and listener arrivals. Metadata only, no recordings copied.

All 26 recursive trees were complete (2,145 file entries). Only
[Click-separator](https://github.com/Project-CETI/Click-separator)
and [Coda-detector](https://github.com/Project-CETI/Coda-detector)
had audio paths. The five names indicate a click example, near and
far clips and two noise examples. The 16 MAT paths alongside them
refer to objects, buffers, weights, eigenvectors or parameters.
No qualifying deployment identified. Filenames cannot rule out
embedded data, links, releases, private files or other containers.

## Snapshot

Repository, tree SHA, truncation, file count, audio hits, possible sensor hits.

```text
Analysis-for-ship-noise cc526321b417b67655dcc9a8aa5dda240fbc370f False 3 0 0
Click-separator 8aee41a51bc997fde1e4ffef2fc5c815eab2639a False 39 1 3
Coda-detector 9974e04c0ababe93086583cfce512c27beac28d9 False 97 4 13
Complete_automated_PAM_pipelne 62823c291ce22b115a46f93f1fcd54758d2fbbc9 False 220 0 13
Database-for-ship-noise 3c0fe9dc49c08c315995ae92e4de9045e07f2b82 False 2 0 0
Glider_Backseat_Driver 83489668132fa8445fa1a9e1561ac3217c8741e6 False 12 0 0
Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics 547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c False 3 0 0
Sperm_whale_click_presence_detector 9c1c425862439d5701376819689cef657a240220 False 20 0 2
Sperm_whale_localization cc24c43284ac3bacfaa36bf073da4d8af551f0a0 False 41 0 18
avatars-code d57146125560941802ca8684df3a4af91b2ce1a6 False 476 0 92
avatars-data b8b728e20c292b1d342bfb8f18819864d3fdfea3 False 473 0 105
buildKernelAndModules a3f377ce298d3e661e936e53cfd442eb7251514b False 15 0 0
ceti-stream 9eeb5e3f59e5aa0a8a2c5dbe0cf1e5b5e7797d59 False 17 0 0
click-detector 5fe1e821a10ead4f1c4832bbeca6ea2704137279 False 81 0 25
coda-vowel-phonology be751b8761c87813754dba10ad7068a9e71367c0 False 6 0 0
data-ingest d7993a4c1e271d90898e54f79f322c02e7b0e7ab False 29 0 0
galapagos-spectral-properties f573b83c54e771adf37248698f33a1b8e66a15ed False 4 0 0
libCetiRecovery fdd26baf995d198dea72ef8b0cc7595a56689f0d False 4 0 0
segmentations_infrastructure 22772d5ba39ee99f527462ff0612ebc79cd76c24 False 18 0 0
sw-combinatoriality 7228c8eed2cc27ddd23b74c51aeccec9d762389e False 212 0 0
tag-vizier dd847726c8d576e962ac06a53db922a41f4f7265 False 10 0 0
theory-of-umt b5444a8678db8a06fc53317c40efff860d61003a False 19 0 0
whale-birth-data-and-analysis-suite 440ccab6c877b757a44e358330eaecb01fa42494 False 24 0 0
whale-tag-embedded 1e3507aa31b186e524c0f3453336daed3011b2a7 False 194 0 3
whale-tag-recovery a001f780dea90272bfe02de39355b4fbf2b9d113 False 65 0 0
wham 00a8b787c040db23cd51ac4417481a09ac354985 False 61 0 0
```

## Repeat in an empty directory

The live inventory can change. For a fixed tree replace the default
branch in the URL with its SHA above. Check pagination if 100 repos return.

```sh
set -e
curl -fsSL --max-time 60 'https://api.github.com/orgs/Project-CETI/repos?type=public&per_page=100' >repos
python3 - >trees <<'PY'
import json,subprocess,collections
from pathlib import Path
for r in sorted(json.load(open("repos")),key=lambda r:r['name']):
 name=r['name']
 uri=f"https://api.github.com/repos/Project-CETI/{name}/git/trees/{r['default_branch']}?recursive=1"
 p=subprocess.run(['curl','-fsSL','--max-time','45',uri],capture_output=True)
 if p.returncode:
    print(name,'unresolved',p.stderr.decode()[:90],flush=True)
    continue
 a=json.loads(p.stdout)
 files=[i['path'] for i in a['tree'] if i['type']=='blob']
 audio=[f for f in files if Path(f).suffix.lower() in ('.wav','.flac','.aif','.aiff','.x3','.mp3','.m4a','.ogg','.sud')]
 sensors=[f for f in files if Path(f).suffix.lower() in ('.nc','.mat','.hdf5','.h5','.dtag','.swv') or any(k in Path(f).name.lower() for k in ('depth','pressure','prh10','accelerom','movement'))]
 print(name,a['sha'],a['truncated'],len(files),len(audio),len(sensors),audio[:2],sensors[:2],flush=True)
PY
set -e
while read -r name sha truncated files audio sensors rest
do
 if [ "$truncated" = False ] && [ "$audio" -gt 0 ] && [ "$sensors" -gt 0 ]; then
 curl -fsSL --max-time 45 "https://api.github.com/repos/Project-CETI/$name/git/trees/$sha?recursive=1" >hit
 python3 - <<'PY'
import json
from pathlib import Path
for r in json.load(open('hit'))['tree']:
 p=Path(r['path'])
 if p.suffix.lower() in ('.wav','.flac','.aif','.aiff','.x3','.mp3','.m4a','.ogg','.sud','.nc','.mat','.hdf5','.h5','.dtag','.swv') or any(k in p.name.lower() for k in ('depth','pressure','prh10','accelerom','movement')):print(p)
PY
 fi
done <trees
```
