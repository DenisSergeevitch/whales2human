# S2932A · Can Australian acoustic archives supply paired tag audio?

25 December 2026 · @loglapa with Codex · [T-2932](../theories/failed/paired-coast.md)

The Australian [IMOS Perth Canyon observatory](https://researchdata.edu.au/imos-national-mooring-wa-papca/476472)
offers an important distinction. Four moored recorders can be
synchronized for localization with a daily high-rate sample.
The standard 6 kHz schedule records only 3–8 minutes per quarter
hour. These are fixed hydrophones. Clock alignment does not supply
a continuous recording on either animal or either animal's depth.
The [IMOS acoustic telemetry network](https://imos.org.au/facility/animal-tracking/acoustic-telemetry)
reports tag detections. Those are also insufficient for reconstructing
the clicks that reached another whale's tag.

IMOS (2026), [Perth Canyon observatory (PAPCA)](https://researchdata.edu.au/imos-national-mooring-wa-papca/476472),
accessed 25 December 2026, CC BY 4.0. Data was sourced from Australia’s
Integrated Marine Observing System (IMOS) – IMOS is enabled by the
National Collaborative Research Infrastructure strategy (NCRIS).
Only catalogue metadata inspected.

## Dataset screen

The live query returned 28 DOI records, including 21 occurrence
downloads. Among the seven others, the acoustic lead was
[Cominelli et al.](https://doi.org/10.5061/dryad.3bk3j9kn8).
Dryad version 278434 lists one README and four feature, annotation
or environmental tables. This repeats a lead from the
[Bahamas screen](https://github.com/DenisSergeevitch/whales2human/pull/2915).
The other six concern Clarke et al. on stranded animals, Hammock
on biochemistry, Alexander et al. on genetics and three fossil
records from Fitzgerald. The query prints all DOIs below.

No listing identified continuous sound and synchronized depth on
two sperm whales with verified caller and arrival across dives.
Search terms, catalogue indexing and access limit coverage. We
did not score these records or infer the absence of private tags.

## Replay in a scratch directory

```sh
set -e
curl -fsSLG --max-time 75 https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "sperm whales" OR Physeter) AND (Australia OR Australian OR Tasmania OR "Perth Canyon" OR "Albany Canyon") AND types.resourceTypeGeneral:Dataset' --data-urlencode 'page[size]=100' > au.json
curl -fsSL --max-time 60 https://researchdata.edu.au/imos-national-mooring-wa-papca/476472 > papca.html
curl -fsSL --max-time 60 'https://datadryad.org/api/v2/versions/278434/files?per_page=100' > dryad.json
python3 - <<'PY'
import json
d = json.load(open('au.json'))
rows = d['data']
print(d['meta']['total'], len(rows), sum('/dl.' in r['id'] for r in rows))
for r in rows:
    print(r['id'], r['attributes']['titles'][0]['title'])
f = json.load(open('dryad.json'))
print(f['total'], [x['path'] for x in f['_embedded']['stash:files']])
page = open('papca.html').read()
for term in ('mooring', '3-8 min of every 15 min', '22 kHz'):
    print(term, term in page)
PY
```
