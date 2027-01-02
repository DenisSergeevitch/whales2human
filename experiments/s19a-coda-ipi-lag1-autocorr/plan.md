# Plan · Short-timescale lag-1 autocorrelation of click IPI in chronological single-wearer S19A sequences

- **Stage:** Stage 2 (individual vocal acoustics; zero listener or social-call claim; reused `S19A`/`S01` recordings)
- **Datasets:** Pinned `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, `Focal in {"1", "1.0"}`, cross-tag duplicates within `(date, m)` at `<= 0.002 s` excluded on both copies, physical `IPI` range `2–9 ms` excluding the `65535` missing-value code; credits Maor Assayag, Shane Gero, Orr Paradise, and Roee Diamant) and `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, opened with `encoding="utf-8-sig"`, for `codaNUM2018` date resolution; credits Sharma et al., Gero et al., and the Dominica Sperm Whale Project).
- **Question:** In chronological single-wearer `S19A` focal coda sequences (`2–9 ms` valid `mean_IPI`, consecutive codas separated by `0 < gap <= 60 s`, `>= 10` pairs/tag), does click `IPI` exhibit positive lag-1 autocorrelation above the exact within-tag random-order permutation null (`2,000` permutations keeping pair indices)?
- **Primary statistic (`P1`):** day-mean excess of lag-1 Spearman `rho(IPI_t, IPI_{t+1})` over the within-tag random-order permutation null (explicitly correcting short-series negative lag-1 bias).
- **Pre-registered guards:**
- **`P1`:** All consecutive focal pairs (`0 < gap <= 60 s`), excess over within-tag permutation null
- **`G1`:** Same coda type pairs only (`guy_coda_type_t == guy_coda_type_{t+1}`)
- **`G2`:** Tighter gap (`0 < gap <= 15 s`)
- **`G3`:** First-click `IPI1` only (`2–9 ms`)
- **`G4`:** Linearly detrended within each tag (removing slow recording-level drift from both observed and permuted series)
- **Decision rule:** `SUPPORTED` iff `P1` and pre-registered gating guards pass `p_day < 0.01` with the same sign; otherwise `NOT_SUPPORTED`.
- **Verification:** `score.py --self-test` must pass, and independent pure-Python stdlib `check.py` must match all five specifications to `< 1e-9`.
