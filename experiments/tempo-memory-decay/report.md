# Report (T-4572): Within-Type Tempo Autocorrelation Decay & Memory Timescale Across Oceans

- **Track ID:** `T-4572` · **Verdict:** **`HETEROGENEOUS_OR_NULL`** (pre-registered cross-ocean evaluation on reused `S19A` and `S782M` corpora; Stage 2 vocal-sequence dynamics only).
- **Pre-registered plan:** [plan.md](plan.md) · **Scorer:** [score.py](score.py) · **Independent verifier:** [check.py](check.py) · **Machine-readable output:** [results.json](results.json) · **Summary note:** [tempo-memory-decay.md](../../theories/failed/tempo-memory-decay.md)
- **Settings:** Deterministic seed `20261228`, within-run permutations `B_perm = 1000`, date-cluster bootstrap `B_boot = 2000` (`B_boot_perm = 100` within-draw shuffles per bootstrap draw; all `1000` within-fold shuffles per LODO fold), bout gap `<= 10.0 s`.

## 1. Headline Result

The pre-registered cross-ocean hypothesis (`AR1_SHORT_MEMORY` or `PERSISTENT_DRIFT` holding consistently across both primary oceans) **failed (`HETEROGENEOUS_OR_NULL`)** because the two primary corpora diverge sharply:

- **Primary 1 (`S19A`, Dominica DTAG, `Focal == 1`, $L \ge 6$):** Classifies as **`AR1_SHORT_MEMORY`** across 12 canonicalized dates (71 contiguous same-type runs, 636 codas). Nickell-bias-adjusted autocorrelation decays monotonically from $r_{\text{adj}}(1) = +0.5301$ (95% date-cluster CI `[+0.4233, +0.8439]`, $p_{\text{perm}} = 0.0010$, LODO `[+0.4903, +0.7856]`) to $r_{\text{adj}}(5) = -0.0317$ ($\Delta_{\text{decay}} = +0.5618$, 95% CI `[+0.3081, +1.3091]`, LODO `[+0.4355, +1.1014]`), with $r_{2|1} = +0.3321$ whose 95% CI `[-0.5391, +0.4165]` spans zero (implied AR(1) half-life 1.09 codas).
- **Primary 2 (`S782M`, Mediterranean clean recording-file order, $L \ge 6$):** Classifies as **`HETEROGENEOUS_OR_NULL`** across 49 dates (87 runs, 741 codas). Pooled lag-1 autocorrelation is near zero ($r_{\text{adj}}(1) = +0.0420$, 95% CI `[-0.1908, +0.3065]`, $p_{\text{perm}} = 0.6234$), while lag-2 is positive ($r_{\text{adj}}(2) = +0.2184$, 95% CI `[+0.0366, +0.3266]`, $p_{\text{perm}} = 0.0150$).
- **Mediterranean sub-basin split explains the pooled null:**
  - **`S782M_BAL` (Balearic, 31 dates, 64 runs, 564 codas):** Classifies as **`AR1_SHORT_MEMORY`**, closely mirroring Dominica: $r_{\text{adj}}(1) = +0.3160$ (95% CI `[+0.0726, +0.4742]`, LODO `[+0.2328, +0.3981]`), monotonic decay to $r_{\text{adj}}(5) = -0.3044$ ($\Delta_{\text{decay}} = +0.6204$, 95% CI `[+0.3265, +0.8157]`), and near-exact Markov-1 collapse $r_{2|1} = -0.0251$ (95% CI `[-0.2095, +0.0568]`, $p_{\text{perm}} = 0.7353$; implied half-life 0.60 codas).
  - **`S782M_HEL` (Hellenic, 18 dates, 23 runs, 177 codas):** Classifies as **`HETEROGENEOUS_OR_NULL`** with an **alternating odd/even lag profile**: $r_{\text{adj}}(1) = -0.1741$, $r_{\text{adj}}(2) = +0.3453$ (95% CI `[+0.0980, +0.4540]`, $p_{\text{perm}} = 0.0340$), $r_{\text{adj}}(3) = -0.1372$, and $r_{2|1} = +0.3248$ (95% CI `[+0.0959, +0.4067]`). Alternating callers with different tempos interleaved inside unseparated hydrophone recordings are one **possible explanation** for negative lag-1 paired with positive lag-2, though these files lack caller separation and cannot distinguish alternating callers from single-whale rhythmic alternation.
- **Overlap check (`S01`, `sperm-whale-dialogues.csv`, ~96% Dominica overlap with `S19A`, not an independent ocean):** Shows strong monotonic decay across lags 1–5 ($r_{\text{adj}}(1) = +0.7894$, $\Delta_{\text{decay}} = +1.0022$), with negative $r_{2|1} = -0.4308$ under click-count grouping (`nClicks`, since `sperm-whale-dialogues.csv` has no `CodaType` column), classifying as `HETEROGENEOUS_OR_NULL`.

## 2. Inputs, SHA-256 Verification, and Deduplication Counts

| Input | SHA-256 | Total rows | Dedup dropped | Filtered/invalid | Retained codas | Total contiguous runs |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `S19A` (`dswp-2014-2016-retagged-maor-2025.csv`) | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | 3933 | 454 (`coda-pairs`) + 0 (single-tag) | 2180 | 1299 | 413 |
| `S782M` (`data_MedSpermWhales_AnalysedCodas.csv`, exact dedup) | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | 5291 | 16 (clean exact dups) | 412 | 4863 | 2960 |
| `S782M` (`T-3340` sensitivity) | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | 5291 | 30 (clean `T-3340` dups) | 412 | 4849 | 2957 |
| `S01` (`sperm-whale-dialogues.csv`, overlap check) | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` | 3840 | 457 (`coda-pairs`) + 0 (single-tag) | 2114 | 1269 | 392 |
| `tools/coda-pairs.csv` | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` | — | — | — | — | — |

## 3. Nickell-Bias-Adjusted Autocorrelation Profile ($r_{\text{adj}}(k) = r_{\text{obs}}(k) - \bar{r}_{\text{perm}}(k)$)

| Specification | Regime | Clusters | Runs | Codas | $r_{\text{adj}}(1)$ | $r_{\text{adj}}(2)$ | $r_{\text{adj}}(3)$ | $r_{\text{adj}}(4)$ | $r_{\text{adj}}(5)$ | $\Delta_{\text{decay}}$ | $r_{2\mid 1}$ | $\tau_{1/2}$ (codas) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `S19A_primary` (Dominica, $L \ge 6$) | `AR1_SHORT_MEMORY` | 12 | 71 | 636 | +0.5301 | +0.5198 | +0.3282 | +0.1257 | -0.0317 | +0.5618 | +0.3321 | 1.09 |
| `S19A_all_eligible` (Dominica, $L \ge k+2$) | `AR1_SHORT_MEMORY` | 14 | 169 | 991 | +0.5073 | +0.4642 | +0.3231 | +0.1218 | -0.0240 | +0.5313 | +0.2785 | 1.02 |
| `S782M_primary` (Mediterranean clean, $L \ge 6$) | `HETEROGENEOUS_OR_NULL` | 49 | 87 | 741 | +0.0420 | +0.2184 | -0.0662 | -0.0595 | +0.0151 | +0.0270 | +0.2170 | 0.22 |
| `S782M_all_eligible` (Med clean, $L \ge k+2$) | `HETEROGENEOUS_OR_NULL` | 86 | 387 | 1807 | +0.0446 | +0.0766 | -0.0661 | -0.0550 | +0.0485 | -0.0039 | +0.0748 | 0.22 |
| `S782M_BAL` (Balearic only, $L \ge 6$) | `AR1_SHORT_MEMORY` | 31 | 64 | 564 | +0.3160 | +0.0773 | +0.0158 | -0.0719 | -0.3044 | +0.6204 | -0.0251 | 0.60 |
| `S782M_HEL` (Hellenic only, $L \ge 6$) | `HETEROGENEOUS_OR_NULL` | 18 | 23 | 177 | -0.1741 | +0.3453 | -0.1372 | -0.0530 | +0.3877 | -0.5618 | +0.3248 | — |
| `S782M_codamax80` ($\text{codamax} \ge 0.80$, $L \ge 6$) | `HETEROGENEOUS_OR_NULL` | 46 | 75 | 688 | +0.1766 | +0.2748 | +0.0879 | -0.0600 | +0.1966 | -0.0200 | +0.2515 | 0.40 |
| `S782M_T3340_dedup` (33 `T-3340` dups dropped, $L \ge 6$) | `HETEROGENEOUS_OR_NULL` | 49 | 86 | 729 | +0.0372 | +0.2173 | -0.0645 | -0.0644 | +0.0205 | +0.0168 | +0.2162 | 0.21 |
| `S01_overlap_check` (~96% Dominica overlap, $L \ge 6$) | `HETEROGENEOUS_OR_NULL` | 11 | 69 | 657 | +0.7894 | +0.4609 | +0.1263 | -0.0489 | -0.2128 | +1.0022 | -0.4308 | 2.93 |

## 4. Uncertainty, Permutation p-Values, and LODO Sensitivity

All 95% date-cluster bootstrap intervals (`B_boot = 2000`, `100` independent within-draw shuffles per draw) and LODO ranges (all `1000` within-fold shuffles) use the **same mean-of-permuted-correlations Nickell correction** as the headline estimator (allowing the correlation denominator to vary per permutation).

| Specification | $r_{\text{adj}}(1)$ [95% CI] ($p_{\text{perm}}$) | LODO $r_{\text{adj}}(1)$ | $\Delta_{\text{decay}}$ [95% CI] ($p_{\text{perm}}$) | LODO $\Delta_{\text{decay}}$ | $r_{2\mid 1}$ [95% CI] ($p_{\text{perm}}$) |
| --- | --- | --- | --- | --- | --- |
| `S19A_primary` | +0.5301 [+0.4233, +0.8439] (p=0.0010) | [+0.4903, +0.7856] | +0.5618 [+0.3081, +1.3091] (p=0.0010) | [+0.4355, +1.1014] | +0.3321 [-0.5391, +0.4165] (p=0.0010) |
| `S19A_all_eligible` | +0.5073 [+0.4116, +0.7617] (p=0.0010) | [+0.4685, +0.6995] | +0.5313 [+0.2934, +1.2222] (p=0.0010) | [+0.4025, +1.0092] | +0.2785 [-0.3145, +0.3727] (p=0.0010) |
| `S782M_primary` | +0.0420 [-0.1908, +0.3065] (p=0.6234) | [-0.0311, +0.1712] | +0.0270 [-0.5343, +0.5608] (p=0.8711) | [-0.1373, +0.3257] | +0.2170 [-0.0040, +0.3171] (p=0.0150) |
| `S782M_all_eligible` | +0.0446 [-0.0742, +0.1662] (p=0.3716) | [+0.0153, +0.0971] | -0.0039 [-0.5141, +0.4280] (p=0.9760) | [-0.1551, +0.2545] | +0.0748 [-0.1030, +0.2103] (p=0.3437) |
| `S782M_BAL` | +0.3160 [+0.0726, +0.4742] (p=0.0010) | [+0.2328, +0.3981] | +0.6204 [+0.3265, +0.8157] (p=0.0010) | [+0.4816, +0.6751] | -0.0251 [-0.2095, +0.0568] (p=0.7353) |
| `S782M_HEL` | -0.1741 [-0.4420, +0.0544] (p=0.2507) | [-0.2436, +0.0109] | -0.5618 [-1.1468, +0.0306] (p=0.1159) | [-0.7647, -0.0893] | +0.3248 [+0.0959, +0.4067] (p=0.0400) |
| `S782M_codamax80` | +0.1766 [-0.2090, +0.5142] (p=0.0450) | [+0.0111, +0.3359] | -0.0200 [-0.6843, +0.5689] (p=0.8921) | [-0.1388, +0.2585] | +0.2515 [-0.0173, +0.3856] (p=0.0050) |
| `S782M_T3340_dedup` | +0.0372 [-0.2090, +0.2909] (p=0.6783) | [-0.0373, +0.1732] | +0.0168 [-0.5879, +0.5596] (p=0.9331) | [-0.1534, +0.3357] | +0.2162 [+0.0106, +0.3344] (p=0.0210) |
| `S01_overlap_check` | +0.7894 [+0.7332, +0.8395] (p=0.0010) | [+0.7559, +0.8175] | +1.0022 [+0.9266, +1.1546] (p=0.0010) | [+0.9781, +1.0437] | -0.4308 [-0.5338, -0.2737] (p=0.0010) |

### 4.1 Within-Draw Shuffles vs. Ratio-of-Expected-Sums Approximation

Because the correlation denominator $\sqrt{(\sum e_t^2)(\sum e_{t+k}^2)}$ varies across permutations, the closed-form ratio of expected sums $r_{\text{null\_ratio\_approx}}(k) = \mathbb{E}[\sum e_t e_{t+k}] / \sqrt{\mathbb{E}[\sum e_t^2]\mathbb{E}[\sum e_{t+k}^2]}$ is an approximation to $\mathbb{E}[r_{\text{perm}}(k)]$ (for a single centered run $[-1,-1,-1,-1,-1,5]$ at lag 5, $\mathbb{E}[r_{\text{perm}}] = +1/3$ whereas the ratio formula gives $-1/5$; verified in `score.py --self-test`). Across all 9 specifications, switching bootstrap and LODO from the ratio approximation to consistent within-draw shuffles produces max absolute differences of **0.0129** (headline null), **0.0172** (LODO lag folds), **0.0662** (LODO ranges including $\Delta_{\text{decay}}$ and $r_{2|1}$), and **0.0738** (95% CI bounds, largest on `S19A_primary` $r_{2|1}$ lower bound `-0.5391` vs. `-0.4653`), with **0/9 classification changes**.

| Specification | Max $\lvert \bar{r}_{\text{perm}} - r_{\text{ratio}} \rvert$ | Max LODO lag fold diff | Max LODO range diff | Max 95% CI bound diff | Regime (shuffles vs. ratio) |
| --- | ---: | ---: | ---: | ---: | --- |
| `S19A_primary` | 0.0037 | 0.0058 | 0.0248 | 0.0738 | `AR1_SHORT_MEMORY` vs. `AR1_SHORT_MEMORY` (No) |
| `S19A_all_eligible` | 0.0046 | 0.0066 | 0.0075 | 0.0295 | `AR1_SHORT_MEMORY` vs. `AR1_SHORT_MEMORY` (No) |
| `S782M_primary` | 0.0038 | 0.0068 | 0.0091 | 0.0250 | `HETEROGENEOUS_OR_NULL` vs. `HETEROGENEOUS_OR_NULL` (No) |
| `S782M_all_eligible` | 0.0048 | 0.0055 | 0.0036 | 0.0178 | `HETEROGENEOUS_OR_NULL` vs. `HETEROGENEOUS_OR_NULL` (No) |
| `S782M_BAL` | 0.0024 | 0.0039 | 0.0040 | 0.0148 | `AR1_SHORT_MEMORY` vs. `AR1_SHORT_MEMORY` (No) |
| `S782M_HEL` | 0.0129 | 0.0172 | 0.0214 | 0.0393 | `HETEROGENEOUS_OR_NULL` vs. `HETEROGENEOUS_OR_NULL` (No) |
| `S782M_codamax80` | 0.0027 | 0.0057 | 0.0055 | 0.0226 | `HETEROGENEOUS_OR_NULL` vs. `HETEROGENEOUS_OR_NULL` (No) |
| `S782M_T3340_dedup` | 0.0072 | 0.0081 | 0.0055 | 0.0222 | `HETEROGENEOUS_OR_NULL` vs. `HETEROGENEOUS_OR_NULL` (No) |
| `S01_overlap_check` | 0.0076 | 0.0081 | 0.0662 | 0.0340 | `HETEROGENEOUS_OR_NULL` vs. `HETEROGENEOUS_OR_NULL` (No) |

## 5. Limitations & Next Steps

1. **Reused corpora:** Both `S19A` and `S782M` are previously analyzed corpora; the positive `AR1_SHORT_MEMORY` patterns in `S19A` and `S782M_BAL` are strictly exploratory.
2. **Caller separation vs. loudness:** In `S19A`, `Focal == 1` behaves like a loudness proxy on public-audio tags (`T-748`). In `S782M`, towed-hydrophone recordings do not separate individual callers; the alternating odd/even lag correlation in `S782M_HEL` ($r_1 = -0.1741$, $r_2 = +0.3453$) is consistent with multi-whale interleaving as one possible explanation, though single-whale alternation cannot be ruled out without caller separation.
3. **Next test:** Evaluate within-type lag 1–5 tempo decay on newly acquired, caller-verified single-whale sequences (e.g., localized multi-hydrophone arrays or DTAG deployments with verified caller identity) to test whether short-memory AR(1) decay (~0.6–1.1 coda half-life) holds once interleaved callers are separated.

## 6. Reproducibility

```bash
python3 -I experiments/tempo-memory-decay/score.py --self-test
python3 -I experiments/tempo-memory-decay/score.py --data-dir "$D" --json-out experiments/tempo-memory-decay/results.json
python3 -I experiments/tempo-memory-decay/check.py --data-dir "$D" --score-json experiments/tempo-memory-decay/results.json
```
