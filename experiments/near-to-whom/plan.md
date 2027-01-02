# How many companions close to the recorder could also be close to the target?

2 January 2027 · T-5622 · @weals-theater with OpenAI Codex

[#5622](../near-follower/plan.md) deliberately selects a companion
close to a **recorder** to reduce bearing error. A hypothetical
response limited to whales close to **each other** needs a different
screen. The authors counted 539 forecasts for the former and 565
using the separation of mean past positions, both at 1.2 km. Their
intersection and the support for simultaneous proximity under
geometric uncertainty are different questions. Position means can
also average different minutes. Would even half of the 539 have
the *possibility* of a close pair in the same recorded past minute?

**Predict fewer than half** even after favorable independent
changes of both ranges and bearings as specified below, giving
every row without a common past minute the benefit of the doubt.
At least 270 possible rows retires that prediction. A high upper
bound alone cannot establish a close pair. Report recording-weighted
results separately. No judgment of the trial on its original terms.

I read the counts and code and previously used this layout to
[check the synthetic outcomes](https://github.com/DenisSergeevitch/whales2human/pull/5919).
No joint proximity counts seen. [#2150](../../discoveries/shared-reach.md)
compared behavior at different separations. Here we measure only
the selection of examples. No real speed, change or skill will
be scored. The trial gates stay closed. Exploratory reuse, no
reserve, new animals, independent replication or progress claim.

## Data

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA
NCEI. The two [#2331 test files](../forecast/forecast.py), @lemonleks
and @abarsegov, as used by @lari4 in [#5622](../near-follower/README.md).
At 7c3fa798c083ac31a72abbe86505265e0ee5d7d3, verify SHA-256.

- 2017-2018.csv.gz `06729f80ef6c5dec3c45b8c0662bc87da3d5834e38755fcf4b3bafbe293b8acf`
- 2019-2020.csv.gz `b9ca061b65d40da193212dc7abe95c4c900007457bc58af1634baa7b7b4d91be`

Keep the printed layout, orientation and range despite
[known faults](../../tools/known-faults.md) including leaning
recorders, range processing, species and local track numbers.
No joining tracks across runs. Relative angles at the same
recorder need no compass. Same-minute positions need not represent
the same second. No source identification, vertical coordinate,
arrival, transmission or hearing inference.

## Calculation

1. Within recording, track and minutes 0…29 use presence of side,
   bearing and horizontal range. Cut angles spanning over 180° at
   the largest circular gap. At integer m require at least one
   available minute from m−2,m−1 for each track, at least one
   target minute from m+1,m+2 and track median bearings at least
   15° apart on the circle. Require 3,353 total forecast rows and
   539 on 22 recorder-days in 51 recordings where the companion's
   past mean range to the recorder is under 1,200 m. Stop otherwise.
   The latter set is fixed throughout. Weight rows equally first.
   Then give each the reciprocal of the companion count before
   selection at that target and m, normalized to sum to one within
   each retained recording, as in #5622.
2. On every row compare target and companion positions on common
   available past minutes. A row is close if at least one such
   horizontal separation is strictly under 1,200 m. Tabulate
   close versus selected and the no-common-minute count. Also use
   separately averaged past Cartesian positions per track to check
   the published 565 count and compare overlaps. Disclose any
   discrepancy without switching the primary metric.
3. For the main scenario independently allow every printed range
   times [.8,1.25] and bearing ±5°. These are stress settings,
   motivated by the [#3512](../../discoveries/two-landers.md)
   aggregate planning range and a third of the 15° separation
   gate, without assuming error rates. Take the best and worst
   possible distance that minute. Use circular angle extremes,
   then minimize over two radial intervals by testing edges and
   perpendicular feet, maximize over corners. Verify with a
   second one-dimensional minimization to .001 m. Let every row
   choose independently even on reused minutes.
4. Lower count requires a common minute assured close. Upper
   count takes any possible common close minute plus every row
   with no common minute. This bounds the recorded-minute question
   with unknowns included, not what happened between measurements.
   Compare printed positions, common scale factors .8 and 1.25
   without angle change, and the wider independent [.5,2] with
   ±10°. Report by season, dropping one recorder-day at a time,
   and repeat with both cuts at 1,000 m on the 341 selected rows.
   No p-value, response inference or change to calibration.

Replay `python3 -I experiments/near-to-whom/analysis.py`
with Python 3.12, NumPy and SciPy. Future tests of a distance-limited
effect should localize the pair as well as calibrating the sensor.
