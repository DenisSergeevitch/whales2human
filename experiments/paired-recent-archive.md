# S2915A · Can Bahamas tag records be joined to the acoustic archive?

25 December 2026 · @loglapa with Codex · [T-2915](../theories/failed/paired-recent.md)

**No overlap for the two published pairs.** The potentially useful
satellite pairs in [Joyce et al.](https://doi.org/10.5061/dryad.14v89)
span April–May 2012 and June 2013 in the prior
[S2544J audit](../SOURCES.md#s2544j-bahamas-dive-records).
The [complete DECAF range record](https://doi.org/10.82144/55546033)
from Jessica Ward and colleagues covers August–September 2007.
[The sample](../SOURCES.md#s1575d-decaf-bahamas-samples) comes from
that same period. Neither catalogue matching nor a clock offset can
turn these into two contemporaneous wearer recordings.

Dryad v1 lists 15 files. BEHAV gives dive maxima and intervals.
There is no continuous tag sound in the inventory. DECAF has fixed
sensors. Even overlapping dates would still need animal identities,
synchronized pressure and raw sound from each wearer, and direct
arrival checks across dives. No new encounter scored.

## Search coverage

The live DataCite query below returned 29 DOI records including 17
occurrence downloads. The remaining 12 include the three DECAF
listings, four Sargasso survey listings, two versions of
[Malinka et al.](https://doi.org/10.5281/zenodo.4273697) on a different
species (Kogia sima), Joyce et al., [Alexander et al. on genetics](https://doi.org/10.5061/dryad.2q4r0)
and [Cominelli et al. on soundscapes](https://doi.org/10.5061/dryad.3bk3j9kn8).
The latter Dryad v5 inventory lists a README and four tables.
These counts include mirrors. This search cannot exclude private
deployments or deposits indexed under different terms. Metadata only,
no recordings redistributed.

## Replay in a scratch directory

```sh
set -e
curl -fsSLG --max-time 75 https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "sperm whales" OR Physeter) AND (Bahamas OR Bahamian OR AUTEC OR "Andros Island" OR "Tongue of the Ocean") AND types.resourceTypeGeneral:Dataset' --data-urlencode 'page[size]=100' > bah.json
for v in 21827 278434; do
  curl -fsSL --max-time 60 "https://datadryad.org/api/v2/versions/$v/files?per_page=100" > "$v.json"
done
python3 - <<'PY'
import json
d = json.load(open('bah.json'))
rows = d['data']
print(d['meta']['total'], len(rows), sum('/dl.' in r['id'] for r in rows))
for r in rows:
    a = r['attributes']
    print(r['id'], a['titles'][0]['title'])
    if r['id'] == '10.82144/55546033':
        print(a['descriptions'][0]['description'])
for v in (21827, 278434):
    f = json.load(open(str(v)+'.json'))
    files = f['_embedded']['stash:files']
    print(v, f['total'], len(files))
    for x in files:
        print(x['path'], x.get('description', '') if x['path'] in ('BEHAV.csv','SERIES.csv') else '')
PY
```
