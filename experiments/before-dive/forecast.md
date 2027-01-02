# Is an average movement gap useful on a held-out day?

[Follow-up plan](forecast-plan.md) · [Code](forecast.py) ·
[Output](forecast.txt) · [Subsequent check plan](support-plan.md) ·
[Recheck](support.py) · [Recheck output](support.txt)

**No general gain from this rule was shown.** With recent motion
included in matching, the coda correction slightly increased mean
squared error. The competing result on a subset with within-tag
comparisons is worth testing on fresh days.

## Why ask again?

The first [comparison](comparison.md) found a larger gap when
matching earlier, while missing the planned size. Shifting every
forecast by the average gap on the same calls would necessarily
reduce squared error on them. Would a shift estimated elsewhere
help? We chose this test **after** seeing both those results and
the original scores. A left-out day has no part in fitting its own
forecast. The rule itself was chosen with knowledge of these data.

## Which signal and which time?

Start afresh with eligible control and coda minutes. At minute a
match by dive phase, age, depth, preceding ship activity and the
sign of net movement over the preceding three minutes. Keep depth
coverage from a−30 through a+20. Require no accepted coda overlapping
the interval from a−30 up to but excluding a+1. Mark a trial if
a coda begins in the following minute, from a+1 up to but excluding
t=a+2. No coda duration or later phase enters that definition.
The cue is available for this retrospective calculation by onset
assignment. The tables cannot tell how soon a live detector could
recognize the onset. The outcome is net movement from t+6 to t+18.

The rebuilt set has 29 coda minutes on 16 tags and 15 days. One
target with its own day lacks sufficient matches under the early
direction rule. For each eligible target use the [cycle and day
weights](comparison.md#one-set-of-calls-two-forecasts) on other
days, requiring ten cycles on at least three days. A control
minute lacks the selected coda mark. There need not be silence.

## How to predict

1. Set aside the entire tag day. For every other day, predict its
   codas using matched controls from days **other than both days**.
   Average actual minus forecast at the supported training codas
   within their days and then equally across days. Learn just this
   one offset. At least eight training days must contribute. The
   primary fit had at least thirteen.
2. On each supported coda of the set-aside day, predict from matched
   controls on training days. Compare that forecast with the same
   value plus the offset. Use squared error, smaller is better.
   Average by day. If r is actual minus the first forecast and b
   the learned offset, gain equals 2b times mean r minus b squared
   within that day. Both calculations agree exactly.
3. Repeat with each of the 33 available days in turn removed from
   **every** training and evaluation. Shared targets, shared control
   days, possible repeat animals and overlapping windows preclude treating
   the predictions or these omissions as independent trials.

| Fit | Codas | Days | Days helped | Baseline error | Adjusted error | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Early, including three-minute direction | 28 | 14 | 7 | .206137 | .207247 | −.001110 |
| Earlier outcome, t−18 to t−6 | 28 | 14 | 6 | .032081 | .033330 | −.001249 |
| Early, without direction | 29 | 15 | 8 | .198150 | .183758 | +.014392 |
| At t, without direction | 29 | 15 | 7 | .193708 | .199233 | −.005525 |

**The forecast prediction failed.** The primary gain is negative
and spans −.009888 to +.014371 across the 33 omissions. Clipping
to the outcome range changes nothing. The comparison with earlier
movement is a diagnostic on a different outcome distribution.

## What counts against a simple negative reading?

Two checks in the forecast plan were outside the decision rule.

* **Without the direction match** the positive gain could partly
  reflect which days qualify. The subsequent [shared-sample
  check](support-plan.md) requires all three fits to use the same
  supported codas in training as well as testing. On 28 codas over
  14 days the gains are −.001110 with direction, +.006270 without,
  and −.012071 at t. Every range crosses zero on deleting days.
  More matching detail need not improve the forecast. Here the
  direction rule also had higher baseline error than either rival.
* **Where a comparison on the same tag exists**, an offset estimated
  from other days helps the forecast at 23 codas on 13 days, on
  average. Each is paired with matched unmarked moments of another
  cycle on that tag at least 54 minutes away. Score the same offset
  there as if a coda had been marked. The mean gain is +.025573 at
  the codas and −.027002 at these control moments. The difference
  favors the codas on 9 of 13 days. In a subsequent sensitivity
  check it remains positive after every single-day deletion with
  refitting, from +.020408 to +.075980.

The second check conditions on having a comparable cycle, possibly
later in the recording. It is not a prospective rule for deciding
when to add the offset. It also selects a different set of codas
from the primary test. A long record, a repeated phase or differences
in marking may select more predictable motion. A next test should
require a matched **earlier** cycle at the time of the decision on
new recordings. The present checks do not isolate an effect of the
sound or distinguish caller motion from that of a listener.
