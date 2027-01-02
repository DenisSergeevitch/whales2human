# Post-Overlap Acoustic and Coda-Type Perturbation in Focal Annotation Roles (`S19A`)

**Verdict:** `NULL_OR_NO_ANSWER_ARTIFACT`
**Destination:** [`theories/failed/post-overlap-perturbation.md`](../../theories/failed/post-overlap-perturbation.md)
**Frozen plan:** [`plan.md`](plan.md) (commit `9db184f471`)
**Framing:** Exploratory reanalysis of familiar Dominica DTAG exchanges (`S19A`, Assayag et al., 2026; Dominica Sperm Whale Project, 2014–2016; `S01` used solely as companion input to `tools/no_answer.py`). No discovery or progress-bar check changes.

## 1. Summary of Findings

In `S19A` (Assayag et al., 2026), `Focal == 1.0` and `Focal != 1.0` are **annotation roles** on a single tag recorder; timestamp overlap on one recorder cannot independently verify a second caller or acoustic arrival at the tag wearer. When a focal-role (`Focal == 1.0`) coda `i` is overlapped in time by a non-focal-role coda on the same tag, the immediately following focal-role coda `i+1` (`0 < gap <= 10.0 s` within the same normalized `(Date, Tag, Bout, Whale)`) shows **no statistically significant post-overlap tempo shift, absolute tempo perturbation, or coda-type switch elevation** within `(Date, Tag, CodaType_i)` strata.

- **Calendar-date normalization:** Published `S19A` splits March 2015 dates across numeric `03` and Hebrew `מרץ` strings (including `sw061b` across `02-03-2015` and `02-מרץ-2015`). Normalizing dates to canonical calendar dates BEFORE forming sequences, strata, and date clusters yields `14` calendar days, `53` informative strata, and `988` informative transitions (vs `17` raw strings, `56` strata, `979` informative transitions in the original raw-string run, retained below for comparison).
- **Pre-calibration passed on all three primary estimands** across 20 `--world turned` and 20 `--world family` `tools/no_answer.py` null worlds (`<= 2/20` false alarms in every cell):
  - `P1_Delta_tempo`: `0/20` (`turned`), `0/20` (`family`).
  - `P2_Delta_abs_tempo`: `1/20` (`turned`), `0/20` (`family`).
  - `P3_Delta_switch`: `0/20` (`turned`), `0/20` (`family`).
  - Any-estimand false-alarm worlds: `1/20` (`turned`), `0/20` (`family`).
- **Real `S19A` outcomes are null across all three primary estimands** (Bonferroni threshold `alpha = 0.016667`):
  - Every date-cluster bootstrap 95% CI includes `0`.
  - Every within-stratum permutation p-value is `>= 0.1824`.
- **Post-hoc `sw106a` attachment-cutoff sensitivity (`tools/s06.py:31`, `TsTo < 30625.0 s`):** Excluding `65` post-detachment rows (`18` eligible transitions, leaving `1072` eligible / `975` informative transitions across `14` calendar days) on BOTH real `S19A` and all 40 `tools/no_answer.py` null worlds preserves calibration (`<= 2/20` FA in every cell) and the null verdict (`NULL_OR_NO_ANSWER_ARTIFACT`, all 95% CIs span `0`, all `p_perm >= 0.2129`).

## 2. Dataset, Deduplication, and Overlap Accounting

| Quantity | Primary (Normalized Dates) | Attachment-Screened (`sw106a < 30625 s`) |
| --- | ---: | ---: |
| `S19A` SHA-256 (Assayag et al., 2026) | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| `S01` `sperm-whale-dialogues.csv` SHA-256 (`no_answer.py` only) | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` |
| `S01` `DominicaCodas.csv` SHA-256 (`no_answer.py` only) | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` |
| Total `S19A` rows | `3933` | `3933` |
| Post-detachment rows excluded (`tools/s06.py` `END`) | `0` | `65` |
| Single-tag near-duplicates removed | `0` | `0` |
| Focal-role rows (`Focal == 1.0`, `Duration > 0`) | `1423` | `1398` |
| `tools/coda-pairs.csv` S19A second-copy lines (`codaNUM2018` IDs) | `454` (`454`) | `454` (`454`) |
| Focal-role transitions excluded as second-tag copies | `103` | `103` |
| Eligible deduplicated focal-role transitions (`0 < gap <= 10.0 s`) | `1090` | `1072` |
| Timestamp-overlapped / non-overlapped eligible transitions | `545` / `545` | `539` / `533` |
| Diagnostic: transitions with non-empty `overlap_pair` column | `295` | `292` |
| Total `(Date, Tag, CodaType_i)` strata / informative strata | `101` / `53` | `98` / `52` |
| Informative transitions (overlapped / non-overlapped) | `988` (`525` / `463`) | `975` (`519` / `456`) |
| Informative calendar-date clusters (`B = 2000`, valid draws) | `14` (`2000`) | `14` (`2000`) |
| Total Cochran-Mantel-Haenszel stratum weight `sum w_s` | `215.6478` | `212.9454` |

## 3. Primary Results (`S19A`, Normalized Calendar Dates: 14 Days, 988 Informative Transitions)

| Estimand | `Delta` (overlapped - non-overlapped) | Date-Cluster 95% CI | `p_perm` (`R=2000`) | LODO Range (Sign Kept?) | `turned` FA | `family` FA | Supported? |
| --- | ---: | --- | ---: | --- | ---: | ---: | --- |
| P1 (`Delta_tempo`) | +0.015563 | `[-0.006859, +0.047026]` | `0.1824` | `[+0.006791, +0.021092]` (Yes) | `0/20` | `0/20` | No |
| P2 (`Delta_abs_tempo`) | +0.004057 | `[-0.012886, +0.024931]` | `0.7016` | `[-0.001017, +0.006847]` (No) | `1/20` | `0/20` | No |
| P3 (`Delta_switch`) | +0.010177 | `[-0.021209, +0.051508]` | `0.6352` | `[+0.003212, +0.020255]` (Yes) | `0/20` | `0/20` | No |

## 4. Pre-Calibration on 40 `tools/no_answer.py` Null Worlds (Normalized Calendar Dates)

Overlap was recomputed directly from moved non-focal-role `(TsTo, Duration)` intervals in every null world (never from stale `pair_category`), with identical `codaNUM2018` two-tag deduplication and canonical calendar-date normalization.

| World Family | Estimand | False Alarms (`<= 2/20` gate) | Null Median | Null Range | Max abs(`Delta_null`) | Nulls with abs(`Delta_null`) >= abs(`Delta_real`) |
| --- | --- | --- | ---: | --- | ---: | ---: |
| `turned` | P1 (`Delta_tempo`) | `0/20` (PASS) | +0.001618 | `[-0.013771, +0.018201]` | 0.018201 | `1/20` |
| `turned` | P2 (`Delta_abs_tempo`) | `1/20` (PASS) | +0.007792 | `[-0.005904, +0.031175]` | 0.031175 | `13/20` |
| `turned` | P3 (`Delta_switch`) | `0/20` (PASS) | -0.006861 | `[-0.022517, +0.037668]` | 0.037668 | `12/20` |
| `family` | P1 (`Delta_tempo`) | `0/20` (PASS) | +0.006086 | `[-0.013419, +0.017724]` | 0.017724 | `1/20` |
| `family` | P2 (`Delta_abs_tempo`) | `0/20` (PASS) | +0.005102 | `[-0.012080, +0.022054]` | 0.022054 | `14/20` |
| `family` | P3 (`Delta_switch`) | `0/20` (PASS) | +0.006254 | `[-0.040252, +0.037976]` | 0.040252 | `12/20` |

## 5. Post-Hoc Attachment-Cutoff Sensitivity (`sw106a` `TsTo < 30625.0 s`, `tools/s06.py:31`)

Applying the `tools/s06.py` `END` tag-attachment cutoffs (`sw106a` detaches at `30625.0 s`, removing `65` post-detachment rows and `18` eligible transitions) to BOTH real `S19A` and all 40 `tools/no_answer.py` calibration worlds leaves calibration and the null verdict unchanged (`NULL_OR_NO_ANSWER_ARTIFACT`):

| Estimand | `Delta` (overlapped - non-overlapped) | Date-Cluster 95% CI | `p_perm` (`R=2000`) | LODO Range (Sign Kept?) | `turned` FA | `family` FA | Supported? |
| --- | ---: | --- | ---: | --- | ---: | ---: | --- |
| P1 (`Delta_tempo`) | +0.014617 | `[-0.007466, +0.046001]` | `0.2129` | `[+0.005508, +0.019721]` (Yes) | `0/20` | `0/20` | No |
| P2 (`Delta_abs_tempo`) | +0.004897 | `[-0.012376, +0.026872]` | `0.6592` | `[-0.000076, +0.007821]` (No) | `1/20` | `0/20` | No |
| P3 (`Delta_switch`) | +0.014611 | `[-0.020334, +0.066201]` | `0.4643` | `[+0.003439, +0.027396]` (Yes) | `0/20` | `0/20` | No |

### Attachment-Screened Null Calibration (40 `tools/no_answer.py` Worlds)

| World Family | Estimand | False Alarms (`<= 2/20` gate) | Null Median | Null Range | Max abs(`Delta_null`) | Nulls with abs(`Delta_null`) >= abs(`Delta_real`) |
| --- | --- | --- | ---: | --- | ---: | ---: |
| `turned` | P1 (`Delta_tempo`) | `0/20` (PASS) | -0.000340 | `[-0.014697, +0.018006]` | 0.018006 | `2/20` |
| `turned` | P2 (`Delta_abs_tempo`) | `1/20` (PASS) | +0.008679 | `[-0.004858, +0.033160]` | 0.033160 | `11/20` |
| `turned` | P3 (`Delta_switch`) | `0/20` (PASS) | -0.003216 | `[-0.024104, +0.036639]` | 0.036639 | `10/20` |
| `family` | P1 (`Delta_tempo`) | `0/20` (PASS) | +0.005693 | `[-0.014194, +0.016174]` | 0.016174 | `1/20` |
| `family` | P2 (`Delta_abs_tempo`) | `0/20` (PASS) | +0.006435 | `[-0.011876, +0.022418]` | 0.022418 | `14/20` |
| `family` | P3 (`Delta_switch`) | `0/20` (PASS) | +0.003086 | `[-0.041474, +0.038201]` | 0.041474 | `9/20` |

## 6. Secondary Pre-Registered Sensitivity Checks and Raw-Date Comparison

### Secondary Pre-Registered Checks (Normalized Calendar Dates, Non-Decisive)

| Sensitivity Check | Estimand | Eligible (Informative) | `Delta` | Date-Cluster 95% CI | `p_perm` |
| --- | --- | --- | ---: | --- | ---: |
| Stratify & switch on `decision_tree_coda_type` (`0 < gap <= 10 s`, normalized dates) | P1 (`Delta_tempo`) | 1090 (52 strata / 976 inf.) | +0.019211 | `[-0.004296, +0.049864]` | `0.1119` |
| Stratify & switch on `decision_tree_coda_type` (`0 < gap <= 10 s`, normalized dates) | P2 (`Delta_abs_tempo`) | 1090 (52 strata / 976 inf.) | +0.003018 | `[-0.015142, +0.023235]` | `0.7811` |
| Stratify & switch on `decision_tree_coda_type` (`0 < gap <= 10 s`, normalized dates) | P3 (`Delta_switch`) | 1090 (52 strata / 976 inf.) | -0.001407 | `[-0.030887, +0.033427]` | `1.0000` |
| Tighter focal-role continuity (`0 < gap <= 5.0 s`, `guy_coda_type`, normalized dates) | P1 (`Delta_tempo`) | 954 (48 strata / 861 inf.) | +0.015182 | `[-0.006165, +0.037752]` | `0.2089` |
| Tighter focal-role continuity (`0 < gap <= 5.0 s`, `guy_coda_type`, normalized dates) | P2 (`Delta_abs_tempo`) | 954 (48 strata / 861 inf.) | +0.003566 | `[-0.016421, +0.017213]` | `0.7441` |
| Tighter focal-role continuity (`0 < gap <= 5.0 s`, `guy_coda_type`, normalized dates) | P3 (`Delta_switch`) | 954 (48 strata / 861 inf.) | +0.010056 | `[-0.014218, +0.043778]` | `0.7046` |

Even under `decision_tree_coda_type`, `P1_Delta_tempo` (`+0.019211`, `p_perm = 0.1119`) has a date-cluster 95% CI spanning zero (`[-0.004296, +0.049864]`) and does not clear Bonferroni `alpha = 0.0167`.

### Original 17-Raw-Date-String Comparison (Retained for Transparency)

Before canonical calendar-date normalization, `sw061b` rows were split across `02-03-2015` and `02-מרץ-2015`, yielding `17` raw `Date` strings, `56` informative strata, and `979` informative transitions (vs `14` calendar days, `53` strata, and `988` informative transitions after normalization). Because merging those split `sw061b` rows changes stratum membership and weights, date normalization DOES affect point estimates and `p_perm` (most visibly `P3_Delta_switch`), while preserving the null conclusion across all three estimands:

| Estimand | Raw-Date `Delta` (17 strings, 979 inf.) | Raw-Date 95% CI | Raw-Date `p_perm` | Normalized `Delta` (14 days, 988 inf.) | Normalized `p_perm` |
| --- | ---: | --- | ---: | ---: | ---: |
| P1 (`Delta_tempo`) | +0.015521 | `[-0.012026, +0.041683]` | `0.1889` | +0.015563 | `0.1824` |
| P2 (`Delta_abs_tempo`) | +0.004102 | `[-0.012733, +0.021527]` | `0.6982` | +0.004057 | `0.7016` |
| P3 (`Delta_switch`) | +0.008696 | `[-0.024899, +0.046029]` | `0.7186` | +0.010177 | `0.6352` |

## 7. Reproduction and Independent Verification

```bash
python3 -I experiments/post-overlap-perturbation/score.py --self-test
python3 -I experiments/post-overlap-perturbation/score.py --data-dir "$D"
python3 -I experiments/post-overlap-perturbation/check.py --data-dir "$D"
```

`score.py` and `check.py` use Python's standard library only; `check.py` has zero imports from `score.py` and independently verifies all hashes, canonical date normalization, two-tag deduplication, `tools/s06.py` attachment cutoffs, brute-force date-cluster bootstrap CIs, within-stratum permutation p-values, LODO ranges, sensitivity checks, all 40+40 null worlds, the raw-date comparison, and the final verdict.
