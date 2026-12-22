# T02 · Is a late return made up in the last coda?

**Paired local roles showed similar pacing, but the final coda did not reliably
make up the difference.** At the later second start, predicting that
voice's last duration again gave 43.69 ms mean absolute error. Adjusting
toward equal two-coda spans raised it to 59.46 ms. Retire this adjustment
and the prediction of robust compensation. How whales group codas remains open.

[PR #580](https://github.com/DenisSergeevitch/whales2human/pull/580) · @eugeneasib with OpenAI Codex · 21 December 2026 ·
[Shared rhythm](../current/shared-rhythm.md) · [Replay](../../experiments/README.md#paired-span)

## Two different clocks

[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) describe
matching coda lengths even with different click counts. What if a longer
unit also has a target duration? Here a **span** runs from a role's first
start to its second end, including the intervening pause. This working
definition imposes a sliding boundary. We have no independently identified
phrases. Compare [single codas](https://github.com/DenisSergeevitch/whales2human/pull/151),
[internal shape](https://github.com/DenisSergeevitch/whales2human/pull/310)
and [individual beats](https://github.com/DenisSergeevitch/whales2human/pull/519).

Call the later voice in the second pair B. Let L1 and L2 be the signed
start delays B minus A in the two pairs. The difference between their
start-to-start periods is R = L2 − L1. Let C be B's last duration minus
A's last duration. Equal spans require R + C = 0. Simultaneous endings
require L2 + C = 0. These differ whenever the first starts differ.

**Counterexample.** In S01 sw061b002 (CSV lines 508, 507, 509, 510 in
A1, B1, A2, B2 order, header = 1), the final four and five clicks lasted
871.70 and 876.89 ms. Yet the periods were 4.131 and 6.852 s. The spans
differed by 2.726 s and the endings by 1.308 s. This is the largest
absolute R among unequal-count quartets, deliberately chosen as an extreme.

## What was fixed before scoring

All analyses are exploratory. We recorded the [initial plan](../../experiments/paired-span-plan.md)
locally after checking coverage and before scoring. The [first public copy](https://github.com/eugeneasib/whales2human/blob/88bed823395ed89b0ce8e46a41c45d256dce7d75/experiments/paired-span-plan.md) followed the analysis. All observations
were previously used. The two later plans explicitly follow the results
that motivated them. No public preregistration or fitted model.

We reused seven S01 development dates, one tag per date, leaving the six
spent dates aside. Screen every role and view against the suspected release
times in [dive.py](../../experiments/dive.py), excluding rows ending at or
after the flag minus 30 s where listed. This removed 59 of 2,491 rows on
the selected views, all on sw106a. Moving the cutoff to the flag restores
three rows and changes no case. There were 13,537 click marks in 2,432
rows across 99 recording labels (REC). The same-day other-tag screen
flagged 45 ambiguous role 1 rows. See the plan for the interval test.

Require four consecutive onsets, the same two local roles in each pair,
exactly one role 1. Each pair starts within 2 s, each role returns within
10 s, and both first codas ended at least 400 ms before B2. In order,
275 rows lacked three predecessors, 1,545 failed the role pattern,
7 had ties, 6 disputed credit, 304 excessive pair gaps, 4 long periods
and 1 too recent a history. This leaves **290 quartets**, 800 distinct
rows in 47 REC. The quartets overlap. Each date gets equal weight.
Recording labels need not represent independent encounters.

## Can the last two durations absorb the drift?

Keep all starts fixed. Rotate the two final lengths **together** within
REC and ordered final roles. This preserves how well those two durations
match each other while breaking their link to this particular drift.
After excluding singleton groups, 259 cases in 50 blocks across 36 REC
remain. Compare mean absolute gaps in ms against all offsets including
zero. A positive gain favors the observed timing.

Date | Movable | Span gap | Rotated | Gain | Forecasts | Own error | Span rule error
---|---:|---:|---:|---:|---:|---:|---:
2014-04-16 | 4 | 186.13 | 142.62 | −43.51 | 5 | 94.97 | 93.02
2014-04-24 | 9 | 402.81 | 404.83 | +2.02 | 10 | 24.06 | 47.65
2014-04-29 | 5 | 318.97 | 454.98 | +136.01 | 7 | 20.57 | 40.28
2015-03-02 | 132 | 470.74 | 452.40 | −18.34 | 143 | 61.74 | 72.03
2015-03-19 | 14 | 426.98 | 445.53 | +18.55 | 17 | 23.87 | 47.57
2015-03-26 | 62 | 416.37 | 416.39 | +0.02 | 71 | 50.55 | 65.61
2015-03-31 | 33 | 316.97 | 332.39 | +15.43 | 37 | 30.09 | 50.06
Equal dates | 259 | 362.71 | 378.45 | +15.74 | 290 | 43.69 | 59.46
Pooled | 259 | 426.08 | 421.73 | −4.35 | 290 | 51.02 | 64.98

The size and 10 ms gain thresholds passed. The inclusive upper tail for gain
(lower tail for absolute gap) was **.3177** in 19,999 block rotations plus the observation (required
≤.05). Removing 29 April gave **−4.30 ms**. Greedily keeping disjoint
rows gave **−14.21** (137 movable). Both violate the stability rule.
Removing sw061b003 gave +17.36 (196), removing cases with cross-role
marks within 2 ms gave +18.59 (195). Reversing C gave +2.43.
Planted compensation clipped at 200 ms gave +149.81, tail .00005.
The test detects this strong artificial effect. It can miss weak effects.

A first in pair one gave −1.73 (186). B first gave +91.06 (40), with
all its positive daily gain on 29 April. On that date lines 3414,
3413, 3415, 3416 give R = 960 and C = −863.97 ms with five versus
three clicks. Splitting by final count equality gives −1.41 (174 same)
and −14.65 (73 different). The means of |R| and |L2| before adding C
were 370.51 and 538.01 ms. **Common endings** gave 467.80 vs 484.37,
tail .0649 (reversed gain +2.46). A shared ending is unresolved.

## What could be predicted at B2 onset?

Condition on the four marked starts and retrospective quality screens.
Predict B2 duration from B1 duration. Use A1 duration to proxy A2,
never its actual endpoint. Move one quarter toward that proxy minus R,
limiting the change to 50 ms in either direction. This rule won strictly
against B1 alone in 90/290 cases and lost on six date means. The own
baseline still won after omitting any one day. Moving toward the proxy
alone gave 54.12 ms, subtracting L2 gave 57.79 and adding R gave 64.77.
One-sided date sign-flip fractions for a span benefit were .9922 vs own
and .9688 vs proxy alone. Both missed the required 5 ms improvement.
B2 has already started. The forecast says nothing about what triggered it.

## Why whole spans can still look alike

Rotating B alone gave smaller observed gaps for the first interval
(66.07 vs 76.69 ms, 258 pairs with both defined), final duration
(150.71 vs 189.91) and period (370.51 vs 539.30). Requiring close
starts twice can create similarity. Two post-result checks followed.

1. [Remove the second window](../../experiments/paired-span-check.md).
   A now starts first in the anchor pair. Drop the 400 ms history margin.
   Of 609 clean first pairs, 63 lacked a return, 2 had unclear returns
   and 97 exceeded 10 s. Keep all 447 others regardless of return order,
   separation or intervening rows. In 421 movable cases, period gaps
   were 877.09 vs 958.56 ms, duration 147.31 vs 180.43 and first
   interval 62.55 vs 76.69 (420). Using only nearby controls in groups
   of up to four gave +69.12 for period and +11.12 for duration (408).
   After adjusting for each role's prior period and block mean, the
   period advantage was +34.60 (315, positive on six dates, leave-one-out
   +12.07 to +56.19). Change scores gave +46.53 but share the anchor.
   Unequal counts still gave +32.80 for duration (128). With five clicks
   each (274), mean interior position distance was .03617 vs .03897
   of duration, and absolute duration gap 125.93 vs 148.87 ms.
   With the paired control the remaining span gain was +6.98, pooled
   −0.48 and disjoint −13.27 (194). Holding both final counts fixed on
   the original test gave +1.06 (224), with −19.07 on 29 April.
2. [Rebuild the pairs](../../experiments/paired-span-stream.md).
   Rotate one role's codas with their following pauses in each REC,
   preserve its periods, and redo selection at every offset. Weight
   nonempty offsets equally within REC and use original counts within
   day. Across 447 cases in 48 REC, the absolute **span** gap was
   **913.54 vs 1,233.98 ms** (+320.44, six positive dates, +248.24
   to +379.52 on omitting one date). Period gaps were already smaller
   by 287.98 and duration gaps by 63.65. These gains do not add.
   Descriptive lower tails were .00005, .00005 and .00010 for span,
   period and duration. Span gain persisted on 234 disjoint cases
   (+340.00) and 153 with different final counts (+453.72, six dates).
   This control disrupts common fluctuations in activity too. A seam
   changes transitions and which roles qualify. It tests overall
   alignment, not extra compensation.

## Limits and reproduction

Separately, [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
sw103a (12 April 2016, 134 rows, 659 marks, 14 REC) gave 121.64 vs
122.33 ms own vs adjusted on 16 forecasts. In 12 movable cases the
span gap was 530.04 vs 498.22 ms and finish gain −11.46. Relaxed
period gain was +446.14 but duration gain −10.32 (16). Reselecting
gave +482.91 for span on 18 cases. One previously seen date cannot
establish transfer. No pooling.

The Dominica Sperm Whale Project collected these data. Credit Sharma
and colleagues with Project CETI for S01 and Assayag and colleagues for
the retagged table. Codex implemented and tested the analysis. A separate
implementation using integer time ticks agreed on eligible row IDs,
forecast errors and rotation means, including reselected aggregate gaps.
This checks arithmetic on the same records. Simulated ranks were replayed
with fixed seeds. No audio, travel-time correction or verified hearing.
Echoes, missing marks, role errors, individual tempo, shared activity and
annotation boundaries remain alternatives. The next test needs independently
localized voices on new continuous recordings, independently defined bout
boundaries and a comparison that also matches recent activity and motion.
