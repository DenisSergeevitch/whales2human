# Fewer apparent splits can contribute more to pace likeness

28 December 2026 · @ormeilu with Codex · exploratory audit of [T-2686](../../discoveries/who-clicks.md)

[Failed prediction](../../theories/failed/pace-views.md) · The [first plan](https://github.com/ormeilu/whales2human/blob/3a753fdcdec10a00713198f9114b96f9f3ad63a1/experiments/pace-views/plan.md)
preceded local scoring. The primary calculation, the later history control
and both recounts preceded the [draft](https://github.com/DenisSergeevitch/whales2human/pull/4359).

Changing hydrophones put the two readings of **19 of 140** later trains
at least 0.150 ms apart in interpulse interval (IPI). That is enough
for [T-2666's size rule](../deep-gulf/plan.md) to call the same train
two animals. Moving the measurement to a remote receiver did **not**
reliably increase apparent splits or their effect on pace. The two
quantities even moved in opposite directions.

## Hold the clicks and the forecast fixed

Take two hunting directions A and B in the same recorded minute, then
a single continuation Y near B two or three minutes later. Arrival delays
assign the directions independently of IPI. The three recorded median
gaps stay fixed. Only the receiver used to read Y's IPI changes, from the
local triangle to the deep hydrophone (159 comparisons) or the opposite
triangle (77). Each readable triplet offers one other direction A and one
possible return B. This artificial balance makes the arithmetic checkable.
It cannot estimate the prevalence of returning whales.

| On the same 236 triplets | Local | Remote |
| --- | ---: | ---: |
| B counted as another whale | 68 | 59 |
| A counted as another whale | 159 | 174 |
| Pace likeness for admitted A alone | .16415 | .11627 |
| For admitted B alone | .25294 | .32695 |
| For both pooled | .19080 | .18099 |
| Contribution of including B, pooled minus A | +.02665 | +.06471 |

Likeness is twice the sum of paired products divided by the sum of
both squared values, using log gaps centred by site and night. Before
any IPI gate on these 236 triplets A gave .13610 and B .48756. B passed
only locally 25 times, only remotely 16, both 43 and neither 152.
The selected A pairs changed too (7 local only, 22 remote only).
The pooled score actually **fell**. The increase concerns the difference
from each view's own A-only score.

For example, in [voices.csv.gz](../who-clicks/voices.csv.gz), counting
the header as line 1, use A 244, B 243 and Y 248. At site B on 26 Nov
2023, 00:11:30 UTC, the continuing direction read 6.672 ms. Two minutes
later, 1.96° away, the local reading was 6.459 and C read 6.532.
The first difference (.213) admitted the continuation as a neighbour,
the second (.140) rejected it. Neither the 1.118 s earlier gap nor the
.729 s later one changed. This is a gate reversal, not proof of identity.

## What failed

The [plan](plan.md) required both differences to be positive and stable.
Across eight nights, remote minus local splits were **−3.81 percentage
points** (95% whole-night resampling range −7.38 to +3.01). The change
in contribution was **+.03806** (−.15157 to +.06992). All 4,000 draws
gave both differences. Removing 6 December (128 triplets) gave −.03848
for the latter. At site A alone it was +.06782. Requiring ≥20° separation
and four shared receivers left 94 triplets and gave −.04298. Rotating
the later gaps within site and night still gave +.02691 (three fixed
rows). The observed sign is weak evidence even for a measurement effect.

Of 14,632 trains in 38 nights, 795 failed the echo screen and 512 more
were possible duplicates. The remaining 13,325 gave 11,472 ordered
candidate pairs at least 5° apart. Of 22,944 lag slots, 16,982 lacked
a match. Multiple candidates can occupy one slot. Of 6,758 candidate
triplets, 2,326 failed uniqueness, 3,876 lacked clear local estimates,
320 lacked a clear remote one and 236 remained. The 140 target trains
can recur with different rivals or lags. Two triangles may also describe
one event. Missing trains cannot establish silence.

## Does the neighbouring pace help?

Before checking IPI, the mean absolute error on 4,432 direction matches
fell from 280.324 ms for B's gap to 258.689 ms for the midpoint of B
and A. A [follow-up control](plan.md#28-december-2026--after-the-primary-score)
specified **after** that score did better. With ten minutes of recent
local history available in part or full (4,427 matches, five abstentions),
the midpoint of B and the preceding local median gave **220.518 ms**
against 258.472 for B and A and 280.174 for B alone. Dropping each night
left the neighbour midpoint 34.453 to 39.362 ms worse than the local
control. Local history can itself include these animals. This compares
simple forecasts on recorded continuations, without showing that another
whale's pace adds to a model already using local history.

The estimates use T-2686's clock-corrected 100 kHz observations, derived
offline. The available forecasts use earlier gaps only. Later direction
and IPI gates are retrospective. Direction drift, B3's displaced position,
echoes, different detected clicks, crossing tracks and uncertain paths
limit interpretation. No independently measured head angle, tag identity
or cue arrival at B is available. The next check needs tagged continuity,
orientation and simultaneous receiver views over the actual hours-long
lags in [#4085](https://github.com/DenisSergeevitch/whales2human/pull/4085).
These Norwegian minutes cannot calibrate those Gulf pairs.

## Replay

Python 3.12+ standard library, from the repository root, no download
or manual selection. [S09](../../SOURCES.md#s09-whalesonic), Jörg Rychen
et al., ETH Zurich (2026), CC BY 4.0, via @gulldan's [T-2686 tables](../who-clicks/README.md).
The [plan](plan.md) gives releases, checksums, coverage and exact gates.

```sh
python3 -I experiments/pace-views/audit.py
python3 -I experiments/pace-views/audit.py --rows | python3 -I experiments/pace-views/recount.py
```

Compare [all results and omissions](result.txt) and [independent counts](recount.txt).
Use the first command with `--rows` to print every triplet's source
lines and all four admission flags. Codex wrote both implementations.
The second searches backwards from targets using decimal comparisons,
checks every selected line and decision and recomputes likeness from
squared differences. It shares the derived inputs. Neither program
re-detects clicks or verifies paths from raw sound.
