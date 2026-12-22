# T-209 · Does a sharp fourth click make the other voice wait?

**The fourth click told us more about the caller’s own ending than about
the other voice’s next start.** On the early dates, the caller reached
seven clicks in 12 of 27 sharp openings and 4 of 158 mild ones. Moving
the sharp labels among nearby calls usually erased part of this contrast.
The same move preserved nearly all the apparent benefit for predicting
the other voice’s return. On the two May dates, every possible rotation
did at least as well for returns as the actual pairing.

Retire the 100 ms delay rule. This exploratory test leaves
[W04](../../discoveries/fourth-click.md) unchanged. It reuses encounters,
and the labels alone cannot establish that a whale heard or acted on a cue.

## Give both openings the same clock

A coda is a short series of clicks. Call its source A. After two gaps
of at least 220 ms, take a third gap of 15 to under 160 ms. As in W04,
an acceleration is **sharp** if this gap is less than one third of the
average of the first two. Otherwise it is mild.

Start the stopwatch **160 ms after A’s third click**. By then we can
classify both kinds of opening. Starting at click four would give a
sharp opening an artificial head start. Ignore all subsequent A clicks
in the forecast. B is the most recent opposite role in the past eight
seconds. Predict the wait to its next marked start, conditional on one
within the next eight seconds. A missing annotation tells us nothing
about silence. B can still be making its previous coda.

History predicts the median wait among 15 similar mild openings on other
training dates. Match on B’s recent start, last click, prior period and
wearer status, activity of B and others and A’s first two gaps. After a
sharp opening, **add 100 ms** to allow room for extra clicks. Cap at
eight seconds. Both forecasts use exactly the same opportunities.
[Plan](../../experiments/fourth-return-plan.md) ·
[Replay and misses](../../experiments/README.md#fourth-click-and-the-other-voice).

## What looked promising

Mean absolute wait error in milliseconds on sharp openings. Each date
with a sharp return gets equal weight. The two count columns check
whether A’s own annotation reached seven on the same scored sample.
Hold out each whole development date in turn, then use development only
for both May dates.

| Date | A ≥7 sharp | A ≥7 mild | History | Delay | Delay wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 1/1 | — | 3549.3 | 3449.3 | 1/1 |
| 2014-04-24 | — | — | — | — | — |
| 2014-04-29 | — | 0/2 | — | — | — |
| 2015-03-02 | 6/18 | 0/105 | 1516.3 | 1474.5 | 13/18 |
| 2015-03-19 | 1/1 | 1/12 | 1508.4 | 1608.4 | 0/1 |
| 2015-03-26 | 2/5 | 2/36 | 720.3 | 660.3 | 4/5 |
| 2015-03-31 | 2/2 | 1/3 | 879.3 | 779.3 | 2/2 |
| **[Development](../../SOURCES.md#s01-dominica-dialogues)** | **12/27** | **4/158** | **1634.7** | **1594.4** | **20/27** |
| 2018-05-20 | 1/1 | 0/20 | 1194.6 | 1094.6 | 1/1 |
| 2018-05-23 | 3/6 | 0/1 | 500.0 | 524.3 | 2/6 |
| **[May](../../SOURCES.md#s04-may-recordings)** | **4/7** | **0/21** | **847.3** | **809.5** | **3/7** |

Both splits cleared the planned coverage and 20 ms improvement floors.
But the May saving depends on one case. Omit one contributing date at
a time and savings range from +25.45 to +75.45 ms in development and
−24.32 to +100 ms in May. Flipping the sign of each day’s saving in
all combinations yielded at least the observed mean in 6/32 and 2/4.
These are sensitivity checks on few dates. Giving mild openings the
same delay cost 11.98 ms in development and saved 26.81 ms in May.

## Did we need the right call?

Rotate the sharp labels in decision order within each recording and
ordered pair of roles. Keep the forecasts from history and the actual
returns fixed. This preserves each group’s sharp count and circular
order, but can disrupt associations with history too. Only 17 of 27
early sharp positions in 11 groups and six of seven May positions in
one group can change. Constant groups cannot distinguish the explanations.

| Comparison | Actual | Mean over all rotations | Fraction tying or beating actual |
| --- | ---: | ---: | ---: |
| Development, B time saved | 40.36 ms | 39.60 ms | 36.95% |
| Development, A reaches seven | 12 | 8.96 | 0.26% |
| May, B time saved | 37.84 ms | 46.72 ms | 100% |
| May, A reaches seven | 4 | 3.57 | 57.14% |

The planned 999 random shifts gave mean savings of 39.07 and 47.03 ms.
In development 357 shifts did at least as well as the actual pairing,
and in May all 999 did. Adding one to numerator and denominator gives
.358 and 1.000, missing the required .05 on both splits. The caller
rotation comparison was added
[after development and before May](https://github.com/Waland2/whales2human/blob/31385f470c08fab2824c818d8ca964d33601bc9f/experiments/fourth-return-plan.md#diagnostic-after-development-before-may).
The corresponding tails were .001 and .563. The table checks these
simulations by counting all shifts, combining counts of equal score
changes across groups. These fractions describe only the control.
Remove March 2 from training and
scoring and the nine remaining sharp cases save 40 ms, with an exact
return tail of .429. The caller count falls to six against 5.33 expected
(tail .333). The caller contrast here depends heavily on that day.

**Why even changing the delay cannot rescue May.** In the only mixed
group, `sw143a_Coda_7`, the lone mild opening (row 3) preceded a wait
959.883 ms longer than predicted. Any delay up to 300 ms helps there
by its full amount. Shifting a sharp flag onto that position replaces
a saving that can be at most that large. At 100 ms, three of the seven
placements including the original tie and four do better. Thus **no
common delay from 0 to 300 ms beats the mean shifted saving** on these
May cases. This is a limitation of the comparison as well as a failure
of the rule.

With hindsight a 300 ms delay saves 115.40 and 90.34 ms against history
alone. The maximum *extra* saving over the mean rotation at the same
delay is 28.00 ms in development and zero in May. Each position gets
its group’s sharp fraction under rotation. Between exact hits and the
eight-second cap points, each error and hence their weighted difference
is linear. Checking those points and the endpoints suffices. No new
forecast was selected.

## What the voices were already doing

- B had started its prior call during A’s opening by the decision in
  nine early cases. Delaying won all nine, versus 11/18 when B started
  before A. The single such May overlap lost. In a retrospective check,
  B’s prior call had a mark **after** the decision in 16 early cases
  (15 wins). Without those, the delay won 5/11 and cost 5.27 ms. This
  distinction uses later marks and cannot select a forecast in real time.
- In `sw140b_Coda_11`, B row 33 **started before** A row 32. Use
  timestamps to sort the sheet. B returned at row 34 after 4081.567 ms
  from the decision against 2886.986 ms predicted.
  This lone May 20 win still missed by over a second and its source
  comparison was ambiguous. In `sw143a_Coda_7`, B rows 43 and 45 around
  A row 44 passed the waveform screen. B returned in 2332.800 ms.
  The delay increased error from 287.283 to 387.283 ms. Rows 50/51/52
  passed and went the other way, reducing error by 100 ms.
- With B marked wearer, the delay won 8/10 in development and 1/1 in
  May. All 34 sharp returns followed A4 by at least 100 ms on the
  recorder. That margin cannot resolve echoes, distance, when a direct
  arrival reached B or whether B had already prepared to start.

## Which marks count?

[Sharma et al., Project CETI and the Dominica Sperm Whale Project](../../SOURCES.md#s01-dominica-dialogues)
supplied the early dialogues. Exclude 810 rows on six spent dates and
540 alternate views. Screen duplicate wearer claims on **all** development
tags as in [#5](latest-gap.md#checking-both-tags) before retaining one
view per date (90 flagged rows across views). For
[Gubnitsky et al.](../../SOURCES.md#s04-may-recordings) exclude 88 rows
on the alternate May tag, 243 without roles and 116 in two disputed
sheets. The remaining 103 early recordings and 13 May sheets contain
2,490 and 311 calls (13,969 and 1,774 clicks).

| First applicable step | Early all | Of which sharp | May all | Of which sharp |
| --- | ---: | ---: | ---: | ---: |
| W04 opening | 407 | 63 | 40 | 10 |
| No recent opposite role | 112 | 18 | 5 | 0 |
| Disputed or colliding cue/history | 54 | 7 | 0 | 0 |
| Already forecasting from this B start | 18 | 4 | 2 | 0 |
| Missing / beyond eight seconds | 10 / 24 | 4 / 3 | 4 / 1 | 2 / 1 |
| Disputed or colliding target | 4 | 0 | 0 | 0 |
| Scored | 185 | 27 | 28 | 7 |

Keep the first qualifying decision for each latest B start. Never skip
a bad target to find a better one. No forecast lacked training support.
The sharp triples share calls, using 72 distinct early calls in 12
recordings and 18 May calls in two sheets. We use original marks even
for W04’s disputed row 110. Dropping its triple after scoring leaves
19/26 wins and 39.68 ms saved. The parent’s reconstruction and different
selection make this a separate count.

One role must be the annotated wearer. The [S01 team](https://pmc.ncbi.nlm.nih.gov/articles/PMC11076547/)
used acoustic features including arrival angle and pulse spacing for
attribution. Follow the exact local B label within an early recording.
The [2018 detector-assisted annotations](https://pmc.ncbi.nlm.nih.gov/articles/PMC11997145/)
give us only a binary focal field here. May pools other sources, so a nominal return
can be a different whale. Reject another series marked within 2 ms of
A1–4 or either B start. Duplicate and collision checks are retrospective
quality screens. Rounding to microseconds gives no guarantee about
measurement accuracy. Onset and first two gaps within 1 ms on the same tag gave
unique matching focal status in [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment)
for all three calls in 27/27 sharp and 156/158 mild cases. These are
the same recordings. Two mild triples lacked a unique match.

The [#88 screen](../../experiments/third_click_transfer.py) compares
the first two pulses of each call. Require within-call correlation
≥.5 and similarity between B calls exceeding both cross-role comparisons
by ≥.10. Two sharp triples passed (one win, one loss, zero net saving),
three had weak pulses and two were ambiguous. Four mild triples passed.
Neither check certifies identity. No score was filtered by these audits.

**Independent calculation.** A separate event-by-event reconstruction
from the CSV and worksheets with integer times and array distances
matched all 213 triples, classes, seven-click outcomes, forecasts and
errors. A separate count with rational weights agreed on the rotation
fractions. This checks arithmetic on the same observations. A fresh
clone and environment reproduced the detailed output byte for byte. See the
[plan and decision record](../../experiments/fourth-return-plan.md)
and [PR #209](https://github.com/DenisSergeevitch/whales2human/pull/209).

**Next test.** Use new synchronized tags with independently located
sources and both sharp and mild openings within each direction on
several days. Mark B’s ongoing activity blind to A’s acceleration.
Compare returns at the same stage of B’s call and check arrival times
at B before interpreting any delay.
