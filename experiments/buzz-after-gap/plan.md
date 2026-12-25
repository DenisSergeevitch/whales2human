# Does the timing of A's feeding buzzes predict B starting after a gap?

@karasunokami with OpenAI Codex · 22 December 2026 · exploratory

[PR #1226](https://github.com/DenisSergeevitch/whales2human/pull/1226)
[retired its general forecast](../../theories/failed/buzz-weights.md)
but found a lead on all four 2019 groups after two minutes without a
new B start. At the same number of marked minutes, **more recent
starts on A should improve the forecast of B starting in the next
minute**. Shared dive phase, persistence in hunting or a changing
prey layer could put both on similar schedules.

## Swap the archives

Keep the [rule](../buzz-weights/plan.md), reverse the fit and evaluation
archives and specify the two zeros now. This tests transfer of the rule,
including refitting the background probabilities. It cannot give blind
confirmation. I have seen #1226 and its subgroup, [#1180](../buzz-order/),
[#547](../buzz-within/), [#1230](../../theories/current/buzz-history.md),
[#1233](../../theories/current/buzz-dive-swap.md) and earlier results on
these recordings, including [#368](../buzz-direction/) and
[#878](../../theories/failed/buzz-second.md). The old test groups
here contributed to the parent's fits. Before this commit I checked the
public queue, methods, metadata, headers and file hashes. I have not
computed this reverse test. No fresh encounters reserved.

| Role | Release and whole recording dates | Tag suffixes |
| --- | --- | --- |
| Fit only | [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), 2019 Aug 29–30, Sep 1–3, Sep 12–13, Sep 16–17 | 241a/b, 244a/245a, 255b/c, 259a/b respectively |
| Evaluate | [S148M](../../SOURCES.md#s148m-norwegian-minute-records), 2005 Jul 18–19 | 199a/b/c together |
| Evaluate | S148M, 2017 Jul 1–2 and Jul 5–6 | 182a/b and 186a/b separately |
| Timing audit | [S101B](../../SOURCES.md#s101b-buzz-tables), same 2005 and 2017 tags | Same seven views, no extra trials |

Use [the pinned reader](../buzz-direction/score.py) for the two minute
tables. Check S101B Data Sheet 1 and its btab CSV against the ledger.
Keep both directions, midnight crossings, other sensors and annotations
(including overlapping S299R and S429C) together. Exclude all other
tags, uncertain dates and same-animal double deployments. No guarantee
of different individuals across groups. Use study masks, recording clocks,
and field teams' assignments independent of this timing test. See
[#401](../../theories/failed/norway-pair-separation.md) and
[S95T](../../SOURCES.md#s95t-norway-deployment-clocks),
[S101T](../../SOURCES.md#s101t-paired-tag-times) and
[S164F](../../SOURCES.md#s164f-double-deployments). Proximity is uncertain
or unlikely on evaluation dates. No waveform, clock drift bound, verified
direct arrival or hearing. Predict annotations only.

## Freeze the decision

For each ordered pair and B minute boundary t at depth ≥20 m, require
five complete baseline minutes on B up to t and five on A ending 30 to
under 90 seconds before t (latest qualifying grid slot). Use finite
first depths, stroke counts and start flags as in [T-547](../buzz-within/score.py).
Assume B's boundary depth available. On evaluation require explicit zero
starts in both last B minutes. Predict ≥1 attributed buzz start in
[t,t+60 s). A zero permits ongoing clicks. Count missing or nonbaseline
targets separately by cue and never fill gaps. Record every miss.

Fit the [T-1180 models](../buzz-order/README.md#calculation) on all
eligible 2019 minutes without the two-zero restriction. Keep penalty 10,
fit-only scaling and the original model inputs. H uses B's earlier buzzes,
strokes, depth and movement. C adds A's earlier activity, motion,
depth separation and lag. M averages the parent update over A's five
flags in every order at fixed count and motion, recomputing the expected
latest flag. Add to logit(M) the [T-1226](../buzz-weights/score.py)
term d = log(1.5) × (2,1,0,−1,−2) · flags / 4, newest first, to get our
forecast R on the log-odds scale. Also reverse d.

## Decision and attempts to disprove

Primary saving is M minus R mean log loss in nats. Give each B minute
one vote (average its eligible A losses first), then each deployment
group one vote. Keep the same (A,B,B-row) intersection across all
clock settings. Hold the a clock fixed in each evaluation group and
move each other device independently by −15, 0 or +15 seconds. Rebuild
lags and histories with relative offsets in both directions. These
81 settings are stress tests, not measured clock errors.

- Require ≥20 distinct B targets with mixed A histories (1–4 marked
  minutes) and both B outcomes per group on reported clocks, else
  inconclusive. With support, retire if nominal saving ≤0 or fewer
  than two groups improve. A candidate needs ≥.001 nats in every
  setting, nominal wins over H, C and reversal, positive saving after
  each group deletion and a win over the rotation mean in each group.
  Otherwise inconclusive. Report all 27 ordered group resamples as
  sensitivity, not independent-minute uncertainty.
- Rotate d over scored times within each ordered pair, continuous B
  baseline stretch ≥20 m and fixed A count. Average all circular shifts
  including zero, holding M fixed. Report movable support. Compare B
  activity before A's newest minute with the target. Also require zero
  recorded buzz time in B's two prior minutes as a sensitivity.
- Check the time bins against all S101B starts with the
  [recording origin](../../theories/failed/buzz-strokes.md#why-the-clock-matters).
  On histories with matching counts, replace each occupied A bin's
  center by the mean actual start within it (add mean fraction of
  minute minus 0.5 to its integer weight before scaling). Compare on
  identical rows. This checks within-minute timing, without changing M.
- For fixed M, use concavity to bound the possible benefit of any
  common nonnegative multiplier on d. No secondary analysis can rescue
  a failed primary prediction.

Run `python3 -I experiments/buzz-after-gap/score.py DATA --rows ROWS.csv`
with private paths. Independently rebuild the forecasts from the
verified sources, perturb future marks, audit clocks and show individual
counterexamples. A listener test needs close pairs with synchronized
recordings, measured arrivals, continuous behavior and prey observations.
