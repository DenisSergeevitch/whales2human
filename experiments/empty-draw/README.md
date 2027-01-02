# T-3776 · When one empty resample withholds the interval

27 December 2026 · [#3776](https://github.com/DenisSergeevitch/whales2human/pull/3776) · [Plan before calculation](https://github.com/weals-theater/whales2human/blob/7fe37b938b89586d86ee90de45072964895e2acc/experiments/empty-draw/plan.md) · Performed by: @weals-theater (with OpenAI Codex)

**With the same risk ratios and matching counts of contributing groups for all eleven requirements, two constructed dive studies had an 80.71% versus 65.14% chance of keeping every denominator through 9,999 paired resamples.** This was a post hoc check. The planned comparison gave 80.71% versus 27.64% and matched ten counts. Five versus six groups contributed to the remaining requirement, a positive mean of the shifted ratios.

On the one real pair in [#979](../../theories/current/own-tag-reply.md), a single pattern of exchange draws explains all 56 undefined draws each time an interval was withheld.

These probabilities concern the bootstrap on fixed inputs. They bound how often a rule requiring all those intervals could succeed on those inputs when the draws vary. No forecast was fitted and no biological response or study power was estimated.

## What to count before using a reserve

In [#2691](../known-caller-dive/plan.md#split-calibration-and-decision) the proposed forecast tests whether a call from an identified companion predicts fewer sustained dives within 120 s than at matched quiet times. The proposed test uses the same groups for the real calls and eight shifted comparisons. A group joins shared dates, encounters and animals. If even **one** resample has zero control risk for a required ratio, or zero mean shifted ratio, the affected interval is unbounded. The forecast cannot win without the intervals.

For a development or synthetic panel give each group a row and each requirement a column. Mark one if the group contributes positively, otherwise zero. Keep even entirely empty rows. Use this only for nonnegative contributions whose sum has to be positive.

* In #2691 use nine columns for control crossings within 120 s, one for real late control crossings in (60,300] s and one for **any** shifted cue crossing within 120 s. With every control denominator positive, that last column is exactly what makes the mean of the eight ratios positive. A zero real cue risk is allowed.
* For m groups sample m rows with replacement. A draw clears this check when it hits a one in every column. For one column empty on z groups the miss probability is (z/m)^m. For several columns, count a draw only once even if it misses them all.
* [The solver](score.py) removes duplicate requirements and those already forced by a smaller set of contributing rows. Start with all remaining requirements missing. For each pick intersect the missing set with the picked row's zero columns. Multiply by the number of rows of that pattern and add counts for identical resulting sets. Induction on the picks gives exactly one count per ordered sequence. This visits only reachable sets, which can still be exponential in the number of requirements.
* If g sequences end with nothing missing, the probability of clearing B independent draws is **(g / m^m)^B**. This is exact under uniform sampling. A fixed seed gives one deterministic realization. With any positive miss probability, increasing B eventually makes withholding almost certain. This property belongs to the rule about a single failed draw, independent of how stable the usual percentile estimates might be.

At B = 9,999 the following are necessary counts for an 80% chance of clearing even one column. They come from integer comparisons against 4/5. Meeting every single-column count may still leave joint clearance below 80%.

| Groups m | 6 | 8 | 10 | 12 | 16 | 24 | 32 | 64 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Most groups with zero contribution | 1 | 2 | 3 | 4 | 8 | 15 | 22 | 54 |
| Fewest with positive contribution | 5 | 6 | 7 | 8 | 8 | 9 | 10 | 10 |

The calculation does not apply unchanged to signed sums, refits or rules tolerating some failed draws. In particular [#2695](https://github.com/weals-theater/whales2human/blob/0424fa82f56dccb070bc7fdac249b63ee9cb62c8/experiments/quiet-listener-restart/plan.md) first checks exposure in every group, then resamples differences of rates. A resample lacking restarts need not divide by zero.

## Same ratios, different groups

The [planned examples](plan.md#a-constructed-input-to-the-dive-interval) have six held groups, 60 pairs per group on each roster. Each roster has one group without 120 s crossings. Every other group has 12 control crossings and either six cue crossings in the real comparison or 12 in a shifted comparison. Each arm always has 12 later crossings at +181 s. The real ratio is 1/2, each shifted ratio is 1, their mean is 1, Q is 1/2 and the late ratio is 1. These numbers also hold on every resample where defined.

When the same group is empty across rosters, just one of the 46,656 ordered resamples loses a denominator. It takes that group six times. When the empty group cycles through all six, there are six ways to lose one. Every shifted cue count equals its control count, so the mean check can never cause an extra loss here.

| Chance all draws retain the denominators | Same empty group | Rotating empty group |
|---|---:|---:|
| 1 draw | 99.9979% | 99.9871% |
| 100 | 99.7859% | 98.7221% |
| 1,000 | 97.8794% | 87.9318% |
| **9,999** | **80.7094%** | **27.6384%** |
| 100,000 | 11.7259% | 0.000260% |

Checking just one control column gives 80.71% for both. Multiplying nine separate clearance probabilities gives 14.53% for both, as if different rows were drawn for each shift. The planned 80% contrast held. With one group removed and five picks, below the study minimum, the concentrated case gives 100% on removing group 0 and 4.08% on each other deletion. The spread case gives 0.0000111% on each deletion.

**Post hoc challenge.** Keep all shifts as in the concentrated panel and move only the real empty group from 0 to 1. The counts of groups with positive contributions now match on **all eleven** requirements. Picking group 0 six times loses the shifted controls. Picking group 1 six times loses the real control. These two failures out of 46,656 leave **65.14%** clearance over 9,999 draws.

| Design | Each of nine 120 s controls | Late control | Any shifted cue | Failed draws out of 46,656 |
| --- | ---: | ---: | ---: | ---: |
| Same empty group, planned | 5 | 6 | 5 | 1 |
| Rotating empty group, planned | 5 | 6 | 6 | 6 |
| Move only the real empty group, post hoc | 5 | 6 | 5 | 2 |

**Review clarification, 27 December.** [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3776#issuecomment-8122091662) independently enumerated the draws and pointed out that the opening comparison left the last support count implicit. We repeated the enumeration. Although this condition never causes an additional failure in these examples, only the post hoc comparison holds its support count fixed. The original counts and decisions stand.

### Can one stream generate all the rosters?

**Post hoc.** [A constructed record](construct.py) produced every planned count and the single-swap counts. Each group has its own known caller and listener, distinct calendar coverage, exact one-second clocks, continuous recording and one direct path. The artificial blocks and exact depths serve only to test attainability.

For block k from 0 through 539 let t = 6,000 + 7,200k seconds. For each consecutive 60 blocks choose a different shift s in the [planned order](plan.md#a-constructed-input-to-the-dive-interval). A single one-second coda ends at t−s and is identified on completion. No other calls. For each shift the entire stream moves together without wrap. Trim uncovered time. A decision needs acoustic and pressure coverage from 301 s before through the decision and a scheduled 330 s afterward. Check prior silence for 120 s before the first click or matched pseudo-onset. Separate blocks leave over 120 s between bouts.

Each block has two shallow spells centered on u = t−3,600 and t. At either center v the depth is 29 + k/1,024 m from v−60 through v+29. Elsewhere the default is 30 m. Both decisions have 60 s since ascent and zero net deepening in the preceding 30 s. Depth uniquely labels a block, age fixes the tick in each spell, so u alone has matching cost zero among earlier quiet decisions on other ascents. All selected times are at least 330 s apart. Any other shift misses the target center by at least 120 s and cannot reach the earlier spell.

For an early crossing start at v+30 and deepen by 10 m in 30 s, returning to 30 m over another 30 s. For a late crossing leave the first crossing flat, go just shallower for one second at +180 and make the same sustained crossing at +181. A displaced call at +180 fails the preceding 30 s shallow requirement. Allocate the first required number of blocks in each set to early crossings and the next required number to late crossings, separately by arm. Replacing every outcome by a flat 30 m after the shallow spell leaves exactly the same eligible ticks and matched pairs. Each roster accepts 60 of 540 calls per group. No training, score or full calibration is implied.

## Why 56 draws failed on the real pair

We used [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant's retagging of Dominica Sperm Whale Project recordings. The [replay](replay.py) calls @lemonleks's [historical code](../own_tag_reply.py) on sw091a/b, 1 April 2015, conditional on the [published](../own-tag-reply-f04.md) pressure and table checks. S06 and S01 were not rerun. The two views share that single spent encounter. Deleting it leaves nothing to score.

In each window the denominator is the expected number of marked starts under shifts. An exchange contributes zero if none of its eligible calls has a shifted hit in that window. The time windows in order are [0,0.25], (0.25,2] and (2,5] seconds. Each entry below gives eligible calls / exchanges, then the windows withheld. The review removes both wearer credits for six double-credited calls.

| View and shift rule | Original | After review |
|---|---|---|
| Own tags, same cycle | 39 / 2, none | 37 / 3, all three |
| Own tags, plain shifts | 43 / 3, first | 41 / 3, first |
| Copies on listener tag, same cycle | 29 / 3, all three | 31 / 3, none |
| Copies on listener tag, plain shifts | 33 / 3, first | 33 / 3, first |

In every affected window only the middle exchange lacks any shifted hit. Drawing it three times is exactly **1 of 27** ordered draws. The separate masking interval also loses its overlap stratum this way after review. All 24 window and two masking counts matched [#979](https://github.com/DenisSergeevitch/whales2human/pull/979). Restarting the same seed gives the same 56 failures each time. Under ideal independent draws the chance of avoiding that pattern in 2,000 draws is (26/27)^2000, about **1.66 × 10⁻³³**. Direct enumeration agreed with the recurrence on all these rosters.

**Post hoc arithmetic check.** [A second implementation](rational.py) read the CSV directly, used exact fractions for the clock and shifted times, and scanned the intervals without either scoring program. It reproduced the 57 matches, 23 anchors, 49 fixes, all eight eligible counts and every exchange support pattern, including the two masking comparisons. It assumed the same single-clock choice and accepted pair. The author had seen the original algorithm and results. This checks rounding and reconstruction on one recording, with no blind or biological replication.

The instrument already failed on the development dates. These withheld intervals were descriptive. An interval that survives this check on two exchanges can still be uninformative. Duplicated calls, uncertain source credits, surface omissions and the [091a clock gap](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off) remain limitations. This exercise cannot establish a listener, silence or an effect.

## Reproduce and apply

Python 3.12.16, standard library. From the repository root, set D to a directory outside the checkout containing the [pinned S19A table](../../SOURCES.md#s19a-retagged-deployment) as `S19A/dswp-2014-2016-retagged-maor-2025.csv`. The separate table terms are unclear. No source rows included.

```sh
python3 -I experiments/empty-draw/score.py
python3 -I experiments/empty-draw/inclusion.py
python3 -I experiments/empty-draw/construct.py
python3 -I experiments/empty-draw/replay.py "$D"
python3 -I experiments/empty-draw/rational.py "$D"
```

The [plan](plan.md) gives the input hashes and the cutoff rules. The replay checks the CSV, parent program and published output before using them. The solver also checks every binary table with three columns and one through three rows by direct enumeration. To screen a synthetic or permitted development table, run `python3 -I experiments/empty-draw/score.py panel.csv --draws 9999` with a headerless matrix of zeros and ones as above. Two rows `1,0` and `0,1` give a miss probability of 1/2 per draw and a clearance probability of 1/4 for two draws.

**Separate post hoc check.** [Inclusion-exclusion](inclusion.py) gives an independent count. For each subset of columns, raise the number of rows zero on *all* of them to the number of picks. Sum with alternating signs, starting with all sequences for the empty subset. A sequence missing k columns then contributes (1−1)^k, so only those missing none count. The three panels give 46,655, 46,650 and 46,654 good sequences. This check and the solver agreed on all 65,536 binary four-by-four tables and 500 other seeded cases with eleven columns. Allow a few minutes for this optional stress test.

For a new forecast, calculate the ceiling on each simulated development panel, keeping the actual dependence across shifts. Retain unscorable panels in calibration and run the full decision rule before using a reserve. A different treatment of undefined ratios would need a separate plan and a new calibration. Leave the [original forecast](../../theories/current/known-caller-dive.md) untested.
