# Per-echo geometry, 1-to-1 window assignment, and clustered uncertainty on the Atlantic echo finder

2027-01-02, @antonakulov with Gemini Neon. Exploratory retrospective methods audit of [T-4607](../../discoveries/version-4.md), [#5251](../recheck-atlantic-finder-cutoff/README.md), and [#5447](../found-again/right_line.py). [Frozen plan](plan.md) (`1e7677a413`), [full numerical output](summary.txt), [primary scorer](analyze.py), [independent verifier](recount.py).

**The `#5251` baseline reproduces exactly. Under `#5447` per-echo time-aligned geometry and strict within-window 1-to-1 maximum bipartite matching on the exact same `#5251` out-of-fold cutoffs (`right_1to1`), v4 matched 413 of 736 eligible Atlantic reference whale-minutes versus 284 of 736 for v3 (+17.527 percentage points; 95% UTC date-group cluster interval +10.497 to +26.024 pp; recording cluster interval +10.414 to +25.953 pp).** Match-gain verdict: **MATCH_GAIN_SURVIVES**. Joint `#5251` verdict: **INCONCLUSIVE** (unchanged), because four-microphone backing among adjudicable issued lines depends only on issued lines and judge labels, leaving its lower bound at **-4.024 pp** (-3.970 pp by recording cluster) against the -3.0 pp noninferiority floor.

## 1. Exact `#5251` reproduction and 2x2 factorial decomposition

All 13 pinned input digests, the frozen `plan.md` SHA-256, and `#5447` per-echo integrity checks (0 missing echo sets, 0 pair-count mismatches, 0 median-delay discrepancies > 0.051 ms across all 736 eligible rows) passed. The screened `#5251` cohort retains 115 active recordings across 108 UTC date groups (49 with eligible minutes, 0 cutoff abstentions) after excluding 6 propeller recordings (745 lines, 3 eligible minutes; 0 known missed propellers in scope) and 72 reference rows below 26 ms. The 736 eligible reference rows sit in 429 `(recording, mid)` window centers: 298 single-target centers (298 rows) and 131 multi-target centers (438 rows).

| Cell (736 rows, 429 windows) | v4 hits | v3 hits | v4 - v3 (pp) | UTC date-group 95% CI (primary) | Recording 95% CI | Naive window-center 95% CI (no vote) | Width ratio (win / date) |
| --- | ---: | ---: | ---: | --- | --- | --- | ---: |
| `old_many` (`#5251` baseline) | 333 (45.245%) | 236 (32.065%) | +13.179 | +6.194 to +22.240 | +6.277 to +22.034 | +9.494 to +17.030 | 0.470 |
| `old_1to1` (old geom + 1-to-1) | 327 (44.429%) | 234 (31.793%) | +12.636 | +5.807 to +21.430 | +5.913 to +21.172 | +9.079 to +16.327 | 0.464 |
| `right_many` (`#5447` geom + many) | 423 (57.473%) | 287 (38.995%) | +18.478 | +11.243 to +27.027 | +11.007 to +26.999 | +14.752 to +22.318 | 0.479 |
| **`right_1to1` (primary new cell)** | **413 (56.114%)** | **284 (38.587%)** | **+17.527** | **+10.497 to +26.024** | **+10.414 to +25.953** | +13.932 to +21.330 | 0.476 |

All 10,000 bootstrap draws were valid (`inv = 0`) across every primary interval. Paired decomposition on the identical 10,000 UTC date-group draws separates the two methodological changes:

| Effect decomposition | v4 change (rows) | v3 change (rows) | Gain change (pp) | UTC date-group 95% CI |
| --- | ---: | ---: | ---: | --- |
| `#5447` geometry transfer under many-to-one (`right_many - old_many`) | +90 | +51 | +5.299 | +1.940 to +8.255 |
| `#5447` geometry transfer under 1-to-1 (`right_1to1 - old_1to1`) | +86 | +50 | +4.891 | +1.848 to +7.747 |
| 1-to-1 constraint under old geometry (`old_1to1 - old_many`) | -6 | -2 | -0.543 | -1.284 to +0.000 |
| 1-to-1 constraint under `#5447` geometry (`right_1to1 - right_many`) | -10 | -3 | -0.951 | -1.680 to -0.184 |
| Combined change (`right_1to1 - old_many`) | +80 | +48 | +4.348 | +1.189 to +7.293 |

Forbidding within-window line reuse trims v4's apparent gain by -0.543 pp under old geometry (-6 v4 rows vs -2 v3 rows, far smaller than the prior deterministic worst-case bound of 29 rows per finder) and by -0.951 pp under `#5447` geometry (-10 v4 rows vs -3 v3 rows, 95% date CI strictly negative at -1.680 to -0.184 pp). That penalty is real and statistically detectable, but modest next to the +4.891 to +5.299 pp net gain unlocked when per-echo timing stops penalizing sloped echo tracks.

Four-microphone backing among adjudicable issued lines is invariant to matching geometry and 1-to-1 assignment: **1,003/1,410 (71.135%)** for v4 vs **561/791 (70.923%)** for v3, difference **+0.212 pp** (UTC date-group 95% CI **-4.024 to +4.365 pp**, recording 95% CI **-3.970 to +4.083 pp**; unadjudicable issued lines: 768 v4, 287 v3).

## 2. Single-target vs multi-target windows and assignment ambiguity

Splitting the 429 window centers by eligible reference-target multiplicity reveals a sharp contrast between single-target windows and concurrent multi-target windows (a single eligible reference row does not prove a physically isolated lone whale, only that one tracked whale met the four-microphone reference criteria in that minute):

| Stratum and cell | Windows / rows | v4 hits | v3 hits | v4 - v3 (pp) | UTC date-group 95% CI | Recording 95% CI | Naive window 95% CI (no vote) |
| --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| Single-target, `old_many` (= `old_1to1`) | 298 / 298 | 189 (63.423%) | 113 (37.919%) | +25.503 | +15.068 to +35.838 | +14.870 to +35.688 | +19.463 to +31.544 |
| Single-target, `right_many` (= `right_1to1`) | 298 / 298 | 212 (71.141%) | 126 (42.282%) | +28.859 | +18.771 to +39.483 | +18.586 to +39.358 | +22.819 to +34.899 |
| Multi-target, `old_many` | 131 / 438 | 144 (32.877%) | 123 (28.082%) | +4.795 | -2.575 to +13.713 | -2.660 to +13.409 | +0.477 to +9.246 |
| Multi-target, `old_1to1` | 131 / 438 | 138 (31.507%) | 121 (27.626%) | +3.881 | -3.140 to +12.131 | -3.295 to +11.861 | +0.000 to +8.009 |
| Multi-target, `right_many` | 131 / 438 | 211 (48.174%) | 161 (36.758%) | +11.416 | +1.587 to +20.818 | +1.273 to +20.617 | +7.073 to +15.862 |
| Multi-target, `right_1to1` | 131 / 438 | 201 (45.890%) | 158 (36.073%) | +9.817 | +0.790 to +18.571 | +0.515 to +18.303 | +5.721 to +14.027 |

- In **single-target windows**, v4 holds a large, unambiguous +28.859 pp advantage under `right_1to1` (+29.195 pp after `+40 ms` shift subtraction, date CI +19.173 to +39.837 pp), with zero 1-to-1 loss by construction.
- In **multi-target windows** (59.5% of all 736 reference rows), `old_many` and `old_1to1` both have date-group CIs straddling zero (while naive window bootstrap on `old_many` falsely excluded zero at +0.477 to +9.246 pp). Under `right_1to1`, the raw multi-target gain clears zero (+9.817 pp, date CI +0.790 to +18.571 pp), **but** subtracting `+40 ms` shifts pulls its date-group CI across zero (+8.904 pp, **-0.388 to +17.849 pp**; symmetric `+/-40 ms` +8.676 pp, **-0.136 to +17.119 pp**), and removing the dominant date `2019-06-16` also pulls its date-group CI across zero (+10.256 pp, **-0.429 to +19.933 pp**). Across exact multiplicities under `right_1to1`, v4 leads at `k = 1` (+28.859 pp, 298 rows), `k = 2` (+19.444 pp, 54 windows / 108 rows), and `k >= 4` (+10.163 pp, 49 windows / 246 rows), but trails v3 at `k = 3` (25/84 vs 28/84, -3.571 pp, 28 windows).

Exact unweighted bipartite ambiguity counts (across all 429 windows; single-target = 298, multi-target = 131):

| Geometry and finder | Hit windows (`nu >= 1`) | Loss windows / rows | Shared-line multi windows | Multiple unweighted max matchings (all: single + multi) | Target-subset ambiguous windows | Min-residual tied windows (`<= 1e-9 ms`) | Target rows: forced hit / ambiguous / forced miss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `old`, v4 | 264 | 6 / 6 | 7 | 11 (4 + 7) | 6 | 0 | 321 / 12 / 403 |
| `old`, v3 | 184 | 2 / 2 | 5 | 56 (25 + 31) | 2 | 4 | 232 / 4 / 500 |
| `right`, v4 | 306 | 10 / 10 | 11 | 20 (8 + 12) | 10 | 0 | 403 / 20 / 313 |
| `right`, v3 | 219 | 3 / 3 | 6 | 87 (34 + 53) | 3 | 4 | 281 / 6 / 449 |

Two distinct mechanisms drive assignment ambiguity:
1. **Target-subset ambiguity (competing whales in one window):** Under `right` geometry, v4 has 10 multi-target windows (containing 40 reference rows in total, of which 20 rows are specifically ambiguous targets while the other 20 are forced hits or forced misses) where unweighted 1-to-1 maximum cardinality cannot even decide which reference whale receives credit (vs 3 windows containing 10 total rows, of which 6 are ambiguous target rows, for v3). While `nu(G_W)` and all aggregate hit rates are completely invariant to tie-breaking, individual whale attribution inside those windows is not determined by the `< 4 ms` gate alone. (Implementation note on [plan.md](plan.md): under the residual orientation `M` as `U -> V` and `E \ M` as `V -> U` stated there, alternating reachability from unmatched targets `U_free` to matched targets `U(M)` traverses the reverse direction, `U -> V` along `E \ M` and `V -> U` along `M`, which is what [recount.py](recount.py) implements.)
2. **Line-grid multiplicity (why v3 has 87 ambiguous-matching windows vs 20 for v4):** Inspection of the locked line timestamps shows that v4 emits lines exclusively on the 30 s grid (`mid % 30 == 0`), whereas v3 emits lines on a 5 s grid (`mid % 30 in {0, 5, 10, 15, 20, 25}`). Consequently, multiple adjacent v3 lines regularly fall within `+/-20 s` of a single target, producing 87 windows with multiple equally good unweighted maximum matchings and 4 single-target windows with exact minimum-residual ties (zero-slope v3 lines at identical delay across adjacent timestamps).

## 3. Delay-shift controls (`+/-40 ms`) and dominant-date (`2019-06-16`) refit

| Cell | `+40 ms` hits (v4 vs v3) | `-40 ms` hits (v4 vs v3) | Net `0 - (+40 ms)` gain (pp) | Net `+40 ms` date 95% CI | Net `0 - mean(+/-40 ms)` (pp) | Net sym date 95% CI |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| `old_many` | 35 vs 28 (+0.951 pp) | 20 vs 14 (+0.815 pp) | +12.228 | +5.384 to +21.482 | +12.296 | +5.373 to +21.461 |
| `old_1to1` | 35 vs 28 (+0.951 pp) | 20 vs 14 (+0.815 pp) | +11.685 | +4.950 to +20.638 | +11.753 | +4.963 to +20.699 |
| `right_many` | 22 vs 19 (+0.408 pp) | 15 vs 8 (+0.951 pp) | +18.071 | +10.751 to +26.841 | +17.799 | +10.596 to +26.441 |
| **`right_1to1`** | **22 vs 19 (+0.408 pp)** | **15 vs 8 (+0.951 pp)** | **+17.120** | **+10.000 to +25.793** | **+16.848** | **+9.852 to +25.317** |

The `#5447` echo-time rule simultaneously increases unshifted reference matches and **reduces** shifted chance hits (`+40 ms`: 35 to 22 for v4, 28 to 19 for v3; `-40 ms`: 20 to 15 for v4, 14 to 8 for v3). At `+/-40 ms`, 1-to-1 matching changes zero chance hits (identical counts for `many` and `1to1`).

Removing the dominant UTC date group **`20190616`** (87 reference rows, all residing in 16 multi-target windows) and strictly refitting all out-of-fold v4 cutoffs on the remaining 107 UTC date groups (48 with minutes, 114 active recordings, 0 abstentions, 649 rows, 413 windows: 298 single-target + 115 multi-target) **increases** the overall gain across all four cells:

- `old_many`: 290/649 vs 194/649, **+14.792 pp** (date CI +7.066 to +24.165 pp; reproduces `#5251` exactly).
- `old_1to1`: 286/649 vs 193/649, **+14.330 pp** (date CI +6.814 to +23.256 pp; `+40 ms` net +13.405 pp).
- `right_many`: 365/649 vs 238/649, **+19.569 pp** (date CI +11.392 to +28.853 pp; `+40 ms` net +19.260 pp).
- **`right_1to1`**: 358/649 vs 236/649, **+18.798 pp** (date CI **+10.897 to +27.954 pp**, rec CI **+10.811 to +27.788 pp**; `+40 ms` net **+18.490 pp**, date CI **+10.460 to +27.663 pp**; 1-to-1 losses: 7 v4 rows, 2 v3 rows).
- Backing without `20190616`: 956/1,344 vs 520/734, **+0.286 pp** (date CI **-4.158 to +4.526 pp**, rec CI **-4.204 to +4.401 pp**).

## 4. Overlapping 30-second windows, disjoint parity subgrids, and cluster uncertainty

Because minute windows span `(mid - 30, mid + 30)` in 30 s steps, adjacent windows share 30 s of echoes. Cross-window line reuse behaves asymmetrically between the two finders due to their line-center grids:
- **v4 (`mid % 30 == 0`):** **0.000%** cross-window line reuse (0 of 423 lines under `right_many`; 0 of 413 under `right_1to1`), because no 30 s grid line lies within `20 s` of two different 30 s window centers.
- **v3 (`5 s` grid):** **34.098%** cross-window line reuse under `right_many` (104 of 305 hitting lines match targets in `>= 2` window centers) and **22.944%** under `right_1to1` (53 of 231 canonical matched lines; 21.739% / 15.271% under `old`).

Splitting the 429 centers into two strictly non-overlapping 60-second parity subgrids reduces cross-window line reuse to **0** for both finders and eliminates all echo overlap:
- **Odd parity (`mid % 60 == 30`, 218 windows / 370 rows):** `right_1to1` gives 212/370 (57.297%) vs 140/370 (37.838%), gain **+19.459 pp** (date CI **+11.444 to +29.083 pp**, rec CI **+11.175 to +29.242 pp**).
- **Even parity (`mid % 60 == 0`, 211 windows / 366 rows):** `right_1to1` gives 201/366 (54.918%) vs 144/366 (39.344%), gain **+15.574 pp** (date CI **+8.851 to +23.644 pp**, rec CI **+8.685 to +23.368 pp**).

Comparing uncertainty estimators confirms why overlapping windows must not receive independent votes: recording-level cluster CIs closely match UTC date-group cluster CIs (width ratios **0.977 to 1.013** across all four cells), whereas naive window-center resampling contracts CI widths to **46.4% to 47.9%** of the date-group cluster width (`+13.932 to +21.330 pp` vs `+10.497 to +26.024 pp` on `right_1to1`) and reverses zero-inclusion in multi-target `old_many`.

## 5. Secondary context (unscreened, pooled, and per-deployment)

- **Unscreened date-held (no propeller exclusion, 739 rows, 113 date groups, 120 recordings):** `old_many` 330/739 vs 239/739 (+12.314 pp), `right_many` 416/739 vs 290/739 (+17.050 pp), `right_1to1` **406/739 vs 287/739 (+16.103 pp, date CI +8.834 to +25.038 pp)**; backing 1,147/1,697 vs 771/1,141 (+0.018 pp, date CI -5.836 to +7.090 pp).
- **Screened pooled calibration (736 rows, no vote):** `right_many` 424/736 vs 287/736 (+18.614 pp), `right_1to1` 414/736 vs 284/736 (+17.663 pp); backing 1,004/1,414 vs 561/791 (+0.081 pp).
- **Per-deployment (`right_1to1` vs `old_many`):** v4 leads v3 at 7 of 8 deployments (`BLE2018-384` +15.033 pp on 459 rows, `BLE2019-705` +40.541 pp on 74, `WIL2018-504` +24.000 pp on 75, `VAC2018-510` +17.143 pp on 35, `VAC2019-510` +38.462 pp on 13, `HAT2018-501` +22.222 pp on 9, `HAT2019-378` +100.000 pp on 5) and trails at `SAV2018-509` (15/66 vs 21/66, -9.091 pp, improved from -13.636 pp under `old_many`). All 10 v4 1-to-1 loss rows occur at `BLE2018-384` (8) and `WIL2018-504` (2), and all 3 v3 loss rows at `BLE2018-384` (2) and `WIL2018-504` (1).

## 6. Honest limits of inference

1. **Formal 1-to-1 assignment does not prove whale identity.** Even when a single candidate line uniquely matches a single reference whale under `< 4 ms`, single-hydrophone delay lines carry no direction of arrival and can still align with a different whale at a coincident delay or an unflagged periodic source.
2. **Matching rules cannot repair the four-microphone backing miss.** Changing how reference minutes are matched leaves issued lines and four-microphone labels untouched; the backing lower bound remains -4.024 pp against the -3.0 pp allowance, so the overall `#5251` joint verdict remains **INCONCLUSIVE**.
3. **Exploratory retrospective audit on reused dates.** Every recording comes from the already-examined T-4607 Atlantic voting sample; the primary bootstrap conditions on the fitted out-of-fold cutoffs and does not account for recurring individuals across dates. Confirming an advantage requires freezing one v4 cutoff before opening independent four-microphone recordings.

## Replay and independent verification

Run from the repository root with Python 3.11+ standard library only (no downloads; reads pinned Git blobs or optional files under `--data-dir` / `$WHALES_DATA_DIR`):

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 NUMEXPR_MAX_THREADS=1
nice -n 10 python3 -I -B experiments/atlantic-echo-assign/analyze.py --self-test
nice -n 10 python3 -I -B experiments/atlantic-echo-assign/analyze.py --no-write
nice -n 10 python3 -I -B experiments/atlantic-echo-assign/recount.py --self-test
nice -n 10 python3 -I -B experiments/atlantic-echo-assign/recount.py
```

[analyze.py](analyze.py) and [recount.py](recount.py) are two independent implementations with zero shared imports. [analyze.py](analyze.py) uses descending cross-product cutoff sweeps, Hopcroft-Karp maximum bipartite matching, direct `G \ {e}` / `G - u` deletion ambiguity checks, and Bellman-Ford min-cost max-flow with exact SPFA-bounded branch-and-bound canonical tie resolution. [recount.py](recount.py) runs its own independent synthetic self-test suite (including the residual-tie counterexample) and independently recomputes all 166 lines of [summary.txt](summary.txt) using Union-Find midnight grouping, `fractions.Fraction` ascending cutoff scans, Kuhn DFS certified on every window by Konig's minimum vertex cover theorem (`|M| == |MVC|`), Dulmage-Mendelsohn alternating-graph BFS + Tarjan SCC cycle detection, and the Hungarian algorithm with Murty disjoint-subspace partitioning for exact residual-tie resolution, achieving 100% coverage with 0 skips and 0 mismatches.

**Audit implementation note:** The initial implementation parsed each CSV immediately after verifying that file's SHA-256 and computed all four 2x2 cells before checking the `#5251` baseline reproduction gate. Following independent code audit, both scripts were tightened (without altering inputs, frozen [plan.md](plan.md), or any numerical output in [summary.txt](summary.txt)) so that all 13 input SHA-256 digests and `plan.md` are verified before parsing any CSV row, the `#5447` echo-integrity and exact `#5251` `old_many` baseline gates execute and fail closed before scoring any new cell, and minimum-residual tie resolution enforces the full-matching residual budget strictly.
