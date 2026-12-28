# T-3327 · Can two unusual pulse measurements change the apparent voices?

26 December 2026 · @weals-theater with OpenAI Codex · [#3327](https://github.com/DenisSergeevitch/whales2human/pull/3327)
· [Plan](../../experiments/pulse-anchor/plan.md) · [Replay and source versions](../../experiments/pulse-anchor/README.md)

**The same 15 series give 7 or 14 matching assignments across tags,
depending on how many training examples a group must contain.**
No series has to be deleted. Two earlier, unusually long intervals
on one tag can move the boundary used to classify later clicks.
What caused those intervals is unresolved. A simple correction for a
misplaced timing mark fails on five dates.

## The apparent extra voice

Two tags recorded two conversations off Dominica on 31 March 2015.
In [#3321](https://github.com/DenisSergeevitch/whales2human/pull/3321)
we used pulse spacing **inside** a click (IPI) to predict the median
spacing of the same series on the other tag. Each tag in turn supplies
the predictor. Learn low and high groups by minimizing absolute error
around group medians on earlier series. Assign the current series to
the closer center. A third group sometimes improved prediction. Did
the recorder see another animal, or did the model spend one group on
two extreme measurements?

The original two ranks agreed in 22/22 forward comparisons in the
first bout and 13/21 in the second. All eight disagreements in the
second fall in the last 15 comparisons. The next table holds those
same 15 fixed and keeps all the earlier measurements. The fit updates
after each eligible series. Errors are in 1/120 ms ticks.

| Minimum series per group | High on a | High on b | Rank matches | Error a to b | Error b to a |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 3 (original) | 8 | 0 | 7/15 | 4.87 | 11.82 |
| 4 | 8 | 7 | 14/15 | 4.87 | 4.93 |
| 5 | 8 | 7 | 14/15 | 4.87 | 4.37 |

The remaining disagreement is 2193. At minimum three, the high center
on b was 6.53 ms throughout these tests. **Two observations can set
the median of a group of three.** In a group of five they are a minority.
At four they can still move the median, but on these data the optimal
split already changes. This sensitivity check does not establish a
universally correct minimum. A genuinely rare caller could also be lost
by requiring more examples.

### Removing the suspected cause, then putting it into a different bout

The two largest discrepancies between paired medians were 371 and
555 ticks on lines 2185 and 2187 of the
[Assayag et al. table](../../SOURCES.md#s19a-retagged-deployment).
These were picked after #3321. Removing both from training and scoring
raises two-rank agreement from 11/19 to 18/19 on the **same** scored
rows. Three ranks go from 8/19 to 14/19. Only 2184 is jointly middle.
For those 19 rows, predicting by adding the median past difference
still wins both ways after refitting (3.07 ticks vs 4.71 and 5.21 for
two, 4.53 and 3.38 for three). Error from a to b actually increases
slightly for both group models. On just the last 15 the three-group
model beats the offset in reverse by 0.05 tick.

[Enumerating all 465 pairs](../../experiments/pulse-anchor/influence.txt)
shows the chosen omission tied 40 others for the largest net gain of
seven matches with two groups. Common support varied from 19 to 20.
With three groups ten pairs beat the chosen omission. For a fixed
comparison, 16 eligible series ended on both tags before 2193.
**All 29 pairs containing either suspect series gained seven matches
on the last 15. None of the other 91 pairs did** (80 gained zero,
11 gained two). Omitting either suspect alone was enough. This is
an influence calculation on a reused bout, with no randomization
inference.

For a [reverse test](../../experiments/pulse-anchor/stress.md), take
the first bout and add those two discrepancies to tag b's medians
at every ordered pair of 18 earlier sites. All 15 test series stay
untouched. With minimum three, all **306/306** placements change all
15 assignments on b from high to low. Neither single addition ever
does so (0/36). Minimum four or five prevents all 306 changes.
Mean error from b to a rises from 3.50 to 6.15 ticks at three,
versus 3.60 at four or five.

There is an important catch. The first bout's last 15 were originally
**all high on both tags**. The change from 15 matches to zero is a
shift of the rank label for the entire block. Its members are still
grouped together. The second bout has both ranks on a. The imitation
demonstrates a failure of rank comparisons, not the number of voices
in either block. [All placements summarized](../../experiments/pulse-anchor/stress.txt).

## What happened inside those clicks?

The original test used all five previously studied dates with paired
S19A series in [@lemonleks' catalogue](https://github.com/DenisSergeevitch/whales2human/pull/3074).
We matched equal-length series by position. This differs deliberately
from the relative-to-first-click matching in the profile tests. We
want to see a displaced mark even if it was the first one.
[Per-click intervals](../../experiments/pulse-anchor/observed.txt)
and [timing differences](../../experiments/pulse-anchor/check.txt)
show three different patterns.

* **2184/2471.** The five-click candidate in [#3302](https://github.com/DenisSergeevitch/whales2human/pull/3302).
  All five intervals agree within 0.10 ms. Agreement alone cannot tell
  whether that individual appeared elsewhere.
* **2185/2472.** Relative to the first click, the between-tag lag jumps
  by 6.006 ms on click **2**, where the intervals still agree. Lag
  returns to within 0.037 ms on **3–5**, where spacing ratios become
  1.891, 1.915 and 1.910. Two fit a loose doubling rule. Halving the
  larger misses by 0.188, 0.146 and 0.154 ms. None meets 0.10 ms.
* **2187/2474.** Lag spans only 0.0208 ms across all five clicks.
  The first two have competing marks. On 3–5 ratios are 2.310–2.373.
  Halving misses by 0.529–0.633 ms. Dividing by three fails too.

Neither a skipped equally spaced pulse nor a single displaced start
explains all six extreme comparisons at this tolerance. The ordering
of peaks, sound paths and pairing still need direct inspection.
[#1717](https://github.com/DenisSergeevitch/whales2human/pull/1717)
tested whole-view doubling and [#1958](https://github.com/DenisSergeevitch/whales2human/pull/1958)
looked for returns within one view.

## Does the timing mark move with the interval?

Suppose the beginning of a measured pulse interval is picked late,
the end stays fixed and the timing mark uses that beginning. The lag
error and interval error should cancel when added. For each consecutive
triple, compare the middle lag with a linear interpolation from its
neighbors. Add the same deviation of between-tag pulse spacing.
Score the absolute residual in ms, averaging within a series, then
within a date, then equally over dates. This test becomes available
after the third click. It assumes no known annotation procedure.

| Recording date | Linked | Used | Valid pairs of clicks | Triples | No correction | Add spacing deviation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 94 | 88 | 442 | 265 | 0.3173 | 0.3811 |
| 2015-03-19 | 31 | 17 | 93 | 54 | 1.2617 | 1.4661 |
| 2015-03-31 | 256 | 214 | 1,133 | 684 | 0.2654 | 0.3260 |
| 2015-04-01 | 70 | 62 | 313 | 188 | 0.1178 | 0.2778 |
| 2016-05-12 | 10 | 9 | 45 | 27 | 0.0620 | 0.0637 |
| Total / equal-date mean | 461 | 390 | 2,026 | 1,218 | **0.4048** | **0.5030** |

Removed in order: 6 ambiguous links, 21 length or gap failures,
29 spans above 10 ms and 15 without an eligible triple. Of 2,073
paired positions on retained links, 47 failed the individual screens.
Across 2,026 usable pairs, 1,641 agree within 0.10 ms, 43 fit halving,
44 fit the loose ratio and 18 fit division by three. Flags can overlap.
Triples share clicks. Several pairs can share a recorder.

The full correction costs 24.2% more error than doing nothing.
It beats the opposite sign (0.5698 ms) and rotating the spacing
deviations (0.5838 ms). On 2185 alone it even improves 2.590 to
1.821 ms. Across dates its excess over zero stays between 0.072
and 0.122 ms when omitting any one date. Learning a coefficient
on the other four dates selects zero every time. The same holds
with the 1 ms screen, with IPIs above 2.72 ms, without 31 March,
and with global rather than pairwise endpoint uniqueness.

In [conditional simulations](../../experiments/pulse-anchor/simulate.txt)
the learned rule passed 0, 1,980, 1,992 and 1,998 times out of 2,000
for injected strengths 0, 0.25, 0.5 and 1. The full rule passed
0, 0, 455 and 2,000 times. These reuse the measured lag residuals
and masks. Sensitivity to an imposed common coefficient says little
about events confined to a few clicks. We retire the universal
correction here. Independence of the two measurements remains open.

**Decisive observation.** Check the actual direct and reflected peaks
on 2185 and 2187, then follow independently localized sources across
2184 and 2193. For the original quartets the alternating two-source
interpretation [remains possible](https://github.com/DenisSergeevitch/whales2human/pull/3290).
Neither quartet has a verified head count. See the [start guide](start-detection-guide.md)
and [joint starts](joining-summary.md) for attribution limits. No
claim about tag wearers, behavior, silence or what another whale heard.

## Withholding unstable ranks

@alitsvin · [#3663](https://github.com/DenisSergeevitch/whales2human/pull/3663) · The [follow-up](../../experiments/id-rankhold.md) required each rank to survive every deletion of up to two earlier series. It kept 11 of 21 second-bout comparisons, including one disagreement. Requiring stability only on tag a kept all eight disagreements.

On [the remaining dates](../../experiments/id-ranktransfer.md), both stability and distance from the split retained the same ten comparisons. Preserving group rank counts forces all nine agreements. Only one date supplied ten or more tests before selection.
