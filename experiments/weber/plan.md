# Plan · Does Weber's law hold for the timing of a sperm whale?

Frozen before any scatter of gaps was compared with their length. Owner @boris-timofeenko.

**Idea.** People, rats and birds that time an interval make errors in proportion to it: twice as long, twice the error. This is Weber's law, or scalar timing, and it is the usual mark of an inner timer. A process that counts random pulses would err with the square root of the interval. A pure motor error, such as an unsteady muscle, would be the same number of milliseconds whatever the interval. Sperm whale calls offer the same rhythm at many speeds.

Let **beta** be the slope of ln(error in ms) on ln(gap in ms). **Timer: 1. Counter: 0.5. Motor: 0.**

[T-1374](https://github.com/DenisSergeevitch/whales2human/pull/1374) found no clock that corrects itself inside a call, and that long even calls hold one speed. How the errors around that speed grow was not asked. One fit there suggested larger *relative* errors in long gaps of uneven rhythms. That mixes the place of a gap in the rhythm with its length, which this plan avoids by using even calls only.

It matters for forecasts. With beta = 1 the error to allow for the next click is a fixed percentage. With beta = 0 it is a fixed time.

## Data

[S02](../../SOURCES.md#s02-pacific-codas) Pacific, first test. [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`, second test, without `NOISE` and `i` types. Calls of 5 to 10 clicks. A **group** is one place, date, clan, type and click count with at least 8 calls and is **even** if its longest mean gap is under 1.3 times the shortest. Mediterranean calls have almost no even groups.

## Measure

- **Error of a call:** divide each gap by the group's mean for that position, take the residuals from a straight line through the call, and use their standard deviation times the mean gap of the call, in ms. The line removes the speed of the call and a steady slowing.
- **Between groups, primary:** ln(root mean square error of a group) on ln(mean gap), with a constant for each click count. Groups are weighted by calls. The interval comes from resampling dates.
- **Within groups:** ln(error of a call) on ln(its mean gap), centered inside the group. The same whales and rhythm, faster and slower calls.
- **Marking error** adds the same milliseconds to every gap and pulls beta toward 0. We take 2.8 ms per click, the middle figure of T-1374, remove its share from the squared error, and report beta before and after. Verdicts use the value *after*.

## Verdicts, by the primary slope

- *Timer:* the interval includes 1 and excludes 0.5, in both seas.
- *Counter:* includes 0.5 and excludes 0 and 1, in both.
- *Motor:* includes 0 and excludes 0.5, in both.
- *Between or open:* anything else. The within-group slope must point the same way, or the verdict is called unconfirmed.

## Sensitivity, before the real score

Simulate errors with beta of 0, 0.5 and 1 at the real mean gaps and sizes of groups, scatter between groups included, and give the share of 200 sets in which the right verdict comes out.

## Checks

A second program that uses the median absolute difference of neighboring gaps as the error and a median slope over pairs of groups. We also leave out the clan with the most calls and groups with a mean gap below 100 ms.
