# Credited CC BY 4.0 Extract of `S2648R` (OSF `g698z`)

**Source & license:** Alec Burslem, Patrick Miller, and Saana Isojunno (2026), *Body condition predicts foraging strategy and response to sonar exposure in a deep-diving top predator, digital supplementary material*, OSF project [`g698z`](https://doi.org/10.17605/osf.io/g698z) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)); *Ecological Applications* ([doi:10.1002/eap.70382](https://doi.org/10.1002/eap.70382)). Credit the 3S field and acoustic audit teams for the recordings and sound annotations, and Burslem, Miller, and Isojunno for the derived tables.

This compact extract was committed at maintainer request ([#3107](https://github.com/DenisSergeevitch/whales2human/pull/3107)) so that `score.py` and pure-stdlib `check.py` can be reproduced in full without downloading the 320 MB OSF workspace (`experiment_clean.RData`) or companion OSF `.rd` archives. Both scripts automatically use this folder when all three raw `S2648R` files (`experiment_clean.RData`, `mtabs.rd`, `dtabs.rd`) are absent from `--inputs` (raising an error on a partial raw set). When the raw OSF files are present, `check.py` verifies exact cell-by-cell parity between the raw OSF tables and all five committed extract files, and both modes produce byte-identical `results.json`.

## Upstream source files and SHA-256 digests

- `Pipeline/experiment_clean.RData` (v1, `320,502,077` bytes): `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`
- `Data/mtabs.rd` (`894,548` bytes): `d400813cf6e4485c13ea6d9cfe15bb9f378a61cecac0a6ea0d19752641bfb0fe`
- `Data/dtabs.rd` (`88,529` bytes): `8deb27c094070102bb224ca5d22990631bbb46f07fdc3ff39b21dfd85589771f`

## Extracted files (adaptations under CC BY 4.0)

No `Lat`/`Lon` coordinate columns and zero non-`DW`/`DW?`/`RC`/`BUZZ` audit rows are included (derived `Bathy` and solar-hour `ts_solno` covariates used by `C2b` models are retained from the CC BY 4.0 source; upstream `audit$note` is exported under column name `notes` and was checked across all `99` unique strings for zero coordinates or personal names).

| File | Source object & filter | Rows × cols | Size | SHA-256 |
| --- | --- | ---: | ---: | --- |
| [`s2648r_audit_dw.csv.gz`](s2648r_audit_dw.csv.gz) | `experiment_clean.RData` `audit`: `label %in% c("DW", "DW?")`; cols `ind, sfromtot, GMTtime, duration, label, notes` (upstream `note`), `label_orig` | 1,602 × 7 | 20,928 B | `17da3e260e2b504f2e50ad8a3574f667570c0ee73e7ef6c9f4ec541ba1580f60` |
| [`s2648r_audit_rc_buzz.csv.gz`](s2648r_audit_rc_buzz.csv.gz) | `experiment_clean.RData` `audit`: `label %in% c("RC", "BUZZ")`; cols `ind, sfromtot, GMTtime, duration, label, label_orig` (no `notes`) | 37,663 × 6 | 553,910 B | `68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d` |
| [`s2648r_mtabs_c2b.csv.gz`](s2648r_mtabs_c2b.csv.gz) | `mtabs.rd` `mtab`: cols `ind, sfromtot, depth_mean, nBUZZ, Session, NF Active, dive, tt_reco_bf` | 28,358 × 8 | 454,145 B | `e4277e3ffa4b596f8182f6c03256f9ea474e1e279bdf199ca0366647d6e74c77` |
| [`s2648r_dtab_c2b.csv.gz`](s2648r_dtab_c2b.csv.gz) | `dtabs.rd` `dtab`: cols `ind, Max_depth, dur, deep, mid_active, shallow_sparse, non_foraging, BD.mean, Bathy, ts_solno, SEL_cum_prev, ts_prev, tt_reco_bf, tt_reco_UPAS` | 704 × 14 | 58,149 B | `b8665a492518cbf100c9175ad5ca3ef21ca01c9bc0cebf66ebac3ec14f5ff64b` |
| [`s2648r_base_c2b.csv.gz`](s2648r_base_c2b.csv.gz) | `dtabs.rd` `base`: same 14 columns as `dtab` | 363 × 14 | 28,465 B | `13d850f7c3be6349121cc4ed1736be7258a476949ad34d372bc41934c37ce603` |
