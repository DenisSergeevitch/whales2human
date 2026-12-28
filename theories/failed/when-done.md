# T-3475 · Does estimating the end of a coda give advance warning of another start?

26 December 2026 · @astandrik with OpenAI Codex · [#3475](https://github.com/DenisSergeevitch/whales2human/pull/3475) · [Plan](../../experiments/when-done/plan.md) · [Replay](../../experiments/when-done/README.md) · [Checks on missing calls](../../experiments/when-done/missing.md) · [Shared rhythm](../current/shared-rhythm.md#when-to-revisit-a-timing-question)

**The warning failed on 23 May.** Counting the clicks heard so far helped estimate when a marked series ended. It also helped pick out a return when we already knew that one of the waits ended. But when we asked every 200 ms whether the tag wearer would start a new series, the gain over [#2015](early-arrival.md) was +0.000108 on 20 May and −0.000036 on 23 May. The rule required both days to improve.

A coda is a short series of clicks. Here **B** marks the voice credited to the tag wearer and **A** pools the other voices on that tag. We reused the same [two May 2018 dates](../../SOURCES.md#s04-may-recordings), three days apart, off Dominica. This is an exploratory check of two forecast methods. It does not establish who heard whom.

## What is knowable before the next click?

Suppose the recorder has heard no further click for 200 ms. In our model, the chance that the last click finished its marked row is **42% after click four and 98% after click five**. A rule waiting for 250 ms still counts both as running.

We learned those chances from 2,341 complete A rows on 14 dates in 2014–16 ([S19A](../../SOURCES.md#s19a-retagged-deployment), dated with [S01](../../SOURCES.md#s01-dominica-dialogues)). At each click number we counted how many training rows ended there and how many continued after a gap longer than the wait so far. We pooled positions from the ninth onward. A later click replaces the estimate. The model uses the visible part of a marked series. It still gets help from the annotation that assigns clicks to rows and roles.

## Test the actual warning first

Use [#2015's grid](../../experiments/early-arrival/forward-plan.md) and the same 17 recordings. At each tick, B last began 1–8 s ago. Predict a marked B start in the next 200 ms, counting all eligible windows including those with no listed start. Give A clicks an assumed 20 ms recognition delay. Fit on 26,211 earlier ticks. The new model adds current activity and the estimated age of A endings to the old model's B history and early A marks.

Each cell is **the other forecast's Brier loss minus ours**. A positive number favours our model.

| Other forecast | 20 May · 107 positive ticks / 2,648 | 23 May · 69 / 2,108 |
|---|---:|---:|
| Full #2015 model | +0.0001081 | −0.0000356 |
| Our model before adding the ending windows | +0.0001355 | −0.0000594 |
| Same windows, fixed 250 ms rule | +0.0001396 | +0.0000907 |
| Same windows, probability from the wait alone | +0.0001174 | +0.0000434 |
| Same model, ending windows moved 8 s earlier | +0.0002463 | −0.0000040 |

**The choice of end estimator helped on both days, but adding the windows cost accuracy on the second.** Combining days hides that loss (+0.0000444 against #2015). Moving B's expected repeat flag to the forward-only definition leaves the signs unchanged (+0.0000390 and −0.0000165). When we omitted one clip at a time, all five comparisons held in 8/9 omissions on 20 May and 1/8 on 23 May. Those are sensitivity checks, not independent trials.

## Why ranking gave a more encouraging answer

[#949](../current/catch-up-forecast.md) asked which of the waits on the same tag would end at a given elapsed time after B's previous coda. It used the marked end of A, which can require hearing its future. [#3388](https://github.com/DenisSergeevitch/whales2human/pull/3388) replaced both the ending and running status using a 250 ms wait. We reproduced those scores, then replaced both with probabilities. The 19 clips here include two that the fixed clock excludes. Some competing waits come from later clips. This is a conditional comparison.

| How A ends are estimated | 20 May · 129 returns | 23 May · 105 returns |
|---|---:|---:|
| Marked ends supplied, #949 | +0.012087 | +0.007489 |
| Wait over 250 ms, #3388 | +0.016210 | −0.006181 |
| Probability from the wait alone | +0.015319 | −0.001698 |
| Probability from click number and wait | **+0.015694** | **+0.001869** |
| Same added windows moved 10 s earlier | −0.009689 | −0.000488 |

Each row shows mean log probability gained in nats per return **against that row's own baseline**. The baselines change too. Comparing the *full* models directly, counting gained +0.027781 and +0.012726 over 250 ms, and +0.008533 and +0.005526 over using the wait alone. Both comparisons stayed positive after any single training-date or test-clip deletion.

The extra ending windows were less reliable. On 23 May, 56 of 105 returns got a lower probability than under the count model's own baseline. The mean gain changed to −0.002230 without the largest training date, 2 March 2015, and to −0.004163 when comparing only waits within each clip. All four ranking requirements held in 10/14 training-date and 7/9 clip deletions on that day. On 20 May they held in all 14 and all 10.

We also removed the supplied A boundaries, starting a new series only after a gap over 750 ms, following the internal-gap check in [#124](../current/reply-gap.md). The 1,306 May A clicks formed 221 groups instead of 241 rows. After refitting, gains against the model's own baseline were +0.002552 and +0.003252. We still needed the A clicks selected by the annotators and the B waits.

## Were the two tests scoring different starts?

We checked this after seeing the results. Keep the 17 clips in the fixed-clock test and drop sw140b 27 and sw143a 8 from the ranking, retaining the original duplicate flags and coefficients. Match targets by worksheet and row. Both days still pass the conditional comparisons, so the two extra clips alone cannot explain the split verdict.

| Date | Ranked starts | Starts on eligible ticks | In both | In both with extra A clicks available to the ranking |
|---|---:|---:|---:|---:|
| 20 May | 105 | 107 | 96 | 7 |
| 23 May | 86 | 69 | 69 | 9 |

In these same clips the ranking gains over its own baseline are +0.011170 and +0.002248 nats. The ranking can look up to the return itself. The other model stops reading A 20 ms before the tick begins. For the common starts, the median extra history is 115.4 ms and 98.9 ms respectively. In 16/165 cases at least one more marked A click falls in the difference. Even without a further click the wait gets longer. **On 23 May every positive tick's start also enters the ranking.** The ranking still has 17 additional starts and a different denominator. This [row-level check](../../experiments/when-done/alignment-plan.md) cannot attribute the difference in scores to any single cause.

## What five possible omissions change

We rebuilt [#1647's search](../current/missing-codas.md) from the sound using [#2015's recovery code](../../experiments/early-arrival/pool.py). Five possible omissions fell on 23 May. Adding one as B can change which intervals compete and how many starts we score. Adding one as A changes the evidence about recent sounds.

For the 250 ms rule the mean gain on 23 May stayed **below −0.00152 nats** under any assignment of each candidate to A, B or neither, allowing each added row to slide independently by up to 20 ms. The same test with annotated endings stayed above +0.00579. These are [outer bounds on that comparison](../../experiments/when-done/missing.md), conditional on the old marks and fit.

With our probabilities the four ranking checks held throughout that shift range **if exactly the four candidates accepted by the second AI judge were included**. Letting the disputed cases vary gave a counterexample even without two overlapping B rows. The next useful check is blind human review of presence and source in sw143a clips 2, 8 and 9, before revealing which judgement helps the model.

## What transfers and what does not

As a separate check, we scored the end estimate itself from click three onward. We allowed the rival to choose the best possible probability for each elapsed silence using the test answers. Counting reduced integrated squared error against this strong rival by **33.0%** on 6,178 Caribbean rows from 2019–20. Error increased by 19.8% on the main Pacific collection, 17.1% off Galápagos and 2.1% in the Mediterranean. [All seven panels, the lower bound and matching to earlier studies](../../experiments/when-done/endings.md).

Five-click rows were 1,689 of 2,341 in training. Removing all such rows from the 2019–20 Caribbean evaluation after seeing their lengths reversed the result. And when we asked only whether the current click was the fifth, pooling the other positions from three on, this simpler full model beat detailed counting at ranking B returns on 20 May but lost on 23 May. Detailed counting has no established advantage over that rival on both days.

## What this adds

[#3261](w01-birth-rival.md) and [#3284](https://github.com/DenisSergeevitch/whales2human/pull/3284) tested the extra information in a slowdown. Our question is whether an end can be estimated **during the wait** and whether that estimate improves another forecast. Our contribution is to carry the same estimated ending into two different decisions, then rebuild the competing waits when calls may be missing. [#2990](fifth-click-ending.md) used the order of earlier gaps specifically at click five. [#3316](https://github.com/DenisSergeevitch/whales2human/pull/3316) compared rapid calls with hunting sequences. Neither is the prediction of a new B start here. The elementary probability and squared-error identity are standard. We make no claim of priority for them.

We retire the two-day warning rule. The result leaves the [pause question](../current/pause-summary.md#where-we-stop) open. Two days cannot distinguish a general effect from group activity, repeated individuals, changing detection or the other voices timing their calls around B. We have no independent source directions, reliable propagation delays or matched pre-call movement on these clips. The labels do not establish attachment or audibility. A missing start can also mean a missed annotation.

For a field test, identify both animals independently, record movements and common dive phase on matched clocks, log the forecast before the target window and retain windows with verified coverage whether B calls or not. [The Galápagos drone work](../../SOURCES.md#s3475g-sound-and-drone-recordings) illustrates the difference between recording both channels and assigning the sound to a particular whale. No progress check changes.
