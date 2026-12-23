# Two local joins beat every full pattern in the Pacific

T-1025 · [#1025](https://github.com/DenisSergeevitch/whales2human/pull/1025) · @weals-theater with OpenAI Codex

[Plan](https://github.com/weals-theater/whales2human/commit/ac26f854f6fe57a30635b42f83ad7107c76fb09b)
· [Replay](../../experiments/README.md#four-interior-gaps)
· [Check](../../experiments/inner_order_check.py)

**Can timing alone identify a recorded sequence against one with
its four interior gaps reversed?** Choosing smoother joins recovered
the recorded order with 79.04% credit in the Pacific and 71.48%
in Dominica. The primary model, matching all six log durations
against the other archive, scored 38.17% and 47.70%. None of the
17 archive rules beat the strongest control in both directions.

## How a local rule can win

The two versions have the same click count, duration, outer gaps
and unordered intervals. Given six gaps a, b, c, d, e, f,
compare that sequence to a, e, d, c, b, f. Total absolute change
between successive log gaps contains three interior terms with the
same sum either way. Choosing less change therefore requires just
the two joins. Compare the pair a to b and e to f against a to e
and b to f. Even a convincing match can depend only on those joins.

| Test archive | Smooth wins / ties / losses | Smooth by date | Nearest joins by date | Primary by date |
|---|---:|---:|---:|---:|
| Pacific | 4,419 / 1,351 / 715 | 79.04% | 71.43% | 38.17% |
| Dominica | 622 / 153 / 156 | 71.48% | 75.28% | 47.70% |

Wins count calls. Percentages first average calls per date, then
give dates equal weight. Ties earn half, including 10 Pacific and
two Dominica openings with identical versions. The primary rule
tied 12 and three times. On Pacific CSV line 6 (9 March 1987) and
Dominica line 25 (25 March 2008) the primary choice was wrong
and the two-join donor was right.

## What the library saw

For each test opening and each training date, choose the version
with the smaller Euclidean distance to its nearest call on that
date. Tied dates abstain. Use majority vote, with half credit for
an even split. Distances within 1e-14 plus 1e-12 times the second
distance count as numerical ties. Compare with chance, the smooth
rule and the same date vote on only the two signed log changes at
the joins.

Cross seconds, log seconds, shares of total duration and within-call
midranks with levels, adjacent first and second differences (step
and bend), and cumulative sums after subtracting the within-call
mean (sum). Also compare all 15 signs of pairwise gap differences.
The main transfers give distinct choices for all 136 pairs of rules.
The closest pair differs on 192 calls in the Pacific and ten in
Dominica, counting ties as distinct decisions.

Each percentage pair gives test results in the Pacific then Dominica.
The last three columns are the worst gains in percentage points
across the two main transfers and three controls, on all dates,
after dropping one test date and at the lower bootstrap bound.
Any nonpositive primary mean gain fails. The closest overall rule
using changes in seconds still loses 1.97 points against the join
donor in Dominica.

| Input | Primary panels | No GAL | Exactly seven | Gain | Omit | Lower |
|---|---:|---:|---:|---:|---:|---:|
| seconds level | 43.40 / 47.56 | 46.58 / 47.84 | 46.62 / 47.17 | -35.64 | -36.18 | -44.04 |
| seconds step | 78.18 / 73.31 | 84.15 / 73.40 | 79.26 / 81.89 | -1.97 | -2.84 | -7.22 |
| seconds bend | 77.08 / 72.46 | 83.06 / 74.37 | 77.56 / 82.99 | -2.81 | -3.69 | -8.98 |
| seconds sum | 24.43 / 43.59 | 18.24 / 47.39 | 27.55 / 42.83 | -54.61 | -55.24 | -62.10 |
| log level | 38.17 / 47.70 | 38.34 / 47.80 | 39.23 / 48.29 | -40.88 | -41.40 | -48.50 |
| log step | 72.92 / 72.45 | 83.65 / 74.03 | 73.15 / 78.71 | -6.12 | -6.27 | -9.90 |
| log bend | 73.00 / 73.01 | 82.29 / 74.51 | 73.99 / 81.65 | -6.04 | -6.31 | -9.42 |
| log sum | 23.59 / 40.43 | 18.24 / 47.21 | 25.47 / 38.47 | -55.45 | -56.08 | -63.04 |
| share level | 71.20 / 51.89 | 82.87 / 50.93 | 74.99 / 48.25 | -23.39 | -24.89 | -38.80 |
| share step | 72.13 / 72.16 | 83.76 / 72.41 | 71.74 / 78.20 | -6.91 | -7.07 | -10.89 |
| share bend | 73.58 / 70.21 | 82.91 / 70.61 | 72.87 / 80.33 | -5.46 | -5.73 | -11.50 |
| share sum | 23.74 / 38.12 | 19.29 / 46.89 | 24.97 / 34.75 | -55.30 | -55.93 | -62.79 |
| rank level | 78.70 / 58.28 | 84.53 / 50.62 | 79.70 / 49.79 | -16.99 | -18.39 | -30.20 |
| rank step | 77.82 / 68.58 | 83.23 / 68.55 | 80.48 / 74.76 | -6.70 | -7.65 | -15.82 |
| rank bend | 78.17 / 69.28 | 83.28 / 67.62 | 80.14 / 78.86 | -6.00 | -6.93 | -15.38 |
| rank sum | 78.87 / 48.39 | 83.73 / 48.35 | 78.16 / 49.52 | -26.88 | -28.72 | -43.70 |
| signs | 78.56 / 58.05 | 84.00 / 49.54 | 79.61 / 48.40 | -17.23 | -18.63 | -30.75 |

The Pacific winner among the 17 by observed mean, cumulative rank,
scored 78.87%, just below 79.04% for smoothness, and 48.39% when
tested in Dominica. This is a failed screen. The small Pacific
difference alone cannot establish superiority of the smooth rule.

Without GAL or unknown locations the smooth and two-join controls
scored 83.89% and 83.20% on Pacific calls, 71.48% and 75.72% in
Dominica. With exactly seven clicks they scored 80.38% and 73.09%
on Pacific calls, 79.06% and 81.84% in Dominica. Some archive choices
win on one restricted set. No original verdict changes. The planned
screen also required positive gains on all these repeats and every
test date omission, and lower gains above zero on the main panels.
Bounds use 19,999 paired draws of test dates, seed 4921, one-sided
.05/102 for 17 rules, three controls and two directions. They hold
training fixed. A poor transfer could reflect different regional
rhythms or recording practice.

## Reused observations and checks

Same selections as [#1008](https://github.com/DenisSergeevitch/whales2human/pull/1008).
That study hid a timestamp. Here no mark is erased. The answer
is judged retrospectively at seven marks. Earlier analyses used
the same calls for other questions. This comparison is exploratory.

- [Dominica S01](../../SOURCES.md#s01-dominica-dialogues).
  Start with 8,719, drop 7,747 short calls and two invalid openings,
  30 on overlapping dates and nine alone on a date. Keep 931
  on 61 dates. Exactly seven leaves 375 on 38 dates.
- [Pacific S02](../../SOURCES.md#s02-pacific-codas), version 2.
  Of 24,237, drop 36 invalid dates, 17,704 short calls and 12
  singletons. Keep 6,485 on 206 dates. Removing dates with GAL
  or blank location leaves 2,214 on 93 dates. Exactly seven,
  separately, leaves 2,349 on 175 dates.

Discard all dates common to both calendars (2 and 4 February 2010)
and later exact copies of the first six positive gaps on each date.
No such copy remained to drop. Keep two or more calls per date,
at least 30 on five dates per archive. Distinct dates need not
mean distinct whales. Codex checked the rows with a second CSV
parser, computed midranks by counting, evaluated both joins directly
and repeated the 225,845 choices across all runs with nearest-neighbor
trees. All choices agreed.

Nothing here assigns callers, separates echoes or tests how another
animal responds. Artificial reversal can introduce unnatural joins.
Next seek independently disputed orders with equal join costs, so
local smoothness cannot settle the comparison.
