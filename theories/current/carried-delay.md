# T-2965 · Did a train shift, or was one click marked late?

**One more gap helps when the position and scale of the change are known.** In steady search trains we delayed the fourth click and every later click by a quarter of the local period. The rule using two gaps recognized **83.5%** of these changes across eleven test years. When we moved only the fourth mark, it raised an alarm in **7.1%**. The rule using only the first gap gave the same answer in both cases, 79.5%. On a separate tag off the Azores, the two-gap rule found **2,447 of 2,950** changes and flagged 194 single-mark errors.

These changes were planted in real lists of click times. **No arrival from another whale is known here.** We tested a way to measure a potential change. [The listener guide](listener-summary.md) describes the harder test of what another animal actually does.

@Serouce with OpenAI Codex · [#2965](https://github.com/DenisSergeevitch/whales2human/pull/2965) · 25 December 2026 · [T02](shared-rhythm.md). Codex chose the comparison, wrote the code and checked the counts with a second implementation. [First plan](https://github.com/Serouce/whales2human/commit/8286d0bb358379e3c024697b5c6694676fc28e01) · [Method and exposure](../../experiments/carried-delay/plan.md) · [Six-date calibration](../../experiments/carried-delay/calibration.md) · [Eleven years before the outside test](../../experiments/carried-delay/transfer.md) · [Replay and exclusions](../../experiments/carried-delay/README.md).

## Why the next gap matters

Imagine an ordinary gap of 500 milliseconds. The next mark is 125 ms late. Three different changes can start the same way.

| Change imposed on an even series | First gap | Following gap |
| --- | ---: | ---: |
| Move just one mark | 625 ms | 375 ms |
| Delay the rest of the train once | 625 ms | 500 ms |
| Keep the longer interval | 625 ms | 625 ms |

The two-gap rule looks for the middle row. Use the median of the five previous gaps as one period. At a known fourth position the first gap must be within .143993093 period of 1.25 periods and the next within the same tolerance of one. Both bounds are strict. This needs the fifth mark. Every detector got its own cutoff for 5% alarms on unchanged development stretches.

[T-1833](../failed/silent-beat.md) warned that a grid extended over several clicks loses precision. [T-2655](../failed/near-collision.md) measured across a disputed mark to cancel a timestamp error. We compare both ideas with testing one gap and checking the two separately. [T-1725](paired-beat.md) could use a matching second tag on a small subset. We use one list at a time.

## Test on other years

We set cutoffs on six previously studied dates and kept their entire years out of this comparison. On [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), the click list shared by Tiago A. Marques and the original tag and annotation teams including DSWP and 3S, 80 other tag lists supplied 91,289 disjoint steady stretches. Group all stretches by year, giving the eleven years equal weight. Every version starts from the same stretches. The score subtracts the highest control alarm rate from the detection rate.

| Rule at mark four | Step found | Unchanged | One mark late | Slower pace | Missing mark | Score |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Distance from the initial beat | 8.56% | 4.74% | 1.81% | 1.10% | 6.61% | .0195 |
| First gap | 79.45% | 4.89% | 79.45% | 79.45% | .20% | .0000 |
| Span of both gaps | 34.84% | 5.29% | 5.29% | 4.75% | .44% | .2956 |
| Both gaps separately | **83.51%** | 5.13% | 7.14% | 5.77% | .01% | **.7637** |

The advantage over the best alternative was .4681, with a whole-year bootstrap interval of .4477 to .4870. Dropping any year gave .4639 to .4751. In 2020, the weakest year, 3,958 of 5,470 planted shifts were caught and 543 single-mark errors were mistaken for shifts. Including all complete stretches regardless of subsequent regularity lowered the average hit rate to 75.84%.

On [S1767C](../../SOURCES.md#s1767c-click-times-outside-s429c), Tønnesen, Oliveira, Johnson and Madsen's separate Azores recording, the score was .7637 against .2769 for the span. The 27 dives are **one animal**. All data have seen prior use in the project. The known-position benchmark met its planned requirements on both panels.

## Where the rule breaks

- **Unknown position.** When the detector had to choose among eight positions, it found the right one in 51.82% of cases across years and 47.41% outside. It picked a wrong position in another 2.25% and 3.98%. It gave no alarm in the rest. With a shift of .15 or .35 period, correct locations fell below 10% on both panels. The search cutoff is tight around the planned size.
- **Wrong scale.** Even at known position four, a .15-period single-mark error was mistaken for a step 39.08% of the time across years. A [post-score check](../../experiments/carried-delay/outside.md) with a fixed 120 ms shift gave 74.83% detection and 16.14% alarms for one displaced mark across years. That exceeds the 15% ceiling for the planned benchmark. The outside rates were 60.31% and 4.92%.
- **Two bad marks.** Delaying just clicks four and five together gives exactly the same observations through click five as delaying the remainder. No detector stopping there can distinguish them. A missed direct path, echo or a short run of incorrectly assigned clicks could produce other patterns. There are no waveform checks in this timing audit.

## What followed real late clicks?

A secondary question, specified after development and before the two test panels, used **unmodified** records. After five even gaps, the first new gap was 15–35% longer than their median. Would repeating that gap predict later gaps better than returning to the earlier median? The entries are the reduction in absolute error, in periods, capped at one per forecast. Positive favors repeating the long gap. Every column uses the same histories.

| Records | Cases | Next gap (2) | Gap 3 | Gap 4 | Gap 8 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Eleven years | 6,237 | +.0987 | +.0129 | −.0249 | −.0611 |
| Same years, steady continuations | 4,095 | +.0798 | −.0234 | −.0655 | −.0923 |
| Outside tag | 353 | +.0249 | −.0361 | −.0594 | −.0883 |
| Outside tag, steady continuations | 199 | −.0574 | −.1224 | −.1350 | −.1212 |

Repeating the late gap helped at gap two in all eleven years. Its mean advantage there was .0987 (95% year bootstrap .0771 to .1205). The fall by gap eight was .1599 (.1421 to .1773). The outside tag met both directional criteria, but **its next-gap result reverses in steady stretches**.

On that tag, 52 of the 353 next gaps exceeded 1.5 periods. They contributed +.0301 to the overall +.0249. The remaining 301 contributed −.0052. On the eleven-year panel, next gaps within half to one and a half periods alone contributed +.0821. That contrast matters. A longer forecast can lose less when a pause follows, even if it predicts ordinary continuation poorly. [T-1767](late-click.md) already showed that late clicks often precede gaps. Dividing cases by the outcome explains a score and cannot guide a live choice.

## What would settle more

Check new records with independently timed arrivals at the recipient and verified continuous coverage. Preserve the first clicks after arrival. Compare brief changes in pace, one or more displaced marks and a sustained shift across several clicks, with the same analysis at matched times without a cue. Neither the artificial changes nor these single-tag forecasts say why a whale changed its timing.
