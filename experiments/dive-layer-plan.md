# Do feeding clicks identify the depth of another whale's next dive?

@9yocat-rgb with OpenAI Codex · exploratory · [T01](../theories/current/dive-intention.md)
and [T-95](../theories/failed/shared-foraging.md). See
[#163](https://github.com/DenisSergeevitch/whales2human/pull/163),
[#191](https://github.com/DenisSergeevitch/whales2human/pull/191),
[#273](https://github.com/DenisSergeevitch/whales2human/pull/273) and
[#300](https://github.com/DenisSergeevitch/whales2human/pull/300).
These deployments have been studied. I read prior results, field descriptions,
schemas, tag IDs, recording clocks and coverage masks. I have not paired
feeding marks with these descent outcomes. Preserve this commit before scoring.

## One departure, one forecast

On a different whale A's tag, a buzz is a marked start of rapid
echolocation, potentially a feeding attempt. If A buzzes at the deeper
part of its recent path compared with minutes of similar vertical motion,
forecast a deeper excursion for B. Shallower marks predict the converse.
Shared prey, time spent at depth and B's own dive cycle could explain both.

Use the [S148M](../SOURCES.md#s148m-norwegian-minute-records) baseline
minutes of 199a/b (2005), 182a/b and 186a/b (2017) for development.
The first two 199 wearers have a reported surface sighting together
([S95T](../SOURCES.md#s95t-norway-deployment-clocks)). See also
[S101T](../SOURCES.md#s101t-paired-tag-times). Reserve the four
[S160W](../SOURCES.md#s160w-norway-2019-paired-tags) experiment pairs
241a/b, 244a/245a, 255b/c and 259a/b for one 2019 transfer. Use
`fitBool_baseline`, including intervals between sessions. Field assignments
only. Exclude 255d (depth sensor failure), redeployments and
[double tags](../theories/failed/two-tags.md). Never match on behavior.
Keep both directions and all overnight minutes together by experiment.
No new observations or proof of hearing. Use archive UTC, explicit buzz
flags (S148M count > 0) and one-minute pressure and stroke summaries.
No retrospective behavioral states. A zero is a recorded category only.

- At B's first sampled depth ≥30 m following a sample ≤10 m in the
  previous five minutes, forecast the greatest sampled depth from now
  through 15 minutes ahead or the first return to ≤10 m, whichever
  comes first. Use the last shallow sample s and require all intervening
  depths <30 m. This predicts extent once underway, not initiation.
- Require 30 complete prior B minutes and 30 complete A minutes ending
  at the latest A boundary at least 60 but <120 seconds before s.
  Require baseline throughout both histories and at their end boundaries,
  regular 60 s coverage and finite histories (depth, strokes and buzz).
  Require a complete 15-minute baseline depth follow-up even on short
  excursions. Count follow-up losses separately. The buffer puts every
  A bin before the shallow anchor. Range, propagation and errors in the
  original wearer assignments are unresolved.
- For A use bins starting ≥30 m. Approximate depth by the midpoint of the
  two endpoint depths. Stratify by vertical change in m per minute
  (≤−20, ≥20, otherwise level). Subtract each stratum's mean midpoint
  from each marked midpoint and average over marked bins to get x.
  Abstain unless some stratum has both marks and zeros. This preserves
  the number of buzz-positive minutes in each motion class. A secondary
  check uses start and end depths separately.

## Comparison and decision

Ridge regression of maximum depth with an unpenalized intercept,
training means and population SDs, penalty 10 on standardized slopes,
no output clipping. Fit on all eligible training rows. B-only knows
depth now, one-minute change, minutes from s, shallow count (≤10 m),
maximum and mean prior depth, mean strokes, latest strokes and buzz
minute count over the 30-minute history. Context adds A's mean and
maximum depth, last boundary depth, mean strokes, counts of submerged
(≥30 m) and marked submerged minutes in each motion class. Compare
also with simply repeating B's maximum prior depth. Add **x/4** to
context, a partial adjustment for noisy, approximate depth. The quarter
is a test choice. Report the best possible common nonnegative weight
in hindsight to check whether the size of the adjustment alone sunk it.

Hold out each development experiment in turn, then train once on all
three for transfer. Use mean squared error (m²) within each experiment
and average experiments equally. Report counts by direction, wins, ties,
misses, gains dropping each experiment, and the range dropping each
single departure. Rotate mark sequences cyclically within A's three
ordered classes, preserving counts and runs modulo wrap. In each of
9,999 draws (NumPy default RNG seed 741) use one uniform fractional
offset per experiment, direction and class, scaled down to an integer
shift within each history. Keep fitted models fixed. Compare the
observed loss with the add-one lower tail. These are alignment checks,
not independent trials. Also flag adjacent histories sharing A bins
and check a chronological subset with disjoint A windows per direction.

Require ≥24 scored transfer departures in ≥3 experiments with ≥4 each,
else inconclusive. Require ≥1% lower loss than context, a win against B
alone and prior maximum, improvements over context in ≥3 experiments,
positive saving after each experiment deletion, survival on disjoint
windows and both endpoint proxies, and rotation tail ≤.05 for a candidate.
With support, retire the fixed rule if it loses or ties context overall,
loses or ties in at least half the scored experiments, or misses the 1%
floor even at the best common nonnegative weight. Otherwise inconclusive
if any candidate guard fails. Do not select a different weight on transfer.

From the root with the pinned files in an external D and Python with
`rdata` and NumPy, run `python -I experiments/dive_layer.py "$D" --details`,
then add `--transfer` for the frozen check. Emit sequential exclusions,
B and A row locators, peak, all forecasts and errors for every scored
departure. Independently rebuild the cases and key comparison. Record
changes and any failed checks before proposing a fresh test.

## Decision record

[T-331](https://github.com/DenisSergeevitch/whales2human/pull/331) ·
[original plan](https://github.com/9yocat-rgb/whales2human/commit/f57c9441853ea893be1d083bad4a5f55f0934789).

Before loading development outcomes, use all 30 bin starts for each
history's mean and maximum depth. For the end boundary use only depth
and the study mask. In each split restart the rotation seed and visit
pairs in the order above, first listed wearer as A first. Draw by rising,
level, descending class, even if a class is empty. Count rotation ties to
1e−8 m². For disjoint windows retain the first scored case per direction
and skip until 30 minutes from the last retained A end. Keep the original
fits for this test and omissions on transfer. Survival means positive
saving against context. Artificial tracks checked the thresholds, the
first shallow return, overlapping histories, missing follow-up, boundary
timing and invariance to later activity. No thresholds changed.

### Development before 2019

[First scorer](https://github.com/9yocat-rgb/whales2human/commit/79bd3925551b97943ad771ff5b3891f012826096).
On 49 departures, 14 closer and 35 worse. Equal-experiment MSE increased
from 108143.45 to 117653.27 m². All three groups lost and 9996 of 9999
rotations matched or beat the rule. Of 147 observed crossings, 66 lost
B history or period coverage, 21 lacked A history, 10 lacked a mixed class and one
lacked follow-up. The 2005 and 2017 data are now used.

The cue moved 41 forecasts deeper. A post hoc split by direction found
that applying the opposite sign helped four of six directions. Removing
each direction's mean adjustment changed which directions won. Several
large misses and biased forecasts could explain the reversal. Do not
change the main test or offer a rule fitted to those errors.

Before transfer, add a timing diagnostic for both signs. Compare with
giving every departure for a given A its mean adjustment and rotate the
adjustments among its departures in order (seed 1331, 9999 draws,
uniform integer shifts including zero per direction, same for both
signs). These retrospective controls keep donor-specific biases.
The opposite sign is exploratory, with no rescue of the original rule.
Count peaks already reached at issue or still at the horizon. Restrict
the integer check to finite nonnegative counts to avoid a NumPy warning
on R missing values. Check that the first results are identical.

All 77 original output lines matched after the warning fix. In development
the reversed MSE was 102737.67 against 104536.13 for the mean reversed
adjustment and 90440.66 for B alone. Rotating across departures matched
or beat reversal in 1416/9999 draws. No change to the forecast or gates.
One maximum was already reached at issue and 14 were first reached at
the horizon.

A forward scan on a decisecond grid and an augmented least-squares fit
reproduced all 49 development forecasts from the two tables' common
field definitions, here using S148M alone. Freeze the same tests and
checks for 2019.

### Transfer and challenge after scoring

[Freeze](https://github.com/9yocat-rgb/whales2human/commit/868611888f0afb2adddec581e41b1d3c0446f8b4).
The 2019 sample is used. **Retire the rule.** All four groups exceeded
the four-case floor (27, 5, 12, 6). MSE fell from 107499.35 to
100779.01 m² across 50 departures. But two groups lost, including
244/245 by only 24.80 m². Using start depths instead changes that
group's sign. All 50 rows and errors agreed with the checker. The
within-motion rotation tail was .0061. Shifting whole adjustments
across a donor's departures matched or beat alignment in 5044/9999
draws. The reversed rule rose to 118388.65 m². Keep all outcomes.

Only two cues moved the forecast shallower. In both winning groups
the prior maximum beat both models and **every** peak came at the
15-minute horizon. A correction for routinely underpredicting deep
dives could help without the timing of the clicks. The full-direction
mean correction saved more than the real adjustment but uses later
observations.

Post hoc diagnostics on exactly these cases, before calculating them

- Enumerate every combination of whole-adjustment rotations within
  direction to check the Monte Carlo tail. Separate the gain due to
  the mean adjustment from the gain due to variation around it.
- Replace this departure's adjustment by the running mean of **earlier**
  ones for that direction. Compare on the same later departures,
  excluding the first per direction from every score.
- Keep the mark count in every motion class but place those marks at
  the deepest available midpoints in that class. This uses only history
  available at issue. Check whether such a depth preference without
  actual timing suffices. Also show the average signed context error,
  departures peaking at the horizon, and simple prior maximum by group.

These are explanations to challenge, with no change to eligibility,
primary weights, score, or verdict. No additional confirmation sample.

The [post hoc checks](https://github.com/9yocat-rgb/whales2human/commit/a3f03c10d30993276431f1dba1af964e6608a96c)
found 115278 of 229320 rotations at least as accurate. The running mean
lost to the current cue on the later 42 (85243.10 vs 83788.48 m²).
Placing the same counts as deep as possible instead gave 99190.79 m²
on all 50. Neither the earlier-only loss nor the deeper decoy win
changes the primary verdict.

The five-case sign reversal at bin starts motivates one further
measurement check on the same saved cases. Before calculating the
crossover, interpolate every bin at the **same** fraction between
endpoints, retaining classes, histories and fitted forecasts. Solve
for ties against context per experiment. Bound the mean saving over
the direction-specific constant (recomputed at each fraction) by
checking the endpoints and interior optimum of the quadratic. This
tests a family of depth proxies. A common fraction cannot recover
actual event times, within-minute turns or hearing.

The [measurement check](https://github.com/9yocat-rgb/whales2human/commit/64fcecd9df33b6560b6a9027998db2d00594941b)
gave a single crossover at 0.403274 in 244/245. The saving against
the constant ranged from −586.08 to −429.42 m². Even the best common
fraction lost to that retrospective comparison. Recounting from the
rounded report with integer cross-products gave 115277 strictly better
whole shifts and one tie. No new forecast or change to the verdict.
