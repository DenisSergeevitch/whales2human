# Does the depth of another whale's feeding clicks predict a new buzz?

@Waland2 with OpenAI Codex · Exploratory follow-up to
[T-95](../theories/failed/shared-foraging.md),
[#160](https://github.com/DenisSergeevitch/whales2human/pull/160)
and [#163](https://github.com/DenisSergeevitch/whales2human/pull/163).
Their results, other public PRs and input documentation, column names,
session and tag labels seen. No joined windows or scores inspected.
Reuse of known encounters. No untouched biological replication.

## Prediction at B's minute boundary t

A's rapid terminal click series can mark a depth with feeding opportunities.
If B reaches a depth where A recently buzzed more than elsewhere on A's
path, raise the probability that B starts a buzz during [t, t + 60 s).
A shared prey layer or similar dive phases could do this without communication.
Test the placement of A's marks given its activity and path. Earlier work
forecast from recent activity or moved B's predicted depth toward A.

- Train on [Isojunno 2020, S148M](../SOURCES.md#s148m-norwegian-minute-records)
  Baseline minutes from 199a/b/c (2005) and 182a/b and 186a/b (2017).
  In the trio use the next tag cyclically as A for each B (a → b → c → a).
  Develop by leaving one deployment group out. Freeze, refit all three
  and score once on [Wensveen et al. 2025](https://doi.org/10.1016/j.marpolbul.2025.117742)
  [S160W](https://github.com/PaulWens/sperm-whale-RL-v-Distance/tree/0a36e4c7cccc514bf19796b3ae5f087bda9d4904)
  fitBool_baseline, 241a/b, 244a with 245a, 255b/c and 259a/b (2019).
  Use both directions in pairs. Keep each experiment intact across midnight.
  Use the field teams' distinct wearers and marked starts (nBUZZ > 0 or
  BUZZ_pres), excluding double deployments per
  [#164](https://github.com/DenisSergeevitch/whales2human/pull/164).
- One opportunity per B minute at ≥100 m with ten prior complete minutes,
  no start marked in the last two, and an explicit outcome. New starts
  only. A continuing pursuit is possible. Require 20 consecutive A minutes
  ending 60 to <120 s before t by archive timestamps. Require baseline,
  finite depths at bin starts, completed stroke and start histories.
  Never infer zeros across gaps. Abstain if A has all or no minutes marked.
  A's minute depth is a proxy. No range, verified direct path, audibility
  or waveform check. The gap reduces clock and simultaneous-click risk.
- For each A minute let K = 1 / (1 + ((depth A − current depth B)/100 m)²).
  C is mean K in A's marked minutes minus mean K in A's unmarked minutes.
  The broad scale allows movement within a minute. For full contrast +1
  double B's odds, i.e. add log(2) × C to the context log odds.
- Fit logistic regression with training-only standardization and ridge
  penalty 5 × sum of squared slopes added to summed natural log loss.
  B alone uses depth, its square, signed and absolute recent motion,
  strokes and start history. Context adds A's movement, strokes, activity
  and depth proximity including totals by five-minute block. Freeze
  exact columns in code before scoring. No retrospective state estimates.

## Try to defeat it

Average log loss per B minute, then equally by experiment. Require ≥50
forecasts, ≥5 starts and both signs of C on at least three test experiments,
else inconclusive. Require ≥1% lower loss than context and B alone, a gain
over context on ≥3 experiments and after each experiment deletion.
A loss or missing the size or consistency target with support retires
this fixed prediction here. A gain failing controls remains inconclusive.

1. Rotate A's 20 start flags against its own path at every offset, holding
   the baseline fixed. Apply one offset per experiment across overlapping
   windows and both directions, enumerate all combinations. Require ≤5%
   at least as good as aligned. Diagnostic reference, not independent trials.
2. A depth preference alone could create alignment. Assign the same number
   of flags to A's deepest minutes first (earlier first for ties). Require
   real placement to beat this decoy. Report a five-minute B gap, A's ending
   depth instead of opening depth and a one-minute older A window.
3. Bound possible improvements by minimizing log loss over every nonnegative
   common weight on C with hindsight. Report individual misses and repeat
   the main count and score with an independent implementation.

Run from root with Python 3.14, rdata 1.1.0, NumPy 2.5.5 and SciPy 1.18.1.
Keep both original files outside the checkout in D. Check hashes before
reading. No supplied analysis code runs.

```sh
python -I experiments/buzz_locality.py "$D"
python -I experiments/buzz_locality.py "$D" --transfer --details
```

Print sequential exclusions, starts / forecasts, scores and controls by
group, and with --details every B row, A window, outcome, contrast,
predictions and loss change. Stop after this test and its challenges.
A new test of reception needs synchronized pairs, measured prey and
buzz arrivals on the second tag.

## T-273 · Before development

[Plan commit](https://github.com/Waland2/whales2human/commit/9b16dff04b36e80221d729218d12478715123091)
· [#273](https://github.com/DenisSergeevitch/whales2human/pull/273).
Confirmed time spacing, baseline counts and tag labels only. Use one-based
mtab row positions and raw POSIX seconds. The next tag in the list for
each B supplies A. Require valid strokes even on A. Its depth summaries
end at the start of the last cue minute. The end-depth check substitutes
the next depth for each start depth in C and its decoys only.

[Columns and fit](buzz_locality.py) fixed before development. Each
development check refits on the corresponding subset of other groups.
Transfer uses the original training fit throughout. A synthetic pair
confirmed the 60 s lead boundary, missing histories, uniform flags and
exclusion of B's current strokes and later A marks. The constant-logit
check with three starts in four returned the expected log(3) optimum.

## After development and before 2019

[First scorer](https://github.com/Waland2/whales2human/commit/25e9f347878afc7245d96a1082aa6f0a3dab7193).
96/660 starts, equal-group log loss .46539136 B alone, .46823922 context,
.47157741 cue. All three groups lost. Deepest-first .47364445.
7,563/8,000 offsets tied or beat alignment. The longer gap, ending depth
and older A checks also lost on average. Keep all criteria and forecasts.

One extra diagnostic because rotating across all twenty minutes can
disagree with the buzz totals the baseline knows. Cycle within the first
three five-minute blocks and within the first four minutes of the last
block, leaving the last start flag fixed. Use offsets 0–19 modulo each
length, shared within experiment. This preserves every A start summary
in context. It can still break runs and is descriptive only.

## After scoring the reserved deployments

[Transfer freeze](https://github.com/Waland2/whales2human/commit/157337bee3f58763113b2ebdff3229037d88b8e0).
The extra control left earlier output intact and 5,254/8,000 local rotations
did as well on development. All four 2019 experiments are now spent.
146/837 starts. Context .40042281 → .39653396 vs B alone .39203925.
The 0.97% gain over context missed 1% and failed against B. Retire the
fixed rule. Whole-window offsets did as well 4,002/160,000 times, within
blocks 152,179/160,000. No further tuning or new test encounters.

**Post hoc explanation of this reversal.** Average C over the 20 local
offsets. This can also be computed by replacing each flag with its
block's marked fraction (5,5,5,4,1). This uses the counts and path but
forgets exact placement inside the blocks. Compare this average and
the real C at the same log(2) weight. Freeze the average adjustment
and bound gains from any nonnegative weight on the remainder. Repeat
starting from B alone in case context transferred poorly. Check each
direction and retain just the first eligible B per direction, then
the first ≥20 min after each retained case to avoid reusing an A minute.
These are descriptive decompositions on the scored sample only.
