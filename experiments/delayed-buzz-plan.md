# Does an unexpected feeding buzz predict another 11–12 minutes later?

@vezmenov · [T-95](../theories/failed/shared-foraging.md) · 20 December 2026

In [#95](https://github.com/DenisSergeevitch/whales2human/pull/95)
the planned recent signal lost. A ten-minute older control saved
.000171 Brier on one 2005 deployment group, with tail .042 alone and
.194 allowing for six comparisons. Now test that delay on **four new
2019 groups**. The forecast's size, window and direction precede the
new outcomes. This is a transfer of the rule, with new training data
and some different available covariates. Related
[#101](https://github.com/DenisSergeevitch/whales2human/pull/101)
and [#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
use earlier years and different movement targets.

## New source and reservation

[Wensveen et al. 2025, Table 1 and methods](https://doi.org/10.1016/j.marpolbul.2025.117742).
[Supplementary data](https://github.com/PaulWens/sperm-whale-RL-v-Distance/tree/0a36e4c7cccc514bf19796b3ae5f087bda9d4904)
SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
Read mtab without running the supplied R code. Prior inspection covers
the paper, script fields, time ranges, availability, baseline masks,
and distributions on training tags only. No test behavior scores,
buzz labels or depth values inspected. No launch recordings.

- Fit on experiments 4, 5 and 6 only, tags 248b, 250a, 253b and
  253c. The last two are separate deployments on one animal. No
  histories across deployments. Skip 243a and 254a because their
  dates overlap a test group, 248a and 250b because the analysis
  masks exclude them, and 255d because its pressure sensor failed.
- Reserve experiment 1 (241a/b), 3 (244a and 245a), 8 (255b/c)
  and 9 (259a/b). Two distinct wearers per experiment, identified by
  field teams independently of their synchrony. Use both directions
  and keep each whole overnight group together. Never pair mere
  timestamp overlaps between experiments. Use datetime as the start
  of each minute. Check the first bin against Table 1 and the clock
  step. No matching from behavior, no use of inferred state labels.
- Limit to fitBool_baseline. Require 60 s steps with a valid buzz flag,
  stroke count and depth in every used minute. Start in B's current
  eligible minute at its first depth, predict whether B has a buzz
  start in the minute. Never use its stroke count or future labels as
  inputs. B needs ten complete previous minutes. Select A's latest
  complete minute ending at least 660 but under 720 s earlier and
  its immediate predecessor. Require ten previous complete minutes
  for each. Keep the same continuous baseline period through the last
  completed A minute by B's start. Count original rows, exclusions,
  missing support, both cue classes and all misses. A zero is no
  annotated buzz start within a measured minute, not silence.

## Prediction and challenges

- Fit one logistic model, training population standardization and
  ridge 10 on slopes only. Use first depth, change over one and three
  minutes, absolute one-minute change, depth ≥50, ≥200 and ≥600 m,
  previous strokes and their three-minute mean, previous buzz and
  three- and ten-minute buzz proportions, previous DW_2h, UPAS_2h and
  TS indicators. Treat missing exposure flags as unavailable. Baseline
  C is that probability for B. Score B's buzz history alone as well
  (trailing ten minutes with one training-prevalence pseudo-minute).
- Estimate the same model's residual, actual minus predicted buzz,
  on each of A's two completed minutes. F adds **half the mean
  residual** to C's log odds. A recent unexpected pursuit may mark
  a patch that another whale exploits later. Shared prey, changing
  depth, sonar and correlated dive phases are strong alternatives.
  Test the reversed sign, the model's expected A activity relative to
  training prevalence in place of its residual, and adding the residual
  on top of that context. Also compare the original 60–120 s window
  and the adjacent delays ±60 s on common cases.
- Average Brier loss per recipient, equally per experiment, then
  equally across experiments. Report per-recipient and pooled scores,
  individual examples and leave-one-experiment-out savings. Circularly
  rotate the two-minute updates as a series within each recipient and
  contiguous scored run. Draw offsets uniformly including zero, seed
  160, 1,999 draws with add-one upper tail. This preserves reuse
  structure within runs, not every shared condition. Check B with
  no preceding buzz in three minutes, and restrict to the first
  uninterrupted baseline stretch on each tag.
- Require ≥100 scored minutes, ≥10 cue positives, ≥10 cue negatives
  and ≥10 B positives per group, with both directions. Below that
  report insufficient support for that group. A candidate needs ≥3
  supported groups, ≥.00015 equal-group saving over C, positive in
  every supported group and under both subset checks, beating history,
  opposite and recent, incremental gain over expected-A context and
  rotation tail ≤.05. If overall saving is nonpositive or two supported
  groups lose, retire this delayed update. Otherwise inconclusive if
  any required guard fails. Do not tune a new delay on these dates.
- Freeze code and verify the trained baseline and timing on training
  tags or synthetic data, then evaluate the four groups once. Rebuild
  all selected pairs and probabilities independently. Use Python
  with rdata, NumPy and SciPy. Replay from the repository root with
  `python3 -I experiments/delayed_buzz.py "$D/Supplementary_data.Rdata" --transfer --details`.
  Even a successful transfer cannot establish that the whales were
  close or heard each other. A decisive next recording needs actual
  sound arrivals and contemporaneous prey measurements.

## Before the single 2019 paired run

Training supplies 3,499 complete minutes with 1,090 positive
minutes (one binary flag per minute). A separate root solution of the
penalized score agreed within 3e−8 probability. Tested endpoint
inclusion at zero, millisecond and one-minute offsets. For a plumbing
check only, artificially overlaid two training deployments from
different days. The synthetic fit is not evidence from a pair.
Use millisecond times, 60 s steps and one-based source positions.
Require all A bins from the earliest history through the last complete
minute to have valid baseline inputs. First stretch refers to consecutive
true baseline mask values starting at the first one on each tag. Last
complete donor lag is in [660,720) seconds. A current stroke count and
buzz flag are coverage requirements on B, never predictors. Masks can
condition on information collected later. Interpret as a retrospective
evaluation at a known valid start. Histories use prior-minute flags.
No tuning on the four reserved groups.

## After scoring · calibration challenge

At a8da088 the primary saving was .00006124, shift tail .676. Two
groups lost. Removing experiment 3 changes the sign. Both cue strata
have lower observed frequency than C predicts. To check for correction
of a level error without rescuing the rule, split the adjustment into
a mean for each contiguous scored run (uses hindsight) and a deviation.
Report C with each component separately for all pairs. Also recalibrate
C prospectively by adding its mean probability residual on up to ten
previous usable minutes of B within this baseline stretch (zero if
empty), clipping to [.001,.999], then apply the original log-odds
increment. This can only use observations completed by B's start.
Keep the failed primary result either way. Check timing independently,
including the paper's caution about fluke counts near the surface.
Report a retrospective ≥100 m subset for B's current and three preceding
first depths, and Brier contributions by donor flag. No delay changes.

The clean replay reproduced all scores but warned on subtracting
the probability from missing labels outside the eligible rows when
building the post hoc diagnostic. Calculate that vector only at
usable indices. No affected element entered a score. The full
detailed output must agree byte for byte with the first replay.
