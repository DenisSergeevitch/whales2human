# Cross-whale click-level following on bottom-lander foraging tracks

**Status:** `INCONCLUSIVE` (small positive signal `+0.1296%` clears both null controls and beats the unheard future cue, but falls well short of the pre-registered `+0.50%` useful-effect floor, vanishes beyond `45°` azimuth separation, and planted-signal calibration has `59%` power at $\beta = 0.10$, below the `80%` floor for a formal `NOT_SUPPORTED` ruling).

**Question:** During overlapping deep-water foraging dives on the US Atlantic margin (`SADEON` + `S-AEON`), does one sperm whale's minute-to-minute received click-level change ($\Delta L_A(m) = \text{loud}_A(m) - \text{loud}_A(m-1)$) predict a simultaneously clicking neighbor's next-minute click-level change ($\Delta L_B(m+1) = \text{loud}_B(m+1) - \text{loud}_B(m)$) beyond $B$'s own current level $L_B(m)$ and prior change $\Delta L_B(m)$?

**Experiment:** [`experiments/cross-whale-click-level-following/`](../../experiments/cross-whale-click-level-following/README.md) · Frozen pre-registration: [`plan.md`](../../experiments/cross-whale-click-level-following/plan.md) (Commit 1: `3df1d100b056ce8d1fa52361c71a23cb4f66ab86`) · Independent verification: `160/160` PASS (`max_abs_diff = 2.542e-13`).

## What was tested

Bottom-lander `whale-minutes` tables track simultaneously foraging whales in 1-minute bins with received click-level medians (`loud`, dB), inter-click interval medians (`pace`), click counts, and 3D bearing angles (`SADEON` + `S-AEON`, 32 deployments across 9 sites, 2017–2025). Prior work in this repository showed that individual whales click softer when clicking faster (`softer-when-faster`) and adjust pace/timing during overlapping dives (`shared-rhythm`, `resident-close-newcomer`), while leaving open whether received click-level changes propagate from one foraging whale to a neighbor on the next minute.

For every ordered active pair $(A \to B)$ in the same recording with 3D bearing separation $\ge 15^\circ$ and consecutive valid minutes $(m-1, m, m+1)$:

- **Null model ($M_0$):** $\Delta L_B(m+1) = \beta_0 + \beta_1 L_B(m) + \beta_2 \Delta L_B(m)$
- **Alternative model ($M_1$):** $\Delta L_B(m+1) = \beta_0 + \beta_1 L_B(m) + \beta_2 \Delta L_B(m) + \beta_3 \Delta L_A(m)$
- **Primary score:** Equal-date-weighted leave-one-day-out (LODO, calendar UTC date) out-of-sample MSE gain $\text{MSE}(M_0) - \text{MSE}(M_1)$, with `2,000`-draw date-cluster bootstrap 95% CI, within-date partner shuffles (`N = 500`), within-track circular minute-shifts (`N = 500`), an unheard future-cue mirror ($\Delta L_A(m+2)$ on the common subset where both past and future cues exist), six pre-registered sensitivities (`S1`–`S6`), and planted-signal power calibration (`N = 100` draws per $\beta \in \{0.00, 0.05, 0.10, 0.15\}$).

## Eligibility funnel

| Stage | Count |
| --- | ---: |
| Total recordings across 32 deployments | 58,609 |
| Kept recordings (`fit >= 70.0`, `kind != "other"`) | 37,608 |
| Tracks inside kept recordings | 15,573 |
| Tracks passing VAC double-click & `0.5 <= uneven < 10.0` screens | 14,887 |
| Ordered pairs checked | 30,278 |
| Pair-minutes active for both whales (`m-1, m, m+1`) | 47,255 |
| Pair-minutes after `>= 15.0°` 3D bearing separation | 33,174 |
| **Scored pair-minutes ($N$)** | **30,997** |
| Unique UTC dates / recorders / sites | `385` / `26` / `8` |

## Primary result & controls

| Test | $N$ (dates) | Equal-date MSE gain ($\text{dB}^2$) | Relative gain | Slope $\beta_{\Delta L_A}$ | Detail |
| --- | ---: | ---: | ---: | ---: | --- |
| **Primary LODO (UTC day)** | 30,997 (385) | `+0.011135` | **`+0.1296%`** | `+0.014484` | 95% CI `[+0.0054%, +0.2552%]`; `198/385` dates (`51.4%`) positive; `0` singular folds |
| Pooled LODO (event-weighted) | 30,997 (385) | `+0.001543` | `+0.0196%` | `+0.014484` | `MSE0 = 7.880276`, `MSE1 = 7.878732` |
| Within-date shuffle (`N = 500`) | 30,997 (385) | `+0.000690` (null mean) | — | — | `p_upper = 0.0120` (`check.py` seed `20261230`, `N = 200`: `p_upper = 0.0249`) |
| Within-track circular shift (`N = 500`) | 30,997 (385) | `-0.000047` (null mean) | — | — | `p_upper = 0.0040` |
| **Unheard future mirror: heard past $\Delta L_A(m)$** | 18,169 (315) | `+0.016589` | `+0.1856%` | `+0.01221` | Common subset where $m-1, m, m+1, m+2$ all exist |
| **Unheard future mirror: future $\Delta L_A(m+2)$** | 18,169 (315) | `+0.005536` | `+0.0619%` | `+0.00547` | `past_beats_future = True` |

Full-sample OLS coefficients on the `30,997` scored pair-minutes: $\text{intercept} = +2.944321$, $\beta_{L_B} = -0.147958$, $\beta_{\Delta L_B} = -0.292507$, $\beta_{\Delta L_A} = +0.014484$ (roughly `+0.14 dB` shift in $B$'s next-minute received level per `+10 dB` jump in $A$'s received level).

## Pre-registered sensitivities (`S1`–`S6`)

| Sensitivity | $N$ (groups) | Equal-date gain ($\text{dB}^2$) | Relative gain | Slope $\beta_{\Delta L_A}$ |
| --- | ---: | ---: | ---: | ---: |
| `S1_sperm_only` (strict `kind == "sperm"`) | 23,163 (338 dates) | `+0.010339` | `+0.1189%` | `+0.01260` |
| `S2_no_blake` (drop Blake Escarpment) | 4,910 (306 dates) | `+0.045169` | `+0.5217%` | `+0.04689` |
| `S3_no_dom_date` (drop `20180910`, 4,396 events) | 26,601 (384 dates) | `+0.010154` | `+0.1188%` | `+0.01346` |
| `S4_leave_one_site_out` (LOSO across 8 sites) | 30,997 (8 sites) | `+0.029074` | `+0.2483%` | `6/8` sites positive (pooled `-0.1672%`) |
| `S5a_angle_15_45` (bearing separation `15°–45°`) | 16,808 (303 dates) | `+0.020615` | `+0.2317%` | `+0.02016` |
| `S5b_angle_ge_45` (bearing separation `>= 45°`) | 14,189 (271 dates) | `-0.005324` | `-0.0599%` | `+0.00739` |
| `S5c_with_3d_metres` (3D distance resolved) | 10,893 (73 dates) | `-0.001394` | `-0.0151%` | `-0.00276` |
| `S6_pace_noise_ctrl` (add $\Delta\text{pace}_B(m)$ + ambient noise) | 30,673 (384 dates) | `+0.012388` | `+0.1438%` | `+0.01528` |

## By-site breakdown & extreme dates

| Site | $N$ | Dates | Equal-date gain ($\text{dB}^2$) | Relative gain | Slope $\beta_{\Delta L_A}$ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Blake Escarpment | 26,087 | 88 | `-0.008904` | `-0.1136%` | `+0.00632` |
| Northeast Channel | 3,465 | 202 | `-0.000889` | `-0.0133%` | `+0.02242` |
| Savannah Deep | 483 | 18 | `+0.124008` | `+1.0391%` | `+0.08345` |
| Virginia Canyons | 476 | 47 | `+0.111991` | `+0.8542%` | `+0.05595` |
| Cape Hatteras | 165 | 25 | `+0.097946` | `+0.8340%` | `+0.04624` |
| Jacksonville | 164 | 8 | `-0.165057` | `-2.1342%` | `-0.04710` |
| Wilmington | 108 | 9 | `+0.192404` | `+1.7588%` | `+0.17526` |
| Gulf of Maine, second site | 49 | 5 | `+0.309933` | `+1.6743%` | `+0.11008` |

**Extreme counterexample dates:** Worst equal-date gains occurred on `20180117` (`-0.5821 dB^2`, `N = 2`), `20200324` (`-0.3500 dB^2`, `N = 6`), and `20190326` (`-0.3423 dB^2`, `N = 8`). Best equal-date gains occurred on `20200329` (`+0.8315 dB^2`, `N = 6`), `20190210` (`+0.8077 dB^2`, `N = 3`), and `20190609` (`+0.5054 dB^2`, `N = 1`). Notice that both tails are low-$N$ dates, explaining why equal-date gain (`+0.1296%`) exceeds pooled event-weighted gain (`+0.0196%`) and why the two largest sites (Blake Escarpment and Northeast Channel, `95.3%` of all events) are slightly negative.

## Planted-signal power calibration

Injecting synthetic cross-whale coupling $\beta \cdot \Delta L_A(m)$ into circularly shifted tracks (`N_SIM = 100` draws per $\beta$, `0` failed draws):

| Planted $\beta$ | Detection rate (passes `+0.50%` & CI `> 0`) | Mean relative gain |
| ---: | ---: | ---: |
| `0.00` | `0 / 100` (`0.0%`) | `-0.0024%` |
| `0.05` | `5 / 100` (`5.0%`) | `+0.1957%` |
| `0.10` | `59 / 100` (`59.0%`) | `+1.0924%` |
| `0.15` | `93 / 100` (`93.0%`) | `+2.5954%` |

Because power at $\beta = 0.10$ is `59.0%` (below the `80%` bar for `NOT_SUPPORTED`), the pre-registered decision rule classifies the test as **`INCONCLUSIVE`**. At the same time, strong minute-scale level copying ($\beta \ge 0.15$, mean expected gain `+2.60%`) is decisively ruled out by the observed upper 95% CI bound of `+0.255%`.

## Honest limits & rival explanations

1. **Shared propagation / beam-pointing / track-bleed rival:** The positive effect lives entirely in the narrower `15°–45°` bearing-separation band (`+0.2317%`) and disappears at `>= 45°` (`-0.0599%`) as well as on the 3D-distance-resolved subset (`-0.0151%`). Two whales swimming along similar bearings to a single bottom lander share acoustic propagation paths, synchronized foraging turns toward or away from the hydrophone, and residual beam/tracker bleed-through — all of which can create a tiny positive correlation in received level (`loud`) without true source-level copying.
2. **Site-size imbalance:** `Blake Escarpment` (`26,087` events, `-0.1136%`) and `Northeast Channel` (`3,465` events, `-0.0133%`) together hold `95.3%` of scored pair-minutes and show no positive gain; the overall equal-date gain is carried by smaller-sample canyon/shelf-break sites (`S2_no_blake = +0.5217%`).
3. **Derived single-lander tables:** This test reuses the committed `experiments/whale-minutes/` tables (received level at one bottom lander, not animal-borne source level), which cannot separate source-level adjustment from off-axis beam angle or range changes.

## Next decisive test

Test cross-whale click-level following on **paired animal-borne acoustic tags (DTAGs)** or **widely separated multi-lander arrays** where each whale's true on-axis source level and 3D heading are measured independently of a single receiver's bearing — checking whether source-level coupling persists once relative orientation and range to the hydrophone are removed.

## Sources & credits

- **`SADEON`:** ADEON 4-channel bottom-lander acoustic archive (University of New Hampshire, JASCO Applied Sciences, NOAA NCEI, `doi:10.25921/0ysj-0c90`).
- **`S-AEON`:** AEON bottom-lander recordings (University of New Hampshire, JASCO Applied Sciences, NOAA NCEI).
- **Derived tables:** `experiments/whale-minutes/` by `@lemonleks` (`#2986`, documented in `tools/whale-minutes.md`) using tracking methods by `@abarsegov`.

## Ready-to-append ledger rows (omitted from commit to keep patch `<= 1 MB`)

- **`LOG.md`:**
  `| 2026-12-29 | cross-whale-click-level-following | INCONCLUSIVE | SADEON, S-AEON | 30,997 pair-minutes (385 dates, 8 sites): equal-date LODO gain +0.011135 dB^2 (+0.1296%, 95% CI [+0.0054%, +0.2552%]), clears shuffle (p=0.0120) & shift (p=0.0040) and beats unheard future (+0.1856% vs +0.0619%), but < +0.50% floor, vanishes at >=45 deg (-0.0599%) & 3D subset (-0.0151%), power 59% at beta=0.10 (93% at beta=0.15); check.py 160/160 PASS |`
- **`experiments/README.md`:**
  `| [cross-whale-click-level-following](cross-whale-click-level-following/README.md) | SADEON + S-AEON (whale-minutes) | Does neighbor minute-to-minute click-level change predict focal whale's next-minute click-level change? | INCONCLUSIVE (+0.1296% LODO gain; vanishes >=45 deg; 59% power at beta=0.10; 160/160 check PASS) |`
- **`DISCOVERY_REVIEWS.md`:**
  `| 2026-12-29 | cross-whale-click-level-following | INCONCLUSIVE | Reused local whale-minutes tables; frozen Commit 1 plan.md (3df1d100); 160/160 independent stdlib verification PASS; azimuth 15-45 deg vs >=45 deg split points to shared propagation/beam-turning rival. |`
