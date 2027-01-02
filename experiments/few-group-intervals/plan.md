# Plan: how sure are we of three pooled results that rest on a few unlike groups?

2027-01-02 · `@lebedevilya` with an AI agent · **exploratory**. A recount of our own published group estimates. No new recordings. Written before any of the new intervals was computed. Never edited afterwards. Rules settled later go in dated notes below, before the score. Anything added after the score is called post hoc.

## Question

Three of our studies combine 12 clan or catalogue groups with a DerSimonian-Laird random-effects mean and the interval mean ± z · SE. With few unlike groups this interval tends to be too narrow. The seven Pacific clans also come from one collection. Does each pooled statement survive a safer interval, and what does it say about a new group?

| Study | Pooled statement | Null | Published interval uses z = |
| --- | --- | ---: | ---: |
| [T-5002](../coda-duration-allometry/plan.md), [#5002](https://github.com/DenisSergeevitch/whales2human/pull/5002) | slope α − 1 is below 0 | 0 | 1.96 |
| [T-5003](../terminal-gap-ratio-scaling/plan.md), [#5003](https://github.com/DenisSergeevitch/whales2human/pull/5003) | terminal-gap slope β is above 0 (the study's verdict was already "heterogeneous or null" on other rules) | 0 | 1.959963984540054 |
| [T-5076](../first-gap-duration-predictability/plan.md), [#5076](https://github.com/DenisSergeevitch/whales2human/pull/5076) | first-gap correlation, with click count, is above 0 | 0 | 1.96 |
| T-5076, second row | the same without click count (secondary, no note rests on it alone) | 0 | 1.96 |

## What was seen before

All group estimates, their standard errors and the published pooled values, intervals and I² (95 to 98%). [The catalogue holdouts](../gap-catalogue/README.md) ([#5412](https://github.com/DenisSergeevitch/whales2human/pull/5412), `@ignatnikitenko`) predicted each T-5076 catalogue from the others and noted that the pooled interval does not bound a cohort. [The count screen audit](../gap-score-audit.md) ([#5078](https://github.com/DenisSergeevitch/whales2human/pull/5078)) limits T-5076 to completed codas. Our open [#5648](https://github.com/DenisSergeevitch/whales2human/pull/5648) uses a Hartung-Knapp interval on whales and rhythm groups, not on these three results. We found no Hartung-Knapp or prediction interval for the three results themselves in the repository.

## Inputs

Only the three tracked summaries. A different SHA-256 stops the run.

| File | SHA-256 |
| --- | --- |
| `experiments/coda-duration-allometry/results.json` | `c2741772caffe0c9bbabc120a37697785e5183fb6527140e1b25d1b515eebbcf` |
| `experiments/terminal-gap-ratio-scaling/results.json` | `fb048c7f7dbf5e804d0942c9fed818cc636ec09073c38f3bf3982038d47d9dbc` |
| `experiments/first-gap-duration-predictability/results.json` | `dba4fae72061fe86d134c2f56e64eb99ab13c255f45d149c8455c51782d97012` |

Per group, estimate y and variance v, always the corrected (T-3340 copies left out) numbers that the pages lead with:

- **T-5002:** y = `delta`, v = `se_boot`². Groups from `primary_12_cohorts`, with `S782M_BAL` and `S782M_HEL` replaced by those under `sensitivities.S782M_t3340_dedup`. Published: `sensitivities.S782M_t3340_dedup.meta_12`.
- **T-5003:** y = `equal_date_slope`, v = `boot_se`². Groups from `corrected_t3340.primary.cohorts`, without `S19A_FOCAL`. Published: `corrected_t3340.primary.rollup_12.meta`.
- **T-5076:** y = `z` (Fisher), v = `var_z_boot`. Groups from `corrected_t3340.cohorts_12`, entry `primary` (second row: `uncond`). Published: `corrected_t3340.meta_12.primary_re` (`uncond_re`). Means and interval ends are turned back with tanh.

`S19A` was in none of the three pooled means and stays out.

## Three groupings

1. **Published, 12 groups.**
2. **Pacific as one, 6 groups (this one gives the verdict):** the seven `S02_` groups are first combined into one.
3. **One per collection, 4 groups:** `S02`, `S782M`, `S01`, `S03` (the text before the first underscore). This is the rule for groups that may share recordings: only groups of one source file can. Across the four files none are shared ([overlap list](../../SOURCES.md#which-recordings-overlap); the Galápagos years of S02 and S03 differ).

A combined group gets the DerSimonian-Laird mean of its members as y and 1/Σw as v, w being the random-effects weights. A group with one member keeps its numbers.

## Estimators

With K groups, w = 1/v, fixed mean m = Σwy/Σw, Q = Σw(y − m)².

- **DerSimonian-Laird:** τ² = max(0, (Q − (K−1)) / (Σw − Σw²/Σw)).
- **Paule-Mandel (check only):** τ² solving Σw(τ²)(y − μ(τ²))² = K − 1 with w(τ²) = 1/(v + τ²) and μ the weighted mean; 0 if the left side at τ² = 0 is at most K − 1. Found by bisection.
- Then w* = 1/(v + τ²), μ = Σw*y/Σw*, SE = √(1/Σw*).
- **Plain:** μ ± z · SE, z as in the table above. On 12 groups it must match the published interval within 1e-9.
- **Hartung-Knapp with floor:** q = Σw*(y − μ)²/(K−1), μ ± t(0.975, K−1) · SE · √max(1, q). The floor and t > z keep it from ever being narrower than the plain one.
- **95% prediction interval for a new group:** μ ± t(0.975, K−2) · √(τ² + SE²) (Higgins and colleagues 2009), DerSimonian-Laird.
- **Leave one group out:** the Hartung-Knapp interval without each group in turn, in all three groupings.

## Verdict rule

For each study and grouping, from the DerSimonian-Laird Hartung-Knapp interval and the prediction interval. "Excludes" means the whole interval is on the published side of the null.

- **stands:** both exclude the null.
- **group mean stands but a new group could go the other way:** the Hartung-Knapp interval excludes it, the prediction interval does not.
- **no longer shown:** the Hartung-Knapp interval does not exclude it.

The verdict of a study is the one of the 6-group reading. The words under 12 and 4 groups are printed beside it. The Paule-Mandel interval and the leave-one-out results do not change the word; any disagreement is stated. A dated note goes on a study's page when its word is not "stands". The old numbers stay.

## Was the old interval too narrow here?

Made-up groups with the real v and the fitted DerSimonian-Laird τ² of each study and grouping, true mean at the null: y ~ N(0, v + τ²), 20,000 worlds, `numpy.random.default_rng(20270102)`, a fresh generator per study and grouping, drawn as a 20,000 × K array. Count how often the plain and the Hartung-Knapp interval (both refitting τ²) exclude 0 on either side; 5% is nominal. Also how often the prediction interval holds a new true group value N(0, τ²), drawn after y from the same generator; 95% is nominal.

## Strongest rival explanation, and what this cannot show

A narrow old interval may matter little if the groups differ so much that no mean describes them. The prediction interval speaks to that, but it assumes new groups come from the same normal spread as these. They are not a random sample of sperm whale groups: collections, annotators and call types differ, and one outlying group can widen it. The variances are treated as known. With 4 groups the intervals are wide almost whatever the data say. Nothing here adds recordings, and nothing is about meaning or listeners.

## Run

`score.py` (Python with numpy) writes `results.json`. `check.py` is written from this text, does not import it, uses its own t quantiles and its own random draws, and compares all intervals and words (simulation rates within 0.01).
