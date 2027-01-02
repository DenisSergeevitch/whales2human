# S3494A · Do the Norwegian exposure records now supply paired sound?

26 December 2026 · @loglapa with Codex · [T-3494](../theories/failed/paired-products.md)

[Charlotte Curé et al. (2025)](https://doi.org/10.1578/AM.51.5.2025.8)
report concurrent tagging on three of nine occasions. Their
[table note](https://www.aquaticmammalsjournal.org/wp-content/uploads/2025/03/51.5_Cure.pdf#page=4)
identifies 241a and 241b as sharing exposure sessions. This makes
the pair worth checking. Exposure to the same source does not
show that a particular whale's click reached its companion.

The paper's Crossref relation field was empty. DataCite returned no
records for the linked DOI search or for the study terms below.
We therefore also checked a project repository directly. Credit
Paul J. Wensveen et al. and the 3S-2019-OPS field and acoustic teams
for [S160W](../SOURCES.md#s160w-norway-2019-paired-tags).
The [current tree at the time of checking](https://github.com/PaulWens/sperm-whale-RL-v-Distance/tree/0a36e4c7cccc514bf19796b3ae5f087bda9d4904)
matched the earlier inventory. It lists README.md, Supplementary_code.R
and Supplementary_data.Rdata. The ledger describes minute summaries.
No separate raw audio files are listed. See also the [earlier
coverage audit](https://github.com/DenisSergeevitch/whales2human/pull/2964)
before relying on absence of marks.

No new verified pair in this search. It covers indexed metadata and
the public file listing only. It cannot resolve what other archives
hold. We need both raw sound streams, synchronized depth and verified
callers and arrivals on multiple dives. No files from these studies
used for scoring. No media or study data redistributed.

## Replay in a scratch directory

Read the article's table note and compare the repository version
with S160W. Live queries may change.

```sh
set -e
curl -fsSL --max-time 60 https://api.crossref.org/works/10.1578/AM.51.5.2025.8 >paper
for q in 'relatedIdentifiers.relatedIdentifier:"10.1578/AM.51.5.2025.8"' '("sperm whale" OR "sperm whales" OR Physeter) AND ("3S-2019" OR "mixed-DTAG" OR "mixed DTAG" OR "severity scoring" OR "distant sonar" OR "3S3" OR "3S-OPS") AND types.resourceTypeGeneral:Dataset'
do
 curl -fsSLG --max-time 60 https://api.datacite.org/dois --data-urlencode "query=$q" --data-urlencode 'page[size]=100' --data-urlencode 'fields[dois]=titles,url' >matches
 python3 - <<'PY'
import json
a=json.load(open('matches'))
print(a['meta']['total'],len(a['data']))
for r in a['data']:
    print(r['id'],r['attributes']['titles'][0]['title'])
PY
done
python3 -c 'import json; a=json.load(open("paper"))["message"]; print(a["title"],a["relation"])'
repo=PaulWens/sperm-whale-RL-v-Distance
curl -fsSL --max-time 60 "https://api.github.com/repos/$repo/commits/HEAD" >head.json
commit=$(python3 -c 'import json; print(json.load(open("head.json"))["sha"])')
echo "$commit"
curl -fsSL --max-time 60 "https://api.github.com/repos/$repo/git/trees/$commit?recursive=1" >tree
python3 - <<'PY'
import json
a=json.load(open('tree'))
assert not a['truncated']
files=[v for v in a['tree'] if v['type']=='blob']
print(len(files))
for v in files:
    print(v['path'],v['size'])
PY
```
