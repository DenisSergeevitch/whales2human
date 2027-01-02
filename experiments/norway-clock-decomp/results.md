# Separating Target Clock Shifts from Training Instability in the T01 (#5368) Norway Search-Restart Forecast

- **Primary methodological verdict:** `TARGET_241_CLOCK_AND_TURNOVER_DRIVEN` (`VARIANCE_DOMINANT_FACTOR = TARGET_241` at `95.4921%` of 81-grid variance vs `1.3037%` training-shift main effect and `3.2042%` target x training interaction; `PLUS20_PRIMARY_DRIVER = TARGET_241_ONLY`; `TARGET_PLUS20_MECHANISM = RETAINED_SHIFT_DOMINANT`).
- **Substantive listener status:** `LISTENER_STATUS = UNRESOLVED_UNCHANGED`. No shift tuple in the 81-point grid rescues `#5368` or establishes acoustic reception or a listener effect.
- **Frozen plan (committed before scoring):** [plan.md](plan.md)
- **Complete machine-readable output:** [summary.txt](summary.txt) (`212/212` data lines independently verified, `0` skipped, `0` mismatches)
- **Programs:** [analyze.py](analyze.py) (primary, Cholesky normal equations, pure Python stdlib), [recount.py](recount.py) (independent verifier, zero shared imports, Householder QR augmented least squares and scan joins)
- **Parent experiment and sources:** [T01 (#5368) replay](../recheck-paired-search-restart/README.md) ([plan](../recheck-paired-search-restart/plan.md), [score.py](../recheck-paired-search-restart/score.py), [open question](../../theories/current/paired-search-restart.md)); [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) via [#3107 extract](../dc-blackfish-audit/extract/README.md) and [#3847 minute extract](../tagged-course/norway/README.md); external link-only [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags); [known-faults.csv](../../tools/known-faults.csv).

## Key Findings

1. **Exact `#5368` baseline replay passed (`exact_5368_match = 1`).** Both independent pure-Python implementations reproduce all published `#5368` diagonal results to six decimal places: `sw19_241a/b` at `0 s` (`11` windows, `7` restarts / `4` continued, `C = 0.155889`, `F = 0.131468`, gain `+0.024421`, `0` binary conflicts), global `-20 s` (`13` windows, `+0.009426`), global `+20 s` (`15` windows, `-0.019491`), empty three-way diagonal intersection (`0`), comparison-group leave-one-out mean (`+0.017773`), `47 / 48 / 56` issued cases at `0 / -20 / +20 s`, and prefix-causality invariance across all `47` nominal issued cases.
2. **Control 1 shows that training-pair clock shifts alone do not reverse the sign at `s_241 = 0` in this grid.** Holding target pair `241` fixed at `s_241 = 0` (strictly the same `11` windows) and varying all `27` independent training shift tuples `(s_182, s_186, s_259) in {-20, 0, +20}^3` produces **`0 / 27` sign flips**: every training model keeps Brier gain strictly positive in **`+0.022872` to `+0.033167`** (median `+0.026836`, SD `0.003649`), with identical `6` wins / `1` loss / `4` ties. Applying `#5368`'s own `+20 s` training tuple `(+20, +20, +20)` to the unshifted `11` windows actually **increases** gain by `+0.008217` (from `+0.024421` to `+0.032638`). Conversely, holding `241` fixed at `s_241 = +20` (`15` windows) yields **`27 / 27` negative gains** (`-0.025173` to `-0.011429`, median `-0.019491`, `5` wins / `5` losses / `5` ties in every model). Training shifts still matter via interaction with `s_241` (`3.2042%` of 81-grid variance and `-0.016280` on the `+20 s` diagonal beyond the `-0.035850` target-only shift) and produce `4 / 27` sign flips on the marginal `s_241 = -20` slice (down to `-0.003194`).
3. **Control 2 shows that shifting `241` alone reverses the sign at `+20 s`, and the drop happens inside the `5` retained windows rather than from sample turnover.** With training frozen at `(0, 0, 0)`, moving only `s_241` from `0` to `+20 s` drops `241` gain from `+0.024421` to **`-0.011429`** (`delta_total = -0.035850`). Although `6` baseline rows exit and `10` new rows enter (leaving `5` retained keys), their net composition contribution is slightly **positive** (`delta_composition = +0.003195`: `delta_entered = +0.014250`, `delta_exited = -0.014270`, `delta_ret_wt = +0.003215`). **More than 100% of the drop (`delta_ret_val = -0.039045`, `108.91%` of `-0.035850`) occurs on the `5` retained rows themselves** (whose common-subset gain swings from `+0.057031` to `-0.120491`). Two retained windows contribute `-0.039276` (`109.56%` of `-0.035850`), partially offset by `+0.000231` pair-weighted across the other `3` retained rows (`2` `rr` and `1` `cc` on `sw19_241b`, giving `-0.039045` total):
   - On `sw19_241a` (`1` retained row, `restart -> restart`), the `+20 s` shift moves whale A's causal depth anchor across a minute boundary (`ret_anchor_changed = 1`) and flips whale A's prior vertical-direction sign `d` (`ret_dir_changed = 1`), yielding a full per-window gain contribution of `-0.058689` within `sw19_241a` (`-0.029345` pair-weighted; combined with `+0.000231` from two retained `sw19_241b` restarts, `delta_ret_rr = -0.029114`).
   - On `sw19_241b` (`4` retained rows), one retained row flips A's acoustic risk-set status from `continued` to `restart` (`ret_cr = 1`), yielding a full per-window gain contribution of `-0.019863` within `sw19_241b` (`-0.009932` pair-weighted).
   - Because shifting `s_241` also shifts whale A's features entering the baseline forecast `C` (raising retained-row `L_C` by `+0.016784` on `sw19_241a` and `+0.005259` on `sw19_241b`, `+0.011022` overall), these figures are total per-window contributions (`g^(+20) - g^(0)`), not isolated single-feature effects of `d` or cue status alone.
   - By contrast, for `0 -> -20 s` (`+0.024421` to `+0.013075`, `delta_total = -0.011346`), sample turnover **does** dominate (`delta_composition = -0.009800` vs `delta_ret_val = -0.001546`). The three-way common set `K(-20) & K(0) & K(+20)` is empty (`0` rows) because the `4` keys surviving `0 -> -20` and the `5` keys surviving `0 -> +20` are disjoint, and the single key shared by `-20` and `+20` is absent at `0`.
4. **Across the full 81-point grid, target `241` clock shift accounts for `95.4921%` of total variance.** Exact 2-way ANOVA gives `SS_241 = 95.4921%`, training-shift main effect `SS_train = 1.3037%` (`186`: `0.6195%`, `259`: `0.1746%`, `182`: `0.0718%`, training interactions: `0.4378%`), and target x training interaction `SS_interact = 3.2042%`. Even at nominal `0 s`, `sw19_241a/b`'s gain comes entirely from one direction (`sw19_241a` as B: `+0.050542` on `5` windows; `sw19_241b` as B: `-0.001700` on `6` windows), and across all `81` cells `F` never exceeds `2` binary direction conflicts (vs the floor of `5`), fails to beat B-history `H` in `7 / 27` models at `s_241 = 0`, and loses to ungated `U` in `27 / 27` models at both `s_241 = -20` and `s_241 = +20`.

---

## Module A: Exact `#5368` Baseline Replay

Coupled diagonal shifts `(s, s, s, s)` on target close pair `241` (S160W minute-boundary `depth_first`) and leave-one-comparison-group-out scores at `0 s` on comparison pairs `182`, `186`, `259` (S2648R full-minute minimum `least_depth_m`; kept separate from `241` throughout):

| Group / setting | Depth definition | `n` (`R / C`) | `H` | `C` | Persistence | `F` | `U` | Mirror | Gain (`C - F`) | Conflicts |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `241` diag `-20 s` | Minute boundary | `13` (`10 / 3`) | `0.162587` | `0.142338` | `0.181548` | `0.132912` | `0.108013` | `0.174275` | `+0.009426` | `0` |
| `241` diag `0 s` | Minute boundary | `11` (`7 / 4`) | `0.143429` | `0.155889` | `0.237500` | `0.131468` | `0.158702` | `0.206586` | `+0.024421` | `0` |
| `241` diag `+20 s` | Minute boundary | `15` (`10 / 5`) | `0.213515` | `0.232314` | `0.215278` | `0.251805` | `0.228738` | `0.234154` | `-0.019491` | `0` |
| `182` at `0 s` (far) | Minute minimum | `1` (`1 / 0`) | `0.022289` | `0.077490` | `0.062500` | `0.026144` | `0.026144` | `0.189667` | `+0.051346` | `0` |
| `186` at `0 s` (far) | Minute minimum | `18` (`12 / 6`) | `0.119565` | `0.139690` | `0.170192` | `0.128014` | `0.153600` | `0.168583` | `+0.011676` | `1` |
| `259` at `0 s` (unresolved) | Minute minimum | `17` (`10 / 7`) | `0.080710` | `0.075249` | `0.172348` | `0.084953` | `0.083514` | `0.080470` | `-0.009704` | `2` |
| Comparison mean `0 s` | Minute minimum | `36` (`23 / 13`) | `0.074188` | `0.097476` | `0.135014` | `0.079704` | `0.087753` | `0.146240` | `+0.017773` | `3` |

Nominal `241` detail checks match `#5368` identically: restarts-only `C = 0.089295`, `F = 0.048452` (`+0.040843`); continued-only `C = F = 0.301773`; `6` nonempty 30-minute block omissions spanning `+0.015809` to `+0.036361`; `5` deepening outcomes, `0` flat outcomes; restart A-step signs `3` deeper (`+1`) and `4` shallower (`-1`); `3` shared future-control windows (`1` live / `1` later restart, `C = 0.141717`, `F = 0.139349`, `later = 0.149807`); three-way diagonal intersection `0`; `#5368` verdict `unresolved`.

---

## Module B: Control 1 — Fixed Target `241` Across All 27 Training Shift Tuples

Summary of all `27` training models `(s_182, s_186, s_259) in {-20, 0, +20}^3` evaluated on strictly identical `241` rows at each fixed `s_241` (all `27` individual rows at `s_241 = 0` are recorded in [summary.txt](summary.txt) under `B_C1_ROW`):

| Fixed `s_241` | `n` (`R / C`) | Gain min | Gain median | Gain max | Mean (SD) | `> 0` / `<= 0` | `>= 0.005` | Beats `H` / `U` / mirror | Max conflicts | Train `(-20,-20,-20)` / `(0,0,0)` / `(+20,+20,+20)` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `-20 s` | `13` (`10 / 3`) | `-0.003194` | `+0.004601` | `+0.014792` | `+0.005356` (`0.004763`) | `23 / 4` | `13 / 27` | `27 / 0 / 27` | `2` | `+0.009426` / `+0.013075` / `+0.002719` |
| **`0 s` (main)** | **`11` (`7 / 4`)** | **`+0.022872`** | **`+0.026836`** | **`+0.033167`** | **`+0.027974` (`0.003649`)** | **`27 / 0`** | **`27 / 27`** | **`20 / 27 / 27`** | **`1`** | **`+0.023398` / `+0.024421` / `+0.032638`** |
| `+20 s` | `15` (`10 / 5`) | `-0.025173` | `-0.019491` | `-0.011429` | `-0.018919` (`0.003990`) | `0 / 27` | `0 / 27` | `0 / 0 / 0` | `2` | `-0.024282` / `-0.011429` / `-0.019491` |

On the fixed `11` baseline windows (`s_241 = 0`), single-training-pair sweeps (holding the other two comparison pairs at `0`) move gain by `0.001455` for `182` (`+0.025875` / `+0.024421` / `+0.024526`), `0.002415` for `186` (`+0.024475` / `+0.024421` / `+0.026836`), and `0.007006` for `259` (`+0.023457` / `+0.024421` / `+0.030463`). Companion single-pair sweeps in [summary.txt](summary.txt) (`B_SINGLE_PAIR_SWEEP`) give spans of `0.002222` / `0.012884` / `0.006587` at `s_241 = -20` and `0.003707` / `0.009657` / `0.004461` at `s_241 = +20` for pairs `182` / `186` / `259`. Even though predicted `C` probabilities on individual windows shift by up to `0.088334` to `0.293556` (`max_abs_dC`) across the `26` non-zero training shift combinations (`0.000000` at the `(0, 0, 0)` baseline), no training tuple flips the sign of `C - F` on the fixed `11` windows. Notice, however, that in `7 / 27` training tuples at `s_241 = 0`, `F` still has higher Brier loss than B-history alone (`H`).

---

## Module C: Control 2 — Fixed Training `(0, 0, 0)` Across `s_241` and Exact Row-Turnover Decomposition

Holding the `(0, 0, 0)` ridge models (`n_train = 36`) strictly fixed and moving only `s_241`:

| `s_241` | `n` (`R / C`, `241a / 241b`) | `H` | `C` | Persistence | `F` | `U` | Mirror | Gain (`C - F`) | Restarts gain | Conflicts | W / L / T |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `-20 s` | `13` (`10 / 3`, `7 / 6`) | `0.194346` | `0.174972` | `0.181548` | `0.161897` | `0.139660` | `0.211476` | `+0.013075` | `+0.017905` | `0` | `7 / 3 / 3` |
| `0 s` | `11` (`7 / 4`, `5 / 6`) | `0.143429` | `0.155889` | `0.237500` | `0.131468` | `0.158702` | `0.206586` | `+0.024421` | `+0.040843` | `0` | `6 / 1 / 4` |
| `+20 s` | `15` (`10 / 5`, `6 / 9`) | `0.232201` | `0.233836` | `0.215278` | `0.245265` | `0.230878` | `0.244404` | `-0.011429` | `-0.017144` | `1` | `5 / 5 / 5` |

### Exact Algebraic Decomposition by Matched Key `(b, issue_row)` (Residual `0.000000`, `< 1e-12`)

| Comparison | Scope | `n_from -> n_to` | Ret / Ent / Ext | Ret cue (`rr/cc/rc/cr`) | Ret dir / anchor chg | `delta_total` | `delta_ret_val` (`rr` / `cr`) | `delta_ret_wt` | `delta_entered` | `delta_exited` | `delta_composition` | Common gain (`from -> to`) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `0 -> -20` | `ALL` | `11 -> 13` | `4 / 9 / 7` | `2 / 1 / 0 / 1` | `0 / 1` | `-0.011346` | `-0.001546` (`+0.000411` / `-0.001957`) | `-0.000086` | `+0.012648` | `-0.022363` | `-0.009800` | `+0.006851 -> +0.004312` |
| `0 -> -20` | `sw19_241a` | `5 -> 7` | `3 / 4 / 2` | `1 / 1 / 0 / 1` | `0 / 0` | `-0.028394` | `-0.003323` (`+0.000592` / `-0.003915`) | `-0.000171` | `+0.023104` | `-0.048004` | `-0.025072` | `+0.004231 -> -0.002230` |
| `0 -> -20` | `sw19_241b` | `6 -> 6` | `1 / 5 / 5` | `1 / 0 / 0 / 0` | `0 / 1` | `+0.005702` | `+0.000231` (`+0.000231` / `+0.000000`) | `+0.000000` | `+0.002193` | `+0.003279` | `+0.005472` | `+0.009471 -> +0.010855` |
| **`0 -> +20`** | **`ALL`** | **`11 -> 15`** | **`5 / 10 / 6`** | **`3 / 1 / 0 / 1`** | **`1 / 1`** | **`-0.035850`** | **`-0.039045` (`-0.029114` / `-0.009932`)** | **`+0.003215`** | **`+0.014250`** | **`-0.014270`** | **`+0.003195`** | **`+0.057031 -> -0.120491`** |
| `0 -> +20` | `sw19_241a` | `5 -> 6` | `1 / 5 / 4` | `1 / 0 / 0 / 0` | `1 / 1` | `-0.059376` | `-0.058689` (`-0.058689` / `+0.000000`) | `+0.001354` | `+0.024613` | `-0.026654` | `-0.000687` | `+0.119441 -> -0.200681` |
| `0 -> +20` | `sw19_241b` | `6 -> 9` | `4 / 5 / 2` | `2 / 1 / 0 / 1` | `0 / 0` | `-0.012324` | `-0.019402` (`+0.000462` / `-0.019863`) | `+0.005076` | `+0.003887` | `-0.001886` | `+0.007077` | `-0.005379 -> -0.040302` |
| `-20 -> +20` | `ALL` | `13 -> 15` | `1 / 14 / 12` | `1 / 0 / 0 / 0` | `0 / 1` | `-0.024504` | `-0.000142` (`-0.000142` / `+0.000000`) | `-0.000695` | `-0.006486` | `-0.017180` | `-0.024362` | `-0.057476 -> -0.059318` |

Key observations from the Control 2 decomposition:
- **Why absolute losses rise while composition cancels in `Gain` at `0 -> +20`:** Separate `L_C` and `L_F` decompositions (`C_DECOMP_LC_LF`, reported in [summary.txt](summary.txt) across all `9` `(pair_cmp, scope)` slices) show that at `0 -> +20` (`ALL`) sample turnover raises `L_C` by `+0.066926` (`0.155889 -> 0.233836`, total `+0.077947`) and raises `L_F` by nearly the exact same amount `+0.063730` (`0.131468 -> 0.245265`, total `+0.113797`), leaving `delta_composition = +0.003195` in `Gain = L_C - L_F`. In contrast, the retained-row value shift raises `L_C` by `+0.011022` (`+0.016784` on `sw19_241a`, `+0.005259` on `sw19_241b`) but raises `L_F` by `+0.050067` (`+0.075473` on `sw19_241a`, `+0.024661` on `sw19_241b`), driving `delta_ret_val = -0.039045` (`108.91%` of the gain drop).
- **Exclusion gates driving turnover (`C_EXCLUSION_REASONS`, all `9` `(pair_cmp, scope)` slices):** Every exited row leaves solely through the `no_recent_pause` gate (`7/7` at `0 -> -20`, `6/6` at `0 -> +20`, `12/12` at `-20 -> +20`). Newly entered rows came almost entirely from `no_recent_pause` (`8/9` plus `1` `short_gap` at `0 -> -20`; `9/10` plus `1` `depth_history` at `0 -> +20`; `13/14` plus `1` `depth_history` at `-20 -> +20`). No exited or entered row involved censoring, clock gaps, or missing outcomes.
- **Empty three-way intersection:** `n_common_3way = 0` (`gain_common_3way = NA`, left undefined as specified in the plan).

---

## Module D: Full 81-Combination Grid, Diagonal Path Decomposition, and 2-Way ANOVA

Across all `81` cells (`3` target `241` shifts x `27` training tuples; full table in [summary.txt](summary.txt) under `D_GRID81`): `50` cells have `Gain > 0`, `31` have `Gain <= 0`, `40` reach `Gain >= 0.005`, range `-0.025173` to `+0.033167`, grand mean `+0.004804`, SD `0.019595`, `47/81` beat `H`, `27/81` beat `U`, `54/81` beat `mirror`, and `46/81` have `0` binary conflicts (maximum `2` conflicts anywhere in the grid).

### Exact 2-Step Path Decomposition of `#5368`'s Diagonal Shifts

| Diagonal shift `s` | `Gain(0; 0,0,0)` | `Gain(s; s,s,s)` | Total `diag_delta` | `train_only` (`s_241=0`) | `target_only` (`train=0,0,0`) | `interaction` | Residual |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `-20 s` | `+0.024421` | `+0.009426` | `-0.014995` | `-0.001022` | `-0.011346` | `-0.002626` | `0.000000` |
| **`+20 s`** | **`+0.024421`** | **`-0.019491`** | **`-0.043912`** | **`+0.008217`** | **`-0.035850`** | **`-0.016280`** | **`0.000000`** |

### Exact 2-Way ANOVA Across All 81 Cells (`grand_mean = +0.004804`, `SS_total = 0.03110004`)

| Source of variation | df | Sum of squares | Share of `SS_total` |
| --- | ---: | ---: | ---: |
| Target `241` clock shift (`s_241`) | `2` | `0.02969807` | **`95.4921%`** |
| Training shifts combined (`s_182, s_186, s_259`) | `26` | `0.00040545` | `1.3037%` |
| Training main effect `s_182` (minute minimum) | `2` | `0.00002233` | `0.0718%` |
| Training main effect `s_186` (minute minimum) | `2` | `0.00019265` | `0.6195%` |
| Training main effect `s_259` (minute minimum) | `2` | `0.00005431` | `0.1746%` |
| Training higher-order interactions | `20` | `0.00013616` | `0.4378%` |
| Target `241` x Training interaction | `52` | `0.00099651` | `3.2042%` |
| **Total (`abs_residual = 0.000000`)** | **`80`** | **`0.03110004`** | **`100.0000%`** |

Comparison-group shift inventory (`D_COMP_SHIFT_INVENTORY`, S2648R full-minute minimum depth) confirms substantial training-set window turnover under `+/-20 s` (`182`: `2 / 1 / 2` rows with `0` overlap at `+/-20`; `186`: `16 / 18 / 18` rows with `9` and `10` retained vs `0`; `259`: `17 / 17 / 21` rows with `8` and `12` retained vs `0`). In the 81-grid 2-way ANOVA, the main effect of training shifts across all `27` tuples accounts for `1.3037%` of `SS_total` (reflecting the combined effect of shifted training sets rather than training window turnover as an isolated mechanism), while the target `241` x training interaction accounts for an additional `3.2042%` of `SS_total` and contributes `-0.016280` to `#5368`'s `+20 s` diagonal swing (alongside `train_only = +0.008217` and `target_only = -0.035850`).

---

## Limits, Guardrails, and Credit

- **No shift rescue and no listener claim:** The 81-point grid tests sensitivity to uncalibrated clock displacements. Even though training shifts alone do not flip the nominal `0 s` sign in this grid, the target `241` decomposition reveals why `#5368` remains strictly `unresolved`: at nominal `0 s`, all positive gain comes from a single tag direction (`sw19_241a`: `+0.050542` on `5` windows; `sw19_241b`: `-0.001700` on `6` windows), and a `+20 s` shift flips the entire pair's gain negative via two retained windows whose total per-window contributions (`-0.039276`, combining baseline `C` shifts with an A-depth-anchor direction flip on `sw19_241a` and a `continued -> restart` pause-status flip on `sw19_241b`) overwhelm the remaining windows. Establishing a listener effect requires new synchronized close encounters with verified sound arrivals, both cue classes above support floors, and enough binary direction conflicts.
- **Measurement boundary preserved:** `241` uses minute-start point pressure (`depth_first`, S160W), while `182`, `186`, and `259` use full-minute minimum depths (`least_depth_m`, S2648R).
- **Credits and licensing:** Credit Alec Burslem, Patrick Miller, Saana Isojunno, and the 3S field and acoustic audit teams for [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) (CC BY 4.0, OSF `g698z` v1, extracts from [#3107](../dc-blackfish-audit/extract/README.md) and [#3847](../tagged-course/norway/README.md)), and Paul J. Wensveen and colleagues and the 3S-2019-OPS teams for [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) (article CC BY 4.0; `Supplementary_data.Rdata` link-only at commit `0a36e4c7cccc514bf19796b3ae5f087bda9d4904`, kept outside Git, inertly decoded without R execution; only aggregate statistics are committed).

---

## Offline Single-Threaded Replay

Place the pinned `Supplementary_data.Rdata` (`331,837` bytes, SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`) in an external directory outside Git, export `WHALES_DATA_DIR`, and run from the repository root:

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 NUMEXPR_MAX_THREADS=1 \
  nice -n 10 python3 -I -B experiments/norway-clock-decomp/analyze.py --no-write
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 NUMEXPR_MAX_THREADS=1 \
  nice -n 10 python3 -I -B experiments/norway-clock-decomp/recount.py
```

Expected output:
- `NO_WRITE_CHECK PASS: 0 differences from summary.txt`
- `RECOUNT PASS: verified 212/212 data lines (100.0%, 0 skipped, 0 mismatches)`
