# Can geometry recover the two-lander links?

[Plan](id-landaudit-plan.md) · [#3512](https://github.com/DenisSergeevitch/whales2human/pull/3512) · [#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968)

**Only conditional agreement is measurable here.** One can hide the correspondence and rank already accepted tracks within each recording pair. Independent retrieval among the original competitors needs the pre-match tracks. The exported `whale` counter indexes a link within this construction and provides no animal identity.

## Where the dependence enters

1. [Local tracking][tracks] groups direct and reflected clicks by direction, time and echo delay and attaches extra clicks by direction. [The exporter][load] reruns this on files with tracks. Geometry therefore influences which click times are available.
2. [Cross-lander assignment][match] uses timing alone given those tracks. With at least 15 clicks each after time cuts, it searches pairwise time differences for the densest 12 ms interval. Support must reach 12 and twice the alternative peak more than 50 ms away. The median shift must lie strictly between 49 and 53 seconds. Greedy one-to-one assignment within each file pair precedes window filtering. No cross-lander bearing, distance or depth agreement is required.
3. [Window formation][windows] takes echo-paired clicks on both sides. Each shifted 384 click gets its nearest 705 click within 12 ms, allowing reuse. At least five matches in a 30 s bin on the gap-adjusted 384 clock supply **both** sets of median directions and delays. [Each side][place] must predict reflected elevation within 5° using inferred horizontal distance and depth at assumed water depth 868 m. Even geometry-only scores inherit this joint sampling.
4. [AMAR384 verticals][axes] match [#2968][json] exactly. From 5 November [the fit][fit] aligns AMAR384 directions to AMAR705 positions within 5 km passing its echo check. [The saved axis][save] uses the entire late period despite separate split diagnostics. Holding out a day downstream cannot remove that calibration. The earlier axis comes from local echoes. The [#3512 scale model][scale] also uses linked observations and fitted recording clocks. Its pooled parameters would leak test information.

## Support and overlap

Rows grouped by exact ordered filenames, date from AMAR384. Multi-link groups supply potential alternatives even if their windows never coincide. Last column checks filename pairs in [#2968 input][both] before its fit filters, an additional provenance check prompted by the calibration code. [Different window cuts][old] prevent inferring identical clicks or fitting membership from that overlap.

| Period | Minimum links | Days | File pairs | Links | Windows | Also in #2968 |
|---|---:|---:|---:|---:|---:|---:|
| Before Nov 5 | 1 | 8 | 73 | 188 | 654 | 72 |
| Before Nov 5 | 2 | 7 | 52 | 167 | 591 | 52 |
| Nov 5 onward | 1 | 4 | 25 | 47 | 170 | 25 |
| Nov 5 onward | 2 | 3 | 16 | 38 | 146 | 16 |

Thus 68 of 98 file pairs provide 205 of 235 links and 737 of 824 windows for a closed-set comparison. Exclude joint time, click count, lag, ordering and link IDs from scores. Even shared window counts can reveal the pairing. For an independent test, calibrate on disjoint recordings, generate both catalogues separately in externally aligned intervals, include unmatched tracks and allow refusal. Evaluate against separate timing evidence withheld from feature extraction.

## Replay

Save the linked [table][table] and [both.csv.gz][both] under their original names. Run with Python 3 in that directory.

```python
import collections, csv, gzip, hashlib
from pathlib import Path

assert hashlib.sha256(Path("table.csv.gz").read_bytes()).hexdigest() == "c101b6e0cea2dc9645c29068ff99f4c38128a36f69cceda8656d5d32f3f692ee"
def rows(name):
    with gzip.open(name, "rt") as f:
        yield from csv.DictReader(f)

def pair(r):
    return r["recording_384"], r["recording_705"]

old = {pair(r) for r in rows("both.csv.gz") if r["whale"] != "season"}
groups = collections.defaultdict(list)
for r in rows("table.csv.gz"):
    groups[pair(r)].append(r["whale"])
for late in False, True:
    for n in 1, 2:
        p = {k for k, v in groups.items()
             if len(set(v)) >= n and (k[0][8:16] >= "20191105") == late}
        print(len({a[8:16] for a, b in p}), len(p),
              sum(len(set(groups[k])) for k in p),
              sum(len(groups[k]) for k in p), len(p & old))
```

[tracks]: https://github.com/abarsegov/whales2human/blob/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/adeon/lander.py#L465-L574
[load]: https://github.com/abarsegov/whales2human/blob/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers/table.py#L34-L49
[match]: https://github.com/abarsegov/whales2human/blob/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers/table.py#L52-L96
[windows]: https://github.com/abarsegov/whales2human/blob/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers/table.py#L97-L115
[place]: https://github.com/abarsegov/whales2human/blob/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers/table.py#L63-L68
[axes]: https://github.com/abarsegov/whales2human/blob/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers/table.py#L19-L22
[scale]: https://github.com/abarsegov/whales2human/blob/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers/scale.py#L31-L82
[json]: https://github.com/abarsegov/whales2human/blob/5a9b42efc9b19cecd1359df90b657d0000455784/experiments/lander-moved/verticals.json
[fit]: https://github.com/abarsegov/whales2human/blob/5a9b42efc9b19cecd1359df90b657d0000455784/experiments/lander-moved/second.py#L18-L47
[save]: https://github.com/abarsegov/whales2human/blob/5a9b42efc9b19cecd1359df90b657d0000455784/experiments/lander-moved/second.py#L61-L80
[old]: https://github.com/abarsegov/whales2human/blob/5a9b42efc9b19cecd1359df90b657d0000455784/experiments/lander-moved/both.py#L59-L101
[both]: https://raw.githubusercontent.com/abarsegov/whales2human/5a9b42efc9b19cecd1359df90b657d0000455784/experiments/lander-moved/both.csv.gz
[table]: https://raw.githubusercontent.com/abarsegov/whales2human/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers/table.csv.gz
