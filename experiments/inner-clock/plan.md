# Plan · Does a whale keep time with an inner clock?

Frozen before any relation between neighboring gaps was computed. Owner @boris-timofeenko.

**Idea.** When people tap a rhythm, a gap that is too long is usually followed by one that is too short. An inner clock runs on, and only the single tap was late. If each tap were simply triggered by the one before, a late tap would shift the rest and no correction would follow. We ask which of the two sperm whale calls resemble. The answer says how a listener should predict the next click, which many of our forecasts try to do.

**Three explanations.** Every gap in a call shares its tempo, so all gaps of a slow call are long. Beyond that:

| | Neighboring gaps compared with gaps two apart |
| --- | --- |
| **Clock.** Clicks scatter around a steady beat | Less alike: long is followed by short |
| **Drift.** Tempo changes gradually within a call | More alike |
| **Chain.** Gaps vary independently around the call's tempo | Equally alike |

## Data

| Role | Source |
| --- | --- |
| First test | [S02](../../SOURCES.md#s02-pacific-codas) Pacific. Rows with a year and no day are left out |
| Second test | [S782M](../../SOURCES.md#s782m-mediterranean-dialects) Mediterranean, rows marked `clean` |
| Second test | [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`, without `NOISE` and irregular `i` types |

Seen so far: columns, type counts and the rounding of gaps. Other pages used these catalogues for other questions. The closest one, [T-827](../../theories/failed/adjacent-distortion.md), looked for single displaced marks in Dominica dialogues and did not compare neighbors with gaps two apart.

## Measure

- Calls of 5 to 10 clicks. **Group:** one place, date, clan and call type with at least 8 calls.
- Divide each gap by the group's mean for that position and subtract 1. This removes the rhythm of the type. Leave out calls with a gap more than 50% from the group's median.
- **D** is the mean covariance of neighboring gaps minus the mean covariance of gaps two apart, within a group. A date's value is the mean of its groups weighted by calls. Dates count equally.
- Clock gives D < 0, drift D > 0. For D < 0 the scatter of single clicks is `sqrt(-D)` times the typical gap, in ms.
- **Test:** two-sided sign-flip over dates.

## Predictions

- **P1.** D differs from 0 in the Pacific, p < .05. The sign decides between clock and drift.
- **P2.** The Mediterranean and Dominica each show the same sign with p < .05.
- **P3, use.** Forecast each gap from the third on. The baseline is a regression on the mean of the earlier gaps of the call. The rival adds the last gap minus the mean of those before it. Both are fitted in the Pacific and scored unchanged on the other two collections. The addition must lower squared error by at least 1% in each.
- **P4, only if D < 0.** Careless marking of a click also makes one gap longer and the next shorter. In Dominica the scatter must exceed the marking error. We take that error from calls marked on two tags in [S19A](../../SOURCES.md#s19a-retagged-deployment), paired by clock and click count. If it does not, a clock is not shown.

**Verdicts.** *Clock* or *drift*: P1 and P2, and P4 for a clock. *Chain or too weak to tell*: P1 fails. *Differs between seas*: P1 holds and P2 fails.

## Sensitivity, before the real score

Shuffle the order of gaps inside every call, after dividing by position mean and spread. This keeps the tempo and removes any order. Then move single clicks by a random 0, 1, 2, 3, 5 or 8 ms (standard deviation) and run the Pacific test 200 times each. At 0 it must pass in 2 to 8% of sets.

## Amended before the real score

The planted test ran first. With no order at all it passed in 25% of sets, because gaps vary more at some positions than at others and neighbors have similar spreads. No true order had been looked at.

- **D is now a difference of correlations**, not covariances, so the spread at each position no longer enters.
- The scatter of single clicks is `sqrt(-D * s1 * s2)` in ms, with `s1` and `s2` the spreads of neighboring gaps.
- P3 uses gaps in units of the spread at their position.

## Checks

A second program computes the correlations from the variance of sums and differences of gaps and uses a t test on dates. Signs and verdicts must match. We also repeat P1 without the place with the most dates and with covariances replaced by rank correlations, which a few bad marks cannot drive.
