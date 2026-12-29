# Plan · Within-coda click IPI dispersion (CV) vs. coda duration in single-wearer S19A cells

- **Stage:** Stage 2 (individual vocal acoustics; zero listener or social-call claim; reused `S19A`/`S01` recordings)
- **Datasets:** Pinned `S19A` (`S19A.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, `Focal in {"1", "1.0"}`, cross-tag duplicates within `(date, m)` at `<= 0.002 s` excluded on both copies, physical `IPI` range `2–9 ms` excluding the `65535` missing-value code; credits Maor Assayag, Shane Gero, Orr Paradise, and Roee Diamant) and `S01` (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, opened with `encoding="utf-8-sig"`, for `codaNUM2018` date resolution; credits Sharma et al., Gero et al., and the Dominica Sperm Whale Project).
- **Question:** Within single-wearer `(date, Tag, guy_coda_type, m)` cells (`n >= 10`, `>= 3` valid `2–9 ms` click IPIs per coda) in `S19A`, does within-coda click-to-click IPI dispersion (`CV = SD/mean`) vary systematically with coda duration (`Spearman rho(ln(Duration), CV(IPI))`)?
- **Primary statistic (`P1`):** within-cell Spearman `rho(ln(Duration), CV(IPI))`, averaged within tags then equally across recording days (`exact p_day`).
- **Pre-registered guards:**
- **`P1`:** All qualifying cells (`>= 3` valid `2–9 ms` IPIs per coda)
- **`G1`:** `even` codas subset (`max(mean_ICI)/min(mean_ICI) <= 1.5`, descriptive)
- **`G2`:** `min(ICI) > 50 ms` echo guard
- **`G3`:** Robust dispersion `IQR / median`
- **`G4`:** Longer codas (`nClicks >= 5`)
- **Decision rule:** `SUPPORTED` iff `P1` and pre-registered gating guards pass `p_day < 0.01` with the same sign; otherwise `NOT_SUPPORTED`.
- **Verification:** `score.py --self-test` must pass, and independent pure-Python stdlib `check.py` must match all five specifications to `< 1e-9`.
