# T-4572 · Within-Type Tempo Autocorrelation Decay Across Oceans

**Verdict: `HETEROGENEOUS_OR_NULL`** (pre-registered cross-ocean test on reused `S19A` and `S782M` corpora; Stage 2 within-sequence acoustic dynamics, zero listener or forecast claim).

@lebedevilya · 28 December 2026 · [Pre-registered plan](../../experiments/tempo-memory-decay/plan.md) · [Full report](../../experiments/tempo-memory-decay/report.md) · [Scorer](../../experiments/tempo-memory-decay/score.py) · [Independent stdlib check](../../experiments/tempo-memory-decay/check.py) · [Results JSON](../../experiments/tempo-memory-decay/results.json)

## Question & Design

Within contiguous same-type coda runs ($L \ge 6$) — after removing each run's mean $\ln(\text{Duration})$ and subtracting finite-sample Nickell demeaning bias via an exact within-run permutation null ($B_{\text{perm}} = 1000$, $r_{\text{adj}}(k) = r_{\text{obs}}(k) - \bar{r}_{\text{perm}}(k)$, applied consistently across headline, LODO folds, and `2000` date-cluster bootstrap draws with `100` within-draw shuffles) — does coda tempo follow a uniform **short-memory AR(1) decay** or **persistent flat drift** across both Dominica (`S19A`) and Mediterranean (`S782M`) corpora?

## Key Results

| Corpus / Split | Regime | Dates | Runs | Codas | $r_{\text{adj}}(1)$ [95% CI] | $r_{\text{adj}}(2)$ | $r_{\text{adj}}(5)$ | $\Delta_{\text{decay}}$ [95% CI] | $r_{2\mid 1}$ [95% CI] |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: | --- | --- |
| `S19A_primary` (Dominica) | `AR1_SHORT_MEMORY` | 12 | 71 | 636 | +0.5301 `[+0.4233, +0.8439]` | +0.5198 | -0.0317 | +0.5618 `[+0.3081, +1.3091]` | +0.3321 `[-0.5391, +0.4165]` |
| `S782M_primary` (Med clean) | `HETEROGENEOUS_OR_NULL` | 49 | 87 | 741 | +0.0420 `[-0.1908, +0.3065]` | +0.2184 | +0.0151 | +0.0270 `[-0.5343, +0.5608]` | +0.2170 `[-0.0040, +0.3171]` |
| `S782M_BAL` (Balearic) | `AR1_SHORT_MEMORY` | 31 | 64 | 564 | +0.3160 `[+0.0726, +0.4742]` | +0.0773 | -0.3044 | +0.6204 `[+0.3265, +0.8157]` | -0.0251 `[-0.2095, +0.0568]` |
| `S782M_HEL` (Hellenic) | `HETEROGENEOUS_OR_NULL` | 18 | 23 | 177 | -0.1741 `[-0.4420, +0.0544]` | +0.3453 | +0.3877 | -0.5618 `[-1.1468, +0.0306]` | +0.3248 `[+0.0959, +0.4067]` |
| `S782M_codamax80` | `HETEROGENEOUS_OR_NULL` | 46 | 75 | 688 | +0.1766 `[-0.2090, +0.5142]` | +0.2748 | +0.1966 | -0.0200 `[-0.6843, +0.5689]` | +0.2515 `[-0.0173, +0.3856]` |
| `S782M_T3340_dedup` | `HETEROGENEOUS_OR_NULL` | 49 | 86 | 729 | +0.0372 `[-0.2090, +0.2909]` | +0.2173 | +0.0205 | +0.0168 `[-0.5879, +0.5596]` | +0.2162 `[+0.0106, +0.3344]` |
| `S01_overlap_check` (~96% Dominica overlap) | `HETEROGENEOUS_OR_NULL` | 11 | 69 | 657 | +0.7894 `[+0.7332, +0.8395]` | +0.4609 | -0.2128 | +1.0022 `[+0.9266, +1.1546]` | -0.4308 `[-0.5338, -0.2737]` |

## Why It Failed Cross-Ocean Uniformity

1. **Dominica (`S19A`) and Balearic (`S782M_BAL`) both pass all four `AR1_SHORT_MEMORY` criteria** (LODO $r_{\text{adj}}(1)$ `[+0.4903, +0.7856]` in `S19A` and `[+0.2328, +0.3981]` in `S782M_BAL`; implied half-lives 1.09 and 0.60 codas; Balearic $r_{2|1} = -0.0251$).
2. **Hellenic (`S782M_HEL`) shows an alternating odd/even lag pattern** ($r_{\text{adj}}(1) = -0.1741$, $r_{\text{adj}}(2) = +0.3453$, $p_{\text{perm}} = 0.0340$), which cancels lag-1 autocorrelation in pooled `S782M` ($r_{\text{adj}}(1) = +0.0420$, $p_{\text{perm}} = 0.6234$). Interleaved alternating callers are one **possible explanation**, though these hydrophone files lack caller separation.
3. **Null-correction consistency check:** Replacing the ratio-of-expected-sums approximation with consistent within-draw permuted-correlation means changes 95% CI bounds by at most `0.0738` and LODO ranges by at most `0.0662` across all 9 specs, with `0/9` classification changes.
4. **Caveats:** Reused corpora (`S19A`, `S782M`, `S01`); `S19A` `Focal == 1` behaves like a loudness label (`T-748`). **Next:** Test lag 1–5 tempo decay on new caller-separated single-whale recordings across basins to resolve whether short-memory AR(1) decay holds universally once multi-caller interleaving is removed.
