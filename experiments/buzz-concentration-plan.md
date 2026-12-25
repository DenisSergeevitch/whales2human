# Does a burst of closely packed clicks forecast the other whale's movement?

@ormeilu with Codex · 2026-12-21 · **Exploratory** reuse of Norway
deployments. I know [T-101](../theories/failed/pursuit-rate.md),
[T-119](../theories/failed/buzz-peaks.md), [T-127](../theories/failed/search-time.md),
[T-236](../theories/failed/mid-buzz.md), #377 and #440. I inspected CSV
fields, a few example rows, Table 2 and the clock audit before this plan.
No new concentration scores seen. Unlike peak height or the order of
fast bins, this cue measures how unevenly clicks fill an entire buzz.

At the marked start of whale B's pursuit, forecast natural log RMS
overall dynamic body acceleration (ODBA) over that buzz. If a rapid
flurry on A marks unusually demanding prey, a higher concentration
should predict **greater** B movement. Shared depth, effort already
underway and prey patches are strong rivals. Tags identify separate
wearers. Audited marks and detected rates do not tell us who heard them.

## Fix opportunities before scoring

Use [S101B](../SOURCES.md#s101b-buzz-tables) Data Sheet 1, btab plus
ltab, and Table 2 definitions. Keep all seven tags of T-119 with its
[S148M](../SOURCES.md#s148m-norwegian-minute-records) recording origins,
[S95T](../SOURCES.md#s95t-norway-deployment-clocks) and [S101T](../SOURCES.md#s101t-paired-tag-times)
pair context. Use the common spans of T-236 (seconds UTC 53832–94395,
62236–108052 and 83333–128792, days can cross midnight).
Keep whole July 18 2005 for fitting. Score July 1 and July 5 2017
separately once, both directions kept together. Include experimental
periods, then check removal using T-119 runs.

One target per audited B onset. Require its immediately preceding mark P
to end >0 to 600 s earlier. Take the latest A end on another tag 30–600 s
before B. Reject ties, never replace unsuitable marks. Require A and P
entirely in span, classified and complete for features. Require B follow-up
in span and positive finite ODBA. Do not select on B's assigned class,
rate or movement pattern. Round times to milliseconds. Require at least
four consecutive full half-second bins inside A with complete nonnegative
rates, no internal break, less than one second uncovered at either edge
and positive total. Use all full bins. With rates r use concentration
1 − mean(r)² / mean(r²), zero for constant rates.

## Comparison

Carry forward P's log effort. Also fit ridge on P and A log effort, depth
and depth squared, vertical speed, pitch variance, log duration, maximum
rate, peak count, quality flag and log seconds since end, plus absolute
depth difference and A's mean binned rate. Add concentration alone to
this model. Slopes penalized by 10, unpenalized intercept, training means
and population SDs, discard constant features. No clipping. Mean squared
log error, equal weight per forecast within date and then per date.

Require ≥50 training and ≥20 test forecasts and ≥10 distinct senders'
buzzes per test deployment, else inconclusive. Require a positive fitted
coefficient, ≥2% less error than context and beat carry-forward on each
test deployment. A miss retires the prediction. For support also require
positive savings on each date after removing windows from earliest
input through B end touching experimental runs, and after keeping only
the first B per A. Require fewer than 50 of 999 cyclic rotations to
match or exceed equal-date saving. Rotate A concentration by a uniform
offset including zero within tag, chronological distinct A marks, all
uses together, 2017 only, fixed fit, seed 101. Otherwise unresolved.

Report leave-one-UTC-hour ranges, direction breakdown, how often A
finished before P began, and a restriction to A ending after P. Shift
A times ±10 s and reselect. Check assignment and errors independently.
Run python -I experiments/buzz_concentration.py feed1.zip --rows with
NumPy, reporting exclusions, source IDs, predictions and individual misses.
