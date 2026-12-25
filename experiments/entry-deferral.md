# Does an entry just before the expected start predict a longer wait?

**Retire this prediction.** On 40 matched pairs the mean capped wait was
710 ms after a late entry versus 936 ms after an earlier one. The difference
was −226 ms against a required +100 ms. Only 15 pairs favored deferral,
two tied and 23 went the other way. This does not establish acceleration.

A [post hoc audit](deferral/README.md) found that flipping any two cue roles
kept the sign negative. Excluding day 061 and forbidding shared rows reversed the contrast to +197 ms in 12 pairs.
This subset falls below both support thresholds.

## What was predicted

[Plan](entry-deferral-plan.md) at `03e56d09`, one exploratory run with
no rule changes. Related tests cover [projected clicks](https://github.com/DenisSergeevitch/whales2human/pull/245),
[interruption](https://github.com/DenisSergeevitch/whales2human/pull/256)
and [return phase](https://github.com/DenisSergeevitch/whales2human/pull/927).
Here both groups already have exactly one other marked start in the
projected cycle. Both must reach the same point in that cycle without
another marked wearer start. This avoids giving late entries extra
guaranteed waiting time in the score. It excludes any earlier response.

For consecutive role 1 starts A, B in one REC, predict the next at
L = B + (B − A), using intervals of 1–6 seconds. At L classify the
other start in (B, L] as late if strictly past two thirds of the cycle.
Measure time after L to the next marked role 1 start, capped at two seconds.
Pair without replacement within date, matching the prior cycle's count
of other starts (0, 1, 2+) and closest period by absolute log ratio
(maximum ratio 1.25). Dates group all recordings. No model was fitted.

## Counts and uncertainty

| Deployment day | Late | Earlier | Pairs | Late longer | Mean difference, ms |
|---|---:|---:|---:|---:|---:|
| 2014-106 | 0 | 3 | 0 | 0 | — |
| 2014-114 | 0 | 5 | 0 | 0 | — |
| 2014-119 | 0 | 1 | 0 | 0 | — |
| 2015-061 | 26 | 50 | 25 | 10 | −309.5 |
| 2015-078 | 7 | 7 | 5 | 2 | +117.2 |
| 2015-085 | 8 | 37 | 7 | 2 | −45.7 |
| 2015-090 | 3 | 17 | 3 | 1 | −526.9 |

Of 2,491 primary annotations in 103 REC groups, 966 were role 1.
Sequential exclusions were 82 first starts, 152 out-of-range periods,
65 without a following mark by role 1, 81 with invalid or tied marks
from A through return, 250 returns by L, 144 windows with zero
other starts and 28 with multiple. Of 44 late and 120 earlier cases,
matching left 4 late and 80 earlier cases unused (84 total).
The support floor was 15 pairs and four dates.

Swapping late and earlier within all pairs of each date together gave
14 of 16 sign patterns at least as large as observed. This reference
assumes date-level sign symmetry and has little resolution. Omitting
one contributing date gave −275 to −88 ms, including −88 ms without
day 061. Windows can share history and matching allows different REC
groups, so tempo changes, movement and local activity remain rivals.

For example, on day 061 the late cue at S01 row 1018 preceded a return
(row 1019) just 10.8 ms past L. Its earlier counterpart (743 → 745)
hit the two-second cap. The reverse happened for 824 → 829 versus
737 → 738 (2 s versus 13.3 ms).

## Replay and limits

Use Sharma et al. and the Dominica Sperm Whale Project's
[S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV at
`../inputs/S01/sperm-whale-dialogues.csv` and Assayag et al.'s
[S19A](../SOURCES.md#s19a-retagged-deployment) retagged CSV at
`../inputs/Assayag/roles.csv`. [The loader](masked.py) verifies both
ledger hashes. With Python 3.11+ and NumPy run from the repository root

```sh
python -IB experiments/entry_deferral.py ../inputs
```

Each pair prints day, late then earlier S01 rows (A, B, cue, return),
both capped waits and difference in microseconds. A second calculation
reads the four CSV rows directly with decimal arithmetic and checks
roles, REC, entry category, order and paired difference for every pair.
All passed. The two sums were 28,393,400 and 37,446,300 µs. This checks
arithmetic on the same data, leaving sample selection shared.

Role 1 is a local wearer proxy. The loader checks unique retag agreement
within 1 ms on start and two gaps and screens disputed cross-tag matches.
This retrospective quality check can use clicks after L. Partial annotations
cannot establish silence, direct paths, echo separation or hearing.
Timing uses tag arrivals without travel correction. On new paired tags,
verify both sources and continuous coverage, then repeat with prior
motion and within-encounter matching before interpreting any delay.
