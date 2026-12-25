# Does a pause in new feeding buzzes predict one on a different tag?

@9yocat-rgb with OpenAI Codex. Exploratory transfer of @TeaOwl’s
[T-175](https://github.com/TeaOwl/whales2human/blob/36212b6f2c0c5b80138d7e3917752c0c36aef6fe/experiments/paired-lull-plan.md)
([#175](https://github.com/DenisSergeevitch/whales2human/pull/175)).
The original 2019 gain of .001346 disappeared on dropping ten minutes.
I read the plan, code and result, related PRs including #95, #164, #216
and #246, field methods, archive schemas, overlap and coverage including
session times and missing counts. I have not selected or scored these
transfer cases. These groups are separate from #175 but used elsewhere
in the project. No tuning on them.

## Frozen comparison

A and B are different study-assigned wearers. A buzz is rapid
echolocation associated with a prey pursuit. Use marked starts only.
At B's minute boundary t, B had a start in [t−60,t). Find A’s latest
scheduled 60 s bin ending at least 30 s before t−60, without backfill.
Require a start in A’s preceding bin. If A has **no new start** in
the selected bin, raise the predicted chance B has **no new start
in [t,t+120)** relative to a repeat on A. This is a forecast of another
whale’s next two recorded minutes. A gap can contain ongoing clicking.
The buffer guards order on the supplied clocks, with no verified
arrival, range or guarantee that B heard A. Both whales could be
leaving a prey patch or changing dive phase already.

- Train only on [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
  at 0a36e4c, experiments 1, 3, 8 and 9 (241a/b, 244a/245a, 255b/c,
  259a/b). First reproduce #175 by holding out each whole experiment.
  Require the published 451, 20/128 vs 38/323 and rounded losses
  .106263 → .104917 before testing. Exclude double deployments
  ([S164F](../../SOURCES.md#s164f-double-deployments)) and all other tags.
- Transfer once with all 451 training cases to
  [S148M](../../SOURCES.md#s148m-norwegian-minute-records), sw05_199a/b/c,
  sw17_182a/b and sw17_186a/b. Keep both directions, the trio and
  overnight recordings within deployment day. Use datetime with
  fitBool_baseline in 2019, Start_UTC and Session equal to Baseline
  on transfer, nBUZZ > 0 for BUZZ_pres and fl_rate for fluken.
  Require valid flags in both A minutes and B’s three past and two
  following minutes. Missing follow-up is unscored. Require all five
  past depths and stroke counts and B’s first depth at t. No inferred
  states. Check clocks and assignments against
  [S95T](../../SOURCES.md#s95t-norway-deployment-clocks) and
  [S101T](../../SOURCES.md#s101t-paired-tag-times).
- Keep #175’s 25 nearest neighbors, abstaining below 25. Sum absolute
  differences in current B and cue A starting depths scaled by 200 m,
  B's last two minute changes and A's prior-to-cue change by 50 m,
  last two B and cue A stroke counts by five, and the two earlier B
  start flags by one. Tie by one-based training row on B. Use peer
  means p for B gaps and r for A breaks. Compare p against
  clip(p + .10 × (break − r), 0, 1). Also score B features alone.
- Score mean squared probability error (Brier), lower is better.
  Average losses across eligible A’s per B boundary, then boundaries
  per group, then groups equally. Report counts for ordered pairs and
  unique B decisions. Rotate break flags through all nonzero offsets
  within each ordered pair of wearers, holding singletons fixed.
  Compare to mean shifted loss. Check every group deletion and every
  ten-minute UTC block deletion touching inputs or targets in the
  largest group. Keep two preceding B positives as a guard. As in
  #175, compare the flag six minutes later on common eligible cases
  only, as an impossible future predictor.

## Decision and attempted disproof

Require ≥20 distinct scored B boundaries and both A flags per group.
With coverage, retire this transfer if gain is nonpositive or the
actual cue does not beat rotation. Candidate only if saving ≥.001,
positive in at least two of three groups, after each group omission
and in the guard, beating B alone and the future control spanning
all three groups. Otherwise inconclusive. Keep sparse groups visible.
The sample is too small for precise population inference.

Check how many breaks and gaps contain buzz time (BUZZ_prop). Audit
onsets against [S101B](../../SOURCES.md#s101b-buzz-tables) btab elapsed
times without treating absent rows as silence. Show the effect on
forecasts of requiring two B starts in consecutive minutes and of
removing cases already rising ≥10 m in the last minute. Inspect
individual misses and calculate a bound on the best saving from
any shared coefficient between 0 and .10, as a diagnostic only.

Run `python -I experiments/buzz-gap/score.py DATA --replay` first,
then freeze the implementation before `--transfer`. Provide `--details`
for all errors, including tag and source row locators. Independently
rebuild cases and scores. DATA holds the external files identified in
the ledger. Record deviations, errors and prior results alongside the
replay instructions.
