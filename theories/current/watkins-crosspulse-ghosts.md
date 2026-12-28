# T-2952: One-sided arrival-time collisions flag 20.3% of source tracks in #2762 Watkins scoring tables

**Pre-registered verdict: CONFIRMED (3 of 3 frozen criteria passed on 12 `trusted=yes` held-out scoring tables across 5 independent dates).**

- **Track:** `T-2952` — Parent: [#2762](https://github.com/DenisSergeevitch/whales2human/pull/2762) (`ponikarovskii/whales2human`, commit `9a224fa134aab37dd9d3e5de34f42d7fa4485183`); Related: [#2823](https://github.com/DenisSergeevitch/whales2human/pull/2823), [#2846](https://github.com/DenisSergeevitch/whales2human/pull/2846), [#2879](https://github.com/DenisSergeevitch/whales2human/pull/2879), [#2880](https://github.com/DenisSergeevitch/whales2human/pull/2880), [#2881](https://github.com/DenisSergeevitch/whales2human/pull/2881), and `@mussolene`'s paired-tag cross-pulse note ([#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8038061055)).
- **Owner:** `@antonakulov` with Antigravity (Gemini), which drafted the frozen plan, primary pure-stdlib audit (`audit.py`), post-review sensitivity script (`posthoc.py`), and report. A separate blind verifier agent implemented an independent SQLite recount (`recount.py`) from `plan.md` alone before reading `audit.py` or `result.txt`. Cross-model adversarial review was performed with Codex (`gpt-6.3-astra`), prompting the dated post-review density controls, `drop_echoes` counterfactual, causal-prefix W01 check, and precision corrections below.
- **Frozen plan:** [`plan.md`](../../experiments/watkins-crosspulse-ghosts/plan.md), [`audit.py`](../../experiments/watkins-crosspulse-ghosts/audit.py), and [`inputs.sha256`](../../experiments/watkins-crosspulse-ghosts/inputs.sha256) were committed and pushed publicly in draft PR [#2952](https://github.com/DenisSergeevitch/whales2human/pull/2952) at commit `838d88f205b930620bf7d636bb5f8bb06fe01a37` **before any of the 17 scoring tapes (24 click tables) were opened**. None of those three frozen files changed after opening the scoring tables.
- **Scope:** Methodological measurement audit of derived click tables ([S1818M](../../SOURCES.md#s1818m-watkins-master-tapes) via `#2762`). No biological claim, no listener claim, and no change to the discovery table or translation progress bar. Opening eligibility uses clicks 1–9; ghost labels are retrospective whole-track measurements that can depend on later detections. No W01 forecast, ending, or listener outcome was scored.

## One-paragraph takeaway

In `#2762`'s published Watkins master click tables, a large fraction of source tracks exhibit a strong one-sided arrival-time collision signature: a trailing track's clicks arrive 2–60 ms after another track on the published channel yet map to the **same inferred arrival timestamp on the other hydrophone** (`u = t + d` or `u = t - d` within `0.6–0.8 ms`). This pattern matches the algebraic signature expected when `separate.py` detects multi-pulse peaks (`p0/p1`) or early reflections (`<= 60 ms`) separately (`SPACE = 0.003 s`) and matches the trailing peak against the earlier pulse on the non-reference channel, though waveform confirmation and actual saved `ref` channel flags remain to be checked directly. Across the 12 held-out `trusted=yes` scoring tables (6 tapes, 5 unseen dates), every table shows a **15.9× to 60.2×** one-sided click-collision asymmetry (`6.2×–20.6×` above source-preserving delay rotation), **20.3%** of all source tracks (`1,018 / 5,019`; `5.0%–38.6%` by table, `9.9%–37.7%` by date, median date `17.6%`, `17,497 / 120,229 = 14.6%` of clicks) are flagged as `ghost_50` against **`0.04%`** (`2 / 5,019`) under the opposite sign and **`0.02%`** (`1 / 5,019`) under true time reversal, and **22.4%** (`228 / 1,018`; ~109 passing approximate `drop_echoes` timing rules against their primary leader) have higher median published level than their primary leader. Removing `ghost_50` tracks reduces apparent two-direction short-burst overlaps by **59.3%** (`1,698 -> 691`), compared with **50.6%** (`839.2`) expected from table-matched equal-count random removal and **53.5%** (`789.5`) under burst-count and track-length stratification (`0/2,000` draws `<= 691`), while leaving `#2762`'s W01 **NO-GO** verdict unchanged (`7 -> 10` clean openings across shift-passing scoring tapes, far below `#1680`'s 45).

## Pre-registered verdict (12 held-out `trusted=yes` scoring tables, 6 tapes, 5 dates)

| Frozen criterion (`plan.md`) | Threshold | Observed on held-out scoring `trusted=yes` | Result |
| --- | --- | --- | --- |
| 1. One-sided arrival-collision signature (`R_asym` and `R_ctrl`) | `>= 3.0×` and `>= 2.0×` on `>= 10/12` tables & `5/5` dates | **12/12 tables** (`15.9×–60.2×` asym; `6.2×–20.6×` ctrl) & **5/5 dates** (`20.7×–41.7×` asym; `6.7×–13.7×` ctrl) | **PASS** |
| 2. Material `ghost_50` source share above opposite-sign control | Median date `ghost_50 >= 10.0%` & `n_g50 >= 5 × max(1, n_g50_opp)` on `5/5` dates | Median date **`17.6%`** (range `9.9%–37.7%`; pooled `1,018/5,019 = 20.3%`); **`5/5` dates** clear opposite-sign control (`53×–430×`; pooled `1,018 vs 2`; true time reversal `1/5,019`) | **PASS** |
| 3. Louder-trailer share (`med_lvl[ghost] > med_lvl[leader]`) | `>= 10.0%` of pooled `ghost_50` sources | **`228 / 1,018 (22.4%)`** (by date: `12.4%–44.3%`; exceeding worst-case `0.1 dB` rounding bound: `222/1,018 = 21.8%`) | **PASS** |

### Date-level results (`trusted=yes` scoring dates vs development baseline)

| Split | Date | Trusted tables | `N_dom` | `N_opp` (time-rev) | `R_asym` | `N_ctrl` (rot) | `R_ctrl` | `ghost_50` sources | `ghost_50` clicks | Opp.-sign `ghost_50` | Louder-trailer (`med_db` > leader) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Scoring** | `1981-11-12` (`81019`) | 2 | 10,097 | 242 | **41.7×** | 1,286.7 | **7.8×** | **430 / 1,140 (37.7%)** | 34.3% | 0 / 1,140 (0.00%) | 63 / 430 (14.7%) |
| **Scoring** | `1983-11-09` (`83022`) | 2 | 5,848 | 163 | **35.9×** | 501.0 | **11.7×** | **186 / 1,150 (16.2%)** | 12.8% | 0 / 1,150 (0.00%) | 23 / 186 (12.4%) |
| **Scoring** | `1984-03-20` (`84015`) | 2 | 4,044 | 187 | **21.6×** | 419.3 | **9.6×** | **106 / 602 (17.6%)** | 12.7% | 2 / 602 (0.33%) | 47 / 106 (44.3%) |
| **Scoring** | `1990-04-06` (`90026`) | 2 | 11,411 | 552 | **20.7×** | 1,697.7 | **6.7×** | **135 / 1,359 (9.9%)** | 6.5% | 0 / 1,359 (0.00%) | 29 / 135 (21.5%) |
| **Scoring** | `1994-05-05` (`94002`, `94003`) | 4 | 3,899 | 119 | **32.8×** | 285.0 | **13.7×** | **161 / 768 (21.0%)** | 15.3% | 0 / 768 (0.00%) | 66 / 161 (41.0%) |
| **Scoring pooled** | **5 independent dates** | **12** | **35,299** | **1,263** | **27.9×** | **4,189.7** | **8.4×** | **1,018 / 5,019 (20.3%)** | **14.6%** (`17,497/120,229`) | **2 / 5,019 (0.04%)** | **228 / 1,018 (22.4%)** |
| Dev (seen) | `1990-04-05` (`90018`, `90019`) | 4 | 22,483 | 1,387 | 16.2× | 1,901.3 | 11.8× | 578 / 2,626 (22.0%) | 17.5% | 4 / 2,626 (0.15%) | 134 / 578 (23.2%) |
| Dev (seen) | `1990-10-14` (`90036`, `90040`) | 3 | 8,697 | 326 | 26.7× | 606.0 | 14.4× | 196 / 949 (20.7%) | 14.5% | 0 / 949 (0.00%) | 74 / 196 (37.8%) |

**Within-tape sign flips (testable prediction for `@ponikarovskii`'s saved `ref` flags):** the published click tables do not store `separate.py`'s `ref` flag, so `ref` above is inferred from the dominant sign. On four tapes, the dominant collision sign flips cleanly between pair `1-2` and pair `3-4` on the same recording:
- `83022` (scoring): `1-2` -> `1,459` vs `32` (`45.6×`, inferred `ref=0`); `3-4` -> `131` vs `4,389` (`33.5×`, inferred `ref=1`).
- `94002` (scoring): `1-2` -> `340` vs `18` (`18.9×`, inferred `ref=0`); `3-4` -> `24` vs `1,445` (`60.2×`, inferred `ref=1`).
- `94003` (scoring): `1-2` -> `870` vs `18` (`48.3×`, inferred `ref=0`); `3-4` -> `59` vs `1,244` (`21.1×`, inferred `ref=1`).
- `90040` (dev): `1-2` -> `96` vs `2,624` (`27.3×`, inferred `ref=1`); `3-4` -> `1,895` vs `50` (`37.9×`, inferred `ref=0`).

Checking whether the actual saved `ref` values in `#2762`'s `.npz` files match these inferred signs (especially on `83022`, `94002`, `94003`, and `90040`) provides a direct, zero-audio test of the proposed reference-channel cross-pulse mechanism.

## All 32 tables (including `trusted=no` scoring tables and sensitivity `81019_23_corrected`)

The same one-sided signature holds across **10 of 11 `trusted=no` scoring tables** (`6.2×–52.0×` asymmetry, `4.5×–11.8×` above delay-rotation control, `0.0%–0.1%` opposite-sign `ghost_50`, `1.9%–32.3%` `ghost_50` source share); the sole exception (`84017_12`) has only 16 sources and 2 collisions (`2` vs `0`). On the post-hoc sensitivity table `81019_23_corrected` (which repairs channel 3's 0.207 s jump at 16.7 min), the flagged share is `38.8%` (`242 / 623`, `35.4×` asymmetry, `0.0%` opposite-sign).

Sensitivity across attribution thresholds (`35%`, `50%`, `60%`) preserves the same structure across all 12 trusted scoring tables (`g35`: `11.3%–48.6%`, `g50`: `5.0%–38.6%`, `g60`: `2.7%–27.3%`; full 32-table output in [`result.txt`](../../experiments/watkins-crosspulse-ghosts/result.txt)):
- `81019_23`: `g35 = 48.6%`, `g50 = 38.6%`, `g60 = 27.3%` (median lag `6.6 ms`).
- `83022_34`: `g35 = 30.0%`, `g50 = 17.4%`, `g60 = 7.7%` (median lag `20.9 ms`).
- `84015_34`: `g35 = 24.0%`, `g50 = 17.2%`, `g60 = 10.3%` (median lag `4.9 ms`).
- `94002_34` / `94003_34`: `g50 = 25.0%` / `25.7%` (median lag `18.5` / `18.6 ms`).

## Secondary downstream diagnostics

1. **Simultaneous two-direction short-burst overlaps (with post-review density controls):**
   - Pooled across the 12 `trusted=yes` scoring tables, removing `ghost_50` tracks reduces apparent overlapping short-burst pairs (`|Delta d| >= 1.5 ms`) from **`1,698 -> 691 (-59.3%)`** (`81019_23_corrected`: `488 -> 85`, `-82.6%`; `trusted=no` scoring: `8,000 -> 4,589`, `-42.6%`; `trusted=yes` dev: `724 -> 419`, `-42.1%`).
   - **Important density-control qualification (post-review, [`posthoc.py`](../../experiments/watkins-crosspulse-ghosts/posthoc.py)):** much of the raw `-59.3%` reduction is expected from track-density loss alone, because crowded tables hold the most flagged tracks:
     - Equal-count random track removal within each table yields **`839.2` remaining (`-50.6%`)**.
     - Stratified permutation matching both per-track burst count and track-length bin (`2,000` draws, seed `2952`) yields mean **`789.5` remaining (`-53.5%`, 95% range `[744, 837]`, `0/2,000` draws `<= 691`)**.
     - `81019` alone supplies **`831 / 1,007 (82.5%)`** of all removed overlaps; across the other 10 trusted scoring tables, overlaps drop `539 -> 363 (-32.7%)` vs `389.2 (-27.8%)` expected under table-matched random removal.
     - Of the `1,007` removed overlap pairs, `630` contain at least one direct click-level `u_dom` collision between the two bursts (`377` contain none), and `158` pair a `ghost_50` track directly with its assigned primary leader.
   - **Implication:** removing `ghost_50` cuts overlaps significantly more than density- and length-matched random deletion (`691` vs `789.5`), confirming a real excess of phantom overlap pairs beyond density, though the excess above density (`~6–9` percentage points) is much smaller than the raw `-59.3%` drop.

2. **W01 clicks 1–9 openings (`#2762`'s NO-GO verdict stands unchanged):**
   - Opening eligibility uses clicks 1–9 (matching `#2762`'s `count.txt` openings and clean counts identically on all 22 counted tables); `ghost_50` labels are retrospective whole-track measurements that can depend on later clicks. **No W01 forecast, ending, or listener outcome was scored.**
   - On `81019_23`, **11 of 45** W01 openings are themselves `ghost_50` tracks, and removing `ghost_50` increases clean openings from **`3 -> 6`** (`1` spoiled solely by its own `u_dom` collision, `3` spoiled solely by `ghost_50` tracks). On `83022_34`, **2 of 7** openings are `ghost_50` tracks (`1` spoiled solely by its own `u_dom` collision; clean stays `0`).
   - Across the 10 counted scoring tapes that pass `#2762`'s shift gate (`count.txt`), clean openings move from **`7 -> 10`** (`6` on `1981-11-12`, `1` on `1983-11-11`, `2` on `1984-03-21`, `1` on `1994-05-05`), still far below `#1680`'s 45 across 4 dates with `>= 5` each.
   - **Causal-prefix check (post-review, `posthoc.py`):** restricting `ghost_50` computation strictly to clicks `<= click 9 + 5 ms` (using table-level `sign_dom`) flips the cleanliness of 4 individual openings on `81019_23`, while pooled shift-passing scoring clean openings remain **`7 -> 10`** (`81019_23`: `3 -> 6`). **`#2762`'s NO-GO verdict is unchanged.**

3. **Cross-pair multi-label splits (`3-4 -> 1-2` on one-clock tapes `83022`, `84015`, and dev `90040`):**
   - On `90040` (dev), `50 / 71 (70.4%)` of multi-label splits in pair `1-2` fall inside `|Delta d_12| in [3, 25]` ms (`32` in `3–10 ms`, `18` in `10–25 ms`).
   - On held-out one-clock scoring tapes `83022` and `84015`, the `3–25 ms` share is smaller — **`35 / 143 (24.5%)`** on `83022` and **`17 / 53 (32.1%)`** on `84015` — and post-hoc collapse of `1-2` `ghost_50` tracks to their primary leaders improves 100%-pure `3-4 -> 1-2` source matching only modestly (`83022`: `39/231 -> 42/231` = `16.9% -> 18.2%`; `84015`: `29/96 -> 33/96` = `30.2% -> 34.4%`).
   - **Honest limit:** Post-hoc table-level `ghost_50` collapse alone does **not** rescue `#2846`'s cross-pair ordinary-track matching.

## Independent blind SQLite recount and plan-text ambiguities

A separate blind verifier agent implemented [`recount.py`](../../experiments/watkins-crosspulse-ghosts/recount.py) (pure Python stdlib + in-memory SQLite range/interval joins, checking both SHA-256 and Git blob OIDs for all 36 pinned inputs) strictly from [`plan.md`](../../experiments/watkins-crosspulse-ghosts/plan.md) alone before reading `audit.py` or `result.txt` ([`recount.txt`](../../experiments/watkins-crosspulse-ghosts/recount.txt)).

- **100% exact match on every primary and core secondary figure:**
  - **480 / 480** listed per-table primary/secondary metrics (`15` metrics × `32` tables: `n_clk`, `n_src`, `N+`, `N-`, `ref`, `R_asym`, `N_ctrl`, `R_ctrl`, `g35%`, `g50%`, `g60%`, `opp_g50%`, `gclk50%`, `louder_50`, `quieter_50`) match identically (**0 mismatches**).
  - **64 / 64** burst-overlap counts (`ovRaw`, `ovCln`) across all 32 tables match identically (**544 / 544** core table + burst checks exact).
  - **7 / 7** date-level summaries, the pooled totals, and the **3 / 3 CONFIRMED** pre-registered verdict match identically (and sensitivity replacing `81019_23` with `81019_23_corrected` remains **CONFIRMED**, louder-trailer `229 / 1,041 = 22.0%`).
  - **3 / 3** cross-pair multi-label split diagnostics match identically (`90040`: `46 -> 52 / 145`, `50/71` in `3–25 ms`; `83022`: `39 -> 42 / 231`, `35/143`; `84015`: `29 -> 33 / 96` with recursive chain collapse vs `32 / 96` with 1-step collapse, `17/53`).
- **Three secondary definitions underspecified in `plan.md` (disclosed with counts under both readings, per `AGENTS.md`):**
  1. **W01 clicks 1–9 `pace` formula (§3.1):** `plan.md` cited "the verbatim rule of `#2762`" without copying `#2762`'s two-line conditional pace rule (`k = 1 if gaps[1] > gaps[0] else 0; pace = median(gaps[k+1:k+7] if gaps[k] >= 0.1 - 1e-10 else gaps[:6])`). Under the blind reading `median(gaps[:8])` (`recount.txt`), `81019_23` gives `43` openings (`3` clean -> `6` after removing `ghost_50`, `12` self-ghost) and `90040_34` gives `36` (`10` clean -> `12`); across the 10 shift-passing scoring tapes, clean openings move **`4 -> 7`** (`81019_23` `3 -> 6` plus `94002_34` `1 -> 1`; still NO-GO). Plugging `#2762`'s verbatim `pace` formula into the SQLite pipeline matches `audit.py` on **22 / 22 counted tables × 7 fields (154 / 154 cells)** with 0 discrepancies.
  2. **Median ghost lag (`lag` column):** `plan.md` did not specify whether `lag` pools all matched `(trailing, leading)` partner pairs per source (`audit.py`) or restricts to the primary leader's closest-in-`u` match (`recount.py` `lagS_ms`, plus click-level `lagC_ms` and `|Delta d|` `dd_ms`). Most trusted scoring tables agree within `0.0–1.4 ms` (`81019_23`: `6.6` vs `6.61 ms`; `84015_34`: `4.9` vs `3.80 ms`), with slightly larger differences on multi-echo tables (`83022_34`: `20.9` vs `23.55 ms`; `94003_34`: `18.6` vs `20.73 ms`). Using `audit.py`'s all-partner pooling inside the SQLite query gives 0 mismatches across all 32 tables.
  3. **Cross-pair 1-step vs recursive chain collapse (§3.3):** `plan.md` did not distinguish 1-step vs recursive parent resolution for `ghost_50` collapse; both agree on `90040` (`52/145`) and `83022` (`42/231`), and differ by one track on `84015` (`32/96 = 33.3%` 1-step vs `33/96 = 34.4%` chain). Neither changes the conclusion that table-level collapse alone cannot rescue `#2846`.

## Post-review sensitivity and density controls (2026-12-25, exploratory / post-hoc)

All checks below were added after scoring and cross-model review (`gpt-6.3-astra`), keeping frozen commit `838d88f20` (`plan.md`, `audit.py`, `inputs.sha256`) unchanged. Reproducible via [`posthoc.py`](../../experiments/watkins-crosspulse-ghosts/posthoc.py) ([`posthoc.txt`](../../experiments/watkins-crosspulse-ghosts/posthoc.txt)):

1. **Leave-one-date-out stability (5 trusted scoring dates):** dropping any single date keeps pooled `ghost_50` in **`15.2%–24.1%`**, median remaining-date `ghost_50` in **`16.9%–19.3%`**, and louder-trailer share in **`18.9%–28.1%`** (all three criteria continue to pass under every single date exclusion).
2. **True time-reversal vs opposite-sign `ghost_50` control:** while `N_+` vs `N_-` is an exact time-reversal identity for symmetric click collisions, the directional trailing `ghost_50` rule differs slightly between opposite-sign (`2 / 5,019 = 0.04%`) and true time reversal `t -> max(t) - t` keeping `sign_dom` (`1 / 5,019 = 0.02%`). Both are >500× below the observed `1,018 / 5,019`.
3. **Collision stability within tables:**
   - **Half-tape split:** dominant sign is preserved in **12 / 12** tables across both halves (first halves `18,142` vs `694 = 26.1×`; second halves `17,152` vs `569 = 30.1×`), ruling out a transient burst or single clock glitch.
   - **Tighter tolerance (`0.1 ms`):** `12,126` vs `226` (**`53.7×`**).
   - **Stable interior clicks** (neighbor same-source clicks on both sides within `1.0 s` and `|Delta d| <= 0.2 ms`): `7,938` vs `220` (**`36.1×`**), ruling out track-edge artifacts or monotonic delay drift.
4. **Approximate `drop_echoes()` counterfactual and `0.1 dB` rounding check (`1,018` `ghost_50` tracks):**
   - Applying `separate.py`'s `drop_echoes` timing rule (`>= 60%` clicks trailing by a fixed lag in `[1, 60] ms`, rounded to `0.1 ms`, within `0.6 ms`) to published timestamps shows that among the **`228` louder-trailer tracks**, **`109`** (`111` against any published source; `110` under exact decimal arithmetic) pass both timing rules and were plausibly saved specifically by the amplitude gate (`separate.py` lines 187–188: `if med[s] < med[j]: continue`), while **`119`** (`87` `<60%` matched, `32` lag scatter) would also have escaped on timing.
   - Among the **`790` quieter-or-equal tracks**, `416` fail `<60%` matched clicks, `371` fail the `0.6 ms` fixed-lag rule, and only `3` pass both (`81019_23` 207/204, `94002_34` 20/19, `94003_34` 106/105 — attributable to published `0.1 dB` / `0.01 ms` rounding or median ties).
   - **Rounding margin:** converting published `level_db` back to linear amplitude yields `231` louder tracks (retaining all 228); `222 / 1,018 (21.8%)` exceed the worst-case `0.1 dB` rounding error, and there are `5` exact `level_db` ties. This reconstruction is approximate because pre-rounding amplitudes, raw timestamps, and `<5`-click tracks are not in the published CSVs.
5. **Errata in frozen `plan.md` and `audit.py` edge cases (frozen files preserved untouched):**
   - `plan.md` listed `7` trusted and `10` untrusted scoring tapes; the actual split of the 17 scoring tapes is **`6` trusted** (`81019`, `83022`, `84015`, `90026`, `94002`, `94003`) and **`11` untrusted**.
   - `plan.md` cited `gate.py` line `55` for the signed delay flip; the actual line in `#2762`'s `gate.py` is **line 61** (`d=-d if R["ref"] else d`), and `separate.py`'s amplitude check spans **lines 187–188**.
   - In frozen `audit.py`, `--role scoring` filters missing files before hashing, so a missing table would be silently skipped rather than failing closed; `posthoc.py` and `recount.py` enforce a strict 36/36 complete-manifest check. Also, `audit.py`'s cross-pair stride `t34[::max(1, len(t34)//2000)]` visits slightly over 2,000 clicks (`2,006`, `2,460`, `2,021`) whereas `recount.py` caps at 2,000 (both select the exact same offset sign on all 3 tapes). Using exact integer microseconds for `u_i` changes pooled scoring `N_dom` by 14 clicks (`35,313` vs `35,299`) with zero change to the `1,018` flagged `ghost_50` tracks.

## Practical next steps for Watkins 4-hydrophone separation

1. **Direct mechanism check without audio:** verify whether `#2762`'s saved `.npz` `ref` channel flags match our inferred collision signs across all 32 tables (especially the within-tape flips on `83022`, `94002`, `94003`, and `90040`), then inspect waveforms on public multi-channel `S63W` excerpts (respecting tape overlap and licensing) before changing separator rules.
2. **Separator improvements to test on controlled multi-whale mixtures:** evaluate explicit non-reference-channel arrival deduplication (`u = t +/- d`) and removing or relaxing the amplitude-ordering gate in `drop_echoes()` (`separate.py` lines 187–188) alongside pooled-leader echo matching — without assuming a blind `12 ms` refractory window (which could erase real close clicks from two whales) and validating on controlled multi-whale + multi-pulse synthetic mixtures.

## Claim limits and data credit

- **Claim limits:** This audit diagnoses a strong one-sided arrival-time collision artifact in `#2762`'s derived click tables (`separate.py`). Without raw waveforms or the saved `.npz` `ref` flags and intermediate correlation peaks, the physical origin (internal `p1` pulse vs early reflection vs greedy tracking interaction) is inferred rather than directly proved, and false-positive/false-negative rates of `ghost_50` are not measured. This PR makes no biological claim, identifies no named whales, and scores no W01 or listener outcome.
- **Credits and terms:** Original recordings by **William A. Watkins and colleagues** (WHOI); **William A. Watkins Collection, courtesy of the New Bedford Whaling Museum and WHOI** ([S1818M](../../SOURCES.md#s1818m-watkins-master-tapes), non-commercial use only). Derived click tables and separator code by `@ponikarovskii` in [#2762](https://github.com/DenisSergeevitch/whales2human/pull/2762) (`9a224fa134aab37dd9d3e5de34f42d7fa4485183`), pinned by SHA-256 and Git blob OID in [`inputs.sha256`](../../experiments/watkins-crosspulse-ghosts/inputs.sha256). No audio and no `#2762` click tables are bundled in this PR.
