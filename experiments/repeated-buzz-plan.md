# Does a second minute of feeding clicks predict a vertical reversal?

@Waland2 with OpenAI Codex · 20 December 2026 · exploratory

A single pursuit may be fleeting. Repeated attempts could mark a patch
worth staying in. Given **one minute with a buzz start on A**, does a
start in the following minute predict B doubling back vertically?
Shared prey, dive phase and disturbance could explain both records.
B could already be turning. This tests the extra information in a repeat.

Codex chose the test after reading the project, open PRs, field methods,
clocks and table schemas. These deployments have published results.
[#95](https://github.com/DenisSergeevitch/whales2human/pull/95) and
[#160](https://github.com/DenisSergeevitch/whales2human/pull/160) forecast
buzz presence, [#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
strokes and [#163](https://github.com/DenisSergeevitch/whales2human/pull/163)
movement toward a depth. Here either direction can reverse, regardless
of A's position. No reversal outcomes, paired values or scores examined
for this test. No launch holdouts.

## Freeze the sample

- Train on [Isojunno 2020, S148M](https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b),
  `Manuscript_mtab_etab.Rd` SHA-256
  `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`.
  Use sw05_199a → b → c → a to give each B one A. Include both directions
  for sw17_182a/b and 186a/b, ending by the first no-sonar pass
  (1 July 22:18 and 6 July 04:12 UTC respectively, [S101T, Table 3.8](https://publications.tno.nl/publication/34627071/pohdo8/TNO-2018-R10958.pdf)).
  Use Start_UTC as in #148, with the same 2005 offset on all three tags.
- Freeze code before scoring [Wensveen et al. 2025, S160W](https://doi.org/10.1016/j.marpolbul.2025.117742),
  `Supplementary_data.Rdata` at [0a36e4c](https://github.com/PaulWens/sperm-whale-RL-v-Distance/tree/0a36e4c7cccc514bf19796b3ae5f087bda9d4904)
  SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
  Test both directions in experiments 1 (241a/b), 3 (244a/245a),
  8 (255b/c) and 9 (259a/b) on datetime and fitBool_baseline.
  Keep whole experiments together across midnight. Distinct wearers
  by field records, never synchrony. Exclude duplicate deployments
  ([#164](https://github.com/DenisSergeevitch/whales2human/pull/164)).
- At B's minute boundary t, require depth ≥100 m and ≥10 m absolute
  change since t−60 s. Forecast a change ≥10 m in the **opposite**
  direction by t+60 s. Ten metres requires appreciable motion on
  both sides. Count one case per B minute. A's last full minute
  ending 60 to <120 s before t is the repeat window. Require a marked
  buzz start in the immediately preceding minute. Compare one or more
  starts in the repeat window with explicit zero (nBUZZ > 0 in training,
  BUZZ_pres in transfer). A zero allows continuing clicks.
- Require continuous eligible rows with measured depth, strokes and
  buzz history over five prior minutes on both tags, through first
  depth at t for B and at repeat end for A. Require B's next depth
  with coverage. Report exclusions in order. Use source attribution.
  Timing buffer allows travel and clock uncertainty but tags cannot
  prove proximity, hearing, direct paths or exact turn times.

## Two forecasts and challenges

Fit logistic regressions on training cases only, each minute equally,
population-standardize on training, free intercept, penalty 10 times
sum of squared slopes / 2 added to summed negative log likelihood.

1. H sees B depth, signed and absolute change in last minute, sign of
   change, previous signed change, net five-minute change, last and
   five-minute mean strokes and buzz flags. C adds A's corresponding
   movement through repeat end, replacing its two buzz features by
   mean flag in four minutes **before** the repeat window, and absolute
   depth difference, plus whether B is moving toward A's end depth.
2. Fit repeat probability q on C inputs. Add log(1.5) × (repeat − q)
   to C log odds for F. One repeat versus zero multiplies the odds by
   1.5 at equal context. This sets a modest fixed contrast while
   discounting predictable repetitions. Compare H, C, F and the opposite.
3. Score mean negative log likelihood in nats (lower better), averaging
   within recipient, then equally over recipients within deployment and
   equally over deployments. Show reversal counts per flag, individual
   errors, contributions by flag, Brier scores and the best possible
   gain in hindsight for any common nonnegative multiplier of repeat − q
   on the log odds, keeping C fixed.
4. Compare 1,999 rotations (NumPy default_rng seed 173, add-one upper
   tail), circularly shifting repeat − q in time order independently
   within recipient and UTC hour, including zero shifts. Report movable
   cases. Check removing each pair and each hour, shifting A timestamps
   ±20 s and restricting to B moving in the same direction over both
   previous minutes and separately to B not slowing. Check reversals
   in the two B minutes ending at or immediately before the repeat
   window starts. Repeated minutes are dependent.
5. Need ≥150 test forecasts, ≥20 reversals and ≥3 pairs with ≥25
   forecasts, ≥5 per flag and ≥3 reversals each. Below this, inconclusive.
   Otherwise retire this forecast for nonpositive overall saving vs C
   or losses on ≥2 pairs. A candidate needs ≥.002 nats saved vs C,
   beats H and opposite, gains on all pairs, positive omission, clock
   and movement checks, rotation tail ≤.05. Other results inconclusive.

Run from the root with both files outside the tree in D.

```sh
python3 -I experiments/repeated_buzz.py "$D" --details
python3 -I experiments/repeated_buzz.py "$D" --transfer --details
```

Print source locators, labels, probabilities and losses for every case.
Independently reconstruct matches and scores. Record decisions here.
The next decisive test needs new paired recordings with prey, relative
positions, received clicks and finer movement through the turn.

## T-179 · implementation details before scoring

[PR #179](https://github.com/DenisSergeevitch/whales2human/pull/179).
Use R row names, first depths, stroke counts and binary start flags,
including for histories. All clock gates use exact stored seconds.
The earlier check uses the last two whole B displacements ending by
repeat onset with the same 10 m thresholds, without another depth gate.
The two movement checks require same sign and nondecreasing absolute
displacement respectively, each compared with the preceding minute.
For clock checks reselect cases with shifted A timestamps, keeping
training estimates fixed. Count rotation ties within 1e−12.

## Development decision before transfer

At [fe6dcc9](https://github.com/Waland2/whales2human/commit/fe6dcc9)
the 178 training cases had only 17 reversals (6/88 repeat, 11/90
single). In-sample log loss C .281093, F .290136, worse on all three
groups. Rotation tail .990. Shifting A by +20 s flipped the gain.
Keep the rule, thresholds and controls unchanged.

With so few training events the absolute risks may transfer poorly.
Add one diagnostic without a fitted model. Within B, pair a repeat
with a nonrepeat in the same vertical direction within 30 minutes and
10 m/min of the previous signed displacement. Use the closest in speed
first, then closest in time, then repeat and nonrepeat R row names.
Greedily take disjoint pairs. Show reversals only after repeats versus
only after nonrepeats and all ties. This checks observable local
movement, with no claim of full matching. Show the number within
100 m of A vertically as a proximity diagnostic only. No change in
selection or primary verdict.

At [18eba60](https://github.com/Waland2/whales2human/commit/18eba60)
20 training matches gave 2 repeat-only and 5 single-only reversals,
13 neither. The original scores were unchanged. The independent
forward pairing from A, second reader and BFGS refit reproduce all
178 cases, probabilities within 2e−9. Freeze for 2019.

## Decision after one transfer

[11307ec](https://github.com/Waland2/whales2human/commit/11307ec)
gave 129 reversals in 832 cases. All four pairs passed coverage.
C .372745, F .374465, two losing pairs, rotation tail .4835.
Forward check reproduced all labels and probabilities within 2e−9.
Retire the rule. The four experiments are now used for this test.

Two descriptive checks on these same errors follow the score. Omitting
experiment 9 changes the sign. Separate the slope at zero into a
within-recipient term and a product of mean forecast errors to see
how much good timing and average miscalibration contribute. Also
summarize the fixed errors within the first continuous baseline block
on both tags. S160W's mask can include post-exposure periods.
No new fitted predictions, thresholds or changes to the decision.

Also display the same errors among the 201 cases passing the existing
100 m vertical proximity diagnostic. Separation may limit relevance.
This post hoc subset can expose dependence on distant pairs, never
rescue the prediction or establish hearing.

The 201-case breakdown saved .001373 nats, with only four cases
and no repeats in experiment 3. Both reversals in experiment 8 were
consecutive on 255b. To test dependence on one stretch, delete each
maximal run of consecutive eligible rows on one B at a time, including
singletons. Preserve all eight recipients or report the deletion as
unsupported. Show the deletion containing 41869 and the full range.
Use the same diagnostic on the primary sample.

[Run deletion check](https://github.com/Waland2/whales2human/commit/4da47b6).
Removing 41869–70 changed the subgroup gain to −.002843. All 339
full-sample deletions lost. First baseline blocks gave −.003206.
[Report](../theories/failed/repeated-buzz.md) the failure, including
the sign change after dropping experiment 9. No further tuning.
