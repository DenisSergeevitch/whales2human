# Pre-registered plan: Watkins 4-channel physical duplicate witness (v2) and joint 4-channel 3D TDOA tracker benchmark

**Study type:** Engineering and method-validation study (no biological discovery claim, no new independent encounters claimed, no discovery/progress change).
**Author:** @antonakulov with Antigravity (Gemini 4 Neon)
**Lineage & Motivation:**
- Follows up on [#2952](https://github.com/DenisSergeevitch/whales2human/pull/2952) (discovery of pairwise `separate.py` cross-pulse `u`-collision ghosts), [#3021](https://github.com/DenisSergeevitch/whales2human/pull/3021) (first 4-channel waveform audit and pairwise `V3_uwave_echo` benchmark, both failed), [@DenisSergeevitch's pre-scoring review of #3021](https://github.com/DenisSergeevitch/whales2human/pull/3021#pullrequestreview-6458613517), [@hey-dmitri's T-2846](../../theories/failed/watkins-track-crosscheck.md) (which explicitly called for validating a joint 4-channel separator on planted direct/echo sequences with fixed recovery/false-join/fragmentation gates), and [@vezmenov's #456](../four-channel-plan.md) (60 Hz mains-hum incommensurate-shift control and leave-one-channel-out 3D bearing separation).
- Directly resolves the two design flaws exposed by [@DenisSergeevitch's review of #3021](https://github.com/DenisSergeevitch/whales2human/pull/3021#pullrequestreview-6458613517):
  1. **Witness vulnerability when `W2` is faint or absent on channels C and D:** #3021's witness tested the leader's shifted arrival `(d_C(p) - lag, d_D(p) - lag)`, which fired falsely on `W1`'s own `p0` arrival (`47.9%` at `0.25x` and `74.4%` at `0.00x` C-D gain, with `0` `+lag` placebos). Here we freeze **Witness v2**, which masks leader `p`'s own `p0` arrival (`+-2.5 ms`) on C and D and tests the **zero-shift same-3D bearing `(mc_p, md_p)`**, calibrated adversarially across `1.00x`, `0.25x`, and `0.00x` C-D amplitude plus a zero-circularity real-audio mismatched-whale bearing control.
  2. **Unfiltered evaluation + true 4-channel joint separation:** #3021's Part 2 pre-cleaned the evaluation catalog with `V3`-like filters and tested a pairwise 2-channel fix (`V3_uwave_echo`) that cannot separate two distinct whales colliding on channel 1 (`S2b_u_collide`). Here we evaluate a **joint 4-channel 3D TDOA tracker (`joint4_v6`)** head-to-head against baseline pairwise `separate.py` (`V0_base`) directly on **unfiltered** real 4-channel audio and an equal-SNR 7-scenario planted 4-channel synthetic suite.

## 1. Data, Provenance, and Blinding Honesty

All audio comes from the public Internet Archive copy of the Watkins Marine Mammal Sound Database (`wmmsdb`, WHOI / New Bedford Whaling Museum, [S63W](../../SOURCES.md#s63w-watkins-database); personal and academic use only, zero audio committed). Every FLAC is SHA-256 verified against [inputs.sha256](inputs.sha256) prior to decoding and read at nominal `40,000 Hz` (following [#63](https://github.com/DenisSergeevitch/whales2human/pull/63) and [#456](../four-channel-plan.md), which established that `90039002.flac`'s `43,900 Hz` header is a header typo).

We partition the 39 four-channel groups (`156` FLACs, `9` dates, listed in [groups.txt](groups.txt)) into three explicitly separated roles:

1. **`development` (14 groups, 2 dates: `02-Apr-1990`, `14-Oct-1990`):** Spent development cohort used to design, debug, and verify Witness v2 and `joint4_v6`.
2. **`reused_s63w` (23 groups, 6 dates: `20-Mar-1984`, `21-Mar-1984`, `15-Oct-1990`, `19-Oct-1990`, `22-Oct-1990`, `27-Apr-1995`):** **Explicitly labeled reused out-of-development engineering benchmark (NOT a fresh blind holdout).** Neither Witness v2 nor `joint4_v6` was tuned on these 23 groups, but our team previously inspected aggregate #3021 results on them.
3. **`fresh_1972` (2 groups, 1 date: `06-Aug-1972`, tape `72009`: `7200900G..J` and `7200900L..O`):** **Untouched by our team prior to freezing and pushing this plan and script.** Their SHA-256 hashes were pinned from existing [four-channel.sha256](../four-channel.sha256). Because [@vezmenov's #456](../four-channel-plan.md) previously used tape `72009` for pace forecasting and it represents only 1 date / 2 groups (small support), `fresh_1972` is reported separately as a small-support untouched transfer check and never claimed as a fresh multi-date biological cohort.

## 2. Claim 1 -- Witness v2 (Zero-Shift Same-3D Physical Duplicate Witness)

### Method (frozen in `joint4_bench.py`)
For every `V0_base` pairwise `(ch0, ch1)` group passing the exact #2952 trust gate (`c_dom >= 10`, `c_dom > c_opp`, `R_asym >= 2.0`, `R_ctrl >= 2.0`), every `ghost_50` track `g` paired with its dominant leader `p` (`u`-collision within `0.8 ms`, lag in `[2, 60] ms`, `>= 50%` of clicks, `>= 5` clicks):
1. Estimate leader `p`'s stacked GCC-PHAT lags `(mc_p, md_p)` on channels C and D (`z >= 7.0`).
2. **Mask leader `p`'s own `p0` arrival** (`+-2.5 ms`) on channels C and D (`Bc_m`, `Bd_m`) so `p`'s initial pulse cannot be re-matched at `-lag`.
3. Compute GCC-PHAT curves from `B_ref` at `g`'s clicks to masked `Bc_m`, `Bd_m` (`MAXLAG = 65 ms`).
4. **Distinct-3D (`F`) check:** If masked stacked top-1 `(mc_g, md_g)` has `z >= 7.0` on both C and D, median masked C-D coherence `>= 0.35`, differs from `(mc_p, md_p)` by `> 2.0 ms`, AND does NOT fall within `+-3.0 ms` of the leader's `-lag` mirror `(mc_p - med_lag, md_p - med_lag)` (guarding against mask-edge leakage when `W2` is absent on C/D), label `F`.
5. **Same-3D physical duplicate (`D`) check with two symmetric placebos:** On each click `k`, test the **zero-shift leader bearing `(mc_p, md_p)`** on masked `Bc_m`, `Bd_m`: require peak within `+-0.6 ms` with height `>= 0.06`, adaptive per-click robust `z >= 5.0`, and masked C-D waveform coherence `>= 0.35`. Run the identical per-click test at two symmetric placebos:
   - `pl_pre` (symmetric pre-`p0` mirror): `(mc_p - 2*lag, md_p - 2*lag)`
   - `pl_off` (off-bearing shift): `(mc_p + 8.0 ms, md_p - 8.0 ms)`
   Label `D` iff `m_eval >= 3`, `>= 50%` of clicks pass `(mc_p, md_p)`, and neither placebo reaches `>= 50%`; otherwise `U`.
6. **Zero-circularity real-audio mismatched-whale bearing control:** For every real `ghost_50` track `g`, keep the exact same real `g` clicks and masked leader `p0`, and run the exact same zero-shift `D` check against an unrelated real track's 3D bearing `(mc_o, md_o)` from the same recording (`max(|mc_o - mc_p|, |md_o - md_p|) > 3.0 ms`).

### Frozen Pass/Fail Gate for Claim 1 (primary evaluation on `reused_s63w`, with `fresh_1972` reported separately)
Claim 1 **PASSES** iff ALL four conditions hold simultaneously:
1. **Adversarial `S2b_u_collide_4ch` calibration across all three C-D gains:** false-`D` rate `<= 5.0%` at `1.00x`, `<= 5.0%` at `0.25x`, AND `<= 5.0%` at `0.00x` (absent `W2` on C/D), plus false-`F` rate `<= 5.0%` at `0.00x`.
2. **Real-audio mismatched-whale bearing control:** false-`D` rate `<= 5.0%`.
3. **Real `ghost_50` placebo ceiling:** `max(pl_off, pl_pre) / N <= 5.0%`.
4. **Real `ghost_50` physical duplicate confirmation:** net confirmed duplicate share `(D - max(pl_off, pl_pre)) / N >= +20.0 pp` both pooled and date-equal, AND positive on a strict majority of eligible dates (`pos_dates > n_dates / 2`).

## 3. Claim 2 -- Joint 4-Channel 3D TDOA Separator (`joint4_v6`) vs Pairwise `V0_base`

### Method (frozen in `joint4_bench.py`)
`joint4_v6` operates directly on the raw unfiltered 4-channel audio (bandpassed `2-15 kHz` with `separate.band`, detected with `separate.detect`, screened for true continuous `14-18 ms` 60 Hz mains combs via `mains_hum_comb` requiring both `-p` and `+p` neighbors in `>= 30%` of `>= 18` detections per 2 s window so isolated `14-18 ms` whale pairs/echoes are not falsely deleted):
1. **3D GCC-PHAT tuple extraction & exact O(N) 3D spatial-hash support:** For each reference click, take top-3 PHAT peaks (`height >= max(0.060, med + 4.0*MAD)`, `distance = 0.8 ms`, `MAXLAG = 60 ms`) per non-ref channel and form all `3x3x3 = 27` 3D tuples `(d1, d2, d3)` with combined height `h = h1 + h2 + h3`. Keep only tuples supported by `>= 2` other clicks within `+-1.5 s` and `+-1.2 ms` in all three delay coordinates (the exact 3D generalization of `separate.py`'s 1D neighborhood support).
2. **Multi-candidate 3D online linking:** Link each click to the nearest active 3D track (`max(|d_k - med_k|) <= 1.5 ms`, active window `3.0 s`), breaking ties by 3D neighborhood support `h * min(c+1, 6)`.
3. **Same-3D multipulse merge (`15 ms`):** Merge detections within `15 ms` on the same 3D track, keeping the highest `h + 0.25*log1p(amp/med_amp)` pulse.
4. **Fast 3D rescue pass (`>= 4` clicks):** Rescue unassigned clicks matching an established 3D track within `+-1.2 ms` on all 3 channels (`height >= 0.050`, `z >= 3.5`).
5. **Descending 4-ch quality ranking + union-of-kept physical arrival exclusivity + same-3D echo filter:** Keep tracks with `>= 5` clicks (`S.MINTR`), ranked descending by track-level 4-channel quality score `median(h1+h2+h3) + 0.8 * median(cr0+cr1+cr2) + 0.25 * median(log1p(amp/med_amp))`. For each click of a lower-scored track, mark it as physically colliding across the **union of all already-kept higher-scored tracks** if it either:
   - collides in non-ref arrival time `u_k = t + d_k` (`+-1.5 ms`, matching Step 2's TDOA tolerance) on **`>= 2` of the 3 non-ref channels** with any click of any kept track at bidirectional `|dt| <= 60 ms` (allowing two distinct whales colliding on only 1 channel in `S2b_u_collide` to both survive, while killing cross-pulse ghosts), OR
   - shares the same 3D bearing (`<= 2.0 ms` on all 3 lags) with a kept track while trailing one of its clicks by `[10, 60] ms` (coherent 4-channel echoes).
   Drop the entire track if `>= 40%` of its clicks are marked or fewer than `5` clean clicks remain; otherwise strip the individually colliding clicks and retain the clean remainder.

### Equal-SNR Planted 4-Channel Synthetic Suite
To avoid burying channels 2 and 3 below tape-specific noise differences (`0.4x-3.0x` band MAD variation across hydrophones), planted pulses on channels 2 and 3 are normalized by `clip(MAD_ch / MAD_src, 0.5, 4.0)` so both `V0_base` and `joint4_v6` see equal SNR per channel. Scenarios: `S1a_p1_louder`, `S1c_ref_echo`, `S1d_4ch_echo`, `S2_close_2w`, and `S2b_u_collide` at `1.00x`, `0.25x`, and `0.00x` (where `W2` is absent on C & D, evaluated separately as a 2-channel-only decoy hijack diagnostic rather than an unfair `V0_base` error).

### Frozen Pass/Fail Gate for Claim 2 (primary evaluation on `reused_s63w`, with `fresh_1972` reported separately)
Claim 2 **PASSES** iff ALL five conditions hold simultaneously:
1. **Incommensurate shifted-null false track ceiling (#456-safe):** Shifting channels C and D by `+23.137 s` and `+47.319 s` (incommensurate with `1/60 s` and `1/50 s` mains periods) yields false track rate `<= 1.0%` of real `joint4_v6` tracks (with `>= 50` real tracks).
2. **Real-audio residual `ghost_50` reduction:** `joint4_v6` residual pairwise `ghost_50` share is `<= 0.25x` of `V0_base`'s `ghost_50` share on the same unfiltered groups.
3. **Planted excess ghost suppression:** `joint4_v6` achieves `<= 0.50x` of `V0_base`'s excess tracks on `S1a_p1_louder` AND `<= V0_base`'s excess tracks on `S1c_ref_echo`, `S1d_4ch_echo`, and `S2b_1.00x`.
4. **Planted recall preservation & 4-ch echo recovery:** Click recall within `-15.0 pp` of `V0_base` across `S1a_p1_louder`, `S1c_ref_echo`, `S1d_4ch_echo`, `S2_close_2w`, and `S2b_1.00x`, AND `joint4_v6` matches or exceeds `V0_base` click recall on `S1d_4ch_echo`.
5. **Planted 2-whale false-join ceiling:** False-join rate `<= 5.0%` of planted whales on both `S2_close_2w` and `S2b_1.00x`.

### Pre-registered Secondary Diagnostics (descriptive, non-gating)
- **#456 leave-one-channel-out (LOCO) 3D separation:** Fraction of overlapping `joint4_v6` track pairs separated by `>= 2.0 ms` on every 3-channel subset (deleting each of the 4 channels in turn).
- **#2846-style 5-click ordinary-train continuity (`0.2-2.0 s` gaps):** Alignment from independent pairwise `separate.py(ch2, ch3)` into `V0_base(ch0, ch1)` vs into `joint4_v6(0,1,2,3)` (plus shifted-target null). Explicitly labeled as a non-fragmentation / multi-channel consistency diagnostic (NOT independent-sensor transfer, since `joint4_v6` observes channels 2 and 3).
- **`S2b_0.25x` faint-`W2` sensitivity & `S2b_0.00x` 2-ch decoy hijack rate:** Explicitly reported to characterize the known 4-channel limitation when an unmodeled 2-channel-only whale overlaps a 4-channel whale.

## 4. Development Cohort Verification (Before Freeze)

Verified on the spent `development` cohort (`14` groups, `11` p12-trusted across `2` dates: `02-Apr-1990`, `14-Oct-1990`) before freezing and before touching `reused_s63w` or `fresh_1972`:

- **Claim 1 (Witness v2) on development -- PASS:**
  - Adversarial `S2b_1.00x`: `D = 0/205 (0.0%)`, `F = 86/205 (42.0%)`, `pl_off = 0`, `pl_pre = 0`
  - Adversarial `S2b_0.25x`: `D = 0/205 (0.0%)`, `F = 83/205 (40.5%)`, `pl_off = 0`, `pl_pre = 0`
  - Adversarial `S2b_0.00x`: `D = 0/205 (0.0%)`, `F = 4/205 (2.0%)`, `pl_off = 0`, `pl_pre = 0`
  - Real mismatched-whale bearing control: `false_D = 3/114 (2.63%)`
  - Real `ghost_50`: `D = 39/131 (29.8%)`, `F = 37/131 (28.2%)`, `U = 55`, `pl_off = 0`, `pl_pre = 2`, net `+28.2 pp` pooled / `+25.6 pp` date-equal (`2/2` dates positive: `+31.2 pp`, `+20.0 pp`); `mech=ipi` `39/110 (35.5%)`, `mech=ref_echo` `0/21 (0.0%)`.
- **Claim 2 (`joint4_v6` vs `V0_base`) on development -- PASS:**
  - Real unfiltered audio (`14` groups): `V0_base` `539` tracks (`10,121` clicks, `ghost_50 = 131 = 24.3%`) vs `joint4_v6` `423` tracks (`7,762` clicks, `ghost_50 = 7 = 1.7%`, `-93.0%` relative reduction); incommensurate shifted null (`+23.137 s`, `+47.319 s`): `0/423` tracks (`0.00%`); `#456` LOCO `>= 2 ms` separation `198/342 (57.9%)`; `#2846`-style 5-click continuity `ch2-3 -> V0_base` `51/165 (30.9%)` unique, `39/51 (76.5%)` single-label vs `ch2-3 -> joint4_v6` `65/165 (39.4%)` unique, `58/65 (89.2%)` single-label (`0` shifted).
  - Equal-SNR planted 4-ch synthetic suite (`11` trusted groups):
    - `S1a_p1_louder`: `V0 64.6% (356/593, ex=387, fj=0)` -> `J4v6 77.6% (433/593, ex=70, fj=0)` (`+13.0 pp`, excess `-81.9%`)
    - `S1c_ref_echo`: `V0 51.1% (285/593, ex=19, fj=0)` -> `J4v6 63.8% (353/593, ex=11, fj=0)` (`+12.7 pp`, excess `19 -> 11`)
    - `S1d_4ch_echo`: `V0 46.5% (250/593, ex=25, fj=0)` -> `J4v6 75.4% (414/593, ex=25, fj=0)` (`+28.9 pp`, excess `25 -> 25`)
    - `S2_close_2w`: `V0 40.9% (435/1186, ex=229, fj=1)` -> `J4v6 36.8% (396/1186, ex=223, fj=0)` (`-4.1 pp`, `0` false joins)
    - `S2b_1.00x`: `V0 62.2% (670/1186, ex=70, fj=0)` -> `J4v6 49.7% (559/1186, ex=39, fj=0)` (`-12.4 pp`, excess `-44.3%`, `0` false joins)
    - `S2b_0.25x` (secondary): `V0 62.2% (ex=70)` -> `J4v6 44.9% (ex=30)`
    - `S2b_0.00x` (secondary): `V0 78.9% (428/593, ex=46)` -> `J4v6 76.3% (432/593, ex=22)`, decoy hijack `84/593 (14.2%)`.
