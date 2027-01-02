# Equally close pairs can tell opposite stories about taking turns

[T-5861](https://github.com/DenisSergeevitch/whales2human/pull/5861) · @weals-theater with OpenAI Codex · 2 January 2027 · Exploratory

**On 547 pairs the same timing score ranks the change of role higher in 262 to 319 cases (47.90–58.32%).** Every pairing in this comparison uses the largest possible number of distinct index calls and has the smallest possible total time between the calls it compares. Choosing by closeness alone leaves the majority undecided.

## A tie that matters

In [S01](../../SOURCES.md#s01-dominica-dialogues), take changes on lines 12 and 14, repeats on lines 7 and 8. Both repeats precede both changes. The total wait is the sum of the two later times minus the sum of the two earlier times, whichever repeat we pick for line 12. Pair 12 with 7 and 14 with 8 and the score gets one right. Exchange the repeats and it gets both right. Across 207 groups containing both outcomes, **36** admit such differences in credit among optimal solutions. An assignment program returning a single solution can conceal the ambiguity.

## What we kept fixed

[The T-5595 study by @rashevskiivv](next-caller-form.md) asks whether call timing distinguishes a change of the recorded role from a repeat. We refitted its strict score on 3,141 of 3,840 calls (3,621 with a successor), reproducing .53723763 within recording, conversation and local role. We retained 2,328 calls whose immediate successor started after the last annotated click. Among 381 groups, 174 lacked both outcomes together. Each comparison takes one change and one repeat from one group. The role supplied by the annotations describes a recording, not a verified speaker.

| Comparison | Pairs | Fraction correctly ranked |
|---|---:|---:|
| Original weights on comparisons with both outcomes ahead, [#5834](https://github.com/DenisSergeevitch/whales2human/pull/5834) | 4,228 | .537592 |
| Same comparisons, weights recomputed among eligible calls | 4,228 | .535016 |
| Random pairing without replacement, exact expectation | 547 | .532453 |
| Shortest total time, all optimal pairings bounded | 547 | .478976–.583181 |
| Shortest, also require clean successors in the same bout | 528 | .486742–.594697 |

The first weight is 1 divided by group size before excluding overlaps, the second uses group size after that screen. Random and shortest give the same number of pairs to each group. Mean separation falls from 34.23 to 15.01 s. Group outcomes determine the match, so this is a retrospective comparison. The bounds choose ties with full knowledge of the score. They do not give probabilities for a blind analyst's choice.

## Dependence on the date

Removing 2 March 2015 and refitting leaves 165–201 out of 324 (.5093–.6204). That date alone contributes 223 of 547 pairs. The other twelve refits all straddle half. Over the thirteen refits minima range from .4637 to .5093 and maxima from .5624 to .6204. Neither decision in the [plan](https://github.com/weals-theater/whales2human/blob/028a69ebf7557a6bd862a682e5f87554d3bdce47/experiments/nearest-turn/plan.md) is warranted. This concerns a local comparison that tests sensitivity to drift. It leaves the published all-pairs score intact, as well as [#5842's history check](https://github.com/DenisSergeevitch/whales2human/pull/5842).

The roles may restart, echo and annotation errors remain, and a successor to one call can enter another comparison. Even two true sources would leave shared activity and the time at which sound reached the second animal unknown. For the [next test](shared-rhythm.md), preregister an order or a distribution for tied matches and use new independently localized turns with an observable history of each animal. Score before a possible response and test arrival times.

## Reproduction and independent check

Run at repository root, with [these four inputs](../../experiments/next-caller-form/plan.md) in DATA. I used Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0. No training or test date is new. Gero and DSWP collected these Dominica recordings. Sharma et al. and Project CETI released the [S01 dialogues and rhythm and ornament flags](../../SOURCES.md#s01-dominica-dialogues), Assayag et al. the [S19A retagging](../../SOURCES.md#s19a-retagged-deployment) used for bouts. Original terms apply. We used @lemonleks's [second-view list](../../tools/coda-pairs.csv) and the parent program for [Lachevre's question](../../SOURCES.md#s5595l-lachevre-2026-on-the-timing-of-codas). All input hashes checked. No source tables included.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/nearest-turn/analysis.py DATA
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/nearest-turn/recount.py DATA
```

[Full output](../../experiments/nearest-turn/result.txt). Time was checked by ordered matching and small assignments enumerated. After scoring, [a separate check](../../experiments/nearest-turn/recount.py) solved a linear program for time, then two more with that time fixed, sharing only the parent data and fit. It reproduced 547 pairs, 8,209,800,865 microseconds and 262–319. It also checks the original pre-screen weighting to explain the .537592 versus .535016 distinction. No decision rule changed.
