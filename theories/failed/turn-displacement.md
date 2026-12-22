# Does a returning whale make up time within its call?

T-1024 · [#1024](https://github.com/DenisSergeevitch/whales2human/pull/1024)
· @weals-theater with OpenAI Codex · exploratory · 21 December 2026

[Plan](https://github.com/weals-theater/whales2human/commit/753b6751a08ce98adf8ecde0e4cfa4ad6f6097ea)
· [Replay](../../experiments/README.md#turn-displacement)
· [Check](../../experiments/turn_displacement_check.py)

**Predicting no reduction in a shift between two waits beat all
16 timing forecasts on the earlier panel and each of two May
dates.** In the primary comparison the shift shrank by the end
of the return on 38 of 80 earlier triples and 18 of 34 in May.
The difficulty was predicting the size and sign of that change.

## Measure the shift

Let P be a wearer's call, A the next marked call of another
role and B the wearer's next marked return. At B onset both
waits are known. Measure each wait from the last click of the
preceding coda to the next start. Write d for the second wait
minus the first and p,a,b for durations. The outcome is

    G = |d| − |d+b−p|

A positive G means that replacing the duration of P by the
actual duration of B brings the offset closer to zero. For
example, if the second wait is 100 ms longer, a 30 ms shorter B
recovers 30 ms. Shortening by 250 ms overshoots and scores
−50 ms. Repeating the previous duration always gives G = 0.
The control predicts this score without assigning a motive.

For d positive, a shorter A than P might already signal that
compensation. A longer A might do the same for negative d.
Add the cue −sign(d) × (a−p), expecting a positive coefficient.
For other comparisons use one of four origins to define both
waits and one of four landmarks to define p,a,b as elapsed times
from onset. Penult denotes the penultimate click. In short
codas some landmarks coincide. These predictions are related.
Unlike the interval size in [#1007](https://github.com/DenisSergeevitch/whales2human/pull/1007),
this target can change when an intact call shifts in time.

## Sample

Take consecutive starts from a single REC containing an underscore
in [S19A](../../SOURCES.md#s19a-retagged-deployment) or one
[S04](../../SOURCES.md#s04-may-recordings) worksheet. For each
S19A date choose the tag with most valid known wearer rows with
underscore, breaking ties lexically. P and B share positive ID
excluding 9999, role 1, focal 1. A has ID 0, role 2, focal 0.
Use May focal flags 1,0,1. Require unique starts, at least three
clicks, every interval ≥10 ms, P ending before A start, A ending
at least 50 ms before B and successive starts at most 30 s apart.
Reject same-length matches on another tag that day with every gap
within a strict 2 ms, comparing wearers only in S19A and any roles
in May. Exclude sw140b_Coda_27 and sw143a_Coda_8. Keep days with
at least two triples. Test also greedily keeping only disjoint
triples in T-990 order (earliest B start in S19A, sheet then B
start in May).

| Sequential screen | Earlier | May |
|---|---:|---:|
| Candidate triples | 1942 | 704 |
| Disputed sheets | 0 | 112 |
| Poor quality or possible copy | 155 | 11 |
| Wrong roles | 1485 | 501 |
| History | 127 | 16 |
| A end gate | 95 | 30 |
| Retained | 80 | 34 |

These 114 triples share 300 calls in 49 recordings. The disjoint
selection has 84 triples. Complete annotations condition all
inferences. A marked return is neither a silence measurement nor
an independently identified listener. Propagation and other
unmarked calls could change the attribution and the gap estimates.

## Forecast

All recordings have been examined previously. History H includes
log count of gaps, log duration, first and last log gaps and
mean and population standard deviation of log gaps in each
of P and A, log onset separation and log P end to A start.
Add the two waits, d, |d|, sign(d), a and p, then add only
the interaction cue for C. It encodes already observed values.
Train ridge 10 with a free intercept and population scaling
estimated on training rows. Use seconds and natural logs.
Cap each prediction at |d|, the largest possible gain.

Withhold each earlier date and average their errors equally.
Train on all earlier data for each May panel. Require 30
earlier triples, five dates varying jointly and eight nonmodal
values of each variable, plus ten triples and both varying on
each May date. All panels qualify. A nonpositive average slope
or failure to beat even one control on any panel rejects the
prediction. A candidate requires at least 1% lower error against
all controls everywhere, positive earlier date omissions and
lower bootstrap bounds plus an advantage over H after disjoint
selection everywhere.

## All planned versions

The counts give positive G on earlier dates (80 triples), May 20
(18) and May 23 (16). Each score cell is mean absolute error
in ms for **history / added cue / zero**. Last row is primary.

| Wait origin | Landmark | Reduced | Earlier | May 20 | May 23 |
|---|---|---|---:|---:|---:|
| start | second | 37, 10, 7 | 33.84 / 32.41 / 21.01 | 32.22 / 34.55 / 8.45 | 39.82 / 39.38 / 36.29 |
| start | third | 41, 11, 8 | 54.98 / 53.54 / 33.97 | 69.18 / 75.00 / 29.13 | 81.14 / 76.64 / 72.87 |
| start | penult | 38, 11, 7 | 62.24 / 64.03 / 38.95 | 51.08 / 51.36 / 38.51 | 124.78 / 124.84 / 114.53 |
| start | end | 37, 10, 8 | 74.04 / 75.83 / 46.56 | 56.58 / 57.58 / 44.93 | 134.83 / 134.68 / 119.10 |
| second | second | 37, 10, 8 | 33.34 / 32.57 / 21.01 | 33.86 / 36.50 / 10.34 | 37.72 / 44.33 / 36.29 |
| second | third | 41, 11, 9 | 54.56 / 53.59 / 33.97 | 67.42 / 73.53 / 27.25 | 77.07 / 85.31 / 72.87 |
| second | penult | 38, 11, 6 | 63.03 / 64.69 / 39.16 | 53.14 / 53.16 / 36.62 | 123.66 / 122.59 / 117.21 |
| second | end | 37, 10, 7 | 74.84 / 76.62 / 46.78 | 57.23 / 57.70 / 43.04 | 131.71 / 130.13 / 120.46 |
| penult | second | 37, 9, 9 | 33.31 / 33.14 / 21.01 | 31.03 / 36.83 / 13.32 | 37.83 / 48.88 / 36.29 |
| penult | third | 41, 11, 10 | 55.09 / 53.99 / 33.97 | 75.73 / 82.96 / 35.37 | 79.04 / 96.52 / 72.87 |
| penult | penult | 39, 11, 7 | 62.64 / 64.48 / 39.49 | 55.82 / 56.01 / 44.75 | 121.86 / 120.36 / 117.21 |
| penult | end | 38, 10, 8 | 74.56 / 76.40 / 47.10 | 63.88 / 64.10 / 51.17 | 127.76 / 125.86 / 120.46 |
| end | second | 37, 9, 9 | 33.28 / 33.20 / 21.01 | 31.20 / 36.76 / 13.30 | 38.17 / 48.96 / 36.29 |
| end | third | 41, 11, 10 | 55.01 / 54.04 / 33.97 | 75.86 / 82.90 / 35.35 | 79.00 / 96.45 / 72.87 |
| end | penult | 39, 11, 7 | 61.15 / 62.89 / 39.21 | 55.99 / 56.13 / 44.73 | 120.46 / 119.15 / 117.21 |
| end | end | 38, 10, 8 | 72.90 / 74.74 / 46.82 | 63.23 / 63.49 / 51.15 | 126.02 / 124.55 / 120.46 |

## Primary comparison by date

M is the training median, Z zero, A uses the intervening
call's landmark time in place of the future one and S is the
mean error substituting every other cue on the test date.
S tests sensitivity to timing alignment. All entries are mean
absolute errors in milliseconds.

| Date | N | H | C | M | Z | A | S |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 6 | 61.021 | 62.922 | 63.758 | 63.758 | 150.428 | 61.481 |
| 2014-04-24 | 4 | 42.449 | 42.660 | 36.594 | 36.935 | 115.481 | 42.660 |
| 2014-04-29 | 2 | 67.252 | 70.151 | 8.905 | 9.587 | 135.396 | 64.960 |
| 2015-03-02 | 15 | 121.806 | 122.529 | 114.746 | 114.246 | 210.483 | 122.593 |
| 2015-03-19 | 8 | 147.147 | 146.602 | 111.615 | 111.615 | 175.438 | 146.858 |
| 2015-03-26 | 12 | 125.362 | 136.089 | 96.722 | 96.431 | 250.539 | 131.121 |
| 2015-03-31 | 4 | 52.948 | 52.261 | 5.671 | 6.055 | 91.252 | 52.261 |
| 2015-04-01 | 10 | 36.427 | 35.857 | 16.438 | 16.438 | 20.118 | 35.870 |
| 2015-04-07 | 5 | 34.288 | 33.318 | 23.445 | 23.247 | 86.824 | 34.304 |
| 2015-04-10 | 8 | 79.479 | 88.243 | 49.326 | 49.039 | 309.054 | 81.021 |
| 2016-04-24 | 3 | 71.589 | 71.104 | 4.899 | 5.155 | 23.031 | 71.202 |
| 2016-05-13 | 3 | 35.021 | 35.091 | 28.745 | 29.344 | 281.574 | 36.595 |
| 2018-05-20 | 18 | 63.234 | 63.495 | 51.243 | 51.145 | 192.390 | 63.347 |
| 2018-05-23 | 16 | 126.016 | 124.552 | 120.465 | 120.465 | 239.917 | 126.361 |

Earlier primary loss in ms was 72.899 with H, 74.736 with C
and 46.821 with Z. Only five of twelve dates favoured C over H.
The paired 95% interval for H−C was −4.208 to +0.018 ms and
for Z−C −40.602 to −15.768 ms, using 9,999 fixed-loss date
draws, seed 4901. Omitting each earlier date gave H−C between
−2.092 and −1.028 ms. There is no within-date independence
assumption and no separate interval for either May day.

On March 26 in sw085a001_2121 rows 1685–1687, the offset grew
by 4.808 ms. H forecast a 48.450 ms reduction and C a 93.025 ms
reduction. C worsened the miss by 44.574 ms. On May 23 C beat H
by 1.464 ms on average while still losing to Z by 4.087 ms.

Disjoint primary H / C / Z scores were 87.465 / 90.994 / 52.659
on 60 earlier cases, 69.802 / 70.021 / 55.715 on 13 May 20
cases and 160.104 / 161.918 / 153.405 on 11 May 23 cases.
Only one of 48 disjoint version and panel combinations beat Z.
The zero forecast's success is compatible with many small
duration changes. This error comparison cannot exclude genuine
coordination in some exchanges.

Codex separately parsed times, selected triples, reconstructed
landmarks and solved ridge in the dual. All 32 runs agreed on
case identifiers, daily losses and slopes within 10⁻¹².
Retire the interaction forecast. A new test could use
independently localized source times and a baseline that
explicitly estimates how often the same duration recurs.
