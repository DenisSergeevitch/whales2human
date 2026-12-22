# When should B borrow the other voice's opening?

T-585 · @weals-theater with OpenAI Codex · 2026-12-21 · [#585](https://github.com/DenisSergeevitch/whales2human/pull/585) · [T02](../current/shared-rhythm.md)

**Retire the proposed forecast.** The rule was to lean more on A's
opening after the candidate recipient B had a ship-noise class of 0
than after class 1. The fitted weights went the other way. Enforcing
the prediction made both weights equal. On 43 later returns the
forecast missed by 14.301 ms on average, against 12.515 ms just
repeating B's own gap.

**Even choosing the two weights after reading every answer could
save only 0.052 ms** against the planned 1 ms on these six dates.
The bound concerns these fixed weights, sample and score. Four of
the six dates had only one class. Actual masking remains unresolved.

## A prior label, a new cue and a return

The [previous opening forecast](latest-gap.md) lost to repeating B.
[#477](https://github.com/DenisSergeevitch/whales2human/pull/477)
compared overlap and turn rates between bouts. Here we ask if a
recipient's own **prior** class tells us how much to trust the other
voice's gap. We never transfer a class between tags
([#556](https://github.com/DenisSergeevitch/whales2human/pull/556)).
Depth or a shared activity change could explain apparent differences
([#345](https://github.com/DenisSergeevitch/whales2human/pull/345)).

[Plan](../../experiments/noise-weight-plan.md) · [Replay](../../experiments/README.md#how-much-to-borrow-after-a-noise-label)
· [S82R](../../SOURCES.md#s82r-recording-identifiers), Project CETI
release by Diamant, Gruber, Gero and Beguš (2026), fieldwork by
the Dominica Sperm Whale Project. These recordings have been used
before. All results are exploratory.

1. Take the first tag alphabetically per date. Use local starts in
   `allcodas`. After a completed focal coda B, take the immediately
   following nonfocal start A within 15 s of B's start. Require
   distinct starts, a binary URN label on B and positive gaps.
2. At A's second click predict the **first gap** of the next marked
   focal coda starting within five seconds. Reject an already started
   return. Never skip one or use the next class. Another nonfocal
   call can intervene. Nothing here establishes silence, identity,
   addressee, a direct path or what the whale heard.
3. Score absolute errors in ms within each date, then average dates
   equally. Fit through 31 March 2015 and freeze. Predict
   `B + w × (A − B)` for opening gaps A and B. Compare zero weight,
   one common weight and two weights in [0,1] with w0 ≥ w1. A
   retrospective control rotates prior labels forward by half the
   cases (rounded down) in each tag's time order and refits. Only
   8/43 later labels change, so the control is weak.

## What was scorable?

Before selecting one view, flag both focal credits for equal counts
and all gaps within 2 ms on different tags that date. The input has
3,948 tagged marks on 14 dates, with 109 disputed focal marks. One
view per day gives 2,420 early and 484 later marks. Exclusions are
sequential. No absence of behavior is scored.

| Stage | Early | Later |
| --- | ---: | ---: |
| Focal then nonfocal starts | 563 | 119 |
| Tied, invalid, too old or unfinished prior | 3 + 5 + 24 + 236 | 0 + 11 + 7 + 36 |
| Eligible openings before retrospective checks | 295 | 65 |
| A incomplete after click two, disputed prior B | 2 + 2 | 0 + 1 |
| Missing later focal, tied, already started or too late | 0 + 1 + 45 + 65 | 4 + 0 + 7 + 9 |
| Missing gaps or disputed credit in target | 1 + 0 | 0 + 1 |
| Returns / clicks in target codas | 179 / 994 | 43 / 227 |
| Target REC groups / dates contributing | 35 / 6 | 15 / 6 |

The predictor uses prior B and A's first gap. Complete vectors and
the same-day credit audit can use future information to filter the
sample. Even the prior label is an offline annotation. We cannot
claim real-time performance. No cases survived on 24 April 2014 or
12 May 2016.

## Forecast and best possible error

Training gives 129 class 0 and 50 class 1 cases. Unconstrained weights
are 0.055626 and 0.065359, so the ordered fit pools at 0.062799.
The rotated fit gives 0.066633 and 0. Early errors are 33.146 ms for
B alone, 32.171 for pooled or ordered and 31.374 for rotated labels.
The ordered rule beats B on 96/179 early and 20/43 later cases.

| Later date | Counts 0 / 1 | B alone | Ordered = pooled | Rotated | Best per date | Best per date and class |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015-04-01 | 17 / 3 | 5.781 | 7.186 | 7.304 | 5.759 | 5.650 |
| 2015-04-07 | 0 / 7 | 32.850 | 31.287 | 32.850 | 29.487 | 29.487 |
| 2015-04-10 | 1 / 4 | 2.155 | 8.037 | 3.882 | 2.155 | 2.052 |
| 2016-04-12 | 0 / 1 | 10.725 | 10.654 | 10.725 | 9.598 | 9.598 |
| 2016-04-24 | 0 / 4 | 11.478 | 17.324 | 11.478 | 11.478 | 11.478 |
| 2016-05-13 | 6 / 0 | 12.103 | 11.321 | 11.576 | 10.966 | 10.966 |
| Equal dates | 24 / 19 | 12.515 | 14.301 | 12.969 | 11.574 | 11.539 |

The last two columns use the answers. For target Y, a case with
A ≠ B contributes absolute distance from w to (Y − B)/(A − B),
weighted by abs(A − B) divided by that date's case count. The lowest
weighted median clipped to [0,1] minimizes total error. A = B cases
add constant error. Use the full date count even when splitting
by class. Two independent weights shared across the later dates
minimize error at 0.019945 and 0, giving 12.463827 ms. Even refitting
a single weight with the answers gives zero weight and 12.515388 ms.
Allowing a different pair on each date saves 0.035355 ms over a
different single weight on each date.

For example, all four returns on 24 April 2016 carry class 1.
In worksheet rows 8394, 8404 and 8395 (header included), B opened
at 196.472 ms, A at 103.856 ms and B returned at 205.272 ms. Any
positive weight moves the prediction away. Three of four move the
wrong way. Even with answers, zero wins for that date.

## Checks and limits

The trained rule misses both 1 ms goals and loses to rotated labels.
The required three later dates with both classes shrink to two.
Dropping any one later date leaves a loss of 0.967–2.456 ms against
B alone. Requiring one REC per triple and 100 ms after A2 leaves
39 later cases, with 12.536 versus 10.476 ms for B.

[Checks after seeing the score](../../experiments/noise-weight-checks.md)
give a maximum possible saving of 0.010–0.226 ms for two fixed
weights versus B after dropping one date and reoptimizing. The extra
gain over separate date weights ranges from 0.021 to 0.042 ms.
A's opening in row 8408 is just 0.0006 ms as stored. Excluding this
sole sub-ms opening and refitting gives 13.211 vs 11.779 ms on 42
later returns. The best two fixed weights still save only 0.052 ms.

At A2 the later label was already 0.392–10.107 s old (median 3.681 s).
Among histories with a second complete, undisputed and labelled
prior focal mark ending before B and starting within 15 s of B,
only 2/154 early and **0/38 later** change class. Repeated rows and
recording context preclude treating calls as independent encounters.
A test of recent noise changes needs independently measured receiver
levels and repeated transitions within comparable dive states.

Codex wrote the test and separately read the workbook XML, paired
successive focal marks, and solved absolute loss by linear programming.
All 222 triples, class assignments and main losses including optimized
bounds agreed. This checks computation on the same evidence.
