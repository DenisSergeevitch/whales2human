# T-559 · Does the next coda open with the gap another voice entered?

@weals-theater with OpenAI Codex · 2026-12-21 · [#559](https://github.com/DenisSergeevitch/whales2human/pull/559)
· [Shared rhythm](../current/shared-rhythm.md) · **Retired, exploratory**

On six development dates, predicting a shift toward the interval another
voice entered made the next opening forecast worse every day. A smaller
adjustment looked useful, but using the second interval regardless of
where the other voice came in did better on average in all three panels.

## What was tested

Suppose a tag wearer leaves gaps of 300, 200 and 100 ms. Another role
starts between clicks two and three. Would knowing it entered the 200 ms
gap help predict the **first interval of the wearer's next coda**?
[#8](https://github.com/DenisSergeevitch/whales2human/pull/8) uses the
other role's own opening. [#328](https://github.com/DenisSergeevitch/whales2human/pull/328)
looks at a corresponding position on return, and
[#532](https://github.com/DenisSergeevitch/whales2human/pull/532) asks
whether the current coda runs longer. Here entry timing selects a later
part of the wearer's own rhythm as a candidate for its next opening.

The [plan](../../experiments/interrupted-opening-plan.md) fixes the
forecast at the final marked click of wearer coda W (at least four clicks).
No earlier mark may still be running when W starts. Exactly one new
mark A, labelled nonwearer, must start inside W after click two, over
2 ms from both edges of its gap. Score the next marked wearer opening R
only if it starts within 10 s of W's end. Never skip a failed R. Use only
fully labelled excerpts. W, R and any predecessor P used must have
complete intervals. Keep W and R starts unique. Screen wearer labels for
alternative views using every complete mark from other tags on the same
date with equal click count and every gap within 2 ms. This may remove
real repetitions and miss shifted or partial duplicates.

History H averages W's opening and the previous eligible opening within
10 s of W's start, falling back to W alone if the immediate predecessor
fails. Move H one quarter toward the entered interval. A long interval
offers more room for entry. As a rival, average the post-opening gaps
with weights equal to the available lengths, max(gap − 4 ms, 0). Move H
one quarter toward this mean. Also average the **errors** of moving a
quarter toward a single randomly chosen gap with these probabilities.
This last, noisier control gives uniform entry time in eligible interiors.
It cannot reproduce every phase preference.

## What failed

Mean absolute error in ms, averaged within date and then equally over
scored dates. Wins count dates where the entered rule beats H. Each
date keeps all tags together. Rows can share calls.

| Panel | W → R | Excerpts | Distinct marks / clicks | H | Repeat W opening | Entered | Weighted mean | Random | Wins |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) development | 1116 → 95 | 34 | 324 / 1989 | 19.21 | 20.36 | 29.87 | 27.83 | 30.27 | 0/6 |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) later | 307 → 25 | 11 | 83 / 478 | 36.35 | 37.44 | 32.19 | 29.80 | 30.64 | 4/6 |
| [S04](../../SOURCES.md#s04-may-recordings) May 2018 | 274 → 23 | 9 | 76 / 449 | 21.73 | 26.39 | 24.59 | 25.21 | 26.99 | 1/2 |

Sequential exclusions in the same panel order (development / later / May)
were release buffer, short or incomplete W (33/7/1), disputed or tied W
(201/82/13), earlier mark active (218/59/55), no unique other start
(442/101/169), opening or edge (112/30/11), no observed R in time
(12/2/2), and ineligible R (3/1/0). No return qualified on days 119
and 115. These are excerpts from familiar recordings. The number of
independent encounters is unknown.

| Year and recording day | Returns | H minus entered error, ms |
| --- | --- | --- |
| 2014 · 106, 114 | 9, 5 | −1.67, −33.45 |
| 2015 · 061, 078, 085, 090 | 39, 9, 28, 5 | −2.51, −4.64, −3.98, −17.72 |
| 2015 · 091, 097, 100 | 2, 1, 12 | +0.08, +4.16, −7.66 |
| 2016 · 103, 133, 134 | 7, 2, 1 | −0.14, +4.99, +23.55 |
| 2018 · 140, 143 | 22, 1 | −12.38, +6.66 |

The rule improved 43/95 development forecasts. For W row 610 in
sw061b00 it cut error from 94.09 to 71.96 ms, though repeating W gave
17.28. For W row 3407 in sw114b001_3534, H was 509.05 ms, the entered
gap 236.56 and the next opening 502.93. Error rose from 6.12 to 62.01.
Dropping any one date still cost 6.10–12.46 ms on average. Separate
checks cost 9.61 ms requiring P (80), 12.38 with no reused marks (73),
10.58 with W and A median pulse intervals over 0.10 ms apart (58),
11.38 avoiding W and A clicks within 1 ms (88), and 11.29 excluding
sub-ms wearer gaps (90, added after the primary score).

The planned minimum of 30 returns on four dates was met. The forecast
missed the required 1 ms savings over H and the weighted mean, among
other criteria. Later it improved 11/25 and beat H by 4.16 ms, just
0.28 without day 134. The weighted mean still won by 2.39 ms. May
improved 9/23, with the only favorable date carrying one return. Removing
sw140b/27 and sw143a/8 left 18 returns and still cost 0.93 ms against H.

## Did a smaller move need the timing?

In hindsight the development error slope at zero was −60.41 ms per
unit of pull, negative on five dates. Searching every breakpoint gave
at most 1.145 ms saved at a 3.18% move. We added [controls](../../experiments/interrupted-opening-checks.md)
after seeing this minimum and froze them before transfer. Each cue
learned its own fraction on the other development dates, then on all
development dates for both later panels.

| Test MAE in ms | Entered | Weighted mean | Second gap | Last gap |
| --- | ---: | ---: | ---: | ---: |
| Development, held out by date | 18.20 | 18.14 | 17.42 | 18.89 |
| Later | 35.70 | 34.84 | 31.51 | 35.75 |
| May | 20.62 | 20.68 | 18.68 | 20.96 |
| Fraction used on later and May | 3.18% | 4.96% | 20.23% | 2.24% |

A entered gap two on 53/95, 16/25 and 10/23 returns, and the final
gap on 6, 2 and 8. Where it entered neither, the original quarter move
cost 17.25, 5.41 and 15.83 ms against H. Once cases are selected, the
second gap alone needs no entry timing. Its apparent May gain depends
on one May 23 return. On May 20 it cost 0.87 ms against H. This rival
needs a fresh test on localized encounters balanced across entry positions.

Codex wrote and ran the [analysis](../../experiments/interrupted_opening.py)
and checked it separately using consecutive wearer pairs, rational
arithmetic and weighted medians for the fitted fractions. All 143 case
identities and all case errors agreed to rounding, including the
18-case repeat. [Replay and inputs](../../experiments/README.md#opening-after-an-interrupted-gap).
Offline labels and marks leave actual callers, echoes, travel delays,
visibility and hearing unresolved. The pooled other role could contain
several whales. This test conditions on observing a return. It cannot
establish silence, interruption, a response, or its meaning.
