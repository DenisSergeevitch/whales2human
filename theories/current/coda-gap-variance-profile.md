# Within-Coda Log-ICI Variance Declines Toward the Terminal Interval Across Most Coda Catalogues, With a Hellenic Exception

- **Status:** Pre-registered exploratory reanalysis (`CONSISTENT_GRADIENT`; frozen plan [`plan.md`](../../experiments/coda-gap-variance-profile/plan.md) at `4baf19b8a3`). **Not** an independent biological replication on new recordings and **not** evidence of listener response, caller intent, or linguistic encoding. Leaves `README.md` and `assets/progress.json` unchanged.
- **Evidence:** [Full experiment report](../../experiments/coda-gap-variance-profile/report.md) · [Scorer](../../experiments/coda-gap-variance-profile/score.py) · [Independent verifier](../../experiments/coda-gap-variance-profile/check.py) · [Results](../../experiments/coda-gap-variance-profile/results.json).
- **Parents:** [T-1762](rhythm-universals.md) · [T-5002](coda-duration-allometry.md) · [T-5003](../failed/terminal-gap-ratio-scaling.md).

## Question & Pre-Registered Result

Across **12 non-overlapping primary cohorts** (`31,381` unique `4..10`-click codas; `25,652` codas in `1,371` `(Date, CodaType, n)` or `(Date, n)` strata of size `>= 5` across `368` qualifying cohort-dates, after excluding all 33 `T-3340` repeated `codanum` second copies in `S782M`), relative timing jitter $L_{s,k} = \tfrac{1}{2}\ln(\text{Var}[\ln(\text{ICI}_k)] + 10^{-6})$ shows a consistent **negative position gradient** (`CONSISTENT_GRADIENT` passing all 6 pre-registered gates on both `slope_pos` and `delta_term`):

- **Linear position slope (`slope_pos`, opening $u=0$ to terminal $u=1$):** `mu_RE = -0.24453` (DL 95% CI `[-0.36951, -0.11955]`, `p_RE = 0.0001`; HKSJ 95% CI `[-0.43560, -0.05345]`, `p_HK = 0.0168`, `I^2 = 92.2%`). `11/12` cohorts have negative slopes (`8/12` individually `NEG_GRADIENT`), and `12/12` LOCO folds exclude zero on both DL (`[-0.29322, -0.17815]`) and HKSJ.
- **Terminal vs. Interior (`delta_term`):** `mu_RE = -0.16465` (DL 95% CI `[-0.25938, -0.06992]`, `p_RE = 0.0007`; HKSJ 95% CI `[-0.31181, -0.01749]`, `p_HK = 0.0315`, `I^2 = 92.3%`). `9/12` cohorts are negative (`7/12` `NEG_GRADIENT`) and `12/12` LOCO folds exclude zero on DL.
- **Opening vs. Interior (`delta_open`):** `mu_RE = +0.06649` (DL 95% CI `[+0.01115, +0.12183]`, `p_RE = 0.0185`; HKSJ 95% CI `[-0.00657, +0.13955]`, `p_HK = 0.0704`), failing the pre-registered Bonferroni and HKSJ gates.
- **Sensitivity & external `S19A_FOCAL` checks:** `slope_pos` stays strictly negative on both DL and HKSJ across `S02_FINE_GRID` (`-0.26289`), `S02_POST1993` (`-0.28043`, `k = 11`), `S02_REG_OMIT_20000409` (`-0.24466`), `MAD_ROBUST` (`-0.20596`, HKSJ `[-0.40369, -0.00823]`), and `MIN_STRATUM_10` (`-0.26127`). Separate Dominica DTAG validation `S19A_FOCAL` (`1,270` codas, `Focal == 1.0` table annotation role only, `sw106a < 30,625 s`) gives `slope_pos = -0.19239` (`p_perm = 0.0010`; `drop_both`: `-0.17921`).

## Strongest Counterexamples & Scope Limits

- **Hellenic reversal (`S782M_HEL`):** The Hellenic Mediterranean cohort (`2,194` codas) reverses every primary metric (`slope_pos = +0.30208`, `delta_term = +0.15996`, `delta_open = -0.17080`, all `p_perm = 0.0005`), driven by 4-click codas with wide/variable terminal intervals (whereas `S782M_HEL` 5-click codas follow the decreasing-variance pattern).
- **Grouping & prediction-interval boundary ([T-5650](../../experiments/few-group-intervals/README.md)):** Pooling the 7 `S02` Pacific clans into 1 group (`k = 6`) or combining to 4 collections (`k = 4`) leaves `slope_pos` negative on DL (`-0.19784` `[-0.36657, -0.02912]` and `-0.32008` `[-0.56507, -0.07508]`), but small-`df` HKSJ intervals cross zero (`[-0.52790, +0.13222]` and `[-0.77843, +0.13828]`), and the 12-cohort 95% prediction interval spans zero (`[-0.71445, +0.22539]`).
- **Untyped `S03_GAL` & annotation noise:** `S03` is stratified by `(Date, nClicks)` rather than `(Date, CodaType)`, and click-picking precision at coda onset vs. offset can vary across analysts.

## Next Decisive Test (To Confirm or Falsify)

On **unseen multi-ocean DTAG deployments with verified caller identity** and fixed coda types (`n >= 5`), test whether within-caller, within-type log-ICI SD declines monotonically from `k = 1` to `k = n - 1` (`slope_pos < 0`) after ruling out click-onset picking jitter and controlling for coda duration (`r` vs. `Duration`).

## Sources & Credits

- [S02](../../SOURCES.md#s02-pacific-codas): Hersh et al. (2022).
- [S782M](../../SOURCES.md#s782m-mediterranean-dialects): **Hersh et al. (2026) and the Balearic and Hellenic survey teams (`CC BY-SA 4.0`)** (all 33 `T-3340` repeated `codanum` second copies excluded in primary cohort).
- [S01](../../SOURCES.md#s01-dominica-dialogues): Sharma et al. (2024), Project CETI & Dominica Sperm Whale Project.
- [S03](../../SOURCES.md#s03-galapagos-codas): Beguš (2026).
- [S19A](../../SOURCES.md#s19a-retagged-deployment): **Maor Assayag, Shane Gero, Orr Paradise & Roee Diamant (2026)** (*Bioacoustics*) and DSWP (`Focal == 1.0` table annotation role only; `sw106a < 30,625 s` cutoff per `tools/s06.py`).
