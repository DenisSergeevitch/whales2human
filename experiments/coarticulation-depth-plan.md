# Exploratory Plan: Coda-Vowel Coarticulation vs. Hydrostatic Depth, Subtype Flags, and Bout Context (S58B + S81A + S06)

**Status:** Exploratory retrospective audit frozen before writing the final standalone verification script and report. Because [S58B](../SOURCES.md#s58b-spectral-labels), [S81A](../SOURCES.md#s81a-april-annotations), and [S06](../SOURCES.md#s06-depth-and-posture) are public archives that have already been inspected in this repository, every split below is retrospective rather than a blind out-of-sample test.

## 1. Research Question

Beguš, Dąbkowski, Sprouse, Gruber, and Gero (2026, *Proceedings of the Royal Society B*, [S58B](../SOURCES.md#s58b-spectral-labels)) report adjacent-coda vowel coarticulation in Dominica sperm whale focal codas (`focal-coarticulation-metadata.csv`, `PhonologyCodaVowel.R` lines 211 to 265): when a focal whale switches coda vowel (`ia` or `ai`, `type = Change`) within `0 < deltasec < 10 s`, the first click of the second coda is reported as significantly more likely to have a peak-count mismatch (`match = 1`, meaning `numpks == 2` on an `a`-coda or `numpks == 1` on an `i`-coda) than when the vowel repeats (`aa` or `ii`, `type = noChange`).

This audit tests whether that coarticulation effect survives:

1. Exact reproduction of the published `PhonologyCodaVowel.R` binomial mixed model (`match ~ type + handvcat + prevhandvcat + (1 | whale)`) and its non-separating pooled form (`match ~ type + handvcat + (1 | whale)`) on `0 < deltasec < 10` across the four analyzed whales (`ATWOOD`, `FORK`, `PINCHY`, `TBB`), plus the full `1,097`-row table.
2. Screening annotator-flagged non-clean vowel qualifiers (`handvsubtype` values `'Blend'`, `'Overlap'`, `'?'`, `'Fade'`) and cross-bout pairs.
3. Continuous hydrostatic depth and causal past-only posture controls from [S06](../SOURCES.md#s06-depth-and-posture) v2 (`log(P + 10)` and linear `P`, interacting with target vowel because pressure pushes `a`-coda mismatch down and `i`-coda mismatch up; plus past-5-second vertical speed `dp/dt` and instantaneous `pitch`).
4. Direction- and position-specific negative controls:
   - **Within-coda Last-Click control (`clast_match`, `clast_f1pk`):** perseverative carryover from the preceding coda should peak at Click 1 and decay by the Last Click of the same coda, not persist equally or strengthen at the Last Click.
   - **Time-reversal (backward) placebo (`prevmatch`, `prevf1pk`):** predicting the Last Click of the preceding coda from whether the *next* coda changes vowel (`ai` vs `aa` for `a`-codas; `ia` vs `ii` for `i`-codas).
   - **Inter-coda gap decay (`deltasec`):** testing whether any residual spectral shift decays with `deltasec` (`0–3 s`, `3–6 s`, `6–10 s`, `>= 10 s`, cross-bout).
5. Continuous first-peak frequency (`f1pk`) and spectral-peak (`specpk`) audits:
   - Hydrostatic scaling of `f1pk` strictly inside pure non-switching codas (`aa` and `ii`), across vertical phases (descending, level, ascending), within individuals, and across date splits.
   - Switching effects (`ia` vs `aa` and `ai` vs `ii`) under depth, posture, whale fixed effects, and strict within-bout fixed effects (comparing switches only against stays in the same bout).
   - Within-coda progression (`Click 1 - Last Click` `f1pk`) on both `ia` and `ai` to test whether shifts have opposite signs as required by bidirectional perseverative coarticulation.
6. Concentration, date-split, and data-integrity audits:
   - Per-whale switch counts across all pairs, strictly same-rhythm `1+1+3 -> 1+1+3` pairs, and depth-matched (`|dP| <= 5 m`, `<= 2 m`, `<= 1 m`) subsets.
   - Explicit split between earlier development dates (`< 2015-04-01`, 7 dates) and already-scored later dates (`>= 2015-04-01`, 6 dates), plus leave-out checks excluding `PINCHY`, `PINCHY + FORK`, and `sw15_061b` (`ATWOOD`).
   - Audit of `tagondt` / `codadt` month-day swaps, cross-bout `deltasec` gaps, and exact `TsTo` timing match against [S81A](../SOURCES.md#s81a-april-annotations).

## 2. Inputs and Integrity Checks

All source files are verified by SHA-256 at runtime and are not redistributed in this repository:

- **[S58B](../SOURCES.md#s58b-spectral-labels)** (`Project-CETI/coda-vowel-phonology`, commit `be751b8761c87813754dba10ad7068a9e71367c0`):
  - `focal-coarticulation-metadata.csv`: SHA-256 `2033d4a9eb7a008ce369b613d637b365f704a9b4295db989204623f019d90f22` (`1,097` rows)
  - `codamd.csv`: SHA-256 `e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899` (`1,375` rows)
- **[S81A](../SOURCES.md#s81a-april-annotations)** (`Shane_Annotations.xlsx`):
  - SHA-256 `88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d`, joined on `codaNUM2018` (`prevcodanum` and `codanum`) for deployment `REC`, `Date`, `Bout`, `TsTo`, and `Duration`.
- **[S06](../SOURCES.md#s06-depth-and-posture)** (Jacobs et al. v2 `.mat` kinematics, 19 deployments covering all 1,097 pairs; 18 files at `10.0 Hz` and `sw16_134aprh13.mat` at `12.5 Hz`):
  - `sw14_106aprh10.mat` (`22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c`)
  - `sw14_106bprh10.mat` (`88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae`)
  - `sw14_114bprh10.mat` (`f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6`)
  - `sw14_119bprh10.mat` (`782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e`)
  - `sw15_061bprh10.mat` (`3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861`)
  - `sw15_078aprh10.mat` (`d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c`)
  - `sw15_078bprh10.mat` (`d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef`)
  - `sw15_078cprh10.mat` (`88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704`)
  - `sw15_085aprh10.mat` (`4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc`)
  - `sw15_090aprh10.mat` (`3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371`)
  - `sw15_090bprh10.mat` (`277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8`)
  - `sw15_091aprh10.mat` (`f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e`)
  - `sw15_091bprh10.mat` (`b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853`)
  - `sw15_097aprh10.mat` (`10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5`)
  - `sw15_100aprh10.mat` (`7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792`)
  - `sw15_100bprh10.mat` (`4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b`)
  - `sw16_115bprh10.mat` (`e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274`)
  - `sw16_133aprh10.mat` (`06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261`)
  - `sw16_134aprh13.mat` (`c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6`)

Sensor extraction uses strictly past-only causal indices: `idx = floor(t * fs)` at `t_cur = TsTo(cur)` for Click 1 of the current coda, `t_prev_end = TsTo(prev) + Duration(prev)` for the Last Click of the previous coda, and `t_cur_end = TsTo(cur) + Duration(cur)` for the Last Click of the current coda. Vertical speed `dp/dt` is computed over the trailing 5 s ending at `idx`.

## 3. Inference and Survival Criteria

- **Binomial mixed models (GLMM):** exact Gauss-Hermite quadrature (`n_gh = 21`, cross-checked against `n_gh = 41`) with random whale intercept `(1 | whale)`, supplemented by two-sided Fisher exact tests on each vowel direction separately (`ia` vs `aa`, `ai` vs `ii`) and `1,000`-replicate date-clustered and bout-clustered bootstraps (seeded deterministically).
- **Continuous spectral models:** OLS with whale fixed effects and strict within-bout fixed effects, paired with `1,000`-replicate date- and bout-clustered bootstraps and two-sided Mann-Whitney / Wilcoxon rank tests.
- **Criteria for the published coarticulation claim to survive on S58B + S06:**
  1. On clean same-bout pairs (`handvsubtype == ""`, `0 < deltasec < 10`, 4 whales), `Change` must retain a positive, statistically supported Click-1 mismatch increase after adding continuous `S06` depth (`log(P + 10)` and linear `P`, interacting with vowel) and posture, with support in both vowel directions (`ia` vs `aa` and `ai` vs `ii`), not driven by one whale or one deployment.
  2. Click-1 mismatch (or continuous `f1pk` shift) must exceed both the within-coda Last-Click control (`clast_match` / `clast_f1pk`) and the time-reversed backward placebo (`prevmatch` / `prevf1pk`), and show directional signs consistent with perseverative carryover (negative on `ia`, positive on `ai`) rather than same-sign tilts.
  3. Any continuous `f1pk` coarticulation effect must survive strict within-bout fixed effects (`BoutFE + Depth`) and decay with inter-coda gap `deltasec`.

If these conditions fail, the published coarticulation claim is marked **Failed (not supported on S58B + S06)**, while transparently reporting any residual secondary patterns (such as within-coda `Click 1 - Last Click` `f1pk` tilt) and bounding what the small sample of depth-matched clean switches can and cannot rule out.

## 4. Claim Limits

- This audit tests the published coarticulation evidence in [S58B](../SOURCES.md#s58b-spectral-labels) joined to [S81A](../SOURCES.md#s81a-april-annotations) and [S06](../SOURCES.md#s06-depth-and-posture); it does not re-extract click spectra from raw DTAG audio waveforms.
- Failure of the published claim on these 19 deployments does not prove that sperm whales are physically incapable of coarticulation; it shows that the `S58B` evidence does not establish coarticulation once annotator-flagged `Blend`/`Overlap` codas, hydrostatic depth, and bout context are controlled, and that fresh paired/tagged whales with balanced depth-matched clean vowel switches and full click-by-click spectra are required to test the question cleanly.
