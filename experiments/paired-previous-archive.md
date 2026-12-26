# S2954A · Can the Mascarene tracking records verify arrivals?

25 December 2026 · @loglapa with Codex · [T-2954](../theories/current/paired-previous.md)

A [dataset by Philippine Chambault et al.](https://doi.org/10.5061/dryad.bnzs7h482)
describes 21 satellite tracks and coordinated departures in the
Mascarene Archipelago. Those tracks are a movement lead. The
[DataCite description](https://api.datacite.org/dois/10.5061/dryad.bnzs7h482)
does not establish continuous audio and depth on two whales.
The Dryad API returned an unavailable identifier message. The file
inventory remains unresolved. No inference about private recordings.

Two Figshare leads were checked at version 1 (CC BY 4.0).

- [Véronique Sarano et al.](https://doi.org/10.6084/m9.figshare.19669100.v1)
  list two PDFs for underwater photo-identification.
- [François Sarano et al.](https://doi.org/10.6084/m9.figshare.13738097.v1)
  list one ZIP described as supplementary sampling videos. Its contents
  were not inspected. Neither inventory documents paired tag streams.

The live southwest Indian Ocean search returned 37 DOI records,
including 26 occurrence downloads. Other titles cover kinship,
genetics, survey observations and the leads above. Versions and
mirrors count separately. See also [S785F](../SOURCES.md#s785f-mauritius-availability).
No qualifying release identified by this metadata screen. Terms
and indexing limit coverage. No third-party files redistributed.
Verification still requires continuous paired raw audio, synchronized
depth, verified wearers and direct arrivals across dives.

## Replay in a scratch directory

```sh
set -e
curl -fsSLG --max-time 75 https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "sperm whales" OR Physeter OR cachalote) AND (Mauritius OR Réunion OR Madagascar OR Seychelles OR "Mozambique Channel" OR "Mascarene") AND types.resourceTypeGeneral:Dataset' --data-urlencode 'page[size]=100' --data-urlencode 'fields[dois]=titles,url' > titles.json
for key in 19669100 13738097; do
  curl -fsSL --max-time 60 "https://api.figshare.com/v2/articles/$key/versions/1" > "$key.json"
done
curl -fsSL --max-time 60 'https://datadryad.org/api/v2/datasets/doi%3A10.5061%2Fdryad.bnzs7h482' > dryad
curl -fsSL --max-time 60 'https://api.datacite.org/dois/10.5061/dryad.bnzs7h482' > metadata
python3 - <<'PY'
import json
d = json.load(open('titles.json'))
rows = d['data']
assert d['meta']['total'] == len(rows) == len({r['id'] for r in rows})
print(len(rows), sum('/dl.' in r['id'] for r in rows))
for r in rows:
    print(r['id'], r['attributes']['titles'][0]['title'])
for key in ('19669100','13738097'):
    a = json.load(open(key+'.json'))
    print(a['license']['name'], [x['name'] for x in a['files']])
    print(a['description'])
d = json.load(open('dryad'))
print(d.get('message'), d.get('_links',{}).get('stash:version'))
print(json.load(open('metadata'))['data']['attributes']['descriptions'][0]['description'])
PY
```
