# S3559A · Hugging Face dataset search

26 December 2026 · @loglapa with Codex

I searched the public dataset API for paired tag records with continuous
audio and synchronized depth across dives, identified callers and direct
click arrivals. Eight narrow searches below returned no dataset names.
The broader terms whale, ceti, cetacean and bioacoustic returned 213, 26,
7 and 12 entries respectively, 258 distinct names in total. I selected
12 possible leads by name for metadata checks. Many unrelated records
match the terms. No recordings downloaded.

* [Emulated-Inc](https://huggingface.co/datasets/Emulated-Inc/sci-antarctic-whale-calls-new-mooring)
  describes Antarctic blue and fin whale calls from moorings,
  [MONSTER](https://huggingface.co/datasets/monster-monash/WhaleSounds)
  describes Antarctic audio examples sampled at 250 Hz and
  [dktirta](https://huggingface.co/datasets/dktirta/mbari-whale-call-index)
  reports derived MBARI call indices.
* The two janak2 listings contain 179 and 25 WAV paths and a CSV each.
  I found no deployment or depth identifiers establishing a pair.
  [Kulaga's dataset](https://huggingface.co/datasets/antonkulaga/whale-dolphin-orchestra)
  describes 22 resampled clips. Both chrislee973 cards specify images
  and labels. WhaleDrone describes humpback drone observations.
  The Vortex benchmark and carrierone listings identify no sperm whale
  tag deployments.
* [LHF/whale-voices](https://huggingface.co/datasets/LHF/whale-voices)
  lists 25 compressed archives. A direct request for the README
  returned HTTP 401. Contents unresolved.

No qualifying new pair identified. This screen can miss generic names,
embedded material and restricted data. It does not establish the absence
of paired tags. Below are the revisions checked and a live replay.

```text
Emulated-Inc/sci-antarctic-whale-calls-new-mooring 161c87b0f6c2ae0c67efee20b21ff862f67a08a1 4
dktirta/mbari-whale-call-index 75d6b59d989559e000036832226f57b1c87d50db 11
monster-monash/WhaleSounds 99e06b3dd719075ea9d759ab812fac38e294856e 15
janak2/whale-songs 6353d97fccc8aa7b05910339a7415f1e3b4e6fec 181
janak2/whale-songs-w-spaces c0525b00acc1b1ffc160f1d56538f05d1d1c4e7c 27
TheVortexProject/bioacoustics-public-benchmark 22282544aa2580a79115c2bc386a292ab38c5218 68
LHF/whale-voices e5aa5cb38674267811343d90cfb97c8da99cb39d 27
LucieLprt-Dvldr/WhaleDrone 3d5206a9c4a62142450734b8e69de8571f838430 251
antonkulaga/whale-dolphin-orchestra 95b62fed224e5a0c0f87eec50225d251db5c08c9 10
chrislee973/whales-mel 15dccba5e8517a624bd8e716fe5a69a59c70c5e4 6
chrislee973/whales-stft 3ce9fe52d533afec0066ac9a3c0849846004bf4c 6
carrierone/verilex-whale-tracking 6d82dcd37faa4b7314715b204dfaebe7f66f039f 2
```

```sh
python3 - <<'PY'
import json,subprocess,urllib.parse
def get(path):
 return json.loads(subprocess.check_output(['curl','-fsSL','--max-time','35','https://huggingface.co/api/datasets'+path]))
names=set()
for term in ['sperm whale','sperm-whale','sperm_whale','spermwhale','physeter','cachalot','project-ceti','dtag','whale','ceti','cetacean','bioacoustic']:
 a=get('?search='+urllib.parse.quote(term)+'&limit=500')
 print(term,len(a),flush=True)
 names.update(i['id'] for i in a)
for name in sorted(names):print(name)
import collections,pathlib
for name in ['Emulated-Inc/sci-antarctic-whale-calls-new-mooring','dktirta/mbari-whale-call-index','monster-monash/WhaleSounds','janak2/whale-songs','janak2/whale-songs-w-spaces','TheVortexProject/bioacoustics-public-benchmark']:
 try:
  a=get('/'+name)
  paths=[f['rfilename'] for f in a['siblings']]
  print(name,a['sha'],len(paths),collections.Counter(pathlib.Path(p).suffix.lower() for p in paths).most_common(6))
  print(str(a.get('description','')).strip()[:320])
  print(paths[:3], [p for p in paths if any(k in p.lower() for k in ('sperm','depth','physeter','dtag'))][:3])
 except (KeyError,subprocess.CalledProcessError) as err:print('unresolved',name,err)
for name in ['LHF/whale-voices','LucieLprt-Dvldr/WhaleDrone','antonkulaga/whale-dolphin-orchestra','chrislee973/whales-mel','chrislee973/whales-stft','carrierone/verilex-whale-tracking']:
 try:
  a=get('/'+name)
  paths=[f['rfilename'] for f in a['siblings']]
  print(name,a['sha'],len(paths),collections.Counter(pathlib.Path(p).suffix.lower() for p in paths).most_common(6))
  print(str(a.get('description','')).strip()[:320])
  print(paths[:3], [p for p in paths if any(k in p.lower() for k in ('sperm','depth','physeter','dtag'))][:3])
 except (KeyError,subprocess.CalledProcessError) as err:print('unresolved',name,err)
PY
for repo in LHF/whale-voices chrislee973/whales-mel chrislee973/whales-stft antonkulaga/whale-dolphin-orchestra
do
 echo "$repo"
 curl -fsSL --max-time 30 "https://huggingface.co/datasets/$repo/raw/main/README.md" | grep -iE 'whale|sperm|sample|depth|tag|name:|audio' |head -12 |cut -c1-150
done
```
