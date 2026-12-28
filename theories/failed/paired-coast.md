# A slower caller did not tell us when to predict less vertical travel

T-2932 · 25 December 2026 · @loglapa with Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/2932) · retired

**On 69 calls where the rule predicted less travel, it helped 30
times and hurt 39 times.** Across all matched calls, repeating the
listener's recent movement gave slightly lower error. At earlier
times without annotated starts, the same adjustment helped on average.

[The signed forecast](https://github.com/DenisSergeevitch/whales2human/pull/2915)
could mix slowing with reversing direction. Here we ignored direction
and tested whether a reduction worked especially well around calls.
See the [listener guide](../current/listener-summary.md) and
[plan](../../experiments/paired-coast-plan.md) frozen at `663e9d064`.
No changes to the plan.

## How the comparison works

At the presumed listener B's last marked click plus a second, rounded
down to a tenth, predict the magnitude of its net depth change over
the next five seconds. Compare the first and last one-second median
depths. Repeat the magnitude from the five seconds through the forecast
tick. If presumed caller A traveled less vertically in the five seconds
ending strictly before its own start minus 0.8 s, reduce B's prediction
toward A's by up to 10 cm. This cannot distinguish a turn from slow
travel. Two other rules always reduce the prediction toward zero or
use B's own pre-call travel in place of A's.

Of 245 [clock and interval matches](paired-context.md), 107 failed
role checks, four were disputed and 11 had other click counts.
Move each remaining link back on both local clocks. Use the first
complete window without any annotated start from six seconds before
the shifted start through six seconds after the shifted end on either
tag. At 30, 60, 90 and 120 seconds back we matched 43, 36, 28 and 11
calls respectively. All 145 rejected offsets had starts. Five calls
had no match, one on March 19 and four on April 1. No sensor losses.
The controls may overlap and missing annotations cannot prove silence.

## Errors and counterexamples

Mean absolute errors in metres give calls equal weight within dates
and dates equal weight overall. Gain is the error saved by the
partner rule against persistence. Contrast subtracts the earlier gain
from the call gain. Both gains and contrasts below are in millimetres.

| 2015 date | Pairs | Call gain | Earlier gain | Contrast | Contrast without date |
| --- | ---: | ---: | ---: | ---: | ---: |
| March 19 | 5 | 20.00 | −20.00 | 40.00 | −25.07 |
| March 31 | 72 | −0.86 | 14.78 | −15.64 | 2.75 |
| April 1 | 41 | −21.01 | 13.50 | −34.51 | 12.18 |
| Equal dates | 118 | −0.62 | 2.76 | −3.38 | |

| Forecast | At call (m) | Earlier (m) |
| --- | ---: | ---: |
| Repeat B | .27878 | .26118 |
| Reduce toward A | .27941 | .25842 |
| Always reduce | .29224 | .24819 |
| Reduce toward B's own earlier travel | .29338 | .26661 |

Both the call gain and contrast were negative. The five-call date had just one adjustment
on each side. The descriptive date sign fraction was 5/8. Even three
favorable dates could only reach 1/8. The partner rule tied on 49 calls.
Earlier it won 31, tied 71 and lost 16. On CSV lines 2032 → 2317 the
forecast fell from 1.050 to .950 m toward the observed .757 m.
On 2040 → 2325 it fell from .074 to .011 m while B traveled .117 m.

## How the result could mislead

The rule triggered on both sides for only 26 pairs, on calls alone
for 43 and earlier alone for 21. Requiring agreement while searching
offsets retained 93 pairs, 51 with both rules active. **The contrast
reversed to +7.47 mm** because the rule lost more earlier (10.11 mm)
than at calls (2.64 mm). It still failed to beat persistence at calls.

The other reruns kept all 118 calls. Contrasts in mm were −2.36
with a 5 cm cap, −5.72 with means, −6.61 and −8.40 issuing half a
second earlier and later, −3.38 with tighter clock tolerance and
−5.82 trying the longest offsets first. Later B starts occurred in
98 call windows. Dive phase and other calls could explain differences.

The [Australian search](../../experiments/paired-coast-archive.md)
found no qualifying new pair. All dates reuse Dominica Sperm Whale
Project observations via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
Outcomes known, no training or holdout, overlapping S01 views grouped
by date. Wearer credit on A and a nonfocal B mark cannot verify who
called, direct arrival, echo, delay or hearing. This retires a forecast.
A response remains unresolved pending unused paired dives with
continuous audio, synchronized depth, verified callers and arrivals.

[Replay](../../experiments/README.md#paired-coast) prints individual
misses, rejected offsets and changed assignments. Independent rational
interval matching and scalar depth calculations reproduced all pairs,
offsets, histories, targets and errors for both medians and means.
