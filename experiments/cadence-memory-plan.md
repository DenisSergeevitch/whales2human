# Does within-type shape drift level off with elapsed time?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory plan before scoring

[Hersh et al. S02](../SOURCES.md#s02-pacific-codas) v2, Pacific.
[#788](https://github.com/DenisSergeevitch/whales2human/pull/788)
tested geographic proximity. Here compare temporal separations
within clan, location, named type and length. Prior support screen
found 28 such combinations with two dates in each of three years.
No drift fits seen. These familiar records do not establish the
identity, memory or hearing of individual animals.

Require complete dates agreeing with year, known clan, length 3–10,
positive gaps. Drop a later train strictly within 2 ms on every gap
of a retained one that date and length in file order. Repeat with all
copies. Divide each gap by the train's summed intervals. Require two
calls per cell-date. Use every pair of dates in the cell. The target
is squared Euclidean distance between the date means minus the
sum over both days of sample variance of each coordinate divided by
that day's count. Keep negative corrected values. Record elapsed days.

Fit through 2009 on date pairs entirely before 2010. Hold out a
whole clan. Test pairs from that clan with the later date in 2010
onward. Its reference date may precede 2010 but no call from this
clan enters fitting. Predict the corrected distance with intercept
and nonnegative slope on 1−exp(−days/365). Compare a constant and
a nonnegative linear trend in elapsed years, all by least squares.
Weight cells equally, pairs equally within cell. Require at least
three training cells spanning two lags or abstain. Compare mean
squared errors by cell, then equally by held clan.

Require at least three held clans and ten test cells. Require strictly
lower loss than each control, retaining both gains after any held
clan omission. A supported miss retires the prediction. Inadequate
coverage leaves it unresolved. Give paired uncertainty, errors,
a separate calculation and the uncorrected-distance sensitivity.
Irregular campaigns and shared recordings can change the distance
even if rhythms are stable. One year is a fixed scale, not a fitted
biological memory span.
