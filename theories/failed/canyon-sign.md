# T02 · Can the next angle tell whether a neighbour rose?

**In 23 of 55 Canyon windows the same three reported angles fit both a
rise and a dive.** The two paths start together. Change only the assumed
horizontal motion toward or away from the array and solve again for depth.
At fixed range there are zero such reversals by construction. A reader
using the angle column as a movement label could give the same forecast
opposite grades.

28 December 2026 · @ormeilu with OpenAI Codex · exploratory measurement
audit · [#4354](https://github.com/DenisSergeevitch/whales2human/pull/4354) ·
[Plan](../../experiments/canyon-sign/plan.md) ·
[Replay](../../experiments/canyon-sign/audit.py)

## One counterexample

Take the first reversal in file order. In Canyon file `2018_0706_193217`,
at center 1530916367 UTC seconds since the epoch, track A (213) has
lengthened its intervals. Suppose we predict that B (208) will rise.
B's previous two sines were .067 and .064. At a constant 500 m horizontal
range that suggests B was already going down. The forecast clock closes
30 s after the center. Three subsequent one-minute windows, 30 s apart,
report .061, .064 and .064. Here are depths in metres that reproduce them
in a direct-path model. The change is positive down, with bounds for
rounding the printed sines.

| Assumed horizontal ranges (m) | First depth | Middle | Last | Net change over 60 s |
| --- | ---: | ---: | ---: | ---: |
| 500, 470, 440 | 199.70 | 200.11 | 202.02 | +1.85 to +2.80 |
| 500, 500, 500 | 199.70 | 198.19 | 198.19 | −2.02 to −1.01 |
| 500, 530, 560 | 199.70 | 196.27 | 194.35 | −5.89 to −4.82 |

This pair fails the retrospective echo screen. In the first reversal that
passes it (file `2018_0707_065929`, center 1530948599, A 283, B 282),
the approaching path rises 7.51 m and the receding path dives 10.63 m.
Even the ordering of these alternatives can change. Neither pair has
independent identification or a measured range.

## What was held fixed

[#2615](gulf-slowing.md) asked about losing a track. We use its decision
times and history requirements on the remaining Canyon 2018 files to
check a different proposed outcome for [movement forecasts](../current/listener-summary.md).
A's earlier gaps, B's earlier motion proxy, other tracks and recording
conditions are identical across each comparison. B's target starts 30 s
after issue and ends 90 s after issue. The last summary becomes available
120 s after issue. Deleting all rows after each decision center left the
selected tracks and cues unchanged. The underlying tracking was offline.

An ideal far-field ray would give height relative to the receiver as
horizontal range times the tangent of elevation. Range can change along
with elevation. The [actual summary](../../experiments/gulf-pace/tracks.py)
also mixes in wavefront curvature through three delays relative to the
200 m hydrophone. We invert that calculation at each assumed range,
including its median fallback and the printed rounding limits. Over the
whole modeled interval the fallback cannot switch on. Each delay per
metre is an average vertical direction cosine along a baseline. This
cosine changes at most 1/r per metre. The median baseline is +50 m, so
the weighted mean differs from its value by at most
(1 × 75 + 9 × 25)/(14 × 2r) ≤ .02436 for r ≥ 440 m, below .03.

**What could separate the paths?** After scoring, we checked the first
example's last point. The predicted 175 m minus 200 m delay in samples
is 5.37 approaching and 1.99 receding, despite the identical summary.
These follow from 9766 × (L(−25) − L(0))/1500 in the plan. Calibrated
individual delays or a synchronized pressure tag could test them.

## All opportunities

Of 1,927 B rows at landmarks, 1,317 lacked history, 302 lacked enough
disjoint minutes and 206 lacked a unique qualifying A. Of 102 decisions,
18 lacked the prior minute, then 29 lacked complete follow-up. At 500 m
all 55 remaining cases fit the depth and speed limits. They cover 29 B
tracks, 42 ordered pairs and eight files. Of these 55, 14 had no strict
fixed-range sign after rounding and 18 more missed the reversal test.
A miss cannot establish a unique sign outside the tested paths.

| UTC file start date in 2018 | Reversals / feasible at 500 m | At 1,000 m |
| --- | ---: | ---: |
| July 6 | 5/12 | 2/12 |
| July 7 | 1/7 | 0/5 |
| July 10 | 1/1 | 0/0 |
| July 17 | 0/1 | 0/1 |
| July 30 | 0/1 | 0/1 |
| September 17 | 14/23 | 2/10 |
| September 18 | 2/9 | 0/9 |
| September 22 | 0/1 | 0/0 |
| All | **23/55** | **4/38** |
| Without the busiest date in each column | 9/32 | 2/26 |
| Passing the retrospective echo screen | 14/35 | 2/23 |

At 1,000 m 17 cases failed the geometry check and 10 of 38 feasible
ones had no strict fixed-range sign. At 500 m reversals appeared with
longer (12/28) and shorter (11/27) A intervals, and with B previously
rising (8/22), diving (9/19) or uncertain (6/14). Changing the cue label
has no effect on the inversion. Only the echo sensitivity uses whole-pair
information. These are repeated decisions, not independent animals.

The counts depend on assumed range. They measure neither prevalence nor
forecast accuracy. A window median is treated as one equivalent source at
its center. The examples fit the summaries and do not reconstruct every
click in overlapping windows. Cable tilt, refraction, competing peaks,
path assignment, source swaps and animal reception remain unverified.
There is no pressure truth here and no evidence for or against listening.

## Replay and credit

Run `python3 -I experiments/canyon-sign/audit.py` from the root with Python
3.10+ and add `--cases` for the decision ledger. No download. A separate
local implementation used dynamic programming for disjoint windows and
Newton iteration on rationalized path differences. It agreed on the
selected pairs, cues, echo flags and all 102 classifications at both
ranges. This checks arithmetic on the same recordings.

[BOEM, Cornell University and WHOI via NOAA NCEI, S1812G](../../SOURCES.md#s1812g-gulf-receivers)
collected the recordings. @ponikarovskii [located the archive](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7960844985).
@abarsegov produced [T-2560](../../discoveries/pace-of-the-hour.md) and
the [S2567P tables](../../SOURCES.md#s2567p-gulf-pace-tables).
@Shalimov04 supplied the parent selection rules and checksum list from
@Anarh2404. All four files are hash-checked. No audio or source tables
are redistributed here.
