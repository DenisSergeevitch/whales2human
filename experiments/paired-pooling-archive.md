# S3539A · Dryad file inventory

26 December 2026 · @loglapa with Codex

I searched Dryad for the phrase “sperm whale” and queried each current
version's file list. The 32 records listed 165 files. Every count
matched the API total. None had a visible WAV, FLAC, X3, SWV or SUD
suffix. The 25 ZIPs and 37 MAT files make filenames alone inconclusive.
I checked metadata for likely tag studies.

* [Tønnesen et al.](https://doi.org/10.5061/dryad.tqjq2bvwg) list
  13 MATLAB scripts and four MAT files, all four marked sw17_196a.
  No second deployment in those names.
* [Isojunno et al.](https://doi.org/10.5061/dryad.241m4) give one CSV.
  Usage notes describe one-minute states from 12 DTAG records, too
  coarse to verify click arrivals or score second-scale movement.
* [Martín López et al.](https://doi.org/10.5061/dryad.ns1rn8prc)
  describe ten selected ten-stroke blocks per animal in a ZIP.
  These cannot establish continuous coverage across dives.
* [Bhattacharya et al.](https://doi.org/10.5061/dryad.05qfttfc9)
  list a code archive and README for rendezvous research. No identifiable
  pair of synchronized raw tag records in this listing.

I found no new pairing with continuous audio and depth, verified
caller identity and arrivals on the other tag across multiple dives.
This search can miss other wording, repositories and embedded files.
No recording downloaded. The search is live. Use the version numbers
below with /api/v2/versions/{number}/files for this snapshot.

## Replay in an empty directory

```sh
set -e
curl -fsSLG 'https://datadryad.org/api/v2/search' --data-urlencode 'q="sperm whale"' --data 'per_page=100' >dryad
python3 - <<'PY'
import json,subprocess
for d in json.load(open('dryad'))['_embedded']['stash:datasets']:
 v=d['_links']['stash:version']['href']
 uri='https://datadryad.org'+v+'/files?per_page=100'
 p=subprocess.run(['curl','-fsSL','--max-time','35',uri],capture_output=True)
 if p.returncode:
  print(d['identifier'],v,'unresolved',p.stderr.decode()[:80],flush=True)
  continue
 a=json.loads(p.stdout)
 paths=[f['path'] for f in a['_embedded']['stash:files']]
 print(d['identifier'],v,a['total'],len(paths),paths,flush=True)
for d in json.load(open('dryad'))['_embedded']['stash:datasets']:
 print(d['identifier'], d['title'], d.get('usageNotes',''))
PY
```

## DOI, version ID and file count

```text
doi:10.5061/dryad.05qfttfc9 325730 2
doi:10.5061/dryad.34j84c0 22885 2
doi:10.5061/dryad.tqjq2bvwg 72320 17
doi:10.5061/dryad.8jj26 12029 8
doi:10.5061/dryad.81rp6 7800 4
doi:10.5061/dryad.mb2nf 15436 2
doi:10.5061/dryad.53g73 3913 1
doi:10.5061/dryad.4tmpg4fg2 299199 3
doi:10.5061/dryad.2q4r0 10018 1
doi:10.5061/dryad.bcc2fqzbk 99967 1
doi:10.5061/dryad.8th871g 51468 8
doi:10.5061/dryad.ck4h0 5453 1
doi:10.5061/dryad.c2fqz619z 169447 3
doi:10.5061/dryad.63464hf 14257 2
doi:10.5061/dryad.dv41ns233 220400 4
doi:10.5061/dryad.241m4 25758 1
doi:10.5061/dryad.18931zct6 114079 1
doi:10.5061/dryad.7983 8409 1
doi:10.5061/dryad.mcvdnck4c 203754 3
doi:10.5061/dryad.66t1g1k0z 90794 5
doi:10.5061/dryad.bzkh1896w 96623 2
doi:10.5061/dryad.57271 874 17
doi:10.5061/dryad.v2432b2 22470 2
doi:10.5061/dryad.9zw3r22n4 363416 2
doi:10.5061/dryad.62 6167 1
doi:10.5061/dryad.b33m7 17914 1
doi:10.5061/dryad.14sr463 2052 18
doi:10.6076/D1T59H 175916 34
doi:10.5061/dryad.n49p1 17445 1
doi:10.5061/dryad.14v89 21827 15
doi:10.5061/dryad.ns1rn8prc 144413 1
doi:10.5061/dryad.9kd51c5d3 52874 1
```
