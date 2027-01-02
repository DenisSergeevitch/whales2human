# Atlantic echo finder under per-echo geometry, 1-to-1 window assignment, and clustered uncertainty

2027-01-02, @antonakulov with Gemini Neon. Exploratory retrospective methods audit of [T-4607](../../discoveries/version-4.md), [#5251](../recheck-atlantic-finder-cutoff/README.md), and [#5447](../found-again/right_line.py).

## Question and scope

[T-4607](../../discoveries/version-4.md) compared the locked single-hydrophone echo finders v3 (`old`) and v4 (`new`) on US Atlantic bottom-lander recordings. Two subsequent method revisions were never combined on the same cohort and cutoffs:

1. [#5251](../recheck-atlantic-finder-cutoff/plan.md) screened six propeller-contaminated recordings using [#5228](../../tools/whale-minutes.md#some-are-the-propeller-of-a-ship), grouped UTC dates bridged across midnight ([midnight note](../recheck-atlantic-finder-cutoff/methods-note.md)), and chose each held-date v4 score cutoff out-of-fold on the remaining UTC date groups. Using the original midpoint-delay rule, v4 matched 333 of 736 eligible reference whale-minutes and v3 matched 236 (+13.179 percentage points, 95% UTC date-group interval +6.194 to +22.240 pp), while four-microphone backing among adjudicable issued lines changed by +0.212 pp (-4.024 to +4.365 pp, below the -3.0 pp noninferiority floor; joint verdict INCONCLUSIVE).
2. [#5447](../found-again/right_line.py) replaced the midpoint-median rule with a per-echo time-aligned rule that compares each candidate line against each known echo of the reference whale at that echo's own timestamp. Its published 427/739 vs 290/739 totals used the unscreened Atlantic voting cohort without the `#5251` out-of-fold cutoffs; [discoveries/version-4.md](../../discoveries/version-4.md) explicitly notes that `#5251` had not been recounted under the `#5447` rule.

In both `#5251` and `#5447`, matching is many-to-one within each minute window: a single issued candidate line may simultaneously satisfy the `< 4 ms` gate for two or more reference whales in the same `(recording, mid)` window center. In addition, reference minute centers advance in 30 s steps over 60 s windows, so neighboring windows share 30 s of echoes and can share candidate lines within `+/-20 s`.

**What was already known before this plan (not the new question):**
- The exact `#5251` cohort structure and baseline counts: 6 propeller-excluded recordings (745 lines, 3 eligible minutes), 115 active recordings in 108 UTC date groups (49 with eligible minutes), 736 eligible reference whale-minutes distributed across 429 `(recording, mid)` window centers (298 single-target centers and 131 multi-target centers), 333/736 vs 236/736 old-rule hits, and 1,003/1,410 vs 561/791 four-microphone backing.
- A prior deterministic packing check on the 736 stored reference delays showed that under the old scalar midpoint rule (`< 4 ms` around one projected delay per line at `mid`), targets separated by at least 8 ms cannot share a line, capping the total old-rule loss from forbidding line reuse at `<= 29` reference rows per finder (leaving at least 68 of the 97 extra v4 hits in aggregate under the old rule). That deterministic bound is NOT the scientific question here: it says nothing about `#5447` echo-time geometry (where co-occurring whales have distinct click times and line slopes break the scalar 8 ms separation argument), does not quantify actual losses or assignment ambiguity in multi-target windows, does not test `+/-40 ms` shifted null controls or honest out-of-fold refitting after removing the dominant date, and does not compare cluster-level vs naive window-level uncertainty across overlapping 30 s windows.

**Exploratory audit boundaries (fixed before scoring):**
- All recordings are reused from the published T-4607 Atlantic voting sample. This is an exploratory retrospective methods audit on already-examined dates; no new encounters are opened and no confirmation claim is made.
- Even a unique formal 1-to-1 maximum bipartite matching within a minute does **not** prove individual whale identity; a single-hydrophone line can still match a different whale at a coincident delay or an unflagged non-whale source.
- Changing how reference hits are counted does **not** change which lines are issued or how the four-microphone judge labels them. Therefore, the four-microphone backing noninferiority miss (-4.024 pp lower bound vs -3.0 pp allowance) cannot be repaired by this audit, and the joint `#5251` verdict remains structurally bounded against a positive advantage claim.
- No audio is downloaded or reprocessed, no detector is rerun, and no thresholds are tuned to outcomes.

## Pinned inputs and data-directory support

All 13 source tables are compressed CSVs already tracked in this repository at three pinned Git commits. Both `analyze.py` and `recount.py` verify the frozen SHA-256 of this `plan.md` and the exact compressed-byte SHA-256 of every file below before parsing any row. If `--data-dir` is passed or the `WHALES_DATA_DIR` environment variable is set and non-empty, the loader checks `<data_dir>/<repo_relative_path>` first; if that file exists on disk, it reads those bytes and enforces the exact SHA-256 below (stopping immediately on any mismatch). Otherwise it reads the exact pinned Git blob via `git show <revision>:<repo_relative_path>` and enforces the same SHA-256. No network access or external downloads are used.

Git revision `39df4cc25ff3271bc66df2bb73a8aa34e459c36d` (T-4607 Atlantic manifests and locked outputs):

```text
87e3da75d98a6120822bfc7261c9c2a835ed2cfae36d30e6de1efd90286d59c7  experiments/echo-version-4/new/atlantic-recordings.csv.gz
aa39845b2d9bb64c69499dbe6371f8cc0390a332ff7be3811f33c1dab6e0946e  experiments/echo-version-4/new/atlantic-lines.csv.gz
a8be314235e68e11cd5f34cf0e61b6a01df3ae06868d4f4d7ed9f37ee0315677  experiments/echo-version-4/new/atlantic-minutes.csv.gz
```

Git revision `dfb6265327f568eb399cbf8bfa17026538b8e67e` (`#5228` propeller tracks and beat powers):

```text
8a762ec685005ed0146476366aed58b6a46c82ca8ecd444de815834919d24421  experiments/whale-minutes/beats.csv.gz
f06cf36c66e800dc89687bea73bab281bc5138633b2089e8c46201f1222369a4  experiments/whale-minutes/whales/BLE2018-384.csv.gz
db316cbfee1c328bfce056ba338da943fc9de7219ef532c56378b2973bc53f6e  experiments/whale-minutes/whales/BLE2019-705.csv.gz
b6d4bee424e63963bf634969441f0b8d214932bab09ec1f2b853aa3cb6149144  experiments/whale-minutes/whales/SAV2018-509.csv.gz
2fd3e6686ee714caf626612f03eb74e6cd36145f9bf3ba56c386a9d6fd89e08e  experiments/whale-minutes/whales/WIL2018-504.csv.gz
aede0fa88516a820216e7320afe9b4da544963369005088c8a5f470f5e501df2  experiments/whale-minutes/whales/HAT2018-501.csv.gz
34d1083141bbbffe3aaec9f6c2d71eaf6b3d31c0831727046dc20b77c20ca26e  experiments/whale-minutes/whales/HAT2019-378.csv.gz
ac5cba2e7f6eb325f0e575dac3292d7610b33b7f6fa24ccbc338931c74e87265  experiments/whale-minutes/whales/VAC2018-510.csv.gz
cd95f24a0752de8038da8c0f8510142795dbfb87f378fc33aa6e4365a87ab0b0  experiments/whale-minutes/whales/VAC2019-510.csv.gz
```

Git revision `feb91e420427298c3be07da54c60c8229f620afa` (`#5447` four-microphone per-echo times and delays):

```text
34b518d331c0ade3dbd758f18ce9f0645bdc48043bb11d1172af3ba2fa270fd0  experiments/found-again/version4.csv.gz
```

## Exact `#5251` cohort, screening, and cutoff rules (copied in full)

Follow [the `#5251` plan](../recheck-atlantic-finder-cutoff/plan.md), [midnight note](../recheck-atlantic-finder-cutoff/methods-note.md), and [scorer](../recheck-atlantic-finder-cutoff/check.py) verbatim for cohort construction, screening, and out-of-fold calibration:

1. **Voting deployments (8):** `BLE2018-384`, `BLE2019-705`, `SAV2018-509`, `WIL2018-504`, `HAT2018-501`, `HAT2019-378`, `VAC2018-510`, `VAC2019-510`.
2. **Manifest validation and UTC date grouping:** Split each `recording` key on the last `_` into `(recorder, YYYYMMDDThhmmssZ)`. Require unique manifest keys, valid UTC timestamps, finite `seconds > 0`, and every line/minute `recording` key present in the manifest. Restrict to the 8 voting deployments and omit manifest rows with nonempty `error` (expect 0). For every non-error voting recording, form the half-open interval `[start, start + seconds)` and collect all UTC calendar dates touched strictly before the right endpoint. Transitively merge any two UTC dates touched by the same recording across all 8 voting deployments before applying any propeller or dominant-date exclusions, and label each component by its earliest `YYYYMMDD` date (expect midnight links `20190425/20190426` and `20200707/20200708`).
3. **Propeller screen (`#5228`):** For each of the 8 voting recorders, join `whales/<recorder>.csv.gz` and `beats.csv.gz` (filtered to `recorder == <recorder>`) on `(recording, whale)` requiring exact one-to-one key equality. Exclude the whole recording `<recorder>_<recording>` from both calibration and evaluation if any track in that recording has `uneven >= 8.0` and `power >= 6.0` (expect 6 excluded recordings: `BLE2019-705_20191215T135956Z`, `BLE2019-705_20200727T173958Z`, `SAV2018-509_20190821T080141Z`, `VAC2019-510_20200222T230101Z`, `VAC2019-510_20200223T000101Z`, `WIL2018-504_20190622T123454Z`; 745 lines, 3 eligible minutes). Also verify that the two known missed propeller keys (`VAC2019-510_20200308T180101Z`, `VAC2019-510_20200308T182101Z`) have 0 matches in the voting manifest.
4. **Eligible lines and reference whale-minutes:**
   - Candidate lines: keep rows of `atlantic-lines.csv.gz` from non-excluded voting recordings with `finder in {"old", "new"}`, retaining each row's 1-based CSV row number (`line_id`, header = row 1, first data row = row 2) as its unique vertex identifier. Parse finite `mid`, `ms`, `way`, `score` and integer `answer, side in {-1, 0, 1}`. Define `backed = 1` if `1 in (answer, side)`, `backed = 0` if neither is `1` and `0 in (answer, side)` (adjudicable unbacked), and `backed = -1` if both are `-1` (unadjudicable).
   - Reference whale-minutes: keep rows of `atlantic-minutes.csv.gz` from non-excluded voting recordings with finite `ms >= 26.0` (expect 736 eligible rows, 72 below 26 ms dropped), retaining each row's 1-based CSV row number (`minute_id`, header = row 1). Validate that `(recording, whale, mid)` is unique across all minute rows and that every `mid` is an integer multiple of 30 s.
   - Per-echo integrity gate (`#5447`): for every eligible reference row `(recording, whale, mid, ms, pairs)`, collect all echoes `(t_i, g_i)` in `version4.csv.gz` for `(recording, whale)` with `abs(t_i - mid) < 30.0` (strict inequality). Require `len(echoes) > 0`, `len(echoes) == int(pairs)`, and `abs(median(g_i) - ms) <= 0.051` ms on 100% of eligible rows. Any failure stops the run as INCONCLUSIVE.
   - Active cohort: recordings in the non-excluded voting set that have at least one eligible line or at least one eligible reference minute (expect 115 active recordings, 108 UTC date groups, 49 UTC date groups with eligible minutes, 429 distinct `(recording, mid)` window centers: 298 single-target centers with `|U_W| = 1` and 131 multi-target centers with `|U_W| >= 2`).
5. **Out-of-fold v4 cutoff calibration:**
   - For each held UTC date group `d`, form the training pool from all adjudicable lines (`backed in {0, 1}`) in all other active date groups `d' != d` in the active cohort.
   - Require `n_old >= 20` adjudicable v3 training lines; otherwise abstain (`cutoff = None`).
   - Across all distinct numeric `score` values among adjudicable v4 training lines, choose the lowest score `c` such that the adjudicable v4 training lines with `score >= c` have count `n_new >= 20` and satisfy exact integer cross-product noninferiority `good_new * n_old >= good_old * n_new` (complete score ties included). If none qualifies, abstain (`cutoff = None`, v4 issues 0 lines on held date `d`).
   - On held date `d`, all v3 (`old`) lines are issued, and all v4 (`new`) lines with `score >= cutoff` (including unadjudicable lines) are issued.
6. **Baseline reproduction gate (must pass before any new scoring):**
   Under old geometry and many-to-one matching on the screened cohort, reproduce `#5251` exactly: `333/736` v4 vs `236/736` v3 (`+13.179 pp`, primary UTC date-group 95% interval `+6.194 to +22.240 pp`), backing `1,003/1,410` vs `561/791` (`+0.212 pp`, `-4.024 to +4.365 pp`), 0 cutoff abstentions, `both = 196`, `v4_only = 137`, `v3_only = 40`, `neither = 363`, and dominant-date (`20190616`) refit `290/649` vs `194/649` (`+14.792 pp`) with backing `956/1,344` vs `520/734` (`+0.286 pp`). Any discrepancy stops as INCONCLUSIVE.

## Matching geometries, 1-to-1 bipartite assignment, and ambiguity rules

### Two geometries and delay shifts (`delta_ms in {0.0, +40.0, -40.0}`)

Let `L = (line_id, mid_L, ms_L, way_L, score_L)` be an issued line of finder `f in {"old", "new"}` in `recording`, and `T = (minute_id, whale, mid_T, ms_T, echoes_T)` be an eligible reference whale-minute target in the same `recording`, where `echoes_T = [(t_i, g_i)]` are all rows in `version4.csv.gz` for `(recording, whale)` with `abs(t_i - mid_T) < 30.0`.

- Common time gate (both geometries): `abs(mid_T - mid_L) <= 20.0` seconds.
- **Old geometry (`old`, `#5251` midpoint rule):**
  `residual_old(L, T, delta_ms) = abs((ms_L + way_L * (mid_T - mid_L)) - 1.0 - (ms_T + delta_ms))`.
  Edge `(L, T)` exists iff `abs(mid_T - mid_L) <= 20.0` and `residual_old(L, T, delta_ms) < 4.0`.
- **New geometry (`right`, `#5447` per-echo time-aligned rule):**
  For each echo `(t_i, g_i) in echoes_T`, compute `r_i = abs((ms_L + way_L * (t_i - mid_L)) - 1.0 - (g_i + delta_ms))`.
  Sort `r_i` ascending; let `residual_right(L, T, delta_ms)` be the exact sample median (`r[(n - 1) // 2]` for odd `n`, `0.5 * (r[n // 2 - 1] + r[n // 2])` for even `n`).
  Edge `(L, T)` exists iff `abs(mid_T - mid_L) <= 20.0` and `residual_right(L, T, delta_ms) < 4.0`.

### Two assignment modes within each window center `W = (recording, mid_W)`

For fixed finder `f`, geometry `g in {"old", "right"}`, shift `delta_ms`, and window center `W = (recording, mid_W)`, construct the bipartite graph `G_W = (V_W, U_W, E_W)`:
- Left vertices `V_W`: all issued lines `L` of finder `f` in `recording` with `abs(mid_W - mid_L) <= 20.0` (each CSV line row is a distinct vertex identified by `line_id`).
- Right vertices `U_W`: all eligible reference whale-minute targets `T` in `recording` with `mid_T == mid_W`.
- Edges `E_W`: all `(L, T) in V_W x U_W` satisfying `residual_g(L, T, delta_ms) < 4.0`.

1. **Many-to-one (`many`):** Each target `T in U_W` counts as 1 hit iff `deg(T) >= 1`. Window hit count is `hits_many(W) = |{T in U_W : deg(T) >= 1}|`. One issued line may cover multiple targets in `U_W`.
2. **1-to-1 within window (`1to1`, maximum bipartite matching):** An assignment `M subset E_W` matches each line `L in V_W` to at most one target `T in U_W` and each target `T in U_W` to at most one line `L in V_W`. Window hit count is the maximum matching cardinality `hits_1to1(W) = nu(G_W) = max |M|`.
   - **Tie-breaking invariance of all primary scores:** `nu(G_W)` is mathematically unique for every window `W`. Therefore all total hit counts (`sum_W nu(G_W)`), hit rates, `v4 - v3` gains, stratum totals (`single_target` vs `multi_target`), per-date-group totals, per-recording totals, `+/-40 ms` shift counts, and all bootstrap confidence intervals require **zero tie-breaking**.
   - Note that for every single-target window (`|U_W| = 1`), `hits_1to1(W) == hits_many(W)` identically (`0` or `1`). Any loss `hits_many(W) - hits_1to1(W) > 0` occurs exclusively in multi-target windows (`|U_W| >= 2`).

### Exact measurement of assignment ambiguity and tie handling

For every window `W` with `nu(G_W) >= 1`, classify ambiguity under the unweighted `< 4 ms` bipartite graph `G_W` without heuristic approximations:
1. **Multiple equally good maximum matchings (`ambiguous_matching`):** True iff `G_W` admits at least two distinct maximum-cardinality matchings `M_1 != M_2` with `|M_1| = |M_2| = nu(G_W)`.
   - Exact characterization 1 (used in `analyze.py` with Hopcroft-Karp): given a maximum matching `M`, true iff for some edge `e in M`, the graph `G_W \ {e}` still has maximum matching cardinality `nu(G_W)`.
   - Exact characterization 2 (used in `recount.py` with Kuhn DFS + König minimum vertex cover certificate): in the directed residual graph of `M` (matching edges oriented `U -> V`, non-matching edges `V -> U`), true iff there exists either (a) an even alternating path from an unmatched target `U_free` to a matched target `U(M)`, (b) an even alternating path from an unmatched line `V_free` to a matched line `V(M)`, or (c) a directed alternating cycle inside `V(M) union U(M)` (detected by Tarjan SCC of size `>= 2`).
2. **Target-subset ambiguity (`ambiguous_target_set`):** True iff `G_W` admits two maximum-cardinality matchings covering different subsets of targets `U(M_1) != U(M_2)`. (Equivalently, `nu(G_W - u) == nu(G_W)` for some `u in U(M)`, or `u in U(M)` is reachable from `U_free` via alternating paths.) When true, even which specific reference whale-minute rows count as hit is not uniquely determined by unweighted maximum cardinality alone.
3. **Shared-line multi-target windows (`shared_line`):** Multi-target windows (`|U_W| >= 2`) where at least one issued line `L in V_W` has `deg(L) >= 2` (matches at least two targets simultaneously under `< 4 ms`).
4. **Forced vs ambiguous target rows:** Across all 736 eligible target rows, partition into `forced_hit` (covered by every maximum matching of `G_W`, i.e., `nu(G_W - u) < nu(G_W)`), `ambiguous_target` (covered by some but not all maximum matchings), and `forced_miss` (covered by no maximum matching).
5. **Secondary deterministic tie-breaker (for diagnostic per-row Venn tables and residual tie audit only, never used for primary window hit totals):** Among all maximum-cardinality matchings `M` of size `nu(G_W)`, select one minimizing total delay residual `sum_{(L, T) in M} residual_g(L, T, delta_ms)`. Report `min_residual_tied_windows` where a second distinct maximum-cardinality matching achieves total residual within `1e-9 ms` of the minimum. If exact residual ties (`<= 1e-9 ms`) remain, break ties by maximizing `sum_{(L, T) in M} score_L` (tolerance `1e-9`), and finally by the lexicographically smallest sorted tuple of `(minute_id, line_id)` pairs.

## Experimental cells, controls, overlapping-window diagnostics, and uncertainty

### Primary 2x2 factorial comparison (screened `#5251` cohort, 736 reference rows, 429 window centers)

Evaluate all four combinations on the exact same `#5251` out-of-fold issued line sets (`v4` vs `v3`):
- `old_many`: old `#5251` geometry + many-to-one (baseline reproduction).
- `old_1to1`: old `#5251` geometry + within-window 1-to-1 maximum bipartite matching.
- `right_many`: new `#5447` echo-time geometry + many-to-one.
- `right_1to1`: new `#5447` echo-time geometry + within-window 1-to-1 maximum bipartite matching (**primary new cell**).

Report explicit factor decompositions in rows and percentage points (with paired UTC date-group cluster bootstrap 95% intervals):
- Geometry transfer under many-to-one (`right_many - old_many`) and under 1-to-1 (`right_1to1 - old_1to1`);
- 1-to-1 assignment constraint under old geometry (`old_1to1 - old_many`) and under new geometry (`right_1to1 - right_many`);
- Combined shift (`right_1to1 - old_many`).

### Separate reporting by target multiplicity

Report all four cells (`old_many`, `old_1to1`, `right_many`, `right_1to1`), ambiguity metrics, and cluster bootstrap intervals separately for:
- Single-target windows (`|U_W| = 1`, 298 windows, 298 reference rows);
- Multi-target windows (`|U_W| >= 2`, 131 windows, 438 reference rows), plus a descriptive breakdown for `|U_W| = 2`, `|U_W| = 3`, and `|U_W| >= 4`.

### Controls and sensitivity analyses

1. **Delay-shift null controls (`+40 ms` and `-40 ms`):** Evaluate all four cells at `delta_ms = +40.0` and `delta_ms = -40.0` overall and in single-target vs multi-target strata. Report both:
   - `+40 ms` chance-adjusted gain (matching T-4607 / `#5447`): `100 * ((v4_0 - v4_up) - (v3_0 - v3_up)) / N`, and
   - symmetric `+/-40 ms` average chance-adjusted gain: `100 * ((v4_0 - 0.5 * (v4_up + v4_down)) - (v3_0 - 0.5 * (v3_up + v3_down))) / N`.
2. **Dominant UTC date exclusion (`20190616`) with honest out-of-fold refit:** Identify the dominant UTC date group algorithmically as the group with the most eligible reference rows (ties broken by earliest date; verified to be `20190616`). Drop all recordings in that date group and strictly refit every remaining held-date v4 cutoff out-of-fold on the remaining 107 date groups (leaving 48 date groups with minutes, 114 active recordings, 649 eligible reference rows). Re-evaluate all four cells, single- vs multi-target strata, `+/-40 ms` controls, ambiguity metrics, four-microphone backing change, and cluster bootstrap intervals.
3. **Overlapping 30-second-step windows and cross-window line reuse:**
   - Because each minute spans `(mid - 30, mid + 30)` and centers advance by 30 s, neighboring windows overlap by 30 s and a single issued line can match targets in two adjacent window centers. Quantify cross-window line reuse directly (count of distinct issued lines matching at least one target in `>= 2` distinct window centers under `many` and under `1to1` canonical matchings).
   - **Disjoint 60-second parity subgrids (zero echo overlap, zero cross-window line reuse):** Partition the 429 window centers into odd parity (`int(round(mid)) % 60 == 30`, centers at `30, 90, 150, ...`) and even parity (`int(round(mid)) % 60 == 0`, centers at `60, 120, 180, ...`). Within either subgrid, adjacent centers are at least 60 s apart, so both their 60 s echo windows and their `+/-20 s` line neighborhoods are strictly disjoint (0 shared echoes and 0 cross-window line reuse by triangle inequality). Report all four cells and UTC date-group cluster bootstrap 95% intervals on both subgrids separately.
4. **Secondary context (no vote):**
   - Unscreened date-held cohort (no propeller exclusion: 113 UTC date groups, 120 active recordings, 739 reference minutes) across all four cells;
   - Screened pooled calibration (736 reference minutes) across all four cells;
   - Per-deployment hit totals across the 8 voting deployments for `old_many` vs `right_1to1`.

### Uncertainty quantification (cluster bootstrap vs naive window bootstrap)

Adjacent 30 s windows overlap by half their duration and share animals and recordings, so window centers must **not** be treated as independent votes for inference. Compute 95% percentile bootstrap intervals using `B = 10,000` draws with Python `random.Random(4607)` and linear quantile interpolation at `(B_valid - 1) * 0.025` and `(B_valid - 1) * 0.975` (omitting zero-denominator draws for that metric only, reporting invalid draw counts, requiring `<= 500` invalid draws for adequacy), conditional on the fitted out-of-fold cutoffs:

1. **Primary uncertainty: UTC date-group cluster bootstrap.** Resample the `G` active UTC date groups in ascending date-group order with replacement (`G = 108` screened, `107` without `20190616`, `113` unscreened), drawing `G` indices via `rng.randrange(G)` per draw. Evaluate all cells, shifts, strata, parity subgrids, cell differences, and backing rate on the exact same 10,000 draw index vectors so `old_many` and backing intervals match `#5251` identically.
2. **Secondary cluster uncertainty: Recording cluster bootstrap.** Reset `random.Random(4607)` and resample the `R` active recordings in ascending recording-key order with replacement (`R = 115` screened, `114` without `20190616`). Keeps all overlapping 30 s windows within a recording together while breaking cross-recording within-date clustering.
3. **Anti-conservative reference only (no vote): Naive window-center bootstrap.** Reset `random.Random(4607)` and resample the `W` `(recording, mid)` window centers with eligible minutes in ascending `(recording, mid)` order with replacement (`W = 429` overall, `298` single-target, `131` multi-target; and the reduced counts without `20190616`). Shown strictly to quantify how falsely narrow intervals become when overlapping 30 s windows and recording/date clusters are treated as independent observations.

## Verdict rules (frozen before scoring)

Separate the match-gain question from the overall `#5251` joint decision so that neither is conflated with the other:

1. **Adequacy and integrity gate:** Require all 13 input SHA-256 checks, frozen `plan.md` SHA-256 check, `#5447` per-echo integrity checks (0 mismatches), exact `#5251` baseline reproduction gate, at least 20 UTC date groups with reference minutes, 0 cutoff abstentions, and `<= 500` invalid draws on every primary bootstrap interval. If any prerequisite fails, record `MATCH_VERDICT = INCONCLUSIVE` and `JOINT_VERDICT = INCONCLUSIVE`.
2. **Match-gain verdict on `right_1to1` (`MATCH_VERDICT`):**
   - `MATCH_GAIN_SURVIVES` iff ALL four conditions hold on the screened `right_1to1` cell:
     (i) raw hit-rate gain (`v4 - v3`) has primary UTC date-group cluster 95% lower bound `> 0.0 pp`;
     (ii) `+40 ms` chance-adjusted gain has primary UTC date-group cluster 95% lower bound `> 0.0 pp`;
     (iii) raw hit-rate gain has recording-level cluster 95% lower bound `> 0.0 pp`;
     (iv) after removing the dominant UTC date group (`20190616`) and refitting cutoffs out-of-fold, both raw `right_1to1` gain and `+40 ms` chance-adjusted `right_1to1` gain remain `> 0.0 pp`.
   - `MATCH_GAIN_FAILS` iff adequacy passes and either raw `right_1to1` gain or `+40 ms` chance-adjusted `right_1to1` gain has primary UTC date-group cluster 95% upper bound `<= 0.0 pp`.
   - `MATCH_GAIN_MIXED` otherwise.
3. **Joint `#5251` verdict (`JOINT_VERDICT`):**
   - `ADVANTAGE` iff `MATCH_VERDICT == MATCH_GAIN_SURVIVES` AND the four-microphone backing-rate change (`v4 - v3` among adjudicable issued lines) has primary UTC date-group cluster 95% lower bound `> -3.0 pp` AND dominant-date-removed refit backing-rate point change `> -3.0 pp`.
   - `AGAINST_ADVANTAGE` iff adequacy passes and either `MATCH_VERDICT == MATCH_GAIN_FAILS` or the backing-rate primary UTC date-group 95% upper bound is `<= -3.0 pp`.
   - `INCONCLUSIVE` otherwise. (Because the backing-rate lower bound of -4.024 pp is invariant to matching geometry and 1-to-1 assignment, `JOINT_VERDICT` cannot become `ADVANTAGE` here; any `MATCH_GAIN_SURVIVES` outcome yields `JOINT_VERDICT = INCONCLUSIVE`.)

## Implementation and independent verification plan

Two standalone Python 3.11+ standard-library scripts (no third-party dependencies, zero shared imports) will implement this plan after this commit is frozen:

- `analyze.py`: verifies all SHA-256 digests, runs self-tests on synthetic bipartite ambiguity/matching/cutoff cases, reproduces `#5251`, computes all 2x2 cells, ambiguity decompositions, strata, `+/-40 ms` controls, dominant-date refit, disjoint parity subgrids, and all three bootstrap schemes using Hopcroft-Karp maximum bipartite matching, direct `G \ {e}` / `G - u` uniqueness checks, and Bellman-Ford successive-shortest-path min-residual tie-breaking; writes `summary.txt` (and supports `--no-write` to verify 0-byte difference against `summary.txt` without modifying files).
- `recount.py`: shares zero code or imports with `analyze.py`; independently loads and verifies all 13 inputs and `plan.md`, rebuilds midnight grouping via union-find, computes out-of-fold cutoffs using `fractions.Fraction`, solves maximum bipartite matching via Kuhn DFS augmenting paths certified on every window by König's minimum vertex cover theorem (`|M| == |MVC|`), checks ambiguity via Dulmage-Mendelsohn alternating-graph BFS and Tarjan SCC cycle detection, resolves secondary min-residual ties via the Hungarian algorithm, and checks 100% of every line in `summary.txt` with 0 skips and 0 mismatches.
- `results.md`: concise scientific report of all findings, controls, ambiguity counts, and honest limits.

## Credit

Uses NOAA NCEI archived SADEON bottom-lander recordings collected by the University of New Hampshire and JASCO Applied Sciences ([SOURCES.md](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)), locked T-4607 and `#5447` tables by @Tenischev, four-microphone tracking by @abarsegov, calibration and `#5228` propeller screens by @lemonleks, and the `#5251` cross-fitted cutoff design by @SeiOkami. No raw audio or source data rows are redistributed.
