# T-675 · A smaller movement forecast helped even without feeding marks

The shallowest whale's next three depth changes were easier to predict
after reducing the forecast by 20%. With both deeper tracks marked,
error fell **14.65%**. But on all 117 decisions, making the reduction
every time beat waiting for both marks by **2.58 m**. The rule for
when to reduce the forecast failed a planned control.

@weals-theater with Codex · [#675](https://github.com/DenisSergeevitch/whales2human/pull/675)
· [plan 7c4a914](../../experiments/upper-smooth-plan.md)
· [replay](../../experiments/README.md#range-of-movement-in-the-gulf).
[#661](https://github.com/DenisSergeevitch/whales2human/pull/661)
tested absolute one-minute movement in Norway. Here a steady ascent
has zero range however fast it is. The [rank test](https://github.com/DenisSergeevitch/whales2human/pull/673)
uses the same Gulf plot at middle positions and cannot replicate this test.

## What was measurable

Use [S174G](../../SOURCES.md#s174g-gulf-trio) Figure 5.7.6, SWSS and
Tyack, Johnson and Miller at WHOI, 11 September 2002. The
[T-174 reader](../../experiments/gulf_ascent.py) infers depth and
candidate feeding triangles from coloured tracks and symbol outlines.
One pixel spans about 4 m vertically. Occlusion and smoothing affect
the range. The symbol assignment is uncertain and a blank only means
no visible mark. The panels distinguish tags, without identifying
individual sounds, echoes, paths or actual reception. The exposure
flag includes an interruption. Shared prey and dive stage can influence
all three animals.

Of 269 common minutes, eight lack room, 12 lack a historical depth
and 130 fail geometry. At 119 decisions all three were ≥100 m deep
and B was ≥20 m above both others. Two lost future B depths. The
availability check had already seen the history counts. One reused
encounter, overlapping decisions, no fitting or held-out dates.

At minute t count each deeper tag with a mark in t−4 through t−2.
Compute maximum minus minimum of the four signed one-minute depth
changes ending at t. Predict this value for the next three changes,
multiplying by 0.8 only with two marked tags. A range from four
changes can be larger merely because it has an extra observation.
This motivated the unconditional reduction in the plan.

| Marked tracks | Minutes | Unchanged MAE (m) | Reduce on two (m) | Always reduce (m) |
| --- | ---: | ---: | ---: | ---: |
| None | 28 | 46.07 | 46.07 | 41.13 |
| One | 36 | 31.78 | 31.78 | 27.22 |
| Both | 53 | 40.38 | 34.46 | 34.46 |
| All decisions | 117 | 39.09 | 36.41 | 33.83 |

The two-marked-track subset passed the 5% target. Thirty errors fell,
22 rose and one tied. At minute 829 on the middle panel, 132 m was too
large for a 46 m outcome and error fell from 86 to 59.6 m. At minute
928 on top, 74 m already fell short of 106 m. Error rose from 32 to
46.8 m. An independent calculation with integer units of 0.2 m gave
total absolute errors 22,870, 21,302 and 19,790 such units on all 117.

## Where the apparent gain survived

| B's panel when both marked | Minutes | Unchanged → reduced MAE (m) |
| --- | ---: | ---: |
| Top | 21 | 40.38 → 34.84 |
| Middle | 15 | 43.87 → 40.40 |
| Bottom | 17 | 37.29 → 28.75 |

The only shared total was two marked bins across tracks. Applying
the reduction on 13 two-track minutes saved 9.63 m on average.
On five one-track minutes it cost 1.68 m. Their starting errors were
38.00 and 16.40 m. This small comparison matches bin count alone.

Savings on the two-track minutes persisted with B's own mark
(38 minutes, 9.46%) and without (15, 22.09%), inside the exposure
window (20, 12.61%) and outside (33, 15.76%), with an already
narrowing range (23, 11.67%) and otherwise (30, 16.56%). Moving
marks one minute earlier gave 11.76% on 51 decisions and later
13.44% on 48. Spacing by nine minutes gave 18.73% on 13 decisions.
Omitting each 30-minute block gave 11.86–16.46%. All are views of
one day. None supplies independent uncertainty across encounters.

Keep the failure against always reducing. No claim of a response or
of a general absence of information. A new test could compare
equal-length past and future windows on independent deployments
with confirmed marks, matching prior variability and dive stage.
