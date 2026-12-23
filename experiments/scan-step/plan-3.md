# Plan 3 — Does the even step survive adjacent-click measurement?

**Parent:** T-1894, [“A hunting sperm whale turns its beam sideways by an even step from click to click”](../../theories/current/scan-step.md). Owner: @SeiOkami. Analysis agent: Codex, slot 05. **Correction dated 2026-12-23:** the preceding plan commit `f42b969f29ccccdd20ecaf2ea7fd554c64ccdd3d` was malformed by a line-ending conversion and contains two literal escape lines instead of this plan. That commit is preserved as instructed. This corrective commit is the complete frozen plan; it does not contain any scored result. This is an exploratory, same-recording audit and reserves no new encounters.

## Question and competing explanations

T-1894 found a near −1 relation between 20-second sideways turning rate and median click gap. Its second program sampled nose directions at clicks but summarized 25-click runs with a rank correlation. This audit asks whether the near-even step remains in the **individual adjacent-click sideways angular increments**, or is a feature of multiplying a smoothed window rate by a median window gap. A fixed scan-step account predicts low within-dive dispersion of the directly measured increment and agreement between direct increments and their same-window rate×gap estimate. Aggregation can manufacture a regular-looking product even when the increments at actual click times are variable or no more aligned with their windows than shifted controls.

Closest work: T-1894’s `score.py`, `sideways.py`, and `check.py` use the same Dominica encounters; `check.py` uses 25-click runs and ranks, not a dispersion comparison of adjacent-click sideways increments against the 20-second product. T-1990 tested speed/range (reported slope −0.23); T-2002 tested transfer to Norway. None is independent confirmation of this same-sample audit. The observation that separates the readings here is per-window direct adjacent-click increment dispersion and its alignment with the same-window product versus within-dive phase shifts.

## Inputs, prior exposure, and rights

Use only `../private/clall.txt` and the 22 `.mat` files in `../private/S06`. The analysis environment at plan time is Python 3.11.9, NumPy 1.26.4, and SciPy 1.16.2. The click table is S429C `clall.txt`, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. The 22 S06 v2 files were individually verified against the repository’s existing `experiments/called-off-dives.sha256`; no source rows or sensor traces will be committed. S06 v2 is credited in the ledger as CC BY 4.0. S429C has no separate license identified and is restricted to local analysis. Publish only analysis code and permitted aggregate results.

All T-1894 results and diagnostics, including the 20-tag first result and its three-tag follow-up, are already exposed. The 22 staged files intersect those same 2014–2016 Dominica encounters; all are exploratory. Do not describe tags, files, windows, or the shifted control as a held-out sample or independent replication. Dates are the bootstrap/resampling groups. Keep simultaneous or same-date tags together.

## Eligibility and clocks

Use tag IDs shared by the click table and a staged S06 file. Exclude `sw14_106b`, `sw14_114b`, `sw14_119b`, and `sw16_133b` because T-1894 identified their acceleration/compass axis as faulty; do not repair them in this audit. Retain only tags with at least 40 eligible T-1894 windows. Report tag, dive, window, click-interval, and exclusion counts, including zero/censored angular increments.

Read S06 `Aw`, `Mw`, `p`, and `fs`. Apply the same second-order Butterworth low-pass at 0.08 Hz to `Aw` and `Mw` with zero-phase forward/backward filtering (`sosfiltfilt`), as in T-1894 `score.py`; build normalized earth-frame nose vectors using its gravity and magnetic projection. This is a retrospective description, not a causal online forecast. Keep the full filtered S06 sample time `index/fs`; linearly interpolate each vector component at the exact S429C click time and renormalize the interpolated vector. Do not floor click times to a whole second. For the window-product arm only, reproduce T-1894’s one-second samples at indices `floor(k*fs)`, `k=0,1,...`, and its 20-second window boundaries. This makes the interpolation difference explicit.

S429C `sss` and S06 sample time are both seconds on the tag recording clock. Sort each tag’s click times. For T-1894 window eligibility, use contiguous intervals where `p > 200 m` as dives; within each dive find samples above 70% of that dive’s maximum depth. Retain a bottom interval only when its first-to-last qualifying sample span is at least 300 s. Starting at its first qualifying sample, make non-overlapping windows `[s,s+20)` every 20 s up to its last qualifying sample. Require at least 8 click onsets in a window. As in `score.windows`, reject the window if the onset of any inter-click gap shorter than 0.25 s or longer than 4.0 s lies in `[s−20,s+40)`. Keep only windows having valid source-time bounds and orientation at every included click. These rules intentionally carry the original search-phase filter; the audit does not redefine hunting/search phase.

For a retained window, adjacent intervals are pairs of consecutive sorted click onsets `t[i], t[i+1]` with both onsets in `[s,s+20)` and gap in `[0.25,4.0]` seconds. Do not include a pair crossing a window boundary. Let `N,E,U` be the interpolated normalized nose-vector components. The direct sideways increment for a pair is

`a[i] = degrees(abs(wrap(atan2(E[i+1],N[i+1]) − atan2(E[i],N[i])))) × cos((asin(U[i+1]) + asin(U[i]))/2)`

where `wrap(x) = (x+π) mod 2π − π`. The direct window estimate `A` is the median of its `a[i]`. A window with no valid pair or a numerically zero/nonfinite median is excluded from both paired estimates and counted. No minimum count beyond one valid pair is imposed; report the interval count so sparse windows remain visible.

Reproduce the T-1894 window estimate `P`: for each of the 20 one-second steps beginning at integer seconds `s` through `s+19`, compute the same absolute wrapped azimuth increment times cosine of mean endpoint tilt from the 1 Hz nose vectors. Take the arithmetic mean of these 20 increments and multiply it by the median of the consecutive click gaps whose first click is in `[s,s+20)`. `A` and `P` are in degrees per click. Use only windows where both are positive and finite; report zero/nonfinite exclusions separately.

## Score, uncertainty, and shifted control

Within each tag separately, fit ordinary least squares to `log(A)` and `log(P)` using the same within-dive-centered design as T-1894 `sideways.fit`: dive indicators plus within-dive-centered depth, bottom-phase fraction and its square, mean tilt, and mean absolute tilt for the 20-second window (in radians). Bottom-phase fraction is `(s − first_bottom_second)/(last_bottom_second − first_bottom_second)`. Compute each estimate’s residual root-mean-square (RMS) per tag. Primary contrast is the equal-tag mean `D = RMS(log A) − RMS(log P)`; negative D means direct increments have lower residual dispersion, positive D means the window product is tighter. Give a two-sided 95% interval from 10,000 bootstrap draws of whole dates, resampling the observed dates with replacement and including every available eligible tag from each sampled date. Seed NumPy’s `default_rng(8)`. A fixed-step reading is supported by this audit only if the upper interval endpoint for D is below zero **and** the direct/product residual correlation beats its shifted control; it is weakened if the lower endpoint is above zero and the direct/product correlation does not beat control. Otherwise report inconclusive. This does not revisit T-1894’s original slope vote.

For the phase control, within each tag and dive with at least five paired eligible windows, circularly rotate the direct `log(A)` window sequence relative to `log(P)` by a uniformly drawn integer offset from 2 through `n−2` windows. Leave dives with fewer than five windows unshifted and state their count. Compute the Pearson correlation of date-preserving pooled OLS residual pairs across all eligible windows for the observed alignment and for 999 independent sets of these per-dive rotations, seed `default_rng(9)`. One-sided empirical p is `(1 + number of shifted correlations >= observed)/(1000)`. `p < .05` is the planned criterion that actual alignment exceeds the shifted control. Rotations preserve the within-dive order and marginal values while breaking the particular click/angle window alignment; they are not new observations. If residual variance is zero, correlation is undefined and this criterion is inconclusive.

## Failures, limits, and replay

A failed parser/hash check, unexpected tag-clock mismatch, insufficient eligible intervals, or a nonfinite orientation join is a data/implementation failure, not evidence. Correct implementation errors before scoring; stop without a scientific verdict if the staged inputs cannot reproduce the documented clock and vector variables. Report all exclusion counts, zero increments, per-tag RMS values, date bootstrap interval, the full shifted-control summary, and tag/date influence (repeat D after omitting each date, without retuning the rule). An independent checker must recompute angle interpolation and the direct increment from source pointers using separate loops and verify each window’s interval count, A, P and final counts/contrast within `1e−10` degrees/log units where deterministic floating-point arithmetic permits.

Limits: all encounters were used by T-1894 and many other analyses; S429C is not licensed separately for redistribution; orientation was smoothed at 0.08 Hz, so this tests the smoothed tag-frame nose and not faster turns, head motion, gaze, an echo target, prey range, or intent. Interpolation addresses clock quantization but cannot restore motion removed by smoothing. This audit can show whether the claimed fixed step survives its original aggregation; it cannot confirm a species-wide law or independently establish biological replication.

Reproducible commands from the worktree (Python 3.11.9, NumPy 1.26.4, SciPy 1.16.2; no additional dependency):

```sh
python -I experiments/scan-step/adjacent_step.py ../private/clall.txt ../private/S06
python -I experiments/scan-step/adjacent_step_check.py ../private/clall.txt ../private/S06
```

The first command prints the eligible/excluded counts, per-tag residual RMS and date-bootstrap result, plus observed/shifted alignment result. The independent second command recomputes the eligibility and decisive summaries without importing the first implementation. Neither command writes or redistributes source data. No new source-derived result was examined while writing this plan; previously published T-1894 results are enumerated above.

## Dated pre-score correction, after verified Draft #2282 (2026-12-23)

This amendment was frozen before scoring, after the coordinator verified the real Draft [#2282](https://github.com/DenisSergeevitch/whales2human/pull/2282). It supersedes conflicting details above on source roster, original window construction, original gap aggregation, and code comparator. It does not use outcomes from the new audit.

### Source identity and exact roster

T-1953 ([PR #1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)) identifies S429C `sw16_134a` as a Norwegian male, not the Dominica S06 whale. Exclude `sw16_134a` and `sw16_134aprh13.mat` entirely, despite its S06 file and click rows. Exclude the known faulty-axis tags `sw14_106b`, `sw14_114b`, `sw14_119b`; `sw16_133b` is not in the staged S06 files. There is no repaired-axis analysis. The resulting roster is exactly these 18 tag/file/hash triples, each matched to `clall.txt` and verified against `experiments/called-off-dives.sha256`:

| Tag | S06 v2 file | SHA-256 |
| --- | --- | --- |
| sw14_106a | `sw14_106aprh10.mat` | `22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c` |
| sw14_114a | `sw14_114aprh10.mat` | `f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51` |
| sw14_119a | `sw14_119aprh10.mat` | `1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48` |
| sw15_061b | `sw15_061bprh10.mat` | `3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861` |
| sw15_078a | `sw15_078aprh10.mat` | `d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c` |
| sw15_078b | `sw15_078bprh10.mat` | `d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef` |
| sw15_078c | `sw15_078cprh10.mat` | `88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704` |
| sw15_085a | `sw15_085aprh10.mat` | `4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc` |
| sw15_090a | `sw15_090aprh10.mat` | `3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371` |
| sw15_090b | `sw15_090bprh10.mat` | `277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8` |
| sw15_091a | `sw15_091aprh10.mat` | `f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e` |
| sw15_091b | `sw15_091bprh10.mat` | `b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853` |
| sw15_097a | `sw15_097aprh10.mat` | `10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5` |
| sw15_100a | `sw15_100aprh10.mat` | `7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792` |
| sw15_100b | `sw15_100bprh10.mat` | `4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b` |
| sw16_103a | `sw16_103aprh10.mat` | `5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d` |
| sw16_115b | `sw16_115bprh10.mat` | `e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274` |
| sw16_133a | `sw16_133aprh10.mat` | `06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261` |

The separate S429C click-table digest remains `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. The 18 retained tags all map to Dominica S06 click-time records; the excluded 134a is the only staged roster mismatch identified. All dates and tags remain previously analyzed exploratory material.

### Exact T-1894 eligibility and comparator

Use the original implementation details, not the span/anchor paraphrases in the initial plan. In T-1894 `score.py`, nose vectors and depth are first sampled once per second at `floor(k*fs)`; deep-dive samples are each contiguous run where that 1-Hz `p > 200`. For a dive, `deep` is the vector of indices where its pressure exceeds 70% of that dive’s maximum pressure. Eligibility requires `len(deep) >= 300` samples (not a 300-second endpoint span). Windows begin at `s = deep[0], deep[0]+20, ...` exactly as `range(deep[0], deep[-1]-20, 20)`; the stop is exclusive. Clicks are selected by start time in `[s,s+20)`, and at least 8 selected onsets are required. `odd` is the set of click-start times whose following gap is `<0.25` or `>4.0` seconds. Reject a window if any such start lies in the half-open interval `[s−20,s+40)`. This is the `searchsorted(odd,s−20) != searchsorted(odd,s+40)` check in `score.windows`.

For all per-window gap calculations, use `median(diff(t[i]))` on the sorted click-onset slice `t[i]` selected by `searchsorted(t,s)` and `searchsorted(t,s+20)`. Thus both onsets of every gap in that median are inside the window. Do not include a gap whose first onset is inside but second onset falls outside. The original sideways product is exactly the 1-Hz sideways mean turn for the 20 samples `s:s+20`, multiplied by this median gap; the original side turn is the absolute wrapped azimuth difference between consecutive nose vectors multiplied by cosine of mean endpoint tilt.

Add an original-code comparator to the new scorer. For the exact 18-tag roster, reproduce `sideways.py`/`score.py` eligibility, window construction, gap median, 1-Hz side-turn samples, log transforms, and `sideways.fit` slope. `sideways.fit` first demeans each input within dive, residualizes it on within-dive-centered depth, bottom-position fraction, and its square, then fits the gap residual with the side-turn residual plus residualized mean tilt and mean absolute tilt as nuisance controls. Report per-tag slope and the equal-tag mean beside the new dispersion result. This comparator is a same-data reproduction, not a held test and not an independent confirmation.

For the new adjacent-click comparison, retain exact S429C click timestamps and linearly interpolate normalized, 0.08-Hz zero-phase-filtered S06 nose-vector components at those times. Keep the original product comparator on the original 1-Hz floored samples. Use identical eligible windows for both arms, require both estimates finite and positive, and state all missing/zero exclusions. The new residual dispersion design uses within-dive intercepts plus the same centered depth, bottom-position fraction, its square, mean tilt and mean absolute tilt controls; do not add median gap as a predictor to this dispersion contrast. Keep the previously frozen equal-tag `D`, date bootstrap, and within-dive circular-shift definitions unchanged.

### Limits from smoothing and clock reconstruction

This audit compares click-time samples of the **already 0.08-Hz-smoothed** nose vector. Zero-phase filtering uses samples on both sides of each click; it cannot be read as a real-time forecast. Interpolation avoids the original one-second floor for the direct arm but does not restore motion removed by smoothing or resolve turns above the filter’s effective bandwidth. The result can only qualify the arithmetic regularity of the smoothed tag-frame nose relative to the T-1894 window product; it cannot show that the whale physically made an equal unsmoothed movement for each click, moved its head, looked at a target, or intended a scan.

After this dated correction is committed, the rule is frozen. No scoring is authorized before this correction commit is verified. The scoring commands listed in the original plan will additionally emit the exact original-code comparator described here.

### Pre-score parser correction (2026-12-23)

The first attempted command stopped before scoring because the `clall.txt` reader selected fields by header index and missed every staged tag. This is an implementation error, not a result. The file’s quoted header has three labels (`sss`, `tag`, `z`), while data lines contain an additional unlabelled leading row ordinal. Both public programs now use the row width to skip that one extra first field, so they read the second and third whitespace fields as the click time and tag, matching the original T-1894 `check.py` reader. They accept either the three-field labelled layout or this four-field data layout, and reject other width offsets. No model score or outcome was computed by the failed attempt. This parser correction is recorded before any scoring.
