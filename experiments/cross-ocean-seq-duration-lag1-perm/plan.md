# Frozen Plan: Permutation-referenced lag-1 coda duration persistence across four ocean catalogues

- **Datasets (reused, four ocean catalogues):**
  - `S02` (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`, ordered by `coda_number` within `date`).
  - `S782M` (`med.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`, `codacontam == "clean"`, 33 `T-3340` duplicate `codanum`s excluded, ordered by `codanum` within `date`).
  - `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, ordered by `codaNUM2018` within `Date`).
  - `S03` (`s03_galapagos_2023.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`, ordered by `codanum` within `date`).
- **Earlier looks:** W01, W04, T-1852, T-2631, T-3340, T-4080–T-4084, T-4126–T-4130. Any positive result is strictly **exploratory on reused data** (not a confirmation).
- **Stage & scope:** Stage 2 (within-catalogue sequential coda stream persistence); zero listener, recipient, or causation claim (adjacent rows can be the same caller).
- **Question:** Along the sequential coda order within each recording date across four ocean catalogues (`S02`, `S782M` clean+deduped, `S01`, `S03`), does total coda duration (`sum(ICIs)`) show positive lag-1 Spearman persistence above 200 within-date permutations?
- **Closest prior result & distinction:** Closest prior results are `T-1852` (coda order reversibility) and `T-4078` (IPI lag-1 persistence in `S19A`). Here we test permutation-referenced lag-1 persistence of total coda duration `sum(ICIs)` across all four ocean catalogues (`S02`, `S782M`, `S01`, `S03`).
- **Strongest competing explanation:** Multi-whale bout clustering (one whale or social unit repeating a coda type across consecutive rows before another group is recorded) rather than active cross-whale convergence.
- **Unit of comparison & inclusion rule:** Recording date (`date` / `Date`); a date qualifies if it has `>= 8` qualifying codas (`>= 2` positive finite `ICI`s, ordered by catalogue sequence ID).
- **Statistic:** Within each qualifying date, compute `obs_rho = Spearman(x[:-1], x[1:])`, subtract the mean of `200` within-date permutations (`rng = default_rng(SEED + cat_idx * 1000 + date_idx)`), yielding `excess_rho = obs_rho - mean(null_rhos)`.
- **Exact statistical inference (per catalogue):**
  - Sort qualifying dates lexicographically; `mean_stat = mean(excess_rho)`.
  - Two-sided sign-flip permutation test: `N_PERM = 10000` random sign vectors in `{-1, +1}^U`, `p_val = (1 + count(|mean(sign * x)| >= |mean_stat| - 1e-15)) / (N_PERM + 1)`.
  - 95% CI: `N_BOOT = 5000` percentile bootstrap draws over the `U` dates (`[2.5, 97.5]`).
  - RNG seed scheme: `numpy.random.default_rng(SEED + idx * 100)` with `SEED = 202612401` and `idx = 0..3` for `S02, S782M, S01, S03`.
  - Universal cross-ocean gate: passes (`EXPLORATORY_SIGNAL`) iff **all four** catalogues have `U >= 6`, `p_val < 0.01`, and the **same sign**; otherwise `NOT_SUPPORTED`.
