# S3492A · Are both Atlantic tag streams available?

26 December 2026 · @loglapa with Codex · [T-3492](../theories/failed/paired-residual.md)

We revisited the Delaware deployment identifiers with and without
the year prefix, following [S300D](../SOURCES.md#s300d-atlantic-archives-and-azores-tags)
and [T-1896](delaware-braking/archives.md). These are previously
studied pairs. We sought a release supplying both raw streams,
synchronized depth and verified click attribution and arrivals
over multiple dives.

Debra Palka and Mark Johnson, editors, *Cooperative Research to
Study Dive Patterns of Sperm Whales in the Atlantic Ocean* (MMS
2007-033), credit the R/V Delaware field team, WHOI and NEFSC.
[Table 2](https://espis.boem.gov/final%20reports/4247.PDF#page=15)
places sw197a and b together on 16 July 2003 and sw206a and c
on 25 July. The third tag sw206b recorded zero hours.
[Section 4.1](https://espis.boem.gov/final%20reports/4247.PDF#page=18)
describes raw sound at 96 kHz for these deployments, separate 50 Hz
sensor data including depth, and an acoustic audit. The report
documents historical custody at WHOI and an archive copy at NEFSC.
It does not establish present access, uninterrupted overlapping
streams or verified arrivals for particular calls.

From the published times and rounded durations, nominal overlap is
48.6 and 154.3 minutes. The respective whole deployments report
2 and 2, then 4 and 3 complete deep dives. No common-dive count
follows from those totals. Treat the windows as leads only.

The identifier search returned zero DataCite records. The second
search returned two identifiers for a Gulf of Alaska survey
([GBIF](https://doi.org/10.15468/zrxqrt) and
[second listing](https://doi.org/10.82144/d18f7881)), a different region.
No new qualifying release in this limited search. Other names,
unindexed holdings and restricted data remain possible. No requests
sent to researchers. No audio, click lists or sensor files from
these deployments used for the score.

## Replay in an empty directory

Read the linked pages. For each pair, take the smaller of the second
duration and the first duration minus the difference in start times.
Live metadata can change.

```sh
set -e
for q in '("sw197a" OR "sw197b" OR "sw206a" OR "sw206c" OR "sw03_197a" OR "sw03_197b" OR "sw03_206a" OR "sw03_206c")' '("sperm whale" OR "sperm whales" OR Physeter) AND ("July 2003" OR "MMS 2007-033" OR "Delaware II" OR "R/V Delaware" OR "DE0306") AND types.resourceTypeGeneral:Dataset'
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
python3 - <<'PY'
from datetime import datetime
def seconds(start, end):
    return (datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds()
for a,b,h,k in [('10:44:17','12:01:41',2.1,2.4), ('11:59:02','13:12:45',3.8,2.6)]:
    lag = seconds('2003-07-01T'+a, '2003-07-01T'+b)
    print(lag, round(min(3600*h-lag, 3600*k)/60, 1))
PY
```
