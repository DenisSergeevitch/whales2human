# S2989A · Irish Atlantic sound and Scottish records

25 December 2026 · @loglapa with Codex · [T-2989](../theories/current/paired-increment.md)

[Berrow et al. (2018), ObSERVE](https://assets.gov.ie/static/documents/aa15e249/Acoustic_Surveys_of_Cetaceans_in_the_Irish_Atlantic_Margin_in_2015-2016_-_Occurrence_distribution_and_abundance.pdf)
is already represented by a [towed survey](../SOURCES.md#s431i-irish-towed-survey).
We checked a separate lead in the same report. The 1,624,871 sperm
whale clicks reported with Figure 5.39 come from acoustic stations.
A large number of clicks does not give a pair of wearers with continuous
audio, synchronized pressure and verified direct arrivals across dives.
Keep the report with S431I. No independent encounter claimed.

The live DataCite query below returned 108 distinct DOI strings over
two pages, including 104 occurrence downloads. Three records describe
scrimshaw. [Conor Ryan and the IWC](https://doi.org/10.82144/64638a33)
report historical Scottish landings from logbooks covering 1903–1951.
These cannot establish the required paired record. No qualifying
release identified by this title screen and report check. Other search
terms, individual download contents and private holdings remain open.
No third-party data or report figures redistributed.

## Replay in a scratch directory

Check PDF pages 55 and 95 (AMAR sites and Figure 5.39 discussion) of the linked PDF against
the S431I hash. Search results can change.

```sh
set -e
curl -fsSLG --max-time 75 https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "sperm whales" OR Physeter OR cachalote) AND (Scotland OR Ireland OR Hebrides OR Irish OR Scottish OR "Rockall Trough") AND types.resourceTypeGeneral:Dataset' --data-urlencode 'page[size]=100' --data-urlencode 'fields[dois]=titles,url' > titles.json
curl -fsSLG --max-time 75 https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "sperm whales" OR Physeter OR cachalote) AND (Scotland OR Ireland OR Hebrides OR Irish OR Scottish OR "Rockall Trough") AND types.resourceTypeGeneral:Dataset' --data-urlencode 'page[size]=100' --data-urlencode 'fields[dois]=titles,url' --data-urlencode "page[number]=2" > second.json
curl -fsSL --max-time 60 https://api.datacite.org/dois/10.82144/64638a33 > scotland.json
python3 - <<'PY'
import json
a, b = [json.load(open(name)) for name in ('titles.json','second.json')]
rows = a['data'] + b['data']
assert a['meta']['total'] == len(rows) == len({r['id'] for r in rows})
print(len(rows), sum('/dl.' in r['id'] for r in rows))
for r in rows:
    if '/dl.' not in r['id']:
        print(r['id'], r['attributes']['titles'][0]['title'])
d = json.load(open('scotland.json'))['data']['attributes']
print(d['creators'][0]['name'], d['descriptions'][0]['description'])
PY
```
