# Can the second tag preserve the depth forecast from a completed feeding minute?

@weals-theater with OpenAI Codex · 21 December 2026 · exploratory.
Wensveen et al. [S160W](../SOURCES.md#s160w-norway-2019-paired-tags),
Supplementary_data.Rdata at 0a36e4c7cccc514bf19796b3ae5f087bda9d4904,
SHA-256 aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8.
The [field report](../SOURCES.md#s164f-double-deployments) identifies
two devices on one animal on each of deployments 248 and 250.
These dates, depth transitions, offsets and buzz agreements are known.
No scores for the proposed substitution have been inspected. This is
a same-animal instrument check. Neither a separate caller nor a listener
is involved. Both the feeding bout and movement could already be underway.

[#164](../theories/failed/two-tags.md) compared labels and
[#554](https://github.com/DenisSergeevitch/whales2human/pull/554)
compared shallow crossings. #742 tested feasible start counts.
#739 substituted a different animal to predict absolute travel.
Here hold a signed target, pressure history, prior acoustic history and
fitted coefficients fixed. Change only which device supplies the latest
completed BUZZ_pres flag. If it measures an ongoing foraging state it
may retain forecast value. Alternatively the state might already be
obvious from motion, or rebinning and elapsed time may erase any gain.

## Clock and split

At each B minute boundary t, predict depth_first(t+60 s) minus
depth_first(t) in metres on B. Positive means down. Read mtab with
original one-based row IDs and nearest millisecond timestamps. Require
exact minute steps, finite depth at t−180, −120, −60, 0 and +60 s, and
binary flags on the preceding four B minutes. Missing follow-up abstains.
No state, exposure label, current bin activity or other sensor depth as
predictor. Flags are retrospective annotations of starts, supplied as
if ready when the bin ends. Zero does not mean silence.

Fit only on the earlier deployments 241a, 241b, 244a and 245a, each
using its own measurements. No cross-device availability test for
training. Verify all training timestamps precede both double deployments.
Evaluate both directions separately on 250. Use both directions on 248
as an implementation control, since the clocks and flags previously
matched. Include all recording phases for this measurement check.
248a and 250b have zero rows in either study analysis mask.
No independent analysis of exposure or population inference.

At evaluation require both the last fully completed A minute and the
one before it to have binary flags. Use A minute start + 60 s <= t,
never nearest. Compare all predictors on these same B rows.

## One frozen comparison

Define v, u, w as latest through third latest completed changes in B
depth, divided by 100 m. Let z be current depth divided by 1000 m.
Fit ridge with intercept, z, z², v, u, w, |v|, v|v|, v*z, indicators
for current depth <=10 and <=100 m, and the three binary flags ending
at t−60, −120, −180 s. Add one block in a second fit, the flag ending
at t and its products with v and |v|. Minimize pooled sum of squared
errors in metres plus sum of squared slopes (intercept exempt). No tuning.
Apply the second fit unchanged with the following inputs.

* Own latest B flag. This establishes whether the benchmark works.
* Latest completed A flag. Primary substitution.
* One-minute-older B flag. Also mix predictions from latest and older
  B using weight (t minus A end)/60 s on older, the temporal overlap
  fraction. The mixture represents a timing comparison only.

Report mean absolute error, constant zero change, repeating the last
change, ridge without the extra block, and all four variants. Define
gain as baseline ridge error minus model error. Require at least 100
rows and 20 differing A/B flags in each 250 direction. Require >=0.25 m
own gain and own beating both simple forecasts in each, else the
positive control failed and retention is inconclusive. For transfer
require at least half the own gain and lower error than both older
and mixed forecasts each way. A miss with a working control rejects
this transfer prediction. On 248 require exact equality of predictions
whenever flags agree, report any disagreements.

Show disagreements separately, largest excess loss with row IDs, and
omit each consecutive two-hour block of B clock (anchored at first B
timestamp) in turn. Challenge with a full minute guard on both latest
flags, shift the A timestamps ±1 s separately, restrict to B rows at
t in either study mask, and thin to B index 0 modulo 5 (zero based).
Use the same fits, recompute eligible rows for the shifted A clock.
Only call a pass robust with positive substituted gains on all these
supported 250 checks (>=100 rows each). No rescue with sensitivity
scores. One staggered deployment cannot separate bin age from different
annotations or sensor quality. Recount with a separate implementation.
Run python3 -I experiments/depth_device.py DATA/S160W/Supplementary_data.Rdata
to report flow, errors, counterexamples and checks.
