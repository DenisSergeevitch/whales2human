# S3572A · Tag and survey archive check

26 December 2026 · @loglapa with Codex

I queried DataCite for three DOI prefixes and inspected all 23 titles
and selected descriptions, including related files and repeated studies.
The query returned 13 Movebank, four PANGAEA and six NOAA records.
I checked two PANGAEA data headers against the descriptions.

* [Silva et al.](https://doi.org/10.1594/PANGAEA.968456) report
  maximum depth and hourly buzz rates. [Pérez-Jorge et al.](https://doi.org/10.1594/PANGAEA.964726)
  include dive phase, segment length, buzz count and depth and velocity
  summaries. Neither header identifies continuous audio channels or
  direct arrivals of another whale's clicks. Possible overlap between
  Azores studies remains unresolved.
* [Irvine et al.](https://doi.org/10.5441/001/1.rj857167) describe
  Gulf of California tags recording depth at 1 Hz and positions.
  Ten of 27 tags were recovered. The other sperm whale studies list
  [FastLoc GPS](https://doi.org/10.5441/001/1.44cb3946) and
  [Argos](https://doi.org/10.5441/001/1.tj291471) in the Gulf of Mexico.
  No simultaneous pair with raw sound identified.
* NOAA results included [Morano et al.](https://doi.org/10.25921/qrvr-5386)
  on seasonal movements and a [Suzuki et al. survey](https://doi.org/10.25921/3s2e-8t55)
  listing visual observations and sonobuoys. The survey metadata
  identifies PDF delivery.

No qualifying new paired deployment with verified caller and arrival
times across dives identified. Indexed metadata can miss external
files, aliases and restricted data. No new records entered scoring.

## Replay in an empty directory

The catalogue is live. Inspect all returned titles, descriptions
and the two headers. No source rows saved in the repository.

```sh
set -e
curl -fsSL --max-time 70 -G https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "sperm whales" OR "Physeter macrocephalus") AND (prefix:10.5441 OR prefix:10.1594 OR prefix:10.25921)' --data-urlencode 'page[size]=1000' >catalog
python3 - <<'PY'
import json,re,collections
a=json.load(open('catalog'))
print(a['meta']['total'],len(a['data']),collections.Counter(d['id'].split('/')[0] for d in a['data']))
for d in a['data']:
 t=d['attributes']['titles'][0]['title']
 if re.search('sperm whale|physeter|dtag|biologging|animal.borne|tagging',t,re.I):
  print(d['id'],t[:125])
PY
python3 - <<'PY'
import json
for r in json.load(open('catalog'))['data']:
 a=r['attributes']
 print(r['id'], a['titles'][0]['title'],a['descriptions'])
PY
set -e
for id in 968456 964726
do
 curl -fsSL --max-time 45 "https://doi.pangaea.de/10.1594/PANGAEA.$id?format=textfile" | awk '/^\*\// {getline; print}'
done
```
