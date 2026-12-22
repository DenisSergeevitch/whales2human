# Which parts of the timing pattern depend on the caller labels?

[T02 · Shared rhythm](../theories/current/shared-rhythm.md) · methods check · @ZabelinK with OpenAI Codex · 21 December 2026

**In these recordings, having enough close starts between different labels forces a shortage one to three seconds apart relative to the short shifts in [#1027](https://github.com/DenisSergeevitch/whales2human/pull/1027).** Keep the same start times. Even without using the durations or knowing who called, any assignment with at most five labels per section and at least 365 close pairs across labels must have this shortage. The supplied labels give 453. The rebound at three to four seconds can reverse while preserving the status of every close pair. **Fix membership of local label 1 as well, and that reversal becomes impossible under the tested rules.**

This is a property of the selected times and the reference model. It does not show that whales suppress replies. [#1027](https://github.com/DenisSergeevitch/whales2human/pull/1027) by @sergey-nechaev already reports the three features and discusses how the shifts redistribute pairs. We ask how the observed count **and its reference mean together** can vary as labels change. See the [exploratory sequence](lag-deficit-plan.md). The lag windows and selection were known, and we added the close-count test after seeing the overlap result.

## Sample and definitions

Use the seven S01 development dates and 13 tags in [#1027](https://github.com/DenisSergeevitch/whales2human/pull/1027) (revision `a2c8b8ca`). Keep labels with at least five codas in each REC, then require at least two retained labels and a retained start span of at least 30 s. This gives 2,307 starts in 47 sections. Freeze membership from here on. The labels helped select these calls. Different initial assignments could change the sample.

Count unordered pairs within each section once, only between different labels. Pool counts across sections. Let N count absolute differences below .5 s, C those in [1,3) s, E the **mean** of the latter count after the short shifts for this particular labeling. Use the same convention for [3,4) s. These are counts on all pairs, including nonadjacent pairs, without normalization by section length. E is not the mean from the wider shifts.

* Randomly order the k occupied labels within a section. Keep the first stationary and shift each following label by the preceding offset plus a uniform .5–2 s increment, independent across steps, with one fair sign shared by the section. Wrap on the retained span extended on each side by half the upper median gap between successive starts within each label, pooling gaps. Use ordinary linear separation after wrapping. New labels imply new gaps.
* For the overlap test keep k as supplied, or choose it anew from two to five in **each** section. Allow singletons and change all label frequencies. Count a clash if the next of two starts in source-tie order precedes the earlier call's end using `Duration`, as in the source proposal. Require different labels on clashes. The supplied assignments meet this rule. Among 453 originally close pairs, 441 clash, forcing at least 441 across labels.
* For the close-count test, remove **all** clash restrictions. Even one label is harmless here since then N, C and E are zero for that section.

## How much can reassignment change?

The supplied C is 520 and E is at least 1,006.573. These bounds concern the pooled sum, without claiming a sharp extremum. Each entry below is an upper bound on **C − E** rounded up. For a family of views we show the largest upper bound. Only ten tags have eligible sections. Taking one eligible recorder on each date gives eight selections. These checks reduce repeated views but can also drop distinct calls.

| Assignments | All 47 | Worst of seven date omissions | Worst of eight recorder choices |
|---|---:|---:|---:|
| Original k, overlap rule | −299.37 | −196.20 | −232.81 |
| Two to five labels, overlap rule | −244.47 | −151.11 | −190.12 |
| Original k, overlap rule, two preceding calls in memory | −85.98 | −7.90 | −28.12 |
| Original k, overlap rule, exclude originally close pairs | −26.96 | +14.51 | +2.05 |

The first result holds separately in 41 of 47 sections. The others are unresolved by this bound. Pooled, we can even bound C − .70 E above by −9.46 for the supplied k, and C − .75 E by −11.76 for variable k. These stronger ratios are not guaranteed on every subset.

**Where does the shortage come from?** The last row omits from both scores every pair initially less than .5 s apart. This leaves C unchanged. It removes those pairs' entire contribution to E, while keeping their calls in the shift law and other comparisons. Simply moving those same pairs into the middle band cannot explain the entire pooled difference under the original k. The bound rises to +2.48 allowing two to five labels. Positive upper bounds are inconclusive. This asymmetric diagnostic still includes other pairs involving the same calls, so it leaves shared rhythmic resets and own-clock effects very much in play.

**Without durations**, the bound is N + .75(C − E) ≤ 364.285 allowing up to five labels. Thus N ≥ 365 suffices. For N = 453 the inequality forces E − C ≥ 118.28. Use the actual section totals for subsets. Even after subtracting their respective overlap-based floors for N, the largest right-side remainder is below −33.63 after a date omission and −44.21 after recorder choice. The price .75 was selected for a useful bound. The threshold is sufficient and need not be minimal.

**At three to four seconds**, there are 626 supplied pairs against a mean at most 424.304. A greedy reassignment changes 804 of the 2,307 labels, leaving each label frequency and every overlap and close pair's same/different status intact. It gives **439 against at least 516.912**. Both signs survive each date omission and each recorder choice using this same assignment. The example allows changes to label 1. Keeping label 1 fixed, the search changed 315 labels, giving 545 against an upper bound of 469.525. We make no claim that any example is a plausible biological assignment.

**Why label 1 matters.** A follow-up bound proves that keeping membership of label 1 exactly as supplied (including its absence), keeping k and preserving the same/different status of overlapping calls guarantees an excess above the 3–4 s mean of **at least 26.44** pairs. Even the worst date omission leaves at least 5.17, and the worst recorder choice at least 16.65. This needs neither the other label frequencies nor a close-pair rule. In 28 two-label sections that contain label 1 this fixes the whole partition. Eight sections lack that label. Treat 1 as a local annotation, without assuming independent verification of a particular animal. This tests how much one known group can constrain the comparison. It does not show that label 1 has a special biological role.

**Which end time?** We initially summed the recorded gaps. After reading [@abarsegov’s new calculation on #1027](https://github.com/DenisSergeevitch/whales2human/pull/1027#issuecomment-7924021771) we checked the source convention and used the supplied duration for the main comparison. One call on 119b changes three overlap decisions. Summed gaps give one same-label clash in that section. Allow its one exception to move within the section for the middle-band bounds. Under this convention C − E is at most −298.31 with original k and −26.57 excluding close pairs. The rebound example changes 802 labels and gives 439 pairs against at least 516.854. The fixed-label bound is unchanged. The linked work already extends the half-second result to this roster under a minimum group size. The present analysis concerns the middle interval and the rebound.

## Why the bounds work

The gap d between the ranks of two distinct labels has probability 2(k−d)/(k(k−1)). Given either common sign and d, the relative change is equally likely to be plus or minus V, the sum of d increments. For x ≥ 0 let p(x) be the probability that |x ± V| is in the band, averaged over this mixture. In seconds the CDF of V at t is

    Σ_{j=0}^d (−1)^j choose(d,j) max(0,t−.5d−1.5j)^d / (d! 1.5^d).

For each pair count the number s of common signs guaranteed to cause **no wrap**. Count the positive direction if the later start is more than 2(k−1) s from the last start, and the negative direction if the earlier start is at least that far from the first. Thus p(x)s/2 is a lower bound on the pair probability, regardless of the new padding. A check on duplicate start times guarantees a positive upper median gap. For a known assignment a complementary upper bound is p(x) + p(L−x), where L is the padded length. Any qualifying linear lag also qualifies across the circle and the length exceeds twice the maximum displacement plus twice the upper band endpoint.

To bound C − rE, give each pair weight I[x in band] − r p(x)s/2, earned only with distinct labels. For the duration-free check add 4/3 for x < .5, then multiply the final bound by .75. Omitting originally close pairs instead sets their probability to zero while retaining clashes.

1. For pairs more than six indices apart, take any positive weight and forgive negative weights and clashes. This can only raise the maximum.
2. Process starts in order. Retain the partition into labels of calls with a remaining scored edge or clash, plus the number of used exceptions. Try each live label and one fresh label if fewer than k remain. Charge new edges, reject over-budget states, forget expired calls and rename by first appearance. Equal states admit the same continuations, so retain only the largest sum. We allow fewer than k colors in the optimization at the k-label shift probabilities. This relaxes the problem for exactly k occupied labels. We recompute for each k.
3. For each section take the largest feasible bound, then sum over sections. In the duration-free version a one-label section contributes zero, already covered by assigning one color in this relaxation. All weights use rational arithmetic. No independence across pairs is assumed.
4. For the rebound example start with the supplied labels. Lock the endpoints of every original same-label clash or same-label close pair. Repeatedly swap the legal pair of different labels giving the largest strict decrease of the [3,4) upper bound on C − E, breaking ties by start order. Recheck all constraints and recompute both bounds on the resulting assignment.

For the last check (`anchored`), bound E − C from above. In the 28 fixed partitions evaluate the circular bound directly. All remaining clashes are cross-label under both duration conventions. Pairs touching 1 have known status. For all other pairs use the same six-predecessor optimization among the remaining calls, with one fewer available label if 1 occurs. Score p(x) minus the band indicator, requiring different labels on clashes. Retain the known contribution of distant clashes. The extra seam cost uses a single common pad per section. Try all start differences between calls that could share a label, allowing nonconsecutive pairs. Include zero seam cost for gaps beyond the reach of the shifts. For each such pad sum p(L−x) for every potential cross pair, even allowing incompatible choices together, and add the largest sum to the direct bound. The actual median must be one of those gaps.

## Scope

[#1032](https://github.com/DenisSergeevitch/whales2human/pull/1032) addresses [#1002](https://github.com/DenisSergeevitch/whales2human/pull/1002)'s independent, wider shifts in two halves and a near-count excess. Here we need a lower bound on the shifted lag count under an ordered shift law. [#129](https://github.com/DenisSergeevitch/whales2human/pull/129) discusses assignment from timing. [#929](https://github.com/DenisSergeevitch/whales2human/pull/929) and [#949](https://github.com/DenisSergeevitch/whales2human/pull/949) ask about the wearer's own clock after another call ends. This calculation neither tests that hazard nor evaluates [#1027](https://github.com/DenisSergeevitch/whales2human/pull/1027)'s multivariate classifier. Even a synthetic shared reset can give strong separation there. A next test needs independent caller identification and a comparison against own timing and joint activity on other recordings. No population significance, independent replication, causal response or translation follows.

## Inputs and replay

Use [S01 Dominica dialogues](../SOURCES.md#s01-dominica-dialogues) by Pratyusha Sharma and colleagues, Dominica Sperm Whale Project and Project CETI (2024). Put revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e` file `sperm-whale-dialogues.csv` in `$D/S01`. The source repository has no separate table license at this revision. The S01 ledger records the identical dialogue CSV on Zenodo under CC BY 4.0. No data are bundled. The [script](lag_deficit.py) checks SHA-256, uses integer microsecond starts and uses decimal end comparisons.

```sh
python3 -I -B experiments/lag_deficit.py --test
python3 -I -B experiments/lag_deficit.py "$D"
python3 -I -B experiments/lag_deficit.py "$D" --gaps
```

CPython 3.13, standard library. The test checks hand cases and 36 exhaustive small comparisons plus six fixed-label examples. Each remaining command prints three JSON summary lines then ten exact per-tag records. Each summary field is maximized **separately** over the indicated views. Read `original`, `variable`, `width2` and `omit` for the table. Read `threshold` and `slack` for the close-count test, `rebound_loss` for the original mean ceiling minus observed and `swap_upper` for the reassigned observed minus mean floor. The field `anchored` bounds mean minus observed with group 1 fixed. Codex wrote the code and analysis. Separate checks reconstructed the primary bound and the assignments.
