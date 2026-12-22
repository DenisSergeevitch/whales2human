# Remote loudness asymmetry does not reproduce the directional joining excess on S62R

[T-1033](https://github.com/DenisSergeevitch/whales2human/pull/1033) · [T02 · Shared rhythm](shared-rhythm.md) · `@dreamdes7` · pre-registered on reused remote archive · 2026-12-21

Related: [#737](https://github.com/DenisSergeevitch/whales2human/pull/737) (wearer onset-joining), [#865](https://github.com/DenisSergeevitch/whales2human/pull/865) (lead-placebo directional ratio `1.57` on S19A and `1.76` on May 2018), [#908](https://github.com/DenisSergeevitch/whales2human/pull/908) (May 2018 pulse-recovery masking asymmetry), [#914](https://github.com/DenisSergeevitch/whales2human/pull/914) (stereo source check on `sw061b`), [#579](https://github.com/DenisSergeevitch/whales2human/pull/579) (quiet overlapping train audit on S62R), [#62](paired-opening.md), [#126](coda-sonar.md) and [#129](role-free.md).

**Frozen verdict: `H_SYM_SUPPORTED` (no `Q → L` directional excess).** On the 33 remote hydrophone recordings in [S62R](../../SOURCES.md#s62r-remote-codas) (2022–2023, Haifa annotations, no tag wearer), unequal-loudness pairs (`|ΔL| ≥ 6 dB`) separated by `0.2–1.0 s` gave **28 `Q → L` vs 43 `L → Q`** across 14 active stem-clusters (`p_QL = 0.394`, 95% cluster-bootstrap CI `0.246–0.520`, `OR_QL = 0.651`, exact cluster sign-flip `p_two = 0.169`, `p_one(Q→L) = 0.945`). Subtracting the non-overlapping `2.0–4.0 s` control (`104/223 = 0.466`) gave `Δp = −0.072` (`95% CI −0.259 to +0.077`). The upper bound of the 95% CI (`p_QL ≤ 0.520`, `OR_QL ≤ 1.08`) rules out a `#865`-sized `Q → L` directional excess (`1.57–1.76`) arising from loudness differences of `≥ 6 dB` alone on these remote recordings.

**Crucial contrast with single-pulse masking:** On the **exact same 33 WAVs**, a `#908`-style single-click injection audit (`1,332` paired placements per attenuation) reproduced strong physical post-onset masking (`91.59%` before vs `65.09%` after at `12 dB`, `V_before / V_after = 1.41×`; `81.01%` vs `53.60%` at `18 dB`, `1.51×`, reaching `2.22×` at `250 ms`). Yet the Haifa multi-click coda annotations did **not** show a `Q → L` surplus — overlapping pairs (`t_B < end_A`) actually leaned `L → Q` (`18 vs 38`), driven by repeated real two-whale `1+1+3` exchanges in which the quieter whale began `250–640 ms` after the louder whale.

## Why test loudness order on remote hydrophones?

On single-whale DTAGs (`S19A`, `S04`), the tag wearer (`Focal = 1`) is simultaneously the identified recipient and the loudest acoustic source (`+10 to +40 dB`). Consequently, an excess of other-voice onsets `0.2–1.0 s` before a wearer start over `0.2–1.0 s` after ([#737](https://github.com/DenisSergeevitch/whales2human/pull/737), [#865](https://github.com/DenisSergeevitch/whales2human/pull/865)) is completely confounded with loudness order (`Q → L` vs `L → Q`). On remote hydrophones ([S62R](../../SOURCES.md#s62r-remote-codas)), neither whale wears the recorder: loudness difference `ΔL = L(B) − L(A)` reflects distance and orientation to a remote receiver rather than a biological role. If `≥ 6 dB` masking in Haifa coda annotations manufactured the `#865` asymmetry, `S62R` should show `Q → L > L → Q` specifically in `0.2–1.0 s` overlapping pairs, scaling with `|ΔL|` and exceeding `2.0–4.0 s` non-overlapping controls.

The plan (`experiments/remote-loudness-join-plan.md`, commit `91bf899`) and both independent implementations (`experiments/remote_loudness_join.py` and `experiments/remote_loudness_join_check.py`, commit `0165351`) were frozen and passed synthetic self-tests before any `S62R` file was opened or scored. No thresholds or decision rules changed after scoring.

## Selection funnel and primary results

Across all 33 SHA-256-verified `S62R` WAV/XLS pairs (27 stem-clusters; 23 date-merged clusters using [S120](../../SOURCES.md#s120-dominica-pulse-intervals) March 2023 dates):

- **Codas:** `1,184` raw worksheet rows → `0` invalid → `78` exact duplicate rows removed (matching [#579](https://github.com/DenisSergeevitch/whales2human/pull/579)) → `1,106` deduplicated codas → **`1,060` level-valid codas** (`≥ 2` clean non-colliding `±15 ms` clicks with `SNR ≥ 6 dB`) and `46` excluded.
- **Ordered pairs:**
  - `W_near` (`0.0–0.2 s`): `85` raw → `5` exact-ICI echo copies excluded → `19` missing level → `61` valid (`22` with `|ΔL| ≥ 6 dB`).
  - `W_join` (`0.2–1.0 s`, primary): `193` raw → `0` exact-ICI echo copies → `14` missing level → `179` valid (**`71` with `|ΔL| ≥ 6 dB`** across `14` active stem-clusters).
  - `W_ctrl` (`2.0–4.0 s`, non-overlapping `t_B > end_A + 0.2 s`): `825` raw → `0` echoes → `45` missing level → `780` valid (**`223` with `|ΔL| ≥ 6 dB`**).

| Comparison (`|ΔL| ≥ 6 dB`) | `Q → L` | `L → Q` | Total | Clusters | `p_QL` (95% cluster CI) | `OR_QL` | `Δp` vs `W_ctrl` (95% CI) | Exact sign-flip `p_two` | Verdict |
| --- | ---: | ---: | ---: | ---: | --- | ---: | --- | ---: | --- |
| **Primary (stem-clusters)** | **28** | **43** | **71** | **14** | **0.394 (0.246–0.520)** | **0.651** | **−0.072 (−0.259..+0.077)** | **0.169** | **`H_SYM_SUPPORTED`** |
| Date-merged clusters (S120) | 28 | 43 | 71 | 14 | 0.394 (0.246–0.522) | 0.651 | −0.072 (−0.268..+0.079) | 0.169 | `H_SYM_SUPPORTED` |
| Overlapping (`t_B < end_A`) | 18 | 38 | 56 | 12 | 0.321 (0.175–0.444) | 0.474 | −0.145 (−0.335..+0.011) | 0.031 | `H_SYM_SUPPORTED` (see note) |
| Non-overlapping (`t_B ≥ end_A`) | 10 | 5 | 15 | 7 | 0.667 (0.250–0.909) | 2.000 | +0.200 (−0.259..+0.457) | 0.516 | Inconclusive (<30) |
| Near-coincident (`0.0–0.2 s`) | 10 | 12 | 22 | 9 | 0.455 (0.235–0.647) | 0.833 | −0.012 (−0.259..+0.204) | 0.820 | Inconclusive (<30) |
| Disjoint nearest-neighbor | 28 | 42 | 70 | 14 | 0.400 (0.250–0.526) | 0.667 | −0.093 (−0.361..+0.104) | 0.199 | `H_SYM_SUPPORTED` |
| Click 1 only (onset-available) | 28 | 39 | 67 | 13 | 0.418 (0.225–0.586) | 0.718 | −0.076 (−0.325..+0.116) | 0.464 | `H_SYM_SUPPORTED` |
| Peak amplitude dB | 29 | 37 | 66 | 13 | 0.439 (0.261–0.596) | 0.784 | −0.045 (−0.275..+0.140) | 0.530 | `H_SYM_SUPPORTED` |
| Mean-flank background SNR | 28 | 43 | 71 | 14 | 0.394 (0.246–0.520) | 0.651 | −0.077 (−0.267..+0.075) | 0.169 | `H_SYM_SUPPORTED` |
| Strict `±30 ms` collision guard | 28 | 42 | 70 | 14 | 0.400 (0.246–0.529) | 0.667 | −0.068 (−0.258..+0.087) | 0.207 | `H_SYM_SUPPORTED` |
| `#62` waveform-dissimilar only | 8 | 4 | 12 | 8 | 0.667 (0.333–0.917) | 2.000 | +0.200 (−0.207..+0.457) | 0.516 | Inconclusive (<30) |

*Note on the overlapping row (added after review):* this subset (`18` vs `38`, CI `0.175–0.444`, `p_two = 0.031`) also meets every condition of the frozen `Reversed` gate (`p_QL < 0.50`, CI upper bound `< 0.50`, two-sided `p ≤ 0.05`). The frozen rule checks the symmetry gate (CI upper bound `< 0.60`) before `Reversed`, so `Reversed` could never be returned for a subset with enough support. We keep the frozen verdict and report this subset as an `L → Q` lean that the decision rule could not label.

- **Cluster balance and LOCO:** Equal-cluster-weighted `p_QL_cluster = 0.331` (`95% CI 0.154–0.524`). Leaving out each of the 14 active stem-clusters in turn keeps `p_QL` in `0.355–0.426` and `Δp` in `−0.113 to −0.036`.
- **Dose-response tiers (`W_join` vs `W_ctrl`):** There was no rise toward `Q → L` above `6 dB`. Across the four tiers `p_QL` was `0.470`, `0.524`, `0.429` and `0.318`, so it did not change monotonically with `|ΔL|`:
  - `< 3 dB`: `31 / 35` (`p = 0.470`) vs `184 / 156` (`0.541`) in `W_ctrl`
  - `3–6 dB`: `22 / 20` (`p = 0.524`) vs `107 / 110` (`0.493`) in `W_ctrl`
  - `6–12 dB`: `21 / 28` (`p = 0.429`) vs `72 / 80` (`0.474`) in `W_ctrl`
  - `≥ 12 dB`: `7 / 15` (`p = 0.318`) vs `32 / 39` (`0.451`) in `W_ctrl`

## Secondary pre-registered tests

### Test B · Within-file circular rotation (`Low` vs `High`, `0.2–1.0 s`)

| Split | Files | `Low → High` `O / E` (`O/E`, `p`) | `High → Low` `O / E` (`O/E`, `p`) | `R_dir` (`p_one`) |
| --- | ---: | --- | --- | ---: |
| File median | 30 | `27 / 67.37` (`0.401`, `1.000`) | `40 / 68.54` (`0.584`, `1.000`) | `0.687` (`0.821`) |
| Top vs bottom tertile (`≥ 6 dB` gap) | 25 | `7 / 29.00` (`0.241`, `1.000`) | `11 / 29.08` (`0.378`, `0.999`) | `0.638` (`0.694`) |

Neither split shows a `Low → High` excess over `High → Low` (`R_dir = 0.64–0.69`), and both `O/E` values sit below 1 (diagnosed post hoc below).

### Test C · Direct pulse-injection visibility (`#908` analog, 33 files, 333 anchors × 4 lags = 1,332 paired placements per `ΔL`)

| Attenuation `ΔL_inj` | Before (`Q → L`) | After (`L → Q`) | `V_before / V_after` | At `250 ms` (Before vs After) | At `850 ms` (Before vs After) |
| --- | ---: | ---: | ---: | --- | --- |
| `6 dB` | `1,304 / 1,332` (`97.90%`) | `1,170 / 1,332` (`87.84%`) | `1.115×` | `97.6%` vs `75.7%` | `97.9%` vs `95.8%` |
| `12 dB` | `1,220 / 1,332` (`91.59%`) | `867 / 1,332` (`65.09%`) | `1.407×` | `90.7%` vs `45.3%` | `89.5%` vs `78.4%` |
| `18 dB` | `1,079 / 1,332` (`81.01%`) | `714 / 1,332` (`53.60%`) | `1.511×` | `81.4%` vs `36.6%` | `79.0%` vs `66.7%` |

Single-click physical masking after loud coda onsets is real and strong on `S62R` — quantitatively matching `#908`'s `86.2%` vs `64.6%` asymmetry on May 2018 at `12 dB`. The divergence between Test C (`1.41–1.51×` single-click masking) and the primary annotation result (`28 Q→L vs 43 L→Q`) shows that single-pulse detector masking does not automatically translate into a `Q → L` bias in multi-click Haifa coda annotations, because later clicks of a 4–5 click coda fall between or after the louder whale's clicks.

## Post hoc diagnostics (exploratory, added after scoring)

1. **Are overlapping `L → Q` pairs unscreened multipath echoes? No.** Checking all 71 primary pairs for constant-lag partial click copies (`B` matching `A + τ` even when click counts differ) found **0 of 71** matching `≥ 3` clicks and `≥ 80%` of `B` within `±5 ms`, and excluding the `9` pairs matching `≥ 3` clicks and `≥ 60%` of `B` left `24 Q→L vs 38 L→Q` (`p_QL = 0.387`; at `±10 ms`, `19 vs 33`, `p_QL = 0.365`).
2. **Concrete case inspection explains the `L → Q` clusters (`CETI22-027` and `CETI23-239`) and why `#62`'s waveform screen rejected them:**
   - In `CETI22-027`, five consecutive overlapping `L → Q` pairs (`rows 79→78, 75→74, 73→72, 71→70, 68→69`, `Δt = 248–460 ms`, `ΔL = −13.8 to −21.9 dB`) are distinct two-whale `1+1+3` exchanges where `A` has ICIs `~[255, 263, 173, 149] ms` and `B` has consistently longer ICIs `~[328, 300, 160, 145] ms` — ruling out echoes despite `#62`'s channel-1 cross-correlation reaching `0.71–0.88` (shared remote propagation channel).
   - Similarly, all five pairs in `CETI23-239` (`rows 30→29, 26→25, 23→22, 21→20, 12→11`, `Δt = 401–643 ms`, `ΔL = −6.2 to −15.0 dB`) are distinct two-whale exchanges (e.g., `23→22`: `[129, 134, 127, 137] ms` vs `[224, 210, 137, 165] ms`).
   - Thus, only `12` of `71` pairs passed `#62`'s waveform-dissimilarity cutoff (`8 Q→L vs 4 L→Q`, underpowered) largely because remote-hydrophone propagation makes distinct whales' 3–20 kHz click envelopes correlate above `0.55`.
3. **Possible reasons Test B gave `O/E < 1` and `p_ctrl = 0.466`:** Across the 30 files with `≥ 6` valid codas, received loudness drifts strongly over recording time (median `|Spearman(time, L)| = 0.421`, negative in the largest files: `CETI22-027: −0.686`, `CETI23-223: −0.486`, `CETI23-203: −0.466`, `CETI23-222: −0.449`; median lag-1 autocorrelation `+0.205`, up to `+0.674`). Gradual departure or fading would place louder codas earlier and quieter codas later in each file, which could inflate file-wide circular-rotation expectations in Test B and pull `W_ctrl` slightly below `0.50` (`0.466`). Drift is at most a partial contributor: in review, assigning `High` and `Low` at random within each file, which removes drift, still gave pooled `O/E = 0.65` ([review of #1033](https://github.com/DenisSergeevitch/whales2human/pull/1033)). We have not tested what else lowers `O/E`. Our pre-registered `Δp = p_QL(W_join) − p_QL(W_ctrl) = −0.072` cancels a linear drift in the primary contrast.

## Independent check and claim limits

An independent implementation (`experiments/remote_loudness_join_check.py`, stdlib `wave` PCM decoding, brute-force collision and pair scans, no shared imports) reproduced every funnel count (`1,184 / 78 / 1,106 / 1,060`), primary count (`28 / 43`, `p_QL = 0.394366`, `OR_QL = 0.6512`, `Δp = −0.072002`), overlap split (`18 / 38` vs `10 / 5`), dose-response tiers, sensitivities, and all `3,996` pulse-injection outcomes (`1,304/1,170`, `1,220/867`, `1,079/714`) identically.

**Limits:**
- This tests received-level differences of `≥ 6 dB` (pulse injection covered `6–18 dB`) on **remote** Haifa-annotated hydrophones. It does **not** rule out extreme on-animal DTAG self-noise/clipping (`+25–40 dB` wearer clicks on `S19A`/`S04`) or focal-first tag annotation workflows.
- `S62R` lacks persistent individual whale IDs and recording dates for 21 of 33 files; independent encounters across 2023 files are unknown (hence stem-cluster and `S120` date-merged cluster inference).
- No claim of listener response, hearing, causality, or meaning. **No discovery or progress-bar stage changes.**

**Next decisive test:** Pair two synchronized multi-channel/DTAG recorders on distinct whales across `≥ 9` independent dates (per [#978](https://github.com/DenisSergeevitch/whales2human/pull/978)) where each whale's codas are read from its own unmasked tag (`#208`/`#979` design) or localized by 3D hydrophone array geometry independently of loudness.

[Pre-registered plan](../../experiments/remote-loudness-join-plan.md) · [Scorer](../../experiments/remote_loudness_join.py) · [Independent check](../../experiments/remote_loudness_join_check.py) · [Replay instructions](../../experiments/README.md#remote-loudness-and-onset-order) · [Sources](../../SOURCES.md#s62r-remote-codas)
