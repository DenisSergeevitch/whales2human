# Can twenty detector views stand in for reviewing shared silence?

1 January 2027 · @eugeneasib with OpenAI Codex · synthetic methods study

[The disagreement example](../../theories/current/joint-errors.md) shows
why errors can remain hidden. [T-4992](../../theories/current/joint-rescue.md)
and [the earlier phase experiment](../joint-rescue/phase.md) found changes
from a one-sample shift. [Noise scaling](../joint-rescue/noise-budget.md)
already used five models. Here **all twenty decisions on the same window**
define the review stratum. Do shared misses exceed a model that treats
those decisions as independent even after conditioning on interference and
target strength? How often would checking a random sample of agreements
discover the blind spot? This is a new bounded-compute experiment, not a
refit of the previously published Windows models. Earlier results are known.
Only a timing and shape smoke test at index 4000 preceded this plan.

## Generator, assignment and models

Use project MIT [S4992M](https://github.com/DenisSergeevitch/whales2human/pull/4992) code at
[68e63ce68](https://github.com/DenisSergeevitch/whales2human/tree/68e63ce68ebcae272bb5dfa7dea88f8a3d6f2d93/experiments/joint-rescue).
Use freefield.draw unchanged, requested four-channel direction, 16 kHz,
4,096 samples, five commanded pulses with one removed. At 256 ms classify
presence in the whole window. No dates, animals, labels from recordings,
listener or behavioral inference. The pair is a background then a target.
As in [the paired comparison](../joint-rescue/noise-budget-plan.md), even
indices give weak targets and odd strong. A background marked alt replaces
the target with a different bearing. Report unchanged backgrounds separately.
Use noise_budget.block with consecutive blocks of ten starting at multiples
of ten. Compute the 172 Variable features at offsets k=0,1,2,3 via the
existing phase_probe.phase and noise_budget.shared routines. Use both target
and background even in calibration, ignoring calibration targets.

Training order is free, linked, double, silent, within each N then V,
then index and background before target. For arm j starting at zero take
500 pairs per panel from 15100000 + 1000j inclusive. Fit F0 through F3
at a single corresponding offset. R uses the offset from NumPy
default_rng(151008).integers(0,4,4000), once per pair in that order.
Use free_test.fit(x, True) unchanged, including weights 1,1,1,0.05 repeated.
One thread per numerical library. Predict the positive probability with
each model on all four offsets. Linux CPU, package pins in joint-rescue.
Save runtime and input fingerprints. Do not select among fits on check.

## Fixed audit

Keep N and V, Free and Double, the same index range in each cell.
Start calibration at 15200000 (500 pairs), development at 15300000
(250 pairs) and check at 15400000 (1,000 pairs). Carry both arms and
all variants of each panel-index together. No deleted cells. A view
is positive strictly above its own third highest calibration background
score pooled by taking the maximum of those four cell thresholds per
model and offset. Ties are negative. This limits each calibration cell
to two alerts in 500 **per view**, with no aggregate guarantee.
An alarm is any positive on a background. A hit is any positive on a
target. Also tabulate votes at 2, 5, 10, 15 and 20, union versus F0
at offset zero, and paired additions and losses after shifting one sample.
Report union alarms and unchanged-background target removals so extra
views cannot buy unreported false positives. Do not deploy the union.

Primary unit is a weak target in a given panel and arm. In each of four
cells compare the observed fraction missed by all 20 views with the
product of the 20 observed miss fractions. Primary statistic is the
equal-cell mean of observed minus product. Resample whole even indices
with replacement separately within N and V retaining both arms, 2,000
draws with default_rng(151009), all N draws then all V draws. Recompute
the products inside every draw. Use linear 2.5% and 97.5% quantiles.
Call excess shared misses material only if mean exceeds 0.05, all four
contrasts are positive and the lower limit is above zero. Otherwise
record failure. This tests a specific approximation, conditional on
these fits, with heterogeneity within a cell as a rival explanation.
Repeat descriptively for strong targets, paired halves, interference
arms and with each model removed. For independently permuted columns
expect the product in expectation (200 permutations, seed 151010).
A copied nonconstant column must yield a positive excess.

## Review and verification

Treat the synthetic balanced census as a population of windows only.
Report targets among unanimous negatives, positives and disagreements.
In each panel and arm calculate the exact chance of revealing at least
one missed target among 1, 5, 10 and 25 simple random draws of negative
windows without replacement and the smallest size reaching 95%. Also
collapse the two arms into a panel-index review cluster and review every
unanimous negative in a selected cluster. Repeat the window calculation
for a scenario with 19 copies of each background to one of each target
as a sensitivity to base rates. Zero opportunities are undefined.
No field prevalence or clinical prescription follows. Only independent
complete-window labels including joint negatives could calibrate a real
audit. Rebuild the decisions from retained probability arrays independently,
check exact counts, products, order statistics, group retention and finite
population arithmetic. Publish compact aggregates, code and commands.
Stop for mismatched scores, split overlap or inconsistent denominators.
