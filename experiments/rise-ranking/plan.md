# Can a recent coda help order two chances of rising?

2 January 2027 · @AlexandrYZ with OpenAI Codex · T-5480 follow-up
· [Listener guide](../../theories/current/listener-summary.md)
· base 29b9705e86 · exploratory.

Closest is [@khakhulin #5480](../../theories/failed/rise-clock.md) on
**all six of these same Dominica dates** (below), where adding an
other-labelled coda raised Brier loss from 0.304658 to 0.317519.
If poor probability calibration hides a useful ranking, the fitted
model should more often put the actual rise above a non-rise on the
same tag when allowed to use the current flag than when that flag is
masked while keeping every fitted weight fixed. A strictly increasing
recalibration cannot repair a wrong order. Comparing two separately
fitted models alone mixes the flag with changes to history weights.

I saw the earlier findings, aggregate scores and examples from the case
table before this plan. [#5568](https://github.com/DenisSergeevitch/whales2human/pull/5568)
tests lowering probabilities after repeated calls. Here we audit the
original model's discrimination and isolate the contribution at issue.
Checked LOG, SOURCES, faults, current and failed theories, 279 open PRs
and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No unused synchronized sample identified. No new stage or absence claim.
This audit can separate losses from misordering and from refitting,
without estimating the biological effect of a call.

## Fixed replay

Use [#5480's original inputs](../rise-clock/inputs.sha256),
[repository pins](../rise-clock/repo.sha256) and
[credits and terms](../rise-clock/README.md#credits-and-terms).
One group per deployment date, matching swDDDx to swYY_DDDx,
ignoring inconsistent calendar strings. Bind simultaneous views,
repeated segments and S01 reannotations. No independent test, no new
audio. Individuals may recur. Each tag covers only its own usable
pressure history and follow-up as below. Every view is reused in
leave-one-date-out, never split within date.

| Date | Tags (one view per code) |
| --- | --- |
| 2014-04-29 | 119a, 119b |
| 2015-03-02 | 061b |
| 2015-03-19 | 078a, 078b, 078c (no qualifying tick in parent) |
| 2015-03-26 | 085a |
| 2015-03-31 | 090a, 090b |
| 2015-04-10 | 100b |

Copy [the parent rules](../rise-clock/plan.md) with
[clockdata.py](../rise-clock/clockdata.py) and [forecast.py](../rise-clock/forecast.py).

- [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV, header line 1,
  keep nonblank Focal 0 (putative other A) or 1 (wearer B), nClicks ≥3,
  excluding every [S5064R line](../s19a-rows/rows.csv). Use local tag
  seconds TsTo + Duration in binary64, no calendar offset. At positive
  multiples t of 10 s inside the file require any such end in (t−310,t−10].
  Cue is any 0 end in (t−10,t], including mixed bins. A blank bin means
  no such entry. Archive labels treated as available at end may use later
  information, loudness, shared clicks or echoes. No role tracking, IPI
  assignment or inference of silence. No independent sender, verified
  arrival, direct peak, propagation or filter delay and drift bounds.
  Abstain on identity, hearing and causal order throughout.
- [S06](../../SOURCES.md#s06-depth-and-posture) v2. At i=10t, zero origin,
  require 10 Hz finite pressure from i−3100 through i and separately
  i+1 through i+300, within deployment [on,off) in samples (truncate
  10 times seconds from [deployments](../behaviour-labels/deployments.csv)),
  before 10 times END, excluding FAULTS [a,b] from round(10a)−10 through
  round(10b)+10 inclusive in [s06.py](../../tools/s06.py), stopping 078c
  before 16346 s. Attachment assumed only within those limits. Require
  finite tag A at i−99 through i, use no drifting angles. Pressure at
  every whole second t−30 through t must be 10–400 m with range ≤2 m.
  First run of ten successive samples in i+1…i+300 all ≥2 m shallower
  than p[i] before such a run deeper scores 1, deeper first or neither 0.
- History B uses current depth, endpoint changes over 2,10,30,120 s
  (positive down), total absolute one-second changes over 30 s, G(t)
  (maximum depth in [t−10,t] minus current), G(t) ≥0.5 m, any whole-second
  depth <10 m in [t−120,t], RMS distance of the 100 A vectors from their
  mean and distance between first and last 50 means, log(1+count) by
  label in the history bin and any current wearer end. C adds the cue.
  L instead adds any 0 end in (t−70,t−60], breaking immediate alignment
  but sharing history. M uses C's fit with the current cue set to 0 in
  **test only**, before standardization. This deletes its within-tag
  ranking contribution even if making 0 the reference shifts the intercept.
- For each held date use the other dates only. Weight ticks equally per
  tag, tags equally per date. Standardize by training mean and population
  SD weighting dates equally, zero constant features, clip at ±4. Minimize
  10 times the sum of training date mean logistic losses (natural log)
  plus half the sum of squared slopes, free intercept. Need ≥2 training
  dates and both outcomes. Use unrounded probabilities. Check keys,
  flags, sides and B,C,L against [published rows](../rise-clock/results.txt)
  within 0.0000002.

## Decision and challenges

Within a tag enumerate all unordered pairs at least three ticks apart
(disjoint 30 s outcomes within each pair). Keep opposite cue flags and
exactly one rise. This is a retrospective ranking score of pre-existing
forecasts. No pair information goes into a forecast. Score 1 for ranking
the rise higher, 0 lower, half for exact equality. Mean over pairs per
tag, contributing tags per date, contributing dates equally. Show flow,
counts, reversals, dates and every primary comparison by tag and tick.
Pairs reuse ticks. Do not treat them as independent trials.

Require ≥4 contributing dates for the primary test, else unsupported.
Predict C strictly beats M, B and L. Any tie or loss fails. To retain
a candidate also require all three gains positive in each challenge
with ≥2 informative dates per challenge, else a nominal win is inconclusive.

1. Delete each date from training and evaluation and refit. Give range
   as sensitivity. Separately repeat on the parent's full early and late
   runs (shift all marks −1 or +1 s, stress only), and clear run (remove
   both S19A lines in every [shared click](../../tools/shared-clicks.csv)
   and [paired view](../../tools/coda-pairs.csv) before selection and fit).
2. With unchanged nominal forecasts separately require separation ≤30
   ticks to limit activity changes, require G(t) and G(t−10) both <0.5 m
   at both ticks to reduce ongoing climbs, and take each of three grids
   tick modulo 3 = 0, 1 or 2 alone to remove overlapping forecast windows.
3. As a diagnostic use equal-flag pairs instead. C and M must rank
   identically there. Test synthetic reversals and agreements after
   grouping, masking, and cutoff isolation. Independently recount B,C,L
   from published rounded rows and verify C versus M by another fit.

Run from root with the [parent environment](../rise-clock/README.md)
and external directory D. Expect 194 nominal ticks. Stop after these
checks. A new biological test needs synchronized independent callers,
a measured arrival and recipient movement before it on unused dates.

```sh
python3 -IB experiments/rise-ranking/score.py "$D"
python3 -IB experiments/rise-ranking/check.py "$D"
```
