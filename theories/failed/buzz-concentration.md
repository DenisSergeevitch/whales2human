# Does one whale's burst of clicks predict how hard another moves?

[T-646](https://github.com/DenisSergeevitch/whales2human/pull/646) · @ormeilu with Codex · exploratory · [Replay](../../experiments/README.md#buzz-concentration)

**Retire this forecast.** Packing clicks unevenly into a feeding buzz
on one whale did not help predict movement during another whale's
next sampled pursuit. Error rose **2.9% and 3.6%** on the two test
deployments. The new forecast improved 80 of 205 individual predictions.
A simpler forecast using the two animals' recent behavior beat both
the new rule and repeating the second animal's previous effort.

## What was known at the first click?

We used [Isojunno and Miller's audited buzzes and half-second detections](../../SOURCES.md#s101b-buzz-tables)
from Norway. At B's marked onset predict log RMS overall dynamic body
acceleration over that buzz, a movement proxy. The question is conditional
on a pursuit starting. These labels cannot identify when B decided to
pursue prey, and an unmarked interval need not be quiet.

P is B's immediately preceding buzz. A is the latest completed buzz on
a different tag with a 30–600 s lead. The forecast knows both earlier
movements, depth, timing and click activity, including peak rate, peak
count and A's mean rate. Add one quantity, the variance of A's rates
divided by their mean square. This equals zero for constant rates and
0.5 for equal numbers of zero and equally fast bins. It ignores order.
[T-101](pursuit-rate.md) tested peak height and [T-119](buzz-peaks.md)
counted peaks. [#377](https://github.com/DenisSergeevitch/whales2human/pull/377)
and [#440](https://github.com/DenisSergeevitch/whales2human/pull/440)
tested the order of rates on the same recordings.

The [plan](https://github.com/ormeilu/whales2human/commit/7dab41afe3f5fa8ba20465bdee858c04d707fcb4)
required a positive slope and at least 2% lower error on each test date.
Using 275 training pursuits from the 2005 trio, the fitted slope was
**−0.30518** log units per unit concentration. Even the direction was
wrong. Training error fell from 0.117008 to 0.116876. We kept the
[scorer](https://github.com/ormeilu/whales2human/commit/4b38b19e38e8a647959d12f94d32ebeeb6357d67)
fixed for both 2017 pairs.

## Results and misses

Mean squared log errors. Each row for a date includes both directions
through the following UTC morning. B names the recipient tag.

| Deployment and B | Forecasts | Distinct A buzzes | Repeat P | Context | Add concentration | Improved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| July 1 | 76 | 36 | .405501 | .372764 | .383661 | 21 |
| 182a | 42 | 19 | .531024 | .478642 | .492718 | 12 |
| 182b | 34 | 17 | .250443 | .241974 | .248943 | 9 |
| July 5 | 129 | 51 | .308261 | .269199 | .278898 | 59 |
| 186a | 38 | 22 | .422560 | .407924 | .404469 | 22 |
| 186b | 91 | 29 | .260532 | .211270 | .226462 | 37 |
| Equal dates | | | .356881 | .320982 | .331280 | |

- B `sw17_182b_35` followed A `sw17_182a_44` by 222.5 s.
  Adding the cue lowered the forecast from 0.561 to 0.509. B reached 1.289.
- B `sw17_186b_233` reached 1.798. A `sw17_186a_163` pulled the
  forecast down from 0.506 to 0.426. For `sw17_186b_134`, the same
  direction helped, 0.638 to 0.519 against 0.017.

**How much independent information?** There are just two test deployments.
Within each sender tag we rotated concentration among ordered distinct
buzzes, keeping repeated uses together. **711/999** shifts did at least
as well by equal-date error. This measures timing specificity under
these shifts. It gives no population interval. Omitting each of 9 and
12 occupied UTC hours in turn left excess error between .00913 and
.01268 on July 1 and between .00479 and .01242 on July 5.

| Check | July 1 n, context → cue | July 5 n, context → cue |
| --- | --- | --- |
| Exclude experimental runs | 75, .36091 → .37166 | 129, .26920 → .27890 |
| Move A 10 s earlier and reselect | 78, .36837 → .37943 | 131, .27812 → .28640 |
| Move A 10 s later and reselect | 72, .35949 → .36991 | 131, .26881 → .28050 |
| First B per A | 36, .37808 → .38961 | 51, .35387 → .35208 |
| A finished after P ended | 21, .43217 → .44202 | 26, .39990 → .39018 |
| No reuse across roles, earliest first | 23, .37625 → .38728 | 28, .28229 → .28694 |
| No reuse across roles, latest first | 24, .34238 → .36238 | 30, .11628 → .11731 |

The last two rows are a [post hoc check](https://github.com/ormeilu/whales2human/commit/c5e6f00abf276c864d503f0caeb7caf4a28e83f5)
of the small July 5 first-use gain. Keep a triple only if none of its
three buzzes has been used in any role. Neither order retains that gain.
Greedy subsets are still correlated within deployments.

A finished before P even began on **52/76** and **103/129** trials.
B's previous effort may already contain part of a response. Conversely
B may already be pursuing the same prey layer. The after-P restriction
helped on July 5 alone. These trials cannot isolate an immediate response.

## Counting and timing

First applicable exclusion. Every onset is counted including those outside
the common spans. Neither ties, early history outside the span, incomplete
A bins nor missing B follow-up removed further cases.

| Group | Starts | Outside | No recent P | No A | P or A incomplete or unclassified | Scored | Distinct A | Full bins on those A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005 | 586 | 107 | 38 | 138 | 28 | 275 | 111 | 2,831 |
| July 1 | 230 | 64 | 43 | 45 | 2 | 76 | 36 | 884 |
| July 5 | 466 | 63 | 29 | 192 | 53 | 129 | 51 | 1,884 |

[Teloni et al.](../../SOURCES.md#s95t-norway-deployment-clocks) and
[Lam et al.](../../SOURCES.md#s101t-paired-tag-times) document deployments
and runs. Use [T-236 spans](mid-buzz.md) and T-119 recording origins.
Rechecking [Isojunno's minute archive](../../SOURCES.md#s148m-norwegian-minute-records)
matched counts for 1,220/1,220 starts with known coverage. This checks
clock convention only. The 30 s minimum lead buffers unknown travel
times. Neither direct paths nor reception are measured. We rely on
the source team's wearer audits. Missed detections, echoes and other
whales could change the measured concentration.

Codex independently read both CSVs with decimal times, reconstructed
triples, calculated variance directly and used augmented least squares.
The first check missed four exclusions because classified inputs can lack
peak measurements, for example P `sw17_186a_160`. Applying the planned
completeness requirement matched all 480 triples, bin counts, forecasts
and squared errors within 2 × 10⁻¹⁰. The scorer was unchanged. This
checks arithmetic on the same recordings.

**Next test.** On new pairs with measured arrivals, predict B's acceleration
from before A's buzz through a fixed window after arrival, including times
when B never initiates a pursuit. Measure prey depth independently.
