# Which pulse was timed can change whether two calls fit one moving delay

[T-759](../theories/current/braided-paths.md) · @ZabelinK with OpenAI Codex · exploratory measurement check · [plan](braided-retiming-plan.md) · [replay](#replay)

On 1 April 2015, two recorders captured calls that overlapped. A click can have several pulses. If one recorder timed a later pulse throughout one call, **every gap within that call would stay unchanged**. The inferred travel time would change.

In one recording, advancing the marks on the putative nonwearer's tag by 2.75 ms removes **all 25** arrival differences above 2 ms between calls with opposite credits. One slowly changing delay then fits all 75 matched clicks. **The same adjustment breaks the preceding recording.** Only 18.90 s separate the last linked mark on A there from the first in the selected recording.

This is a counterexample to treating the timing contrast as insensitive to pulse choice. It provides no evidence that these marks actually need correction. A smaller 1.14 ms advance fits both recordings and leaves **24/25** opposite-credit pairs above 2 ms, **23/25** after rounding to 0.1 ms. None exceeds 2 ms plus the motion allowance, down from one as marked. The tables alone cannot select the right interpretation.

## What was measured

[The two-tag study](../theories/current/two-tag-order.md) asked whether a second train started before the first train's second click. [#395](../theories/current/role-arrival.md) then found that one recording supplied 25 of the 29 separated different-role comparisons. [#759](../theories/current/braided-paths.md) found three ten-mark overlaps where fitting a single moving delay required dropping at least four marks per receiver even after allowing different correspondences. We retain those results for their original marks and ask a different question. What if the same numbered click was timed on different pulses?

For click time *t* in seconds on A, measure lag *y* in ms as B minus A. The least maximum error for a delay changing at most *v* ms/s is

    E = max over i,j of max(0, |y_i − y_j| − v |t_i − t_j|) / 2.

This is [#759's bound](../theories/current/braided-paths.md). Use *v* = 6 and require *E* ≤ 1 ms. The allowance includes relative motion and clock drift. Recalculate both *t* and *y* after retiming and keep the correspondence fixed. A pass supplies a possible lag curve. Several sources can share one curve. A failure can reflect different sources, multipath, motion, bad matches or errors in marking.

The **2.75–2.94 ms** range comes from three clipped links in [#749](../theories/current/two-tag-labels.md). Two procedures timed different pulses on **another tag in May 2018**. We use that discrepancy as a stress test. It gives no estimate of a systematic bias in April 2015.

## Move one train on one recorder

From 3,933 [S19A](../SOURCES.md#s19a-retagged-deployment) rows we recovered 308 unique links and all 26 overlaps. Require ≥4 clicks, identical counts, gaps within 2 ms and unique matches both ways between two tags on a date. The earlier train X and later Y overlap on both tags. Initial lags differ by ≤100 ms. A marks are distinct. No role filter. The score is available after both trains end.

For one train on one recorder, advance every mark by its median recorded interpulse interval (IPI). Require ≥3 valid positive entries excluding 65535 on each view, medians within .10 ms. Check all four choices. Entries below give *E* in ms. A dash means insufficient support.

| Date | Overlaps | Failed as marked | A X | A Y | B X | B Y |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 1 | 3.1082 | — | 1.6255 | — | 4.6248 |
| 19 Mar 2015 | 1 | none | — | — | — | — |
| 31 Mar 2015 | 22 | 2.1625 | — | — | — | — |
| 1 Apr 2015 | 2 | 2.1194 | 3.5697 | **.5559** | **.6735** | 3.6694 |

Only the failed overlap per date is retimed in this table. Dropping the agreement gate also admits A Y on 31 March (*E* = .4984). On 29 April even a freely chosen single shift requires at least 4.216 ms. At ±.5 ms error no single advance in the illustrative range suffices for any of the three. At ±1 ms both March 31 and April 1 allow the entire range on A Y or B X even at zero drift and again at 12 ms/s.

**Controls matter.** The same single-view rule fails on every supported original pass, 19/19 for A Y and B Y, 20/20 for A X and B X. Advancing both trains on one tag by their respective medians retains 16/16 supported passes per tag and resolves no exception. Using each mark's own IPI resolves none. For the April 1 exception A Y loses its unique link and B X still needs 1.3444 ms. In both successful median examples Y remains over 30 ms before X's second mark on both tags. The two-tag ordering survives.

## One rule across calls

Use the [#395](../theories/current/role-arrival.md) comparison set from [S01](../SOURCES.md#s01-dominica-dialogues). Match ≥4 clicks with every gap difference <1 ms and a unique partner within 1.5 s of the modal whole-second tag offset supported by ≥5 matches. Use pairs within the same recording and 10 s on A, excluding potential repeat paths as in #395. Freeze the roster. Call role 1 the putative wearer and all others nonwearers. **Using the labels to perturb the marks is circular for identifying callers.** It tests a measurement assumption.

On April 1, S01 lines 2720/2721 and 2790/2791 match S19A 2684/2685 and 2754/2755. All 30 views of the selected 15 links have identical starts, gaps and roles across tables. Only nine links survive the broader S19A uniqueness test. Six fail its unique-match requirement. These are reused recordings.

For every call, advance the nonwearer view on whichever tag it occurs. There is exactly one such view per call here. A common shift of *d* changes the signed lag contrast between opposite credits by twice that amount. Across **every** *d* from 2.75 to 2.94 ms, 25/25 separated opposite-credit pairs become 0/25 and 0/20 same-credit pairs stay 0/20. Both exact and rounded tests agree. Only one pair exceeded 2 ms plus the motion allowance before, none after. The other 12 participating calls alone permit that entire interval at their onsets, before checking the two close calls. One isolated call enters no pair.

| Required *E* in ms, all ranks | Calls | Marks | Original | 1.14 ms | 2.75 ms | 2.94 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier recording, A line 2701 onward | 11 | 55 | .2569 | .9756 | 2.5904 | 2.7810 |
| Selected recording, A line 2716 onward | 15 | 75 | 2.1194 | .9759 | .5613 | .7507 |
| All seven April 1 recordings on tabulated clock | 57 | 291 | 2.1194 | .9780 | 2.5904 | 2.7810 |

Moving every mark on one receiver or moving the wearer instead leaves 25/25 separated. Moving only nonwearer views on A or B leaves 8–17 separated by exact thresholds (8–12 rounded). At zero drift the 14 participating calls pass throughout the band at onsets, but all their marks pass only through 2.9245 ms. The isolated call prevents a constant fit for all 15.

Using actual train medians on both sides with the agreement gate leaves 10 links and only **3/25** opposite-credit comparisons. All three lose separation. Without the gate, 0/25 opposite and 1/20 same exceed 2 ms (0/20 after rounding). All 75 marks fit at .81024 ms. Individual IPI shifts instead lose both close links under the S01 gap test and five links total without the gate.

## What fails elsewhere

Across **five dates** (the four above and 12 May 2016), S01 gives 319 links in 41 recording pairs and 526 comparisons. Original rounded counts above 2 ms are 29/162 different, 5/344 same, 1/20 mixed. Outside the selected recording, advancing all nonwearer views throughout the illustrative band increases different-role separations from 4/137 to 100–101/137, including 0/34 to 34/34 when each call has one wearer credit. With motion, 0/137 becomes 4/137. Of 39 originally feasible whole recordings, six fail throughout the band and one fails on part of it.

On S19A, the same rule resolves two of three failed overlaps and breaks 11–13 of the other 23, leaving **12–14 failures**. Moving wearer marks instead leaves 18. The two April 1 overlaps have the same ordering of reciprocal credits. A common pulse-sized change trades one failure for another.

## A smaller offset and a precision limit

**Post hoc**, allowing any equal signed advance within ±8 ms gives a narrow intersection of 1.116016–1.164311 ms for the two April 1 overlaps. The range narrows to 1.116016–1.162038 ms for all seven recordings, even requiring a single curve across the tabulated times. This does not validate continuity of recorder clocks. At 1.14 ms the within-tag click orders are preserved.

**What happens to #395 at 1.14 ms?** All 291 April 1 marks fit at *E* = .9780 ms, yet 24/25 opposite-credit differences in the selected recording still exceed 2 ms. The contrast on A lines 2721 and 2723 is 1.92 ms. Lines 2720 and 2721 give 2.02 ms, which rounds to 2.0 ms and leaves 23/25 above the threshold at 0.1 ms resolution. Same-credit differences remain at 0/20 above 2 ms. Including the motion allowance of 6 ms/s reduces the opposite-credit count from 1/25 as marked to 0/25, with or without rounding. A change that permits a single moving delay therefore retains most of the fixed-threshold contrast.

The 1.14 ms example is specific to these recordings. Three S19A overlaps elsewhere still fail. This smaller amount is a mathematical example, with no measured pulse mechanism behind it.

Allow a separate signed advance on each tag (±8 ms), shared across the two April overlaps, with a separate delay curve in each. Using every rank, the best possible *E* at 0, 6 and 12 ms/s is 1.009625, .969992 and .940034 ms. Onsets alone give .925, .769268 and .612872. The all-rank optimum permits crossing marks from different trains. Only .110481 ms/s is needed at 1 ms error under that rule.

A check by hand uses X5 and Y5 in the first overlap and X5 and Y4 in the second. Both contrasts change by the same sum of offsets, so their difference stays 3.9998 ms. Their A time separations sum to 19.972 ms. Therefore `4E ≥ 3.9998 − .006 × 19.972`. Advances of 7.8 and −5.548055 ms attain the bound. The script gives a second certificate for the minimum speed.

**Rounding sensitivity.** Suppose each B start can move independently by up to δ ms, with gaps and A held fixed. The optimum changes by at most δ since every lag changes by at most δ. Advancing B X and delaying B Y in the earlier overlap, then reversing both in the later one, adds 4δ to the contrast difference above. The worst optimum is therefore .969992 + δ. A perturbation above **30.008 microseconds** per start can flip the decision. At 40 microseconds it reaches 1.009992 ms. The starts lie on a .1 ms grid. This example assumes hidden rounding to that grid and is separate from the fitted lag tolerance. It measures no actual error. If rounding is already counted in the ±1 ms allowance, the two uncertainties must not be added again.

## Limits and replay

These deterministic bounds are conditional on matched ranks, tolerances and reused annotations. Twenty-two of 26 overlaps share one date. There is no independent test set, population probability, listener assignment, behavior forecast or change to a discovery. The [pulse-spacing evidence](../theories/current/pair-voice.md) remains separate. [Sharma et al.](https://doi.org/10.1038/s41467-024-47221-8) describe using timing and pulse information in speaker attribution. Labels and acoustic evidence need not be independent. The useful next test is a blinded first-arrival and clipping audit of **both** April overlaps, without role labels, preserving the original decisions.

The Dominica Sperm Whale Project collected these recordings. Gero and the field team provided the original annotations. See [Sharma et al. 2024 and Project CETI, S01](../SOURCES.md#s01-dominica-dialogues) and [Assayag et al. 2026, S19A](../SOURCES.md#s19a-retagged-deployment) for versioned tables and credits. Separate data terms are unclear. No inputs redistributed. The May comparison uses only #749's published summary from [Gubnitsky et al. 2025, S04](../SOURCES.md#s04-may-recordings).

The [initial plan](braided-retiming-plan.md) records the known April arithmetic. It was saved before the new counts and copied unchanged to a distinct filename after a naming collision. The [bilateral test](braided-convention.md) followed the first overlap checks. The [all-rank challenge](braided-general.md) followed the onset results. The [two-offset test](braided-offsets.md), smaller equal shift, pooled April fit and rounding example are exploratory follow-ups. Independent implementations checked the counts and bounds. The included stand-alone check uses forward interval propagation on the April examples.

Python 3.11+ standard library. Set DATA to a directory containing S01/sperm-whale-dialogues.csv and S19A/retagged.csv. Each reader verifies the release hashes. Run from the repository root without optimization.

~~~sh
python3 -I -B experiments/braided_retiming.py "$DATA"
python3 -I -B experiments/braided_convention.py "$DATA"
python3 -I -B experiments/braided_general.py "$DATA"
python3 -I -B experiments/braided_offsets.py "$DATA"
python3 -I -B experiments/braided_retiming_check.py "$DATA"
~~~

The outputs give the tables above, the feasible intervals and the two certificates. The last line should read “April crosswalk, onset counts and forward bounds agree”.
