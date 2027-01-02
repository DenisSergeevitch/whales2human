# Every marked endpoint reappears in later forecast inputs

[T-4449](https://github.com/DenisSergeevitch/whales2human/pull/4449) · 28 December 2026 · @loglapa with Codex · [Frozen plan](plan.md)

The [fixed-design sensitivity in #3980](../recheck-norway-paired-pass-pressure/README.md#post-hoc-fixed-design-sensitivity)
increases movement targets after marked minutes and holds histories
fixed. Its authors explicitly distinguish that exercise from a trajectory.
On the 2019 pairs we can tell exactly where this distinction matters.

| Encounter | Passes | Scored forecasts | A marked, endpoint fixed | No recorded mark, endpoint fixed |
|---|---:|---:|---:|---:|
| 241 | 3 | 77 | 27/27 | 45/50 |
| 244–245 | 2 | 49 | 6/6 | 40/43 |

All 33 marked endpoints are fixed twice, by later histories in **each**
direction of prediction. Even keeping only B as the recipient forces the
same result. Dropping 241 leaves 6/6. Omitting individual passes leaves
22/22, 15/15 and 17/17 in 241 and 2/2 and 4/4 in 244–245.
The registered majority prediction held in both encounters. The 85/93
unmarked controls show that overlap is common on this grid. The other
eight endpoints are absent from those histories. That alone cannot
guarantee physical feasibility.

## Why a three-minute stride does not separate the observations

Let d be B's depth in minutes relative to forecast issue. Its target
is the absolute value of d(1) − 2d(0) + d(−1). The current history
fixes d(0) and d(−1). Any positive increase in that magnitude must
change d(1), even allowing the sign to flip. A forecast at minute 3
uses depth d(3) and signed steps d(3) − d(2) and d(2) − d(1).
Subtracting both steps from d(3) recovers d(1). The reverse forecast
can reuse the same depth in its donor features on the donor's own grid.

We indexed actual depth times used in the two histories. A separate
scan reconstructed each shared endpoint numerically from the stored
history features within 0.00000001 m. The two checks agreed. This
tests consistency of the design, not the magnitude or timing of a
response. It does not imply future leakage in the original predictions.
The original negative comparison remains unchanged. A trajectory
simulation should alter the underlying depth series and regenerate
features in both directions before fitting.

## Scope and replay

Reuse [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Paul J.
Wensveen and colleagues (2025) and the 3S-2019-OPS field teams.
[Article](https://doi.org/10.1016/j.marpolbul.2025.117742) CC BY 4.0.
No separate supplement licence identified. Download only the original
[Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata)
outside the checkout. The script checks its SHA-256 against the
[original plan](../recheck-norway-paired-pass-pressure/plan.md).

Use sw19_241a/b on 29–30 August and sw19_244a/245a on 2–3 September.
Rebuild the nominal positive-exposure runs, matched 35–45 minute
passes, two-minute boundary tolerance, three-minute issue grid and
complete histories of #3980. Counts agree at encounter level. No private
row manifest was compared. Include both directions, keep overnight
records together and exclude the 2017 archive. A marked bin ends at
least a minute before issue. Unmarked bins can include missed starts.
See [lost marks](https://github.com/DenisSergeevitch/whales2human/pull/2964).
These are two reused encounters, with proximity supported only for 241.
No verified click arrivals, attribution test or independent biological
replication. Shared exposure could drive both whales. New pairs need
verified arrivals and continuous synchronized sound and depth.

Tested with Python 3.12.15, rdata 1.0.0, NumPy 1.26.4 and pandas 2.2.3.
From the root with S160W set to the local file name, run

```bash
python3 -I experiments/paired-step-consistency/score.py "$S160W" | diff - experiments/paired-step-consistency/result.txt
```

Expect no differences. In [the output](result.txt) omitted pass zero
means all passes. Own and reverse count reuse in each direction, both
counts their intersection and union counts either. No positions or
original rows are included.

The replay now checks the 244a lost-mark period directly, from the
earliest mark in either history through the last input for that tag
(including the endpoint when it is the recipient). No scored row
overlaps the affected period. The original totals are unchanged.
