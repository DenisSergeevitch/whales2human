# T02 · Does an earlier rhythm help after the other voice moves on?

**Repeating B's own gaps gave 25.47 ms error. Adding the latest A
opening gave 25.58 ms. Adding the older A opening at B's pace raised
that to 26.17 ms.** Reversing its gaps did worse. Retire these fixed
updates. Memory in identified whales remains an open question.

@Nafarion with OpenAI Codex · [#1240](https://github.com/DenisSergeevitch/whales2human/pull/1240)
· [Plan](../../experiments/older-rhythm/plan.md) at `b33008614`
· [Views, dates and credits](../../experiments/older-rhythm/sources.md)
· [Replay](../../experiments/README.md#older-rhythm).

## What is predicted?

[#1224](../../experiments/onset-order/lead.md) found five complete
three-return traces. Here we ask a different question at **each marked
B start**. Can we predict the next three gaps in that series? We can
use partial exchanges. We cannot infer whether B will start, or when.
[Latest gap](latest-gap.md) tested one gap. [#506](../current/rhythm-return.md)
tested a return to the same role's former pace. Here the older and
newer patterns come from the same **other** local label.

B's first mark sets time zero. Use the latest different label A within
eight seconds, its immediately preceding opening and B's immediately
preceding opening. All three must start in the last 16 seconds in this
excerpt, with four marks each before zero. The older A prefix must
finish before the newer A starts. Reject tied starts and competing
marks within 2 ms of a used click through zero. Hiding later marks
preserved every three-gap decision. Censor targets with fewer than
four marks or a conflict at any of the first four on the full clock.

The baseline repeats B's previous three gaps. Context gives 90% weight
to B and 10% to the latest A, scaled so its gaps sum to B's prior span.
Take another ten percentage points from B for each test. Apply the
specified operation to the older A, to the latest A again, or to an
older A from a circular shift within the same excerpt and directed
roles. The last column averages all offsets, including zero, keeping
B and the latest A fixed. A common repertoire can make a wrong pairing
look useful. No fitting.

## Seven development dates

Mean absolute error in milliseconds, averaging gaps, then returns
within day, then days equally. Lower is better. On Sharma et al.
[S01](../../SOURCES.md#s01-dominica-dialogues), 615 targets from 52
excerpts reuse 561 distinct older openings. 577 targets were in
blocks of at least two. Only two of seven dates favor adding scaled
old A over context.

| Operation on the added 10% | Older | Latest again | Rotated older | Older wins / ties / losses vs context |
| --- | ---: | ---: | ---: | --- |
| Scale to B's pace | 26.170 | 26.484 | 26.203 | 190 / 211 / 214 |
| Scale and reverse gap order | 31.104 | 31.116 | 31.068 | 127 / 171 / 317 |
| Keep original intervals | 26.547 | 26.211 | 26.620 | 273 / 0 / 342 |

| Tag | Scored | Changed | Own | Context | Scaled older |
| --- | ---: | ---: | ---: | ---: | ---: |
| 106a | 28 | 18 | 26.56 | 27.32 | 28.44 |
| 114b | 16 | 1 | 10.59 | 10.09 | 9.87 |
| 119b | 3 | 2 | 31.80 | 32.44 | 33.96 |
| 061b | 358 | 109 | 38.25 | 38.11 | 38.85 |
| 078a | 43 | 9 | 33.09 | 32.68 | 32.31 |
| 085a | 122 | 23 | 20.14 | 20.58 | 21.73 |
| 090a | 45 | 5 | 17.88 | 17.88 | 18.03 |

The planned sample floors passed. The scaled older update beats adding
the latest twice by 0.314 ms, but beats rotation by only 0.032 ms.
Neither reaches 1 ms. It **loses** to context by 0.586 ms. Dropping
each date in turn leaves a loss of 0.430–0.746 ms, including 0.560
without March 2. Dropping 078a and 085a together leaves a 0.665 ms loss.
CSV row 616 improved by 13.35 ms. Row 1869 worsened by 24.04 ms with
only 38 ms lead. These are conditional examples with the header as row 1.

## Did the earlier change matter?

Changed means any corresponding old and new A gap differs by a factor
above 1.20. Return means A's third-last opening matches its latest
within that tolerance, and the middle one differs from both. This
checks a detour even when the other voice has already switched back.

| S01 cases | N | Own | Context | Scaled older | Reversed older | Raw older |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Changed | 167 | 32.47 | 33.09 | 33.63 | 35.21 | 34.15 |
| Return after change | 15 | 30.21 | 30.71 | 31.85 | 37.50 | 29.82 |
| Old fourth mark ≥5 s ago | 497 | 25.48 | 25.61 | 26.19 | 31.20 | 26.59 |
| Prior B started after old A4 | 496 | 21.45 | 21.62 | 22.23 | 27.07 | 22.60 |
| No such intervening B | 119 | 44.72 | 44.52 | 44.79 | 48.08 | 45.32 |

**The apparent exception is fragile.** In those 15 returns across
four dates, raw older gaps won nine times against context. Rotating
them gave 29.88 ms, only 0.06 ms worse. In the [post-score checks](../../experiments/older-rhythm/checks.md)
at `22ddf8548`, only 14 distinct middle rows remained and only six
targets on two dates allowed a nonzero shift. On those six raw older
scored 14.53 vs 15.00 rotated. Removing March 2 from the original 15
leaves seven and reverses the raw advantage, 10.58 vs 10.32 context.
The alternate annotation also reverses it, 37.93 vs 37.02 on 11.

## Separate recordings and checks

[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) 103a
and [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings) in May
are previously studied dates. The alternate S19A row reuses S01 dates.
The same update would have to improve all three later dates.

| View | N | Own | Context | Scaled older | Reversed older | Raw older | Scaled rotation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2016-04-12 | 17 | 22.21 | 22.00 | 21.66 | 21.72 | 22.07 | 21.66 |
| 2018-05-20 | 110 | 35.98 | 36.07 | 37.22 | 39.77 | 36.73 | 37.03 |
| 2018-05-23 | 40 | 31.68 | 34.41 | 39.80 | 36.17 | 38.93 | 39.56 |
| Alternate | 505 | 27.09 | 27.30 | 28.01 | 32.70 | 28.30 | 28.03 |

- Only three changes on 103a. Its 21.663 ms primary error narrowly
  loses to 21.658 rotated. Both May dates lose to repeating B.
- Requiring 250 ms lead gives 26.64 vs 26.07 context (572). Shifting
  non-1 labels by −2 or +2 ms with reselection gives 24.38 vs 23.85
  (676) and 26.16 vs 25.64 (659). Using four gaps throughout gives
  20.92 vs 20.61 (414).
- Further post-score checks give 28.41 vs 28.59 for nonzero shifts
  on 577, still worse than 28.01 context. With only two labels in
  the excerpt, 21.08 vs 19.70 context (226).
- Same-span predictions tie on absolute error if all gaps miss in the
  same direction. Scoring each gap as a share of its opening still
  gives 2.038 vs 1.996 percentage points for scaled older vs context,
  1.023 vs 1.093 on 103a and 3.485 vs 3.209 on May dates.

## Accounting and limits

First exclusions in order of screening. Short and contested columns
are post-decision. S01 changed histories lost 13 contested, the rest
lost 27 contested and two short. The replay prints every issued row.

| View | Rows | B tie | No recent A | Missing history | History tie | Unfinished | Conflict | Issued | Short | Contested | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S01 | 2490 | 8 | 752 | 365 | 9 | 514 | 185 | 657 | 2 | 40 | 615 |
| 103a | 134 | 0 | 58 | 27 | 0 | 26 | 4 | 19 | 1 | 1 | 17 |
| May | 399 | 0 | 137 | 43 | 0 | 61 | 5 | 153 | 2 | 1 | 150 |
| Alternate | 2222 | 8 | 730 | 331 | 9 | 434 | 167 | 543 | 1 | 37 | 505 |

A separate SQL reconstruction using decimal timestamps and rational
arithmetic reproduced all S01 row assignments, 167 changes and five
main errors. This verifies computation only. Same-recorder labels are
retrospective. A mark can be an echo or a duplicate. The 2 ms check
is a sensitivity test, with no calibrated bound on propagation,
masking, direct arrivals or clock drift. No audio was filtered or
independently localized here. The roles can mix callers, especially
May's nonfocal group. Neither movement nor emission and hearing times
are known. No inference about silence, intentional imitation, click
counts or biological memory follows. The next informative evidence
would be new, independently localized returns after a brief detour
with multiple distinct cues per pair for displacement controls.
