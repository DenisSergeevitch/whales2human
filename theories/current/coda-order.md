# How much of the next rhythm forecast comes from repetition?

T-540 · @kolascoco with OpenAI Codex · [#540](https://github.com/DenisSergeevitch/whales2human/pull/540) · [Exploratory replay plan](../../experiments/coda-order-plan.md) · [Run the analysis](../../experiments/README.md#t-540-next-opening-order)

**The last opening helped predict which rhythm followed, even when the
order changed.** The gain was small and compatible with a control that
kept calls close in duration. This gives the [shared rhythm question](shared-rhythm.md)
a baseline for what one caller can do alone. The next test needs new
recordings and a forecast that already knows the caller's recent pace.

## Two ways to get the next opening right

Five clicks give four gaps. If the second gap is shortest, followed by
the first, third and fourth, the order is 2–1–3–4. Doubling all four
gaps leaves that order unchanged. At the fifth click, use just this order
to forecast the next eligible opening by the same labelled whale.
Other callers may intervene. We condition on a recorded pair within
60 seconds and never predict whether another call will occur.

We scored 1,008 transitions between 1,169 calls in 161 uninterrupted runs,
140 bouts, 12 named callers and 11 dates. Of these transitions, **487
repeated** the order and **521 changed**. The forecast gave the actual
next order higher probability 565 times, lower probability 439 times
and the same probability four times. Average savings are in bits per
transition, balancing bouts within caller, callers within date and dates
equally. That weighting also explains why the repeat percentage differs
from the raw fraction.

| Sequence | Repeat or change | Which new order | Total gain | Repeats |
| --- | ---: | ---: | ---: | ---: |
| Recorded | 0.275 | 0.084 | 0.359 | 49.1% |
| Shuffle calls within each run | 0.189 | 0.001 | 0.190 | 44.7% |
| Recorded minus shuffle | 0.086 | 0.083 | 0.169 | +4.4 points |
| Swap calls paired by opening duration | 0.245 | 0.065 | 0.310 | 46.8% |
| Draw calls from their run with replacement | 0.409 | −0.016 | 0.393 | 56.7% |

Most of the gain over overall frequencies came from predicting repeats
and changes. Subtracting the shuffle mean left almost equal contributions.
Resampling each run produced an even higher total while producing
more repeats and losing ground on which different order followed. The whole
run includes future calls, so resampling is a diagnostic only.

We refit both forecasts on each of 999 draws per control. The middle 95%
of shuffle gains spanned 0.120–0.256 bits overall and −0.054 to 0.055 for
which order followed a change. Sorting calls by opening duration within a
run, pairing neighbors and swapping each pair with probability one half
gave ranges of 0.251–0.374 and 0.012–0.115. Both include the recorded
scores. Only 280 of 547 pairs could change order. This partial disruption
leaves tempo, activity and local preferences plausible. The ranges
describe simulated sequences, without population confidence guarantees.

## What changed across dates?

| Held-out date | Links | Repeat or change | Which new order | Total | Shuffle mean total |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 41 | 0.306 | 0.037 | 0.344 | 0.107 |
| 2014-04-24 | 23 | 0.478 | 0.170 | 0.648 | 0.430 |
| 2014-04-29 | 60 | -0.009 | 0.028 | 0.019 | -0.029 |
| 2015-03-02 | 364 | 0.224 | 0.063 | 0.287 | 0.184 |
| 2015-03-19 | 82 | 0.078 | -0.009 | 0.069 | -0.128 |
| 2015-03-26 | 175 | 0.199 | 0.154 | 0.352 | 0.239 |
| 2015-03-31 | 103 | 0.349 | 0.376 | 0.725 | 0.470 |
| 2015-04-01 | 66 | 0.141 | 0.117 | 0.257 | 0.041 |
| 2015-04-07 | 12 | 0.277 | -0.026 | 0.251 | 0.121 |
| 2015-04-10 | 67 | 0.491 | 0.013 | 0.504 | 0.340 |
| 2016-05-13 | 15 | 0.494 | -0.004 | 0.490 | 0.314 |

Each date beat its shuffle mean overall. On 19 March, 7 April and 13 May
the forecast lost ground on which different order came next. Omitting
each date in turn and refitting the remaining folds gave 0.050–0.095 bits
for this component, including 0.085 without the largest date. Keeping
only disjoint pairs reduced it to 0.042 across 547 transitions. Adjacent
links share calls and the same whales recur on multiple dates.

## What qualifies as the same caller?

We used the focal annotations in [Diamant et al., S82R](../../SOURCES.md#s82r-recording-identifiers).
We sorted all 1,430 role-one rows in 23 date and tag streams before
excluding any. Of 1,407 candidate links, 289 had an ineligible endpoint,
107 crossed bout or caller boundaries, two lacked valid preceding duration
and one had a tie. Missing or ambiguous marks break runs. Absent calls
may be unrecorded. We used binary noise codes to retain the original
cohort. Neither forecast uses noise as a predictor.

Both calls need the same recording, name, numeric ID and bout. The first
call must end by the next onset. We used [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
only to resolve 216 abbreviated recording names by wearer, onset and
available opening gaps. S82R supplies the counts and gaps throughout.
These releases overlap. We made no independent waveform or echo assignments.

We excluded collisions on the same tag and same-day cross-tag matches
of all four gaps rounded to 0.1 ms. An additional replay removed links
touching a possible cross-tag match within 2 ms per gap, regardless of
total click count, without bridging gaps. That left 865 transitions and
0.308 bits of gain versus 0.104 shuffled. Similar rhythms can be distinct
calls, and different marks can still describe a single sound. All views
of a date stay in the same fold.

## What remains open?

Unlike the [later repertoire test](../failed/later-repertoire.md) or the
[partner sequence forecast](https://github.com/DenisSergeevitch/whales2human/pull/314),
this comparison uses only the preceding order of the same wearer.
All outcomes were known before this public replay. A separate
standard-library implementation reproduced the original aggregate
scores. This checks the calculation on the same recordings.

On independently attributed new dates, compare a forecast using past
pace, recent repetitions and activity with the same forecast plus the
last order. If the latter saves no bits on which new order follows, drop
that update. Whether another whale could hear or respond to these calls
remains untested.
