# T02 · Two tags can rule out late cues but cannot identify the caller

[@khakhulin](https://github.com/khakhulin) with OpenAI Codex · [#383](https://github.com/DenisSergeevitch/whales2human/pull/383) · [Plan](../../experiments/click-order-plan.md) · [Replay](../../experiments/README.md#click-order-on-two-tags)

**Both tags put the second start before the earlier series' third
click in 19 of 28 pairs. One date dominates.** March 31, 2015 supplied
26 pairs, 18 of those 19 cases and all nine cases with a start before
click two. If the marks are corresponding first arrivals, those later
clicks cannot have triggered the start. Checking competing marks and
hiding the tested position leaves 17/25 before click three and 8/26
before click two. The second tag ruled out no additional cues.

Tag agreement tells us little about the number of callers. The test
missed every imposed delay of 10 ms or less. The only raw sign change
looks like a click shared between two annotations. The strongest
single-source speed check depends on **assumed** timing accuracy.
Start times account for 4.2 of the 4.4337 ms difference. The bound
exceeds 15 m/s for errors below 0.8804 ms per mark, but falls to
6.77 m/s at the planned ±1 ms. Neither accuracy is calibrated here.

The [initial prediction](https://github.com/khakhulin/whales2human/blob/0089bc0cb4b305713b64c08eba85850afafcf189/experiments/click-order-plan.md)
required one clear reversal among early clicks. The retirement rule
counted pairs. The independent unit for generalization is a date.
[62c1807](https://github.com/khakhulin/whales2human/blob/62c1807dd1c305bb33cad07a91746a065549ef66/experiments/click-order-plan.md)
fixed the omission window, May partner search, cue availability,
within-series counts and audio threshold **before the first score**.
We retire this prediction on these tables only.

## What was available at the start?

Call the earlier series on the first tag A and the other B. Compare
B's first marked arrival with successive arrivals from A. If A's click
reaches a recorder after B's start, sound from that click could not have
reached B and then the recorder first. This uses the earliest path
inequality in [W03](../../discoveries/paired-starts.md). It fails for a
missed direct arrival, an echo picked instead of a direct pulse or a
misidentified event. An earlier arrival leaves the cue *possible*. B
could still have started before hearing it.

| A position | B already started on both tags | Same comparison after both checks |
| --- | ---: | ---: |
| 1 | 0/28 | 0/27 |
| 2 | 9/28 | 8/26 |
| 3 | 19/28 | 17/25 |
| 4 | 22/28 | 20/25 |
| 5 | 23/27 | 23/27 |

A had only four marked clicks in the May pair. Across the 139 available
positions, tag one alone left 66 possible cues, both tags also 66.
Exactly 9, 10, 3, 2 and 4 pairs respectively allowed one through five
clicks. The 73 exclusions held on each tag separately. Among cases
where B preceded A's third click, the smallest margin was 18.1167 ms
before allowing for timing error.

These are **retrospective limits** on a forecast. Finding the pairs
requires later clicks from both series. A model could not use this
sample selection at B's start. The test does not estimate the chance
of a reply, establish an animal's earlier state, or show that a rhythm
predicts movement better than that animal's history.

## How many separate recordings?

[Sharma, Gero et al., Project CETI and the Dominica Sperm Whale Project
(S01, 2024)](../../SOURCES.md#s01-dominica-dialogues) supply the seven
development dates. [Gubnitsky, Mevorach, Gero, Gruber and Diamant
(S04, 2025)](../../SOURCES.md#s04-may-recordings) supply the May
worksheets and sound. We used overlapping views only for measurement.
All of these dates have been studied before.

| Date | Series on file | Linked across tags | Close pairs | Recording pairs with support | Comparisons passing / tested | A3 too late |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014 Apr 16 | 175 | 0 | 0 | 0 | — | — |
| Apr 24 | 51 | 0 | 0 | 0 | — | — |
| Apr 29 | 189 | 70 | 0 | 0 | — | — |
| 2015 Mar 2 | 1,284 | one tag | 0 | 0 | — | — |
| Mar 19 | 264 | 11 | 1 | 1 | 20/25 | 1/1 |
| Mar 26 | 436 | one tag | 0 | 0 | — | — |
| Mar 31 | 631 | 182 | 26 | 10 | 608/650 | 18/26 |
| 2018 May 20 | 177 | 22 | 1 | 1 | 16/20 | 0/1 |
| Total | 3,207 | 285 | 28 | 12 | 644/695 | 19/28 |

The tables contain 18,040 marks, counting views. The first two dates
gave no candidate links. On March 19, four on tags b/c missed the
five-link clock minimum and none matched a/b. Only a/c qualified.
All 56 links used for close pairs were distinct. The two local role
labels differed within each view in all 28 pairs. A label can change
across tags and gives no independent source assignment.

Reproduce the [#49 links](../current/convergence.md) with four gaps
agreeing to 1 ms and a unique peak in whole-second clock offsets.
Require one partner each way in the peak bin. Reproduce the [#202
links](sensor-shape.md) with full May gap sequences agreeing to 120
samples and one partner each way, then check offsets against the other
links in that clip pair. This May check selects against large changes
in path delay, just where a reversal might become visible. It affects
one close pair. No candidate survived at the accepted clocks
when reversing one gap sequence or moving the clock anchor one second
either way. These controls test accidental matches, not echoes.

Pair linked series in the same two recordings within 1.5 s on both
tags. Use A and B positions 1–5 where present, in all combinations.
Require a margin over 2 ms on each tag for order, allowing ±1 ms per
mark. Reject comparisons with a mark from another series within 2 ms
on either tag (47) or a nonunique match when withholding the tested
position (four more). The [plan](../../experiments/click-order-plan.md)
specifies how to bridge the missing click and freeze eligibility. We
still selected links using their timing. Withholding one position
cannot make selection independent of rhythm.

## What nearly contradicted a single source?

[PR #81](https://github.com/DenisSergeevitch/whales2human/pull/81)
reported no reversal of starts in a different, overlapping selection.
Here we compare *each* early click across the two series and examine
interval size as well as sign. There were zero clear reversals for
starts alone, for any A click against B's start and for all positions,
even before the two checks. Dropping March 31 leaves just two
pairs. Dropping either other contributing date leaves 27. All give zero.
Three contributing dates are too few to estimate a population rate
from these correlated and selected comparisons.

- **Likely shared annotation.** S01 CSV lines 2259/2260 and 2547/2548
  (header is line 1). B2 minus A4 was +0.0167 and −0.0102 ms.
  The local roles were 1/2 on both tags. One pulse could have been
  counted twice, as A4 and B2, when overlapping trains were split.
  The marks give no evidence of two separate arrivals at these
  positions. Without the audio we cannot verify that reading.
  Both positions fail the competition check.
- **Same order, different intervals.** On March 31, S01 lines
  2214/2215 and 2502/2503 (roles 1/2 and 2/3), B1 preceded A3 by
  18.1167 and 22.5504 ms. Of the 4.4337 ms difference, 4.2000 ms
  comes from the two B1 minus A1 intervals (549.4000 and 545.2000 ms).
  The other 0.2337 ms comes from the A1 to A3 spans (567.5167 and
  567.7504 ms). Subtract the corresponding spans from the start gaps
  to check these margins. On this date 570 of 631 source starts
  (`TsTo`) carry four decimal places in seconds. An arbitrary fixed
  clock offset cancels, but start-mark error need not. A single source
  would require a speed limit of at least 58.51 m/s if marks were
  accurate to ±0.25 ms, but only 6.77 m/s at ±1 ms. This was the
  largest lower bound in the sample. The break-even mark allowance
  for a 15 m/s limit is **0.8804 ms**. Decimal precision in a table
  does not guarantee that accuracy.

For the second check, assume straight first paths, sound speed
`c ≥ 1400 m/s` in a static medium and a common speed cap `v < c`
for source and receivers. For emission interval T and arrival interval
D, the range change satisfies `c |D − T| ≤ v (D + T)` by the triangle
inequality. Thus the longer arrival interval divided by the shorter
is at most `((c + v)/(c − v))²`. Subtract two mark tolerances from
the longer interval and divide by 1.001, add two to the shorter and
divide by 0.999. If the resulting ratio R exceeds one, the lower bound
is `1400 (√R − 1)/(√R + 1)` m/s. Passing this necessary condition
cannot establish that one moving source fits all the data.

At ±0.25, 1, 2 and 5 ms per mark the counts above 15 m/s were 1, 0,
0 and 0 pairs. Four comparisons drove the one case. No reversal or
change in the 66 possible cues at any setting. No speed flag even at
±0.25 ms in 1,130 consecutive within-series intervals, a weak control
because the gaps helped select the links. All error and speed limits
are scenarios. No deployment-specific calibration is assumed.

## Could these rhythms reveal a reversal?

After the null result we [recorded a sensitivity test](https://github.com/khakhulin/whales2human/blob/c306a74/experiments/click-order-plan.md).
Move B on tag two alone, keeping all its internal gaps, one pair at a
time. Recompute clock alignment, eligibility, competition and omission
checks. Count only that original pair. Each row starts with 28 pairs.

| Added delay | Retained | Reversal before checks | After checks | Of those, at B's start |
| --- | ---: | ---: | ---: | ---: |
| −50 ms | 27 | 12 | 12 | 4 |
| −20 ms | 27 | 2 | 2 | 0 |
| −10, −5, +5, +10 ms (each) | 28 | 0 | 0 | 0 |
| +20 ms | 27 | 1 | 1 | 0 |
| +50 ms | 27 | 7 | 6 | 1 |

A concrete limit comes from A3 and B3 on S01 lines 2306/2307 and
2603/2604. Their gaps of +10.3318 and +9.8140 ms include the smallest
absolute value passing both checks. With tag one fixed, tag two would
need an advance of **more than 11.814 ms** for B to pass −2 ms.
At 1,400 m/s that is a change in relative path length of over 16.5 m
if propagation alone changed. It measures neither whale separation
nor an actual route. The geometry is unknown.

The May link fails the 15 ms offset check for the two larger shift
sizes. Even at ±20 ms the test finds **no** reversal at entry. A
difference in paths often leaves order unchanged. These artificial
delays diagnose the timing design, without simulating animal movement
or estimating statistical power in a new encounter.

## What the audio can settle

The May pair uses sw140a clip 16 rows 22/21 (roles 0/1) and sw140b
clip 21 rows 18/17 (1/0). Withholding B's start loses unique matching.
In the [S04 audio](../../SOURCES.md#s04-may-recordings), the planned
3–20 kHz peak test passed at all 18 marks (nine per tag) but also at
17/18 windows shifted 30 ms later. The peak to background ratios
ranged from 899 to 4,208 at marks versus 7.1 to 25.9 later. The fixed
threshold of eight was a poor discriminator. We did not retune it.
Local energy does not tell us which pulse took the first path.

[@siriusfreak's independent review](https://github.com/DenisSergeevitch/whales2human/pull/383#pullrequestreview-6432884078)
reproduced the principal timing and sensitivity results from the
source tables without using either program. The reviewer flagged
date concentration, shared annotations, start precision and selection
on offset. The review did not include the May audio. The two columns
of the entry table above give the separate counts before and after
the guards.

A [separate calculation](../../experiments/click_order_audit.py)
using native source units and matrices of tag offsets recovered all
285 links by count, all 695 signed interval pairs and every exclusion
flag. It checks speed feasibility directly at 15 m/s. This is a
recount on the same recordings. No new encounter, localization or
individual behavior was verified.

**Next test.** Recover both original March 31 waveforms with
independently identified first paths and calibrated mark errors. The
18.1167/22.5504 ms case is the first one to check. On new encounters,
localize both sources independently of rhythm, then freeze a forecast
[before B starts](../current/shared-rhythm.md) and compare against B's
own earlier movement, recent pace and shared activity. The cases here
do not reassign either of W03's two encounters.
