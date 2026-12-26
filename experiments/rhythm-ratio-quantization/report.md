# Cross-Ocean Small-Integer Rhythm-Ratio Quantization in Sperm Whale Codas

- **Track:** `[#3544](https://github.com/DenisSergeevitch/whales2human/pull/3544)` (T-3544) · **Owner:** @lebedevilya with Antigravity · **Date:** 2026-12-26
- **Pre-registered plan:** [`experiments/rhythm-ratio-quantization/plan.md`](../../experiments/rhythm-ratio-quantization/plan.md) (frozen in commit `73216c615` before any scoring code was written).
- **Data & code:** [`score.py`](../../experiments/rhythm-ratio-quantization/score.py), [`check.py`](../../experiments/rhythm-ratio-quantization/check.py), [`results.json`](../../experiments/rhythm-ratio-quantization/results.json).
- **Verdict:** **`ISOCHRONY_ONLY`** — Across `38,068` qualifying `nClicks >= 3` codas (`127,678` adjacent-click ratios) in 5 multi-ocean catalogues, **H1 (`all_5`, including 1:1 isochrony)** passes in **`4/5`** datasets (`S02, S782M, S01, S19A`), whereas the primary music-like integer quantization test **H2 (`noniso_4`, `{1/4, 1/3, 2/3, 3/4}` on `25,771` non-regular codas / `86,905` ratios)** passes in **`0/5`** datasets. Strong `1:1` isochrony drives virtually all small-integer ratio clustering; non-isochronous ratios show no cross-ocean small-integer quantization beyond flanking off-integer bands and within-`(date, nClicks)` marginal ICI distributions.

## 1. Research Question, Reanalysis Framing, and Prior Work

Following Roeske et al. (2020), for every coda with `nClicks >= 3` and inter-click intervals $\mathrm{ICI}_1, \dots, \mathrm{ICI}_{n-1} \ge 0.015\,\mathrm{s}$, we compute adjacent-click rhythm ratios $r_k = \mathrm{ICI}_k / (\mathrm{ICI}_k + \mathrm{ICI}_{k+1}) \in (0, 1)$ and measure excess probability mass in fixed-width (`W = 0.040`, half-width `delta = 0.020`) on-integer bins relative to strictly disjoint flanking off-integer bins centered at $t \pm 1/24$.

- **Explicit reanalysis qualification:** All five catalogues ([`S02`](../../SOURCES.md#s02-pacific-codas), [`S782M`](../../SOURCES.md#s782m-mediterranean-dialects), [`S01`](../../SOURCES.md#s01-dominica-dialogues), [`S03`](../../SOURCES.md#s03-galapagos-codas), [`S19A`](../../SOURCES.md#s19a-retagged-deployment)) have been used extensively in prior `whales2human` analyses, `S01` and `S19A` overlap on Dominica 2014–2016 recordings, and `S02` and `S03` both include Galápagos recordings from different eras. This is a **pre-registered cross-catalogue reanalysis**, not an independent biological replication.
- **Relation to [T-1644 (`theories/failed/ratios.md`)](../../theories/failed/ratios.md):** T-1644 tested coda-type medians in `S02`, `S782M`, and `S01` against a shifted-grid null for `{3:2, 2:1, 3:1}` and found no excess (`15%` vs `24%` in Pacific; `24%` vs `23%` in Mediterranean and Dominica). Here we test individual-coda Roeske et al. (2020) ratios across all 5 catalogues, explicitly isolating `1:1` isochrony (`H1`) from non-isochronous ratios `{1:3, 1:2, 2:1, 3:1}` on non-regular codas (`H2`, `max(ICI)/min(ICI) >= 1.3`), and testing against both local flanking bands and a within-`(date, nClicks)` cross-coda ICI-pairing null (`199` draws, seed `20261226`).

## 2. Datasets, Checksums, and Sample Sizes

All counts and metrics below are generated directly from [`results.json`](../../experiments/rhythm-ratio-quantization/results.json).

| Source | Region / Basin | SHA-256 (prefix) | Raw rows | Codas kept | Regular (`< 1.3`) | Non-regular (`>= 1.3`) | H1 dates / ratios | H2 dates / ratios |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [`S02`](../../SOURCES.md#s02-pacific-codas) | Pacific (7 clans) | `96bbf264286e…` | 24,237 | 23,341 | 9,916 (42.48%) | 13,425 (57.52%) | 196 / 83,279 | 192 / 49,209 |
| [`S782M`](../../SOURCES.md#s782m-mediterranean-dialects) | Mediterranean | `67148f6eed6d…` | 5,291 | 4,775 | 412 (8.63%) | 4,363 (91.37%) | 110 / 11,530 | 110 / 10,640 |
| [`S01`](../../SOURCES.md#s01-dominica-dialogues) | Caribbean (Dominica) | `53dd44fbfb00…` | 8,719 | 8,106 | 1,721 (21.23%) | 6,385 (78.77%) | 97 / 26,303 | 96 / 21,077 |
| [`S03`](../../SOURCES.md#s03-galapagos-codas) | Pacific (Galapagos 2023) | `7836c5e6c051…` | 687 | 674 | 135 (20.03%) | 539 (79.97%) | 23 / 2,163 | 23 / 1,935 |
| [`S19A`](../../SOURCES.md#s19a-retagged-deployment) | Caribbean (Dominica focal tags) | `17b37605e56a…` | 3,933 | 1,172 | 113 (9.64%) | 1,059 (90.36%) | 14 / 4,403 | 13 / 4,044 |

## 3. Primary Results: H1 (`all_5`) vs H2 (`noniso_4`)

### H1 (`all_5`: all qualifying codas, targets `{1:3, 1:2, 1:1, 2:1, 3:1}`)

Pre-registered pass rule: equal-date excess `> +2.00 pp`, equal-date bootstrap 95% CI lower bound `> 0`, and cross-coda null `p <= 0.05`.

| Source | Equal-date excess | 95% boot CI (eq-date) | Pooled excess | Pooled on/off | Null mean (`p_null`) | Null-adj. excess | LODO eq-date excess (dropped) | Pass? |
| --- | ---: | --- | ---: | ---: | --- | ---: | --- | --- |
| `S02` | `+27.80 pp` | `[+23.42, +32.13] pp` | `+33.13 pp` | `2.810×` | `+11.29 pp` (`p = 0.005`) | `+16.51 pp` | `+27.79 pp` (`2000-04-09`, 1,962) | **PASS** |
| `S782M` | `+20.40 pp` | `[+14.56, +25.92] pp` | `+10.78 pp` | `1.466×` | `+12.49 pp` (`p = 0.005`) | `+7.91 pp` | `+20.55 pp` (`2005-07-19`, 275) | **PASS** |
| `S01` | `+16.96 pp` | `[+12.84, +21.50] pp` | `+24.51 pp` | `2.139×` | `+6.22 pp` (`p = 0.005`) | `+10.74 pp` | `+16.92 pp` (`2015-03-02`, 1,086) | **PASS** |
| `S03` | `+8.06 pp` | `[+1.76, +15.24] pp` | `+7.42 pp` | `1.315×` | `+6.29 pp` (`p = 0.085`) | `+1.77 pp` | `+8.13 pp` (`2023-02-15`, 52) | FAIL |
| `S19A` | `+27.95 pp` | `[+15.76, +41.46] pp` | `+26.49 pp` | `2.220×` | `+15.26 pp` (`p = 0.005`) | `+12.69 pp` | `+28.63 pp` (`sw061`, 404) | **PASS** |

### H2 (`noniso_4`, primary test: non-regular codas `max(ICI)/min(ICI) >= 1.3`, targets `{1:3, 1:2, 2:1, 3:1}`)

Pre-registered pass rule: equal-date excess `> +1.00 pp`, equal-date bootstrap 95% CI lower bound `> 0`, and cross-coda null `p <= 0.05`.

| Source | Equal-date excess | 95% boot CI (eq-date) | Pooled excess | Pooled on/off | Null mean (`p_null`) | Null-adj. excess | LODO eq-date excess (dropped) | Pass? |
| --- | ---: | --- | ---: | ---: | --- | ---: | --- | --- |
| `S02` | `-1.13 pp` | `[-2.01, -0.27] pp` | `-1.08 pp` | `0.884×` | `-0.93 pp` (`p = 0.850`) | `-0.20 pp` | `-1.09 pp` (`2000-10-03`, 791) | FAIL |
| `S782M` | `+5.65 pp` | `[+2.04, +9.33] pp` | `+1.35 pp` | `1.111×` | `+4.26 pp` (`p = 0.060`) | `+1.39 pp` | `+5.71 pp` (`2005-07-19`, 263) | FAIL |
| `S01` | `-1.27 pp` | `[-2.72, +0.22] pp` | `+0.51 pp` | `1.067×` | `-1.34 pp` (`p = 0.435`) | `+0.08 pp` | `-1.28 pp` (`2015-03-02`, 868) | FAIL |
| `S03` | `+0.41 pp` | `[-2.56, +3.40] pp` | `-0.18 pp` | `0.984×` | `-0.11 pp` (`p = 0.305`) | `+0.53 pp` | `+0.59 pp` (`2023-02-15`, 40) | FAIL |
| `S19A` | `+6.40 pp` | `[-2.43, +20.27] pp` | `+1.35 pp` | `1.178×` | `+4.09 pp` (`p = 0.080`) | `+2.32 pp` | `+6.97 pp` (`sw061`, 404) | FAIL |

## 4. Per-Target Decomposition (`1:1` Isochrony vs Non-Isochronous Ratios)

Equal-date (and pooled) excess probability mass by target ratio:

| Source | H1 `1:1` (`0.50`) eq-date (pooled) | H2 `1:3` (`0.25`) eq-date (pooled) | H2 `1:2` (`0.333`) eq-date (pooled) | H2 `2:1` (`0.667`) eq-date (pooled) | H2 `3:1` (`0.75`) eq-date (pooled) |
| --- | --- | --- | --- | --- | --- |
| `S02` | `+28.66 pp` (`+33.77 pp`) | `+0.08 pp` (`-0.03 pp`) | `-0.64 pp` (`-0.53 pp`) | `-0.65 pp` (`-0.50 pp`) | `+0.08 pp` (`-0.03 pp`) |
| `S782M` | `+14.65 pp` (`+9.54 pp`) | `-1.35 pp` (`-1.10 pp`) | `+6.91 pp` (`+2.46 pp`) | `-0.01 pp` (`-0.08 pp`) | `+0.10 pp` (`+0.07 pp`) |
| `S01` | `+18.33 pp` (`+24.11 pp`) | `-0.09 pp` (`-0.09 pp`) | `-0.22 pp` (`-0.17 pp`) | `-0.53 pp` (`+1.95 pp`) | `-0.42 pp` (`-1.19 pp`) |
| `S03` | `+8.01 pp` (`+7.58 pp`) | `+1.22 pp` (`+0.80 pp`) | `-0.05 pp` (`-0.21 pp`) | `-0.87 pp` (`-0.90 pp`) | `+0.11 pp` (`+0.13 pp`) |
| `S19A` | `+22.08 pp` (`+25.26 pp`) | `-0.06 pp` (`-0.06 pp`) | `-0.23 pp` (`-0.22 pp`) | `+7.94 pp` (`+2.97 pp`) | `-1.24 pp` (`-1.34 pp`) |

**Key diagnostic:** In every single catalogue, `1:1` isochrony explains nearly all of the H1 excess (`+8.01 pp` to `+28.66 pp` equal-date; `1.57×` to `3.64×` pooled on/off ratio). On non-regular codas (`H2`), the only positive single-target excesses are **regionally opposite** and fail the cross-coda pairing null: Mediterranean `S782M` shows a `1:2` peak (`+6.91 pp` equal-date, `+2.46 pp` pooled, consistent with `3+1` / short-before-long Mediterranean codas), yet permuting ICIs across codas within the same `(date, nClicks)` stratum already produces `+4.26 pp` mean H2 excess (`p_null = 0.060`); Dominica focal tags `S19A` show a `2:1` peak (`+7.94 pp` equal-date, `+2.97 pp` pooled, consistent with `1+1+3` / long-before-short Dominica codas), yet fail both the equal-date bootstrap CI (`[-2.43, +20.27] pp` across 13 tag-days) and the cross-coda null (`+4.09 pp` mean, `p_null = 0.080`), and the broader Dominica catalogue `S01` (`96` dates) is negative overall on H2 (`-1.27 pp` equal-date, `p_null = 0.435`). Pacific `S02` shows a net *deficit* on H2 (`-1.13 pp`, 95% CI `[-2.01, -0.27] pp`, `p_null = 0.850`), and 2023 Galápagos `S03` is flat (`+0.41 pp`, `p_null = 0.305`).

## 5. Per-Clan Heterogeneity in Pacific `S02`

| Clan | Total codas | Non-regular codas | H2 dates | H1 equal-date excess | H2 equal-date excess | H2 pooled excess |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `FP` | 2,585 | 2,264 | 27 | `+10.37 pp` | `-0.65 pp` | `-1.29 pp` |
| `PALI` | 2,101 | 1,947 | 15 | `-0.42 pp` | `+0.26 pp` | `-0.56 pp` |
| `PO` | 2,083 | 1,921 | 16 | `+27.51 pp` | `-0.33 pp` | `-0.45 pp` |
| `REG` | 8,285 | 1,191 | 47 | `+74.18 pp` | `-0.32 pp` | `-0.61 pp` |
| `RI` | 1,766 | 1,565 | 19 | `+8.45 pp` | `+0.93 pp` | `-0.05 pp` |
| `SH` | 5,257 | 3,572 | 52 | `+6.41 pp` | `-2.33 pp` | `-1.70 pp` |
| `SI` | 1,264 | 965 | 16 | `+32.81 pp` | `-4.96 pp` | `-4.73 pp` |

Pacific H1 excess varies enormously by clan — from `+74.18 pp` in the Regular (`REG`) clan to `-0.42 pp` in `PALI` — reflecting each clan's share of regular (`1:1`) codas. On non-regular codas (`H2`), **0 of 7** clans have positive pooled excess (`-4.73 pp` in `SI` to `-0.05 pp` in `RI`), and equal-date H2 excess is negative in 5/7 clans and below `+1.00 pp` in all 7.

## 6. Secondary Bandwidth Sensitivity (`delta = 0.015, 0.020, 0.025`)

At `delta = 0.015` and `delta = 0.020` (primary), on-integer and flanking bins are strictly disjoint (`2 * delta < 1/24 = 0.04167`). At `delta = 0.025`, adjacent on- and flanking bins overlap by `0.00833` and are counted symmetrically with independent bin tests. Across all three half-widths, the qualitative separation between strong H1 isochrony and weak/absent H2 non-isochronous excess is unchanged.

| Source | H1 `delta=0.015` eq-date | H1 `delta=0.020` (primary) | H1 `delta=0.025` eq-date | H2 `delta=0.015` eq-date | H2 `delta=0.020` (primary) | H2 `delta=0.025` eq-date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `S02` | `+25.32 pp` | `+27.80 pp` | `+28.93 pp` | `-0.82 pp` | `-1.13 pp` | `-1.20 pp` |
| `S782M` | `+17.89 pp` | `+20.40 pp` | `+21.37 pp` | `+4.10 pp` | `+5.65 pp` | `+4.84 pp` |
| `S01` | `+14.19 pp` | `+16.96 pp` | `+18.10 pp` | `-0.88 pp` | `-1.27 pp` | `-1.59 pp` |
| `S03` | `+6.45 pp` | `+8.06 pp` | `+7.80 pp` | `-0.54 pp` | `+0.41 pp` | `+0.56 pp` |
| `S19A` | `+25.34 pp` | `+27.95 pp` | `+30.31 pp` | `+6.76 pp` | `+6.40 pp` | `+6.81 pp` |

## 7. Limitations, Competing Explanations, and Next Step

- **Familiar-catalogue reanalysis:** All five datasets are reused public catalogues (`S01` and `S19A` overlap on Dominica 2014–2016; `S02` and `S03` both include Galápagos in different eras). Even with zero H2 passes, this confirms and generalizes [T-1644](../../theories/failed/ratios.md) rather than constituting a fresh field test.
- **Isochrony vs. music-like integer ratios:** The strong `1:1` peak (`H1` passes in `4/5` datasets; `S03` is `+8.06 pp` with `p_null = 0.085` on only 23 dates) is biologically real (regular codas and equal-interval runs inside multi-click codas), but does not generalize to `1:3`, `1:2`, `2:1`, or `3:1`.
- **Marginal ICI structure explains regional non-isochronous peaks:** In both `S782M` (`1:2` peak, `p_null = 0.060`) and `S19A` (`2:1` peak, `p_null = 0.080`), breaking within-coda pairing while preserving click-position marginal ICI distributions reproduces most of the observed H2 excess (`+4.26 pp` of `+5.65 pp` in `S782M`; `+4.09 pp` of `+6.40 pp` in `S19A`). Thus, apparent `1:2` or `2:1` bumps largely reflect repertoire-level short/long ICI modes rather than within-coda integer ratio locking.
- **Annotation precision and coda-type boundaries:** Catalogue ICIs carry ~2–10 ms marking jitter, though the primary `delta = 0.020` bin (`±4%` of interval sum) is wide relative to marking error for typical 150–500 ms ICIs. We also did not test ratios *between* consecutive codas (inter-coda pauses) or non-adjacent intervals.
- **Next decisive test:** A within-whale, within-coda-type tempo-scaling test on newly recorded multi-encounter audio (testing whether individual whales hold `1:2` in Mediterranean `3+1` or `2:1` in Caribbean `1+1+3` codas invariant as overall coda tempo varies, vs. additive-offset scaling).

## 8. Reproduce

Python 3.11+, standard library only. Place the five verified CSVs under `$INPUTS_DIR` (`S02/`, `S782M/`, `S01/`, `S03/`, `S19A/`). Both scripts verify exact SHA-256 checksums before scoring; `check.py` has zero imports from `score.py` and independently recomputes all counts, excesses, per-target values, LODO sensitivities, `S02` clan breakdowns, and independent-seed bootstrap/null checks.

```sh
python3 -I experiments/rhythm-ratio-quantization/score.py \
  --inputs-dir "$INPUTS_DIR" \
  --out experiments/rhythm-ratio-quantization/results.json

python3 -I experiments/rhythm-ratio-quantization/check.py \
  --inputs-dir "$INPUTS_DIR" \
  --results experiments/rhythm-ratio-quantization/results.json
```
