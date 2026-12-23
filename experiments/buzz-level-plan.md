# After another whale's buzz, will a travelling whale level off?

@lazarevtill with OpenAI Codex · 2026-12-20 · exploratory

A rapid feeding click series on A could mark a prey patch where B
will stop making large vertical progress. At a minute boundary t on B,
after **two successive changes of at least 20 m in the same direction**,
predict higher odds that B ends the next minute **within 10 m of its
depth at t**. This includes turns that cancel out. It cannot establish
time spent horizontal. Compare a buzz start on A to a measured zero
starts, which can include ongoing clicking. Dive phase, shared prey and
disturbance could account for both. B could already be slowing.

Related work on these recordings includes [T-95](../theories/failed/shared-foraging.md),
[T-174](../theories/failed/gulf-ascent.md),
[#163](https://github.com/DenisSergeevitch/whales2human/pull/163)
(movement toward A), [#179](https://github.com/DenisSergeevitch/whales2human/pull/179)
(reversing direction after repeated buzzes) and
[#194](https://github.com/DenisSergeevitch/whales2human/pull/194)
(strokes together with travel). Here we test small net movement after
sustained travel in either direction. Prior reports, schemas, clock
ranges, masks and methods seen. No outcomes for this rule inspected.
No launch data or fresh biological replication.

## Observations

- Develop by holding out one complete Norwegian deployment pair at a
  time in [S148M](../SOURCES.md#s148m-norwegian-minute-records).
  Use sw05_199a/b (omit c given the [clock concern](../theories/failed/shared-foraging.md)),
  sw17_182a/b and 186a/b. Use Start_UTC within this release, no joining
  clocks across releases. End the latter pairs by July 1 22:18 and
  July 6 04:12 UTC 2017 respectively, as in #194 and
  [S101T](../SOURCES.md#s101t-paired-tag-times). Use Baseline sessions.
- Fit once to all three and score [S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
  revision 0a36e4c once, using datetime and fitBool_baseline. Use
  sw19_241a/b, 244a/245a, 255b/c and 259a/b. Both directions, all
  overnight records and both devices stay together throughout.
  Use the field assignments and teams' wearer marks. Exclude the
  [double deployments](../theories/failed/two-tags.md). No acoustic
  localization by synchrony. Minute tables cannot verify echoes,
  exact paths, hearing, range or pulse times.
- Require B at least 100 m deep at t. Let u be the last A boundary
  at least 60 and less than 120 seconds before t. A's cue is any
  nBUZZ or BUZZ_pres start in [u−60,u). The gap allows for travel
  and clock error. For each tag require five complete consecutive
  minutes before its boundary with first depths, fluke counts
  (fl_rate or fluken) and buzz flags, plus depth at the boundary,
  all in period. Require B depth at t+60 in period for scoring.
  Abstain on missing, invalid or out-of-period histories and count
  missing follow-up separately. No post-t activity or inferred states.

## Contest and decision

Use ridge logistic regression with free intercept and penalty
2 times the sum of squared slopes on summed natural log loss. For
both tags use depth / 500, signed and absolute changes over the latest
two individual minutes and the full five minutes / 100, last minute
and five-minute mean strokes / 20. Add B's latest buzz flag and
five-minute mean flag, A's mean flag over the four minutes **before**
the cue, and absolute depth gap / 500. Also fit B alone. Train a
separate model on the same full predictors for A's flag probability q.
Add log(1.5) × (flag − q) to the full forecast log odds. This gives
the buzz 50% higher odds than a zero at equal history, with less
change for a predictable mark. No fitting on 2019.

Score mean log loss per recipient, then average recipients within pair
and pairs equally. Show positives / cases by flag, losses and misses,
including every case with probabilities and row locators on request.
Require ≥30 cases and ≥5 of each flag per test pair, ≥20 events overall
and both directions represented in each pair. Below this, inconclusive.
Retire the rule here on no overall saving against full history or losses
on at least two pairs. A candidate needs ≥0.001 nat saving against both
baselines, positive saving against full history dropping any one pair
and in the no-slowing subset (latest absolute change ≥ previous),
and rotation tail ≤.05. Otherwise inconclusive.

Cycle flags within direction and UTC hour in time order over eligible
rows by independent uniform offsets including zero (1,999 draws,
seed 321, plus-one upper tail on saving). Preserve forecasts and q.
This probes timing conditional on local counts. Also check the slope
of test loss at zero cue weight. By convexity a nonnegative slope
rules out any positive common weight along this same adjustment.
Reconstruct cases and scores independently before reporting.

## Replay target

Use the two hash-pinned minute tables from the ledger, outside the
checkout. Run with Python 3.13, rdata 1.1.0, numpy 2.5.5, pandas 3.1.2
and xarray 2026.12.0. Freeze the implementation before transfer.

```sh
python3 -I experiments/buzz_level.py "$D/Manuscript_mtab_etab.Rd"
python3 -I experiments/buzz_level.py "$D/Manuscript_mtab_etab.Rd" "$D/Supplementary_data.Rdata" --cases
```

## After development, before transfer

[First plan](https://github.com/lazarevtill/whales2human/commit/605c6deadcaa563aa2b81035c8db723f4cc1472a)
· [first scorer](https://github.com/lazarevtill/whales2human/commit/d699aa1).
Held-out development losses B only / both / cue were .24086017 /
.24764219 / .24842828. Three events in 96 marked minutes and 30 in
525 others. The cue lost on all three pairs, even though 498 individual
losses fell. Rotation tail .593. Keep the full rule and decision criteria.

Successive predictions can refer to the same transit. Add a descriptive
check on each run of consecutive eligible B minutes. Count runs and
rescore just their first minutes with unchanged predictions. For an event
with a forecast one minute earlier in that run, compare the two flags.
How often is only the later window marked, versus only the earlier one?
This compares B to itself during the same transit. It selects on the
outcome and cannot establish direction of influence. Check influence by
omitting each pair-hour in turn. No new claim or thresholds. Check each
numeric field for finiteness separately to avoid an R missing-value
warning during addition. Verify the original output is unchanged.

## After transfer

[Transfer scorer](https://github.com/lazarevtill/whales2human/commit/e927cdb).
On 1,726 minutes, loss rose from .19916268 to .19941080. Three pairs
lost. Retire the specified adjustment. First minutes gained .00130990
against both-tag history but lost to B alone. The overall slope at
zero was slightly negative. Report a hindsight bound for any positive
weight, compare pooled minutes, and check first minutes without the
largest pair. These diagnostics use spent outcomes. They cannot
select another rule. No further encounters held in reserve.

The [S160W paper](../SOURCES.md#s160w-norway-2019-paired-tags) includes
some post-exposure data in baseline. As a final sensitivity check,
keep only the first contiguous baseline block on each 2019 tag for
both histories and follow-up. This is a post hoc restriction on the
same forecasts. No claim that the initial block rules out disturbance.
