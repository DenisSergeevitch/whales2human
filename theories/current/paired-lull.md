# T-175 · Does a gap in feeding buzzes forecast a gap on another tag?

**Correction, 26 December 2026.** With missing starts restored,
the [2019 forecast fails](../failed/paired-lull.md). Excluding
affected dives preserves the original inconclusive score. The
[other deployments](buzz-gap.md) remain a separate question.

## Original result before the plot audit

**Inconclusive.** On 451 occasions one whale had started a feeding buzz
after the other whale's cue window closed. Adding a break in the other
whale's buzz starts then improved the forecast of a two-minute gap on
two of four deployments. A small average saving disappeared when we
left out the smallest deployment group or even ten minutes of that group.

@TeaOwl with Codex · [#175](https://github.com/DenisSergeevitch/whales2human/pull/175)
· [Plan](../../experiments/paired-lull-plan.md)
· [Replay and all errors](../../experiments/README.md#paired-lulls)

## Timing and alternative explanation

[Wensveen et al. S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
supply per-wearer minute flags for the start of a terminal echolocation
buzz. Use the distinct paired deployments in their Table 1. We rely on
the team's acoustic assignments, with no raw check for echoes, distance
or audibility. Exclude other tags including 255d (depth sensor failure)
and the double deployments discussed in
[#164](https://github.com/DenisSergeevitch/whales2human/pull/164).

A recorded a start in one minute. In the next minute either A started
another buzz or there was no marked start (a break). This second minute
ended 35 to 85 seconds before the beginning of B's last minute, assuming
the GMT stamps mark bin starts. B recorded a start in that last minute.
At its end, forecast no marked start in either of B's next two minutes.
A positive flag can cover several starts and a zero can include an
ongoing buzz. Neither proves the presence or absence of feeding.

This order rules out B having already completed the predicted gap.
It cannot rule out a dive phase change already in progress. Shared prey
or dive cycles could make gaps predictable in either time direction.
To account for movement, find 25 similar histories in other experiments,
using both depths, prior vertical changes, stroke counts and B's previous
starts at the [fixed scales](../../experiments/paired-lull-plan.md).
Keep both directions and midnight crossings together. Estimate the gap
probability from those histories. Add .10 times the difference between
A's break indicator and its peer frequency, clipping to [0,1].

These four groups overlap [#160](https://github.com/DenisSergeevitch/whales2human/pull/160),
[#163](https://github.com/DenisSergeevitch/whales2human/pull/163) and
[#170](https://github.com/DenisSergeevitch/whales2human/pull/170).
This exploratory comparison asks about interruptions following documented
activity on both tags. It supplies no independent replication.

## Forecasts and checks

Counts show B gaps per opportunity. Brier loss is squared probability
error, lower is better. Rotate A's break flags through all nonzero
offsets among eligible minutes within each ordered pair, holding the
peer forecast fixed. This retains prevalence and order on the eligible
sequence, but not real elapsed gaps.

| Experiment and pair | A repeated | A broke | Baseline | With break | Rotated |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 · 241a/b | 21/163 | 9/70 | .093686 | .096270 | .096253 |
| 3 · 244a and 245a | 3/10 | 3/11 | .155200 | .149131 | .153685 |
| 8 · 255b/c | 6/56 | 3/17 | .096526 | .094318 | .098728 |
| 9 · 259a/b | 8/94 | 5/30 | .079639 | .079949 | .081569 |
| Total counts, equal experiment losses | 38/323 | 20/128 | .106263 | .104917 | .107559 |

The saving .001346 exceeded the planned .001 and beat the rotation
mean. Improvements on two experiments fell short of three. Omitting
experiments 1, 3, 8 and 9 in turn from scoring gave gains +.002656,
-.000229, +.001059 and +.001898. Experiment 3 had just 21 cases.
At B row 5503, A row 6132 raised the probability from .120 to .196
and B had a gap. At 5762 it rose from .160 to .228 and B had a start.
The raw gap fraction in this group was slightly lower after a break.

- Requiring two consecutive B minutes with starts retained 319 cases.
  The losses were .096886 baseline, .095978 with cue and .097714 rotated.
- On 267 cases A also had coverage and a start immediately before
  the comparison minute six minutes later. Substituting that later flag
  gave .148787 versus .136104 with the actual cue and .145399 baseline.
  This uses future information only for a diagnostic. Just six cases
  in experiment 3 account for most of that difference (.327728 versus
  .282451 there). The later comparison conditions on subsequent activity.
- [After the primary run](https://github.com/TeaOwl/whales2human/commit/5f2af14)
  we removed each ten-minute GMT block touching primary cases in
  experiment 3 and refitted. Removing 21:50–22:00 on September 2, 2019
  removed seven cases and changed the gain to -.001104. Removing
  00:10–00:20 on September 3 gave -.000047. Across 11 deletions the
  maximum was +.002097. Windows can touch multiple blocks. These are
  sensitivity checks on correlated records.

## Coverage and next test

Of 17,710 archive minutes, 8,774 belonged to the eight selected tags.
First exclusions were 1,723 incomplete or nonbaseline B histories,
5,176 lacking the required recent B start, 687 without eligible A
coverage and 733 without the earlier A start. No further field losses.
Four lacked valid baseline follow-up. No training abstentions. The 58
gaps are minute-window outcomes, not independent animals or click counts.

A separate row scan, scaled neighbor calculation and explicit cyclic
shifts reproduced all assignments, probabilities, errors and refitted
block gains within 1e-12 using the same decoded archive. A decisive
test needs fresh pairs with synchronized clocks and independently
audited buzz starts. Repeat the frozen forecast and require positive
gains after omitting each deployment, including the smallest.
