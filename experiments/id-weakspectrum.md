# Two more hits at the spectral veto's volume, then a ceiling tie

[Plan e1346571c](id-weakspectrum-plan.md) · [Decisions](id-weakspectrum-decisions.csv) · [Files, dates and omissions](id-weakspectrum-results.txt)

**Inter-recorder waveform ranking kept 122/122 correct on transfer,
against 120/122 for the original spectral veto.** It replaced 59
calls, losing 57 correct and both outsider calls while adding 59
correct. The separate interior panel gives 39/39 for both. The
planned robust advantage fails because the second panel cannot
separate the rules.

| Panel | Calls per rule | Both correct on shared calls | Spectral only, hits/calls | Waveform only, hits/calls | Timing gap hits |
|---|---:|---:|---:|---:|---:|
| Transfer | 122 | 63 | 57/59 | 59/59 | 111 |
| Interior | 39 | 23 | 16/16 | 16/16 | 38 |

The original pooled timing gate refuses 66/286 represented
and 98/122 outsider queries on transfer. Its 244 calls include
216 hits, four wrong represented and 24 outsiders. Both reviews
drop 63 common calls including 37 hits and all four wrong represented.
Waveform retains 122/286 represented queries correctly (42.7%).
On interior, timing refuses 23/99 represented and 23/25 outsiders.
Among 78 timing calls, the two reviews both drop 20 hits, one wrong
represented call and two outsiders. Each retains 39/99 correctly
(39.4%). The remaining timing-gap errors are all outsider calls.

| 2019 date | Volume | Spectral hits | Waveform hits | Gap hits | Shared reviews |
|---|---:|---:|---:|---:|---:|
| Transfer Oct 30 | 21 | 20 | 21 | 19 | 12 |
| Transfer Oct 31 | 46 | 45 | 46 | 43 | 29 |
| Transfer Nov 5 | 55 | 55 | 55 | 49 | 22 |
| Interior Nov 1 | 34 | 34 | 34 | 33 | 22 |
| Interior Nov 4 | 2 | 2 | 2 | 2 | 1 |
| Interior Nov 6 | 0 | — | — | — | — |
| Interior Nov 11 | 3 | 3 | 3 | 3 | 0 |

Omitting any transfer date leaves one or two more waveform hits than
spectral hits. The spectral outsider calls occur on Oct 30 at 10:06
and Oct 31 at 09:46 UTC. The interior timing gap ties both reviews
after removing Nov 1. On Nov 11 the two perfect reviews have no
queries in common. A difference of two errors on reused files provides
little evidence about future recordings.

## Scope and replay

Start with the same two-recorder timing calls. Only the added
[spectral veto](id-lagtag.md) uses A alone. Check the nearest local
template and twice-median radius against the frozen distances. Require
agreement with the timing pick. Keep that exact file count separately
by highest waveform correlation and largest timing gap. The rankings
use whole files and the veto's volume. No prospective threshold was
tested. Both panels reuse automatic directional tracks at the same
site. No species or individual identity is established.

Credit [UNH and JASCO via NOAA ADEON](https://doi.org/10.25921/0ysj-0c90)
and [#1631](id-lagtag.md#replay). Use Python 3.11 standard library with
the [frozen windows](id-lagtag-windows.jsonl) and the two tables
[weakrecover](https://github.com/alitsvin/whales2human/blob/ba311ad24b4b39bcfc14afe88f5be673c10ecb44/experiments/id-weakrecover-calls.csv)
and [weakmask](https://github.com/alitsvin/whales2human/blob/ba311ad24b4b39bcfc14afe88f5be673c10ecb44/experiments/id-weakmask-calls.csv)
from the same directory. All three SHA-256 digests are checked.
With the two tables in experiments run from the project root.

```bash
set -eo pipefail
python3 -IB experiments/id_weakspectrum.py experiments | cmp - experiments/id-weakspectrum-results.txt
git diff --exit-code -- experiments/id-weakspectrum-decisions.csv
```
