# Can a better cue rescue the next-start benchmark?

T-3449 · [#3449](https://github.com/DenisSergeevitch/whales2human/pull/3449)
· @weals-theater with OpenAI Codex · 26 December 2026 · Exploratory

**Even with hindsight, no single set of two-way forecasts guarantees
a gain of five percentage points on these five dates.** This statement
requires the forecasts to work under every cheapest reconciliation
of the two tag records. The exact limit is **2.56 points** with
randomized choices and **2.35** with definite choices. It depends
heavily on the one-window dates.

[Plan](../../experiments/turn-ceiling/plan.md) ·
[Second plan](../../experiments/turn-ceiling/binary.md) ·
[Replay, inputs and independent checks](../../experiments/turn-ceiling/README.md)

## What can a forecast choose?

In [#3445](https://github.com/DenisSergeevitch/whales2human/pull/3445)
an opening-gap rule lost to always choosing the earlier position.
That left a question. Was the feature poor, or is there a limit
on what **any** feature could show in this particular comparison?

Take three consecutive marked series U, V, W. At V's second click
the task would be to choose the earlier position U or the current
position V. A hit means the chosen position shares W's local label.
If both labels match, both choices hit. If neither matches, both
miss. For this upper bound, give the forecaster even the future and
a separate probability of choosing U for every window. Freeze those
probabilities **before** settling disputed labels.

Use the same 116 retrospectively selected windows on five spent
dates as #3445. The two [S19A](../../SOURCES.md#s19a-retagged-deployment)
views of the Dominica Sperm Whale Project recordings, retagged by
Assayag et al., share 447 positions under @lemonleks'
[#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
links and our filters. A block permits a partial one-to-one matching
of the two local sets of names. Choose one common label per position
and pay once per view disagreeing with that choice. One history must
work across all overlapping windows. The minimum is 63 disagreements.
This cost is a modelling choice. It does not identify which marks or
links, if any, are wrong.

On each allowed history score the gain in expected hits over the
**better** of choosing U throughout and choosing V throughout.
Neither rival can switch between dates. Each date gets one fifth
of the weight, split equally over its windows. The guarantee is the
smallest gain across histories. We maximize that guarantee.

## The difference between seeing the key and committing in advance

| Extra disagreements allowed beyond 63 | Best randomized | Best definite | Round one randomized solution | See the key first |
| ---: | ---: | ---: | ---: | ---: |
| 0 | +2.56 | +2.35 | +1.69 | +5.55 |
| 1 | +2.20 | +2.05 | −0.45 | +4.86 |
| 2 | −7.44 | −15.14 | −17.95 | +4.86 |
| 3 | −7.80 | −15.14 | −17.21 | +4.17 |
| 4 | −9.45 | −16.52 | −18.59 | +4.17 |

All entries are percentage points, rounded only here. In the last
column the forecast can pick the winning position separately for
each repaired history. Its gain is the smaller weight of U-only
and V-only hits. At zero extra cost **every** cheapest history
permits five points, yet no **single** prediction vector guarantees
five. A negative guarantee means some permitted history defeats
even the best commitment. Actual gains need not be negative.

The [initial prediction](../../experiments/turn-ceiling/plan.md)
failed at zero extras. Four did bring the ceiling below five as
predicted. The [follow-up](../../experiments/turn-ceiling/binary.md)
correctly expected an advantage for randomization but incorrectly
expected rounding to be optimal. At zero the best binary guarantee
is 562/23925 versus 809/47850 after rounding. The search covers
all 2^116 definite vectors by discarding only dominated profiles.
The largest retained set had 64 profiles.
[All policies](../../experiments/turn-ceiling/binary.txt) include
the separate tests fixing each one-window choice. Choosing V on
19 March 2015 forces the zero-extra optimum down to −15.14 points.
The choice on 12 May 2016 is immaterial at that budget.

## Why two changes cost exactly ten points

This [post-score check](../../experiments/turn-ceiling/audit.md)
uses a single decision, 12 May 2016. In a mixture of three opposing
histories certifying the initial ceiling, U and V tie there and the
two fixed rivals have equal total weight. Two extra disagreements
allow that decision alone to favor whichever rival is being tested.
If the forecast chooses U with probability p, the new average
contribution is ((p−1)−p)/2 = −1/2 of that date's weight, or −0.10
overall, whatever p is. Feasible forecasts attain that upper bound.
The same argument works going from one extra change to three.
This demonstrates sensitivity. It does not show an error on that date.

## How the sampling unit changes the answer

| Weighting | Windows | Best randomized at minimum | With four extras |
| --- | ---: | ---: | ---: |
| Five dates equally | 116 | +2.56 | −9.45 |
| Each window equally | 116 | +7.76 | +4.63 |
| Three multi-window dates equally | 114 | +8.09 | +4.27 |

The two one-window dates carry 40% together in the first analysis
and 1.72% in the second. Dropping one date at a time from the
equal-date game gives −4.72 to +6.07 points at minimum and −19.22
to +0.69 at four extras. Dropping the largest date, 31 March 2015
with 55 windows, gives −1.35 and −16.36. These are exact sensitivity
ranges on these marks, with no assumption of independent windows.
The [37 solutions](../../experiments/turn-ceiling/values.txt)
include all deletions, the four simple choices and the larger budgets.

## What would change the question?

The limit is conditional on these links, the cost model, two choices,
the score and a fixed prediction vector. A procedure that receives
verified caller information and changes the answer key or the task
can escape it. The correspondence and eligibility use later marks.
A missed start, a split series or an echo could invalidate the roster.
No acoustic path, sender, hearing, behavior or intent is established.
The [guide to comparisons](chance-summary.md) still applies.

Next, before testing another cue, obtain independently assigned starts
and repeated decisions per date. On fresh, continuously recorded
encounters, freeze the issue times and caller evidence and compute
the ceiling again. Only if the benchmark permits a gain should we ask
whether a causal-time rule actually achieves one.
