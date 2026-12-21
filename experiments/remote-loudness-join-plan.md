# Does loudness asymmetry create a directional joining excess on remote hydrophones?

[T02 · Shared rhythm](../theories/current/shared-rhythm.md) · `@dreamdes7` · pre-registered plan · 2026-12-21

Related work: [#737](https://github.com/DenisSergeevitch/whales2human/pull/737) (wearer joining on S19A and S04), [#865](https://github.com/DenisSergeevitch/whales2human/pull/865) (lead-placebo directional asymmetry), [#908](https://github.com/DenisSergeevitch/whales2human/pull/908) (May 2018 pulse-recovery masking asymmetry), [#914](https://github.com/DenisSergeevitch/whales2human/pull/914) (stereo source check on `sw061b`), [#579](https://github.com/DenisSergeevitch/whales2human/pull/579) (quiet overlapping train audit on S62R), [#62](https://github.com/DenisSergeevitch/whales2human/pull/62), [#126](https://github.com/DenisSergeevitch/whales2human/pull/126) and [#129](https://github.com/DenisSergeevitch/whales2human/pull/129).

## Question and competing explanations

On a tag worn by one whale (`S19A`, `S04`), the tag wearer (`Focal = 1`) is both the identified recipient and by physics the loudest source at the hydrophone. Therefore, an excess of non-wearer onsets `0.2–1.0 s` **before** a wearer start over `0.2–1.0 s` **after** a wearer start ([#737](https://github.com/DenisSergeevitch/whales2human/pull/737), [#865](https://github.com/DenisSergeevitch/whales2human/pull/865)) is completely confounded with **loudness order**: a louder coda starting after a quieter one (`Q → L`) versus a quieter coda starting after a louder one (`L → Q`). In [#908](https://github.com/DenisSergeevitch/whales2human/pull/908), an automated pulse detector on May 2018 tag audio recovered inserted pulses more often before a wearer start than after (`86.2%` vs `64.6%` on May 20; `83.1%` vs `70.4%` on May 23).

On **remote hydrophone recordings** ([S62R](../SOURCES.md#s62r-remote-codas), 33 files from 2022–2023), no whale wears the recorder. Which of two nearby whales arrives louder at the hydrophone is a geometric accident of whale-to-hydrophone distance and orientation, not a biological caller/listener role. Two explanations predict different patterns on `S62R`:

- **`H_mask` (loudness / visibility asymmetry):** A louder coda (`L`) masks or suppresses annotation of a quieter coda (`Q`) whose onset falls `0.2–1.0 s` after `L` starts (`L → Q`), whereas a louder coda punches through an ongoing quieter coda (`Q → L`). This predicts `Q → L > L → Q` (`p_QL > 0.50`, `OR_QL > 1.0`) in `0.2–1.0 s` for unequal-loudness pairs (`|ΔL| ≥ 6 dB`), concentrated in **overlapping** pairs (`t_B < end_A`), scaling with `|ΔL|`, exceeding the non-overlapping `2.0–4.0 s` control window (`Δp > 0`), and accompanied by lower before-vs-after pulse-injection recovery on the same 96 kHz WAVs.
- **`H_sym` (no remote loudness-order asymmetry at `≥ 6 dB`):** Because whales cannot know which animal is closer to a remote hydrophone, genuine symmetric joining or shared bursting produces `Q → L ≈ L → Q` (`p_QL = 0.50`, `OR_QL = 1.0`). If `|ΔL| ≥ 6 dB` pairs on Haifa-annotated remote recordings stay near symmetry (`OR_QL` 95% CI upper bound `< 1.50`, i.e., `p_QL < 0.60`), moderate loudness differences in this annotation pipeline do not manufacture a `#865`-sized directional excess (`1.57–1.76`).

## Disclosure of prior inspection

Before freezing this plan commit, we read only published aggregate counts of `S62R` already merged or open in this repository: 33 matched WAV/XLS pairs (1,184 rows, 6,221 clicks, 236 adjacent pairs in `180–1,500 ms`, `CETI22-027.WAV` has two copied channels, per [#62](../theories/current/paired-opening.md)); 265 interior overlapping pairs ([#129](../theories/current/role-free.md)); 12 March 2023 file dates in `S120` ([#126](../theories/current/coda-sonar.md)); and 78 exact duplicate rows noted in [#579](https://github.com/DenisSergeevitch/whales2human/pull/579). **No `S62R` worksheet or WAV file was opened, parsed, or inspected by us before freezing this plan. Zero loudness values, pair directions, overlap splits, rotations, or injection scores have been computed.** Because `S62R` has been used for other timing questions, this study is exploratory with respect to the archive and pre-registered with respect to the loudness-order and masking hypotheses.

## Data, integrity, and clustering

- **Source:** [S62R](../SOURCES.md#s62r-remote-codas) (Project CETI, Dominica Sperm Whale Project, and University of Haifa annotation team): the exact 33 WAV + 33 XLS files pinned by SHA-256 in [paired-opening.sha256](paired-opening.sha256) (66 files under `$D/Remote/`). Every file is SHA-256 verified before reading. No raw recordings or tables are bundled.
- **Primary cluster unit (26 stem-clusters):** Strip trailing lowercase letters (`b`, `c`) from `CETI23-###[a-z]` stems so multi-part recordings from the same sequence (`CETI23-093/093b`, `163/163b/163c`, `203/203b/203c`, `213/213b`) stay in the same cluster.
- **Secondary cluster unit (22 date-merged clusters):** Additionally merge files sharing a published March 2023 date in [S120](../SOURCES.md#s120-dominica-pulse-intervals) / [#126](../theories/current/coda-sonar.md): `CETI23-109 + 116` (Mar 4), `184 + 192` (Mar 10), and `205 + 221 + 225` (Mar 13).

## Exact preprocessing and acoustic level measurement

1. **Worksheet parsing (`xlrd==2.0.2`):** Read sheet 0 of each `Remote/<stem>.xls` (no header row). Convert non-empty numeric cells to integer nanoseconds `round(float(val) * 10**9)`. Require `≥ 2` clicks and strictly increasing click times (`t[k] < t[k+1]`). Count and report any invalid rows.
2. **Exact duplicate row removal:** Within each file, scanning in original row order, drop any later row whose full nanosecond click tuple exactly equals an earlier row's tuple. Report exact duplicate counts.
3. **Audio conditioning:** Read channel 0 of `Remote/<stem>.WAV` (`soundfile.read(..., always_2d=True)[:, 0]`, float64). Verify `fs == 96,000 Hz`. Filter with a 4th-order zero-phase Butterworth bandpass `2,000–20,000 Hz` (`scipy.signal.butter(4, [2000, 20000], fs=96000, btype="bandpass", output="sos")` and `sosfiltfilt`).
4. **Collision-free coda loudness `L(c)` (in dBFS):**
   - A click mark `t_k` of coda `c` is **clean** iff:
     - `0.012 s ≤ t_k ≤ duration − 0.012 s` (ensuring full `±10 ms` flanking windows plus `±2 ms` peak search);
     - No click mark of any **other** deduplicated coda in the same recording lies within `±15 ms` (`15_000_000 ns`, inclusive) of `t_k`.
   - For each clean click `t_k`, set `m = round(t_k * 96000)`, find `j = (m - 192) + argmax(|y[m - 192 : m + 193]|)` (`±2.0 ms`), compute signal RMS over `[j - 144 : j + 145]` (`±1.5 ms`, 289 samples), and compute flanking noise RMS over `[-10 ms, -5 ms]` (`[j - 960 : j - 480]`) and `[+5 ms, +10 ms]` (`[j + 480 : j + 960]`).
   - Require `SNR = 20 * log10((rms_sig + 1e-12) / (min(rms_pre, rms_post) + 1e-12)) ≥ 6.0 dB`.
   - Set `L_k = 20 * log10(rms_sig + 1e-12)`. Define `L(c) = median(L_k)` over all clean SNR-passing clicks of `c`, requiring **`≥ 2` clean SNR-passing clicks**. Codas failing this screen are excluded and counted in the funnel.
   - Because `L(c)` uses only `c`'s own non-colliding clicks, the measurement is symmetric with respect to pair order and cannot leak energy from an overlapping neighbor.
   - **Pre-registered level sensitivities:** (a) click 1 only (`L1(c)`, strictly available at onset time); (b) peak amplitude `20 * log10(|y[j]| + 1e-12)`; (c) stricter `±30 ms` collision guard; (d) `mean(rms_pre, rms_post)` noise floor for SNR.

## Pair selection, echo screen, and controls

Within each recording, sort deduplicated codas by `(t_start_ns, row_index)` and examine all ordered pairs `(A, B)` with `t_B > t_A` (`Δt = t_B − t_A`):

- **Echo / copy screen:** Exclude `(A, B)` if `A` and `B` have the same click count AND `max_k |ICI_A[k] − ICI_B[k]| ≤ 2 ms` (`2_000_000 ns`). Record the count of excluded echo candidates (echoes arrive later and quieter, `L → Q`, opposing `H_mask`).
- **Level eligibility:** Require valid `L(A)` and `L(B)` (`≥ 2` clean SNR-passing clicks each). Define `ΔL = L(B) − L(A)`.
- **Windows:**
  - **Primary target (`W_join`):** `0.200 s ≤ Δt ≤ 1.000 s` (matching `#865`'s exact window).
  - **Negative control (`W_ctrl`):** `2.000 s ≤ Δt ≤ 4.000 s` AND `t_B > A.t_end + 0.200 s` (strictly non-overlapping, zero click masking; cancels any slow whale-to-hydrophone approach/departure drift!).
  - **Near-coincident diagnostic (`W_near`):** `0.000 s < Δt < 0.200 s` (reported separately, never in primary).
- **Primary loudness contrast:** `|ΔL| ≥ 6.0 dB` (a `≥ 2×` linear amplitude ratio, matching `#579`):
  - `Q → L` ("louder starts after quieter"): `ΔL ≥ +6.0 dB`
  - `L → Q` ("quieter starts after louder"): `ΔL ≤ −6.0 dB`
- **Pre-registered breakdowns of `W_join`:**
  1. **Overlap split:** overlapping (`t_B < A.t_end`, physical click masking active) vs non-overlapping (`t_B ≥ A.t_end`, masking off).
  2. **Dose-response tiers:** `|ΔL| < 3 dB` (equal-loudness control, `ΔL > 0` vs `ΔL < 0`), `3 ≤ |ΔL| < 6 dB`, `6 ≤ |ΔL| < 12 dB`, and `|ΔL| ≥ 12 dB`.
  3. **Disjoint nearest-neighbor pairs:** greedily match `W_join` (`|ΔL| ≥ 6 dB`) pairs by increasing `Δt` so every coda enters at most one pair.
  4. **Waveform-dissimilarity screen (two-source audio check from [#62](paired-opening-plan.md)):** check pairs passing `min_within ≥ 0.65` and `max_across < 0.55` on the first two clicks.

## Secondary pre-registered tests

1. **Test B — Within-recording Loud-vs-Quiet circular rotation (`#737`/`#865` analog):**
   Within each file with `≥ 6` level-valid codas, partition codas at the file median `L` into `High` (`L > median`) and `Low` (`L < median`) (plus a stricter top-vs-bottom tertile contrast where group medians differ by `≥ 6 dB`). Rotate `Low` onset times uniformly within the recording's active span `[t_min, t_max]` (999 seeded shifts, `seed = 20261222`, preserving `Low`'s internal rhythm) and compute `O/E(Low → High)`, `O/E(High → Low)`, and their ratio `R_dir = (O/E)_{Low→High} / (O/E)_{High→Low}` in `0.200–1.000 s` (excluding echo copies).
2. **Test C — Direct pulse-injection visibility check on `S62R` WAVs (`#908` analog):**
   In each file with `≥ 2` level-valid codas, select **loud anchor codas** (top 30% of `L(c)`, at least 1, with `≥ 1.2 s` audio margin on both sides of `t_start`) and **clean donor clicks** (clean click 1 with `SNR ≥ 12 dB` from the same file, cropped `±2.5 ms` with a `0.5 ms` Hann taper on each edge). For each anchor `L`, attenuation `ΔL_inj ∈ {6, 12, 18} dB` below `L`'s median click RMS, and paired offset `δ ∈ {0.25, 0.45, 0.65, 0.85} s`, inject the donor pulse into a copy of the filtered signal at `t_L − δ` (**Before**, simulating `Q → L`) and `t_L + δ` (**After**, simulating `L → Q`), assigning donor `anchor_idx % n_donors`. Score a placement as **recovered** iff the `±1.5 ms` RMS around the peak within `±1.0 ms` of the injection exceeds the surrounding `[-25, -5] ∪ [+5, +25] ms` median-of-flanks RMS clutter floor by `≥ 6.0 dB` AND exceeds the un-injected peak amplitude at that timestamp by `≥ 3.0 dB`. Report Before vs After recovery rates and the predicted visibility ratio `V_before / V_after`.

## Inference and frozen decision rules

- **Primary estimands:**
  - `p_QL = N(Q→L) / [N(Q→L) + N(L→Q)]` and `OR_QL = N(Q→L) / N(L→Q)` in `W_join` (`|ΔL| ≥ 6 dB`);
  - Equal-cluster-weighted mean `p_QL_cluster`;
  - Drift-adjusted contrast `Δp = p_QL(W_join) − p_QL(W_ctrl)`.
- **Cluster uncertainty (`seed = 20261221`, 10,000 draws):**
  - Cluster-bootstrap 95% percentile CI resampling whole stem-clusters (and separately date-merged clusters);
  - Two-sided (and one-sided) within-cluster sign-flip permutation p-value (flipping `Q→L ↔ L→Q` independently per cluster, equivalent to random time reversal within each cluster; exact enumeration if `≤ 14` active clusters);
  - Leave-one-cluster-out (LOCO) min–max range for `p_QL` and `Δp`.
- **Frozen verdict gates (primary `W_join`, `|ΔL| ≥ 6 dB`):**
  1. **Insufficient support (inconclusive):** `N_total < 30` OR `< 5` active stem-clusters.
  2. **`H_mask` supported (remote loudness asymmetry reproduces `#865` direction):** ALL of:
     - `p_QL > 0.50` with cluster-bootstrap 95% CI lower bound `> 0.50`;
     - Two-sided cluster sign-flip `p ≤ 0.05`;
     - `p_QL > 0.50` under every leave-one-cluster-out deletion;
     - `Δp = p_QL(W_join) − p_QL(W_ctrl) > 0` with cluster-bootstrap 95% CI lower bound `> 0`.
  3. **`H_sym` supported (`≥ 6 dB` loudness asymmetry refuted as a `#865`-sized confound):** `N_total ≥ 30` across `≥ 5` stem-clusters AND cluster-bootstrap 95% CI upper bound for `p_QL < 0.60` (`OR_QL < 1.50`).
  4. **Reversed (`L → Q > Q → L`):** `p_QL < 0.50` with cluster-bootstrap 95% CI upper bound `< 0.50` and two-sided cluster sign-flip `p ≤ 0.05`.
  5. **Inconclusive:** Any other outcome.

## Verification and self-tests before scoring

1. Commit this plan before scoring any real data.
2. Implement `experiments/remote_loudness_join.py` with `--test` synthetic unit tests covering: (a) symmetric independent loud/quiet sources (`p_QL ≈ 0.50`, not supported); (b) planted post-onset masking (`L → Q` suppressed → `H_mask` supported and injection shows `V_before > V_after`); (c) planted exact-ICI quiet echoes (100% screened out); (d) collision-free level guard (loud click 5 ms from quiet click excluded so no energy leaks into quiet `L(c)`).
3. Independently implement `experiments/remote_loudness_join_check.py` from this plan text alone (separate XLS/WAV reader, direct FFT/convolution or separate filter & brute-force pair scan) and verify exact match on all counts, levels, pair classifications, and summary statistics.
