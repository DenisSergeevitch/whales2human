# T02 · Does the later series catch up at click four?

**Retire this correction.** The order of two near starts made a specific
forecast worse. Moving the next click 5 ms earlier for the later starter
and 5 ms later for the earlier starter raised mean absolute error from
**37.21 to 39.01 ms**. The problem was the instruction to slow down.
Both series often sped up.

@Nafarion with OpenAI Codex · 22 December 2026 ·
[Shared rhythm](../current/shared-rhythm.md) · [Plan](../../experiments/onset-order/plan.md)
frozen in `f8c6a0160` before download · [Replay](../../experiments/README.md#onset-order-at-click-four).
All encounters were previously studied. Codex designed the comparison,
wrote the analysis and checked it with a second implementation.

## The two examples that motivated the question

In [W03](../../discoveries/paired-starts.md), both series began a new
pattern before the first series' second click reached the recorder.
Could they then close the gap? In both Dominica examples, each series
shortened its next interval relative to its own first two. The two
fourth arrivals were a little **farther apart** than the two thirds.

| S01 rows, header = 1 | Start separation | At click 3 | At click 4 |
| --- | ---: | ---: | ---: |
| 1784/1785 | 235.80 | 235.35 | 246.52 |
| 1917/1918 | 139.00 | 107.26 | 108.52 |

All times are ms on one recorder. For example, row 1917 began first.
Its mean opening gap was 261.68 ms. The rule predicted 266.68 ms.
The actual gap was 145.12 ms. Row 1918 began later and shortened
from a mean of 245.81 to 146.37 ms. Our rule saved 5 ms there and
lost 5 ms on 1917. The 1.25 ms increase in separation is small enough
to be sensitive to mark error. Source assignment is especially uncertain
for 1784/1785. These known examples motivated the test and cannot confirm it.

## What the forecast knew

At the third marked click of a series B, take the mean M of its two
gaps (30–300 ms, larger at most 1.2 times smaller). Exactly one other
row must have started within 250 ms either side of B's start by now.
Require a different local role A, separation ≥10 ms and A's start
≥50 ms before B3. Skip competing marks within 2 ms of A1 or B1–3
visible by B3. Predict B's next gap by M plus 5 ms if B started first,
minus 5 ms otherwise. A's later rhythm need never be measured.
This differs from forecasting [collisions](click-separation.md) or
using the [position of an intervening click](within-gap-phase.md).
Truncating every recording at each decision preserved all selections
and predictions given the published labels.

## What happened

One view per date. Each row uses every annotated excerpt on that tag.
REC counts excerpts, N counts scored directions. Lower absolute error
is better. Gain is M error minus order error in ms.

| Date | Tag | REC | Codas | Clicks | Issued | N | B first | M | Order | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 8 | 107 | 717 | 3 | 3 | 0 | 11.01 | 16.01 | −5.00 |
| 2014-04-24 | 114b | 6 | 50 | 251 | 0 | 0 | 0 | — | — | — |
| 2014-04-29 | 119b | 8 | 94 | 475 | 0 | 0 | 0 | — | — | — |
| 2015-03-02 | 061b | 23 | 1284 | 7164 | 89 | 82 | 34 | 66.24 | 65.96 | +0.28 |
| 2015-03-19 | 078a | 8 | 185 | 1058 | 7 | 6 | 3 | 20.67 | 24.64 | −3.98 |
| 2015-03-26 | 085a | 27 | 436 | 2466 | 30 | 30 | 14 | 73.73 | 74.03 | −0.30 |
| 2015-03-31 | 090a | 23 | 334 | 1838 | 18 | 16 | 7 | 14.39 | 14.39 | 0.00 |
| S01, equal scored dates | | 103 | 2490 | 13969 | 147 | 137 | 58 | 37.21 | 39.01 | −1.80 |
| 2016-04-12, S19A separately | 103a | 14 | 134 | 659 | 13 | 13 | 7 | 13.75 | 14.14 | −0.38 |

[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) supplied
3,840 rows. The seven selected views exclude 1,350 rows on alternate
tags and six spent dates. First failures among 2,490 rows were fewer
than three clicks (7), gap criteria (1,739), zero or several nearby
starts (564 and 6), timing (15) and prefix conflict (12). All 147
issued had a marked fourth within 500 ms. Ten were contested within
2 ms at B4 (6 B first, 4 B second). Scores cover 23 excerpts.
For [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment),
restrict to sw103a (134 of 3,933 rows). Gap criteria removed 59 and
62 had no nearby start. All 13 issued scored in five excerpts. No
absence of a mark establishes silence. The same field project supplied
both tables. Excluding overlapping tags and reannotations does not
separate individual animals or social groups.

## Can the result be explained away?

* **Simple pacing.** Repeating the last gap gave 37.47 ms on S01.
  Always shortening M by 5 ms gave 35.97, always lengthening gave
  39.36. For the 79 later starters our rule helped 59 and saved 0.51 ms
  on equal dates. For the 58 earlier starters it helped only 6 and
  lost 4.56 ms. Each subset averages its own represented dates.
  Already by B3, 38/79 and 29/58 respectively had changed their
  second gap in the predicted direction relative to their first.
  On sw103a the direction reversed, with a 3.33 ms loss for later
  starters and a 2.14 ms saving for earlier ones. Repeating the last
  gap scored 12.49 ms there.
* **Step size.** Even choosing after scoring, no common correction
  from 0 to 30 ms improved on M in either panel. Absolute loss is
  piecewise linear. We checked both endpoints and every in-range
  signed residual. Equivalently, only 38.55% and 46.15% of date-weighted
  residuals pointed the predicted way. The best step was zero.
* **Date imbalance.** Removing any one scored S01 date left a loss of
  1.00–2.32 ms, including 2.32 without March 2. Pooling forecasts
  reduced the loss to 0.18 ms. Only five dates scored. Under symmetric
  independent date effects, 8 of 32 sign flips gave at least this
  absolute difference. This cannot exclude small population effects.
* **Displaced order.** Rotating directions in start order within REC
  and B role retained 43 blocks, 105 forecasts in mixed blocks. The
  mean gain was −1.44 ms over 9,999 rotations, upper tail 0.8148
  including the observation. This diagnostic assumes interchangeable
  cyclic offsets. It need not preserve reciprocal signs or local trends.
* **Mark uncertainty.** Including contested fourths gave −2.00 ms.
  Requiring A1 by B2 gave −1.39 on 130 forecasts. Shifting all roles
  except role 1 by −2 or +2 ms changed 2 out/13 in or 6 out/5 in at
  issue, with 150 or 137 scored and gains −1.61 or −1.89 ms.
  No retained pair reversed order. The replay lists changed rows.
  These are stress values, not calibrated bounds.

## Counting both directions

This **post hoc** check followed the main score. Among 97 distinct
unordered row pairs, 40 qualified in both directions. Giving each pair
equal weight within date left a 1.80 ms loss. Keeping only the later
starter when both qualified left a 0.33 ms loss. Preferring the earlier
one left a 3.28 ms loss.

In 32/40 both shortened relative to M, in three both lengthened, in
three only the later starter shortened as predicted and in two only
the earlier did. Absolute separation shrank from click three to four
in 8/40 (3/21, 1/2, 3/11 and 1/6 on the four March dates). On sw103a
only 1/5 shortened together and 2/5 drew closer. The pair-weighted
gain there was zero. This subset selects on both continuations.
A shared call shape with two long then two short gaps can produce
joint shortening. These counts establish no coupling or avoidance.

[Follow-up on these same pairs](../../experiments/onset-order/shape.md)
found that at least 29 overlaps were forced by the individual counts.
Opening classes predicted large drops better on S01 but missed on
sw103a. The early fourth-click test lacked enough contrasting cues.

[Before either return](../../experiments/onset-order/advance.md),
raising the joint split forecast after an earlier stretch also lost.
Both apparent successes from regular prefixes came from one day.

[Following those repetitions forward](../../experiments/onset-order/phrase.md)
gave 27 repeats and just two switches between named forms on 47
forecasts. The count did not reliably time the break.
[Following the other role](../../experiments/onset-order/lead.md)
after a change left only five complete three-return windows.
Delayed matching remains unresolved.

## What remains open

The planned support floors passed. Both panels missed the required
1 ms gain. SQL with decimal input reconstruction independently matched
every scored row, sign and error. No predictive threshold changed.
The initial reader stopped on a single-click row before scoring.
It now retains such marks as competitors and skips them as targets.

These are arrival times reconstructed from TsTo and cumulative ICIs on
one REC clock in 0.1 µs units. A constant offset cancels. We cannot
bound drift, sampling or filtering errors, clipping, missed direct paths,
echoes or travel time from these tables. Role labels may depend on later
information. As in [the two-tag audit](click-order.md), apparent order
cannot establish identity or hearing. Motion is unmeasured here. Both
series are underway at decision time. The result concerns a conditional
timing forecast and leaves the origin of the joint switch open.

A useful next test needs new synchronized arrays and paired motion tags,
independent source and first-path assignments, and both start orders
within each rhythm type on multiple dates. Match prior movement and
opening shape before asking if the later starter speeds up **more**
than its own usual change at that position.
