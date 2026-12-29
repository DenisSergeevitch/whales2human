# S3516A · Can the Delaware archive support a new test?

26 December 2026 · @loglapa with Codex

I revisited the North Atlantic cruise in [Palka and Johnson, editors,
2007](https://espis.boem.gov/final%20reports/4247.PDF#page=18), Table 2
and sections 4–4.1. Credit the R/V Delaware field team, NOAA and WHOI.
See [S300C](../SOURCES.md#s300c-which-tags-overlapped) and the existing
[archive history](../SOURCES.md#where-the-original-atlantic-material-went).

Of 12 deployments, nine have positive recorded duration. Two dates have
two such deployments with at least two full deep dives apiece. Subtract
the later start from the earlier end, capped by the later duration.
These are nominal overlaps using rounded durations and assuming no gaps.

| July 2003 | Pair | Later start minus earlier (s) | Nominal common seconds | Full dives per deployment |
| --- | --- | ---: | ---: | --- |
| 16 | sw197a/b | 4644 | min(2.1 × 3600 − 4644, 2.4 × 3600) = 2916 | 2 and 2 |
| 25 | sw206a/c | 4423 | min(3.8 × 3600 − 4423, 2.6 × 3600) = 9257 | 4 and 3 |

These totals do not count simultaneous dives. The alternate 197b
start noted in the ledger also makes alignment uncertain. The report
describes 96 kHz audio on those tags and a depth sensor stream, with
archival holdings at the time of writing. The public [S429C mark
data](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) already
used for [T-1896](../theories/failed/delaware-braking.md) provide
pressure at marks. They cannot verify continuous paired audio, source
identity or direct arrivals.

The WHOI library discovery endpoint returned a security page on the
first identifier query. I did not count that as a negative result.
All five DataCite searches below returned zero records. Exact identifier
and prefix filters miss unindexed holdings. No new usable deployment
found. No recordings copied or requests sent to archive staff.

Replay in an empty scratch directory. Live metadata can change.

```sh
set -e
for query in '"sw03_197a" OR "sw03_197b" OR "sw03_206a" OR "sw03_206c"' '"sw197a" OR "sw197b" OR "sw206a" OR "sw206c"' '"sperm whale" AND "Delaware" AND "DTAG"' 'prefix:10.1575 AND ("sperm whale" OR "Physeter macrocephalus") AND (tag OR DTAG)' 'prefix:10.25921 AND "sperm whale" AND (DTAG OR "acoustic tag")'
do
 curl -fsSLG --max-time 45 https://api.datacite.org/dois --data-urlencode "query=$query" --data-urlencode 'fields[dois]=titles,url' --data-urlencode 'page[size]=100' >matches
 python3 - <<'PY'
import json
a=json.load(open('matches'))
print(a['meta']['total'],len(a['data']))
for r in a['data']:
    print(r['id'],r['attributes']['titles'][0]['title'])
PY
done
```
