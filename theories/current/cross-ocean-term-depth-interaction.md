# Cross-Ocean `log1p_term × depth_km` Interaction & Matched Depth Strata (Dominica `S590Z` vs Norway `S243C`)

- **Status:** Pre-registered falsification complete (`2026-12-27`, frozen plan [`7182791098`](../../experiments/cross-ocean-term-depth-interaction/plan.md)) · [#4603](https://github.com/DenisSergeevitch/whales2human/pull/4603) (`T-4603`).
- **Owner:** `@sliday` (with Gemini).
- **Verdicts (frozen rules):** **`S590Z_DEPTH_INTERACTION_NULL`** · **`NORWAY_DEPTH_INTERACTION_NULL`** · **`DEPTH_LAW_NULL_OR_OPPOSITE`** · **`PAUSE_DEPTH_INVARIANT`**.
- **Scope & listener caveat:** Single tagged whales only (`S590Z` `20` ind / `243` true dives, `D001..` never deanonymized; `S101B`/`S243C` `28` deps / `23` dates, `.Rd` never loaded); zero listener claim, discovery-table edit, or progress-bar change.

## Why this test mattered

In [`research/norway-s243c-terminal-mechanism`](https://github.com/sliday/whales2human/tree/research/norway-s243c-terminal-mechanism), Norway's `buzztype == 'deep'` stratum gave `log1p_term → log_next_ibi = -0.1125`, matching Dominica [`research/s590z-search-interval-transfer`](https://github.com/sliday/whales2human/tree/research/s590z-search-interval-transfer) (`-0.1185`), while Norway's `shallow-sparse` (`-0.6874`) and `mid-active` (`-0.7688`) strata were strongly negative. Here we eliminate arbitrary cutoffs and test whether a **continuous raw-depth law** (`log1p_term × depth_c`, `depth_c = depth_m/1000 - 0.55`) explains the cross-ocean split across both independent oceans (**zero shared encounters**).

Credits: Isojunno & Miller (2018), Mark Johnson, Peter Madsen, and 3S crews/teams ([`S101B`](../../SOURCES.md#s101b-buzz-tables), [`S243C`](../../SOURCES.md#s243c-individual-buzz-clicks)); Zaffina et al. (2026), Dominica Sperm Whale Project, and Project CETI ([`S590Z`](../../SOURCES.md#s590z-dominica-feeding-buzzes), CC BY 4.0).

## Headline result: raw water depth does NOT explain the cross-ocean split

| Model (`H_COLS`) | `n` (`grps` / `cl`) | `log1p_term` (at `550 m`) | **`term_x_dc` (`dep`/`ind` 95% CI; `LOIO`)** | `depth_c` |
| --- | --- | --- | --- | --- |
| **`S590Z` search (`ind` FE)** | `3,442` (`20` / `20`) | `-0.1433 [-0.3877, +0.0475]` | `-0.1809 [-0.8926, +0.4433]`; `LOIO [-0.2906, -0.0487]` | **`-0.9690`** |
| **`S590Z` search (`dive` FE)** | `3,442` (`243` / `20`) | `-0.0958 [-0.3872, +0.1129]` | **`-0.2105 [-1.2246, +0.6121]`**; `LOIO [-0.4725, -0.0177]` | **`-1.0596`** |
| **`Norway` search (`ind` FE)** | `3,044` (`28` / `28`) | **`-0.7719`** `[-1.1992, -0.5343]` | **`+0.1000 [-1.4122, +0.9124]`**; `LOIO [-0.4972, +0.3470]` | `-0.7417` |
| **`Norway` search (`dive` FE)** | `2,953` (`402` / `28`) | **`-0.4809`** `[-0.8633, -0.2321]` | `+0.1225 [-0.9722, +0.7947]`; `LOIO [-0.2672, +0.4064]` | `-0.7258` |
| `S590Z` pause (`dive` FE) | `3,442` (`243` / `20`) | **`-0.7703`** `[-1.0994, -0.3155]` | `+0.1685 [-1.0041, +1.3188]`; `LOIO [-0.0810, +0.6026]` | `+0.3835` |
| `Norway` pause (`ind` FE) | `1,844` (`24` / `24`) | `-0.0719 [-0.1814, +0.0676]` | `-0.2809 [-0.6553, +0.1336]`; `LOIO [-0.4327, -0.2240]` | `-0.1228` |
| `Norway` pause (`dive` FE) | `1,743` (`273` / `24`) | `+0.0341 [-0.0941, +0.1886]` | `-0.1005 [-0.4457, +0.4281]`; `LOIO [-0.2774, -0.0389]` | **`-0.4408`** |

- **`D1` (`S590Z_DEPTH_INTERACTION_NULL`):** Continuous `term_x_dc` is flat/negative (`-0.2105 [-1.2246, +0.6121]`).
- **`D2` (`NORWAY_DEPTH_INTERACTION_NULL`):** Continuous `term_x_dc` spans zero widely (`+0.1000 [-1.4122, +0.9124]`).
- **`D3` (`DEPTH_LAW_NULL_OR_OPPOSITE`):** Even inside **matched physical depth bins**, Norway remains much more negative than Dominica on `log_next_search` — falsifying a simple raw-depth law!
- **`D4` (`PAUSE_DEPTH_INVARIANT`):** Pause compression shows no depth interaction in either ocean.

## Matched physical depth strata (`STRATA_COLS`, `ind` FE)

| Depth bin | Dominica `S590Z` (`n`, `ind`) | Norway `S243C` (`n`, `dep`) |
| --- | --- | --- |
| `< 300 m` | *(absent; min `324 m`)* | **`-0.6561 [-1.0277, -0.2581]`** (`862`, `26`) |
| **`< 550 m`** | `-0.1734 [-0.5458, +0.2076]` (`419`, `18`) | **`-0.7417 [-0.9457, -0.5133]`** (`1,608`, `27`) |
| **`550–750 m`** | **`-0.3129 [-0.6312, -0.0005]`** (`1,940`, `20`) | **`-1.1534 [-2.0740, -0.7486]`** (`343`, `16`) |
| **`>= 750 m`** | `-0.1052 [-0.3506, +0.1885]` (`1,082`, `18`) | `-0.3714 [-2.0051, +0.5005]` (`1,090`, `10`) |

Also notice the persistent **`log1p_ramp` reversal** inside **every** matched depth bin: negative in Dominica (`-0.2001`, `-0.0806`, `-0.0935`), positive in Norway (`+0.2351`, `+0.1664`, `+0.2241`, `+0.0955`)!

## Scientific interpretation

The six-study cross-ocean arc (`Iter 65–70`) converges on a clean conclusion:
1. **Conserved across both oceans:** deeper dives compress post-pause search wait (`depth_c`: `-1.0596` Dominica / `-0.7417` Norway), and positive `ind`-FE buzz-duration carryover vanishes or flips negative under `dive` FE.
2. **Genuinely distinct across the two populations (not binning, not click energy, not raw depth):**
   - `terminal` duration compresses **post-pause search** in Norway (`-0.7719` at `550 m`, `-1.1534` at `550–750 m`, `-0.7417` at `<550 m`, powering UP `+7.13 dB`), whereas in Dominica it compresses the **immediate post-buzz pause** (`-0.7703` at `550 m`, only `-0.0958` on search).
   - `ramp` duration shifts in **opposite directions** at every matched depth (`+` in Norway, `-` in Dominica).
   - Norway's `buzztype == 'deep'` cluster (`-0.1125`) captures **foraging-mode kinematics** beyond raw water depth alone.

## Sensitivities

| Ocean / Check (`n`) | `log1p_term` (at `550 m`) | `term_x_dc` (`95%` CI) |
| --- | --- | --- |
| `S590Z S_CAP_600` (`3,435`) | `-0.1219 [-0.4019, +0.0827]` | `-0.0723 [-0.9629, +0.6716]` |
| `S590Z S_NO_COMB` (`3,334`) | `-0.1027 [-0.3932, +0.1045]` | `-0.1461 [-1.1359, +0.6897]` |
| `S590Z S_UNWEIGHTED` (`3,442`) | `-0.1560 [-0.3650, +0.0853]` | `+0.1594 [-1.0610, +0.8345]` |
| `S590Z S_DIVE_EQ` (`3,442`) | `-0.1508 [-0.3830, +0.0735]` | `+0.0690 [-1.0118, +0.7896]` |
| `NORWAY NO_RICH` (`3,044`) | **`-0.7021`** `[-1.1208, -0.4600]` | `+0.0249 [-1.4663, +0.8684]` |
| `NORWAY NO_RICH_PP` (`3,044`) | **`-0.5958`** `[-1.0155, -0.3528]` | `+0.0995 [-1.3209, +0.8659]` |
| `NORWAY S_FILT_TRUE` (`1,537`) | **`-1.2261`** `[-1.5986, -0.9540]` | `-0.4668 [-2.1661, +0.3325]` |
| `NORWAY S_UNWEIGHTED` (`3,044`) | **`-0.7701`** `[-1.2118, -0.5594]` | `+0.5715 [-0.9730, +1.2415]` |
| `NORWAY S_DAY_EQ` (`3,044`) | **`-0.8686`** `[-1.2696, -0.6110]` | `-0.3733 [-1.8494, +0.5457]` |

## Next decisive test

Separate **sex/population** from **prey/bottom context** on a **third independent ocean** — Azores `sw17_196a` (`buzz.mat` + `dive.mat` + `echo.mat`, which includes prey-echo density and distance-to-bottom in two-way travel-time seconds) — to test whether `term → search` vs `term → pause` and `ramp` sign track benthic vs pelagic foraging.

## Verification

- Frozen plan commit: `7182791098` (`experiments/cross-ocean-term-depth-interaction/plan.md`).
- Unit tests: `test_score.py` → **`4/4 OK`** (`0.030s`).
- Independent zero-import verifier: `check.py` → **`CHECKED 10 quantities | MAX ABS DIFF: 9.159e-16`**.
