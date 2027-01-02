# T-956 | Can another whale's feeding clicks predict a quicker return to search clicks?

**Retire the forecast.** At the end of a feeding buzz (a rapid series of
clicks), we predicted how long the whale would wait before its next
recorded train of regular clicks. Adding the other animal's typical buzz
rate to both whales' recent activity **raised error on July 1**. On July 5
it helped on one return, hurt on one and tied on 72. Using the recipient
alone beat the full forecast on both dates.

The two samples occupied different depths. On July 5 the fitted model
would have predicted an immediate return in **67 of 74** cases for
*any* rate in the other tag's observed range. In 44 of those 67 there
was a positive wait. This failure says little about what a whale hears.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* This forecast drops a return if the next train is a doubtful one (at most 5 clicks, or more than 5 a second; the table's authors leave these out). If such trains are left out *before* the next one is looked for, 107 returns count on July 5 in place of 74. Then it helped on 37 and hurt on 70, no return is a tie, and the model predicts an immediate return in none of them. In 20 copies that lack as many trains drawn by lot 9 to 75 are ties, and in 20 more that keep the doubtful ones 6 to 59. The recipient alone still beats the full forecast on both dates, so it stays retired ([T-5512](../../experiments/norway-trains/README.md)).

[@Shalimov04 with Codex, #956](https://github.com/DenisSergeevitch/whales2human/pull/956)
? [plan and decision log](../../experiments/tempo-return-plan.md)
? [replay and each miss](../../experiments/README.md#t-956-return-to-regular-clicks)

## How much did the other voice add?

These are **two previously studied overnight deployments** off Norway,
1 and 5 July 2017, each with two separately tagged whales. Fit on one
whole deployment and score the other, then swap. Each recipient has half
the weight on its date. Lower mean squared error on log(1 + seconds) is
better. Cap waits and forecasts at 60 s. The last two columns show mean
absolute error in capped seconds for the two forecasts using both tags.

| Test date | Returns | History | Own rate | Both, without A rate | Both, with A rate | Without, s | With, s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| July 1 | 31 | 1.51880 | 1.72469 | 1.75559 | 2.11317 | 4.98 | 6.24 |
| July 5 | 74 | 3.08444 | 3.03698 | 3.27881 | 3.26968 | 6.73 | 6.73 |

- **History** uses recipient B's current log buzz duration, mean depth,
  depth squared and vertical speed, plus the previous buzz P's rate and
  log(1 + seconds from P's end to B's start). **Own rate** adds B's
  current median rate. Its error in seconds was 5.00 and 6.66.
- **Both** adds the earlier whale A's log duration, mean depth, squared
  depth, vertical speed, absolute depth difference and log seconds from
  A's end to B's start. The last model adds A's median rate. Each model
  uses the [T-127](search-time.md) ridge fit with training standardization
  and penalty 10. A rate means the median detections per second across
  complete half-second bins wholly inside the buzz, at least two bins.
- We expected faster A clicks to shorten B's wait. The fitted slope
  per Hz was **+0.00962** when testing July 1 and **-0.03665** when
  testing July 5. Both dates cleared the sample floor. The wrong sign
  and the losses against the recipient alone each defeat the plan.
  Even July 5's gain over both histories was only 0.28%, below 1%.

The same-whale improvement in [#590](https://github.com/DenisSergeevitch/whales2human/pull/590)
motivated this test. The recordings, tempo measurement and return
definition differ. Unlike [#153](https://github.com/DenisSergeevitch/whales2human/pull/153)
and [#312](https://github.com/DenisSergeevitch/whales2human/pull/312),
we scored a continuous wait and typical rates on both tags. The raw
pause field is never a predictor or outcome.

## What went wrong?

**Post hoc check of the fitted models.** B's mean buzz depths ranged
from 88 to 542 m on July 1 and 705 to 1,836 m on July 5. Every forecast
therefore extrapolates. To see when the rate could make a difference,
hold everything else fixed and substitute the lowest and highest scored
A rates from that sender. The regression is linear in rate before
clipping, so these endpoints span every possible prediction in between.

| Test date | Fixed at zero | Best possible error in that range | Own rate error | Training mean alone |
| --- | ---: | ---: | ---: | ---: |
| July 1 | 0/31 | 1.73367 | 1.72469 | 1.28553 |
| July 5 | 67/74 | 3.11379 | 3.03698 | 1.30022 |

Even giving every target its own ideal rate after seeing the answer
(project the observed log wait onto that interval) could not beat
**Own rate**. This bound applies only to these fitted coefficients.
Holding the models fixed but limiting both depths to their respective
training ranges before recomputing squares and separation changed
the comparison without vs with A rate to 1.90780 vs 2.32989 and
2.02175 vs 1.40706. July 5 improved markedly. Simply using the mean
training log wait still beat both adjusted models on both dates.

The **planned hindsight check** asks a different question. Allow a
new coefficient of any size to shorten the context forecast per Hz
of A tempo above its expected value (ridge on the same context inputs).
The [T-119](buzz-peaks.md) piecewise quadratic minimum after clipping was
1.26018 and 2.08927. So the data allow an in-sample gain above 1% on
each date separately. Choosing a slope from the answers cannot validate it.

## Which observations mattered?

- July 1, B = sw17_182b_35, A = sw17_182a_44. With A at 60 Hz, the
  forecast rose from 9.77 to 14.20 s. Regular train 47671 began at B's
  marked end. Overall A tempo helped 7 times and hurt 24.
- July 5, the sole win was sw17_186a_98 after sw17_186b_142. The
  forecast rose from zero to 0.047 s against a 987.5 s wait to train
  60271, capped at 60. The loss was sw17_186a_178, from 0.842 to
  0.863 s against zero to train 62971. Both are from one recipient.

| Test date | Gain vs context omitting each A | Omitting each UTC decision hour | Rotations at least as good |
| --- | ---: | ---: | ---: |
| July 1 | -0.402 to -0.290 | -0.438 to -0.239 | 94/108 |
| July 5 | -0.00039 to +0.01015 | -0.00041 to +0.01185 | 260/384 |

For deletion checks keep the fits fixed and recompute recipient weights.
Rotate each sender's distinct rates in time order, keeping reuses together.
Include every pair of shifts, including zero. This breaks the exact timing
but can also break associations with depth. Two deployments give little
information about population uncertainty. The 105 forecasts share histories.

Shifting A's clock by either sign of 10 s and reselecting test cases
preserved both losses against Own rate. No scored window from the
earlier of A and P through the regular train intersected a listed
[T-119](buzz-peaks.md) experimental run. Removing empty marks at B's
boundary left 28 and 69 cases with the same verdict. In a post hoc check
requiring P to finish before A started, the comparison against both
histories lost on seven cases and tied on thirteen.

## What could be scored?

We used the [Isojunno and Miller buzz tables](../../SOURCES.md#s101b-buzz-tables)
and [Isojunno et al. regular train table](../../SOURCES.md#s299r-regular-search-trains)
from the same 3S recordings. Roles come from [Lam et al.'s paired
deployments](../../SOURCES.md#s101t-paired-tag-times). Keep the latest
other-tag buzz ending 60-600 s before B's start and the immediately
previous B buzz ending within ten minutes. No substitution if fields fail.

| First exclusion or count | July 1 | July 5 |
| --- | ---: | ---: |
| B buzzes across both tags | 230 | 466 |
| Outside joint window | 64 | 63 |
| No eligible P | 43 | 29 |
| No A in time | 50 | 196 |
| Insufficient rate data | 3 | 54 |
| Forecast opportunities | 70 | 124 |
| No unique B link | 0 | 2 |
| Next train failed detection limits | 39 | 48 |
| Scored returns (a / b) | 21 / 10 | 20 / 54 |
| Distinct A cues | 21 | 40 |
| Distinct buzzes across all roles | 66 | 131 |
| Full bins / detections in these bins | 1,993 / 41,578 | 3,351 / 37,995 |

Match B by tag and both endpoints in milliseconds. Require the next
nonempty mark to be a complete regular train with at least five
detections and no more than five per second. No more exclusions for
copies, ties, overlaps, missing later marks, truncation, other labels
or motion. Two July 5 waits exceeded 60 s. The other 89 opportunities
with unresolved outcomes across both dates are never called silence.
The selected sample may favor cleaner recordings. Only 10 and 3 triples
passed all three fine acoustic filters.

**Timing and verification.** All 2,930 train rows agree with the
[recording origins](../../SOURCES.md#s101c-clock-comparison) to whole
seconds. A ended at least 63.5 and 62.4 s before B started. As a rough
path check, combine modeled horizontal positions at the two buzz starts
with the mean depth difference. Subtracting straight-line travel time
at an assumed 1,450 m/s from each lead left at least 46.5 and 15.5 s.
These are scenarios. Positions change, clocks may drift, and the tables
cannot distinguish echoes, competing arrivals or actual reception.

Codex separately reconstructed origins using GMTtime minus whole elapsed
seconds, matched decimal times, and fit augmented least squares. All 105
scored links, 89 unresolved outcomes and four sets of predictions agreed
within 1e-10 s for forecasts. Enumerating all observed sender rates
reproduced the 67 fixed zeros. This checks arithmetic on the same data.

B was already pursuing prey. The end and filtered motion summaries are
retrospective. Shared prey, ongoing movement and dive stage could drive
both records. Next, collect independent paired records with overlapping
depths and measured arrivals, and mark the next regular click train
blind to the other tag's tempo. Test against the training mean as well
as the recipient's own history.
