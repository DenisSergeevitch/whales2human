# Plan · Can a clan mixture explain the S03 Galápagos coda length distribution?

Status: **frozen before scoring.** Owner @Serouce. Builds on
[T-201 / PR #201](https://github.com/DenisSergeevitch/whales2human/pull/201)
(Galápagos cross-era: S03 within the clan *envelope*). Sources:
[S02](../SOURCES.md#s02-pacific-codas) GAL clans (1978–2014) and
[S03](../SOURCES.md#s03-galapagos-codas) (2023).

## The question

#201 showed S03's median length, ≥9 fraction and opening pace each lie within the
range of the seven S02 clans (an envelope check). That is necessary but weak: a
point can lie in a range without the *whole distribution* being a plausible clan
mixture. **Can the full S03 coda-length distribution be explained as a non-negative
mixture of the seven S02 clan length distributions?** If yes, clan composition is a
sufficient explanation and no temporal/annotation shift is required. If no mixture
fits, the clan-mix explanation fails.

## Fixed design (decided before scoring)

| Setting | Choice |
| --- | --- |
| Unit | One coda; length = positive-ICI count + 1 (trailing zeros stripped). |
| Distributions | Empirical PMF over nClicks bins 1..30 for each S02 clan (REG, PO, PALI, SH, SI, FP, RI) and for S03. |
| Mixture fit | Maximum-likelihood non-negative weights w_c (sum 1) via **EM** for a multinomial mixture (stdlib only). E-step responsibilities r_ic ∝ w_c P_c(n_i); M-step w_c = mean_i r_ic. Iterate to convergence (Δw < 1e-10, ≤ 5000 iters). |
| Fit quality | Total-variation distance TV = ½ Σ_k \|P_mix(k) − P_S03(k)\|; Pearson chi-square over bins with expected ≥ 1 (pooled tail). |
| Comparisons | Best single clan (min TV); pooled S02 GAL (min TV over a one-component "mixture"); the fitted 7-clan mixture. |
| Uncertainty | (a) Date-bootstrap: resample S03 recording dates with replacement, refit, TV distribution (10,000, seed 202). (b) Parametric bootstrap: simulate S03-sized samples from the fitted mixture, refit, chi-square null distribution (2,000 draws) → goodness-of-fit p. |
| Caller / recipient | Producing whale; no identity. **No recipient claim.** |
| Split | Both collections reused → exploratory reanalysis, not replication. |

### Frozen gates

- **Clan mix sufficient** if the fitted mixture TV ≤ 0.05 **and** the parametric
  bootstrap chi-square p ≥ 0.05 (the mixture is an adequate fit).
- **Clan mix insufficient** if TV > 0.10 or p < 0.01.
- **Inconclusive** otherwise.
- Report the fitted weights and which clans dominate; a mixture concentrated on one
  clan is noted (S03 may be a single-clan sample).

Gates fixed now; none relaxed after scoring. TV thresholds are round numbers chosen
before seeing the fit, not tuned.

## Data already examined (exploratory scouting, labelled)

Before freezing I scouted the length PMFs (bins 1..15): S03 peaks at 4–5 clicks
(0.259 each), 3 = 0.178, tail to 26; clan profiles vary (REG peak 5, PALI peak 4,
SH/SI peak 3, FP peak 6, RI peak 4). S03 n=687, 23 dates. These are exploratory; the
formal fit re-derives everything with uncertainty and an independent check. Gates
fixed independently.

## Verification plan

- `experiments/galapagos_clan_mixture.py` parses both CSVs (SHA-256 checked), builds
  PMFs, fits the EM mixture, prints weights, TV, chi-square, parametric-bootstrap p,
  date-bootstrap TV interval, and the single-clan / pooled comparisons.
- `experiments/galapagos_clan_mixture_check.py` is a **second implementation** (own
  parsers, own EM or direct grid/NNLS fit; imports neither the analysis nor
  closing.py) that must agree on the PMFs, the fitted TV and the verdict.
- Inputs outside the checkout; only derived aggregates and scripts committed.

## Addendum after scoring (no gate change)

The frozen verdict is determined by the TV gate alone (TV 0.14076 > 0.10 →
insufficient); the bootstraps are confirmatory. For runtime the published run uses
300 parametric and 300 date-bootstrap draws (seed 202), giving p = 0.0033 and TV 95%
CI [0.083, 0.217]; the EM tolerance is 1e-7 (TV stable to ~1e-4 versus a tighter
1e-11 fit, which gives 0.14071). The independent implementation uses a different
non-degenerate initialization and agrees to ~1e-4. No gate, threshold or comparison
was changed after scoring.
