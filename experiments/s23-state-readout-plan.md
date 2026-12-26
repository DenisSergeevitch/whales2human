# Plan · Do depth and buzz reproduce the published S23 state labels?

Exploratory measurement-validity audit. Owner: `@SeiOkami`; analysis by Codex. [T-2058](https://github.com/DenisSergeevitch/whales2human/pull/2058). This is a partial reconstruction of the published state readout, not a recreation of the paper's complete state model.

## Question and closest work

[Isojunno et al. (2016)](https://doi.org/10.1890/15-0040) report a lowest-DIC model with a depth random walk, echolocation probability that includes regular and buzz clicks, and the pitch–vertical-speed relationship. ODBA was analyzed as a separate response normalized by whale; the methods do not identify it as an input to this state label. The released S23 minute table does not include pitch or the regular-click probability, and its `buzz` indicator captures only the presence of at least one foraging buzz in a minute. This audit asks whether the *available partial proxies* (depth movement and buzz presence) can predict the published categorical `state` labels better than carrying the previous label forward. It cannot establish that labels are circular, recover exact model states, or test an exposure response.

Closest work is [T-89](../theories/failed/positive-control.md), which applied an onset-based listener design to published buzz cessation and state change (1/31 exposure starts scored), and [T-1417](../theories/failed/continuous-pos-control.md), which forecast minute-level buzz from prior buzz and depth kinematics. T-1417's S23 O/E was 0.7407 and its frozen pooled positive-control gate failed. Neither compared the published state label against its available assignment features. Slot 75 tests exposure-triggered state-change risk; this is label reconstruction with no exposure timing. The three simultaneous sw05_199 tags remain a shared experimental context and are not independent biological replications.

## Input and fixed sample

Use only the CC0 Isojunno et al. S23 `spermwhale_sonar_state_series.csv` (Dryad DOI `10.5061/dryad.241m4`, Zenodo record 5014421), SHA-256 `a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797`. The staged copy is read-only and matches this digest. No raw rows will be published.

The target is `state` as an integer category. First exclude any row whose `experiment` label, after trimming and case-folding, starts with `post`. Do not use the remaining experiment labels as predictors or strata. Include a row only when current and immediately prior rows for that tag differ by 60 ± 1 second (the CSV stores elapsed seconds as floating point), both states are in the published 1–6 code set, both depths are finite, and both buzz values are 0 or 1. Use this identical denominator for both methods. Exclude record starts, gaps, and missing values; do not bridge them. Exposure flags, ODBA and `state_prob` are ignored. The unit for summaries is a tag; report all 12 tags separately and their unweighted macro-average. Do not use tags or minutes as independent encounters for population inference.

## Frozen comparison

For each held-out tag, fit on all eligible rows from the other tags only. The partial-proxy classifier is a nearest-centroid classifier over the six state codes. Its fixed features are current depth in metres, depth change over the preceding minute in metres (current minus previous depth), and current-minute buzz presence. Within each training fold, center and scale depth and depth-change by their training means and population standard deviations; if a standard deviation is zero, use 1. Leave buzz as 0/1. For each state code represented in training, calculate its feature centroid and predict the code with minimum unweighted Euclidean distance; break exact distance ties by the lower code. A test code absent from training cannot be predicted and is counted wrong. No tuning, feature selection, or state-probability input is allowed.

The comparator predicts the previous row's `state` unchanged. Score both on precisely the same held-out rows using per-tag accuracy, macro-averaged accuracy, and the paired per-tag accuracy difference (classifier minus persistence). Report the confusion matrix, eligible row count and both accuracies for each tag, with the `sw05_199a/b/c` rows visibly identified as one shared experimental context.

## Decision and limits

The partial proxies count as a useful reproduction signal only if macro accuracy exceeds persistence by at least 0.10 and the classifier beats persistence on at least 8 of 12 tags. Otherwise the test fails this prespecified practical threshold; if fewer than 10 tags have any eligible row or any fold's missing class prevents comparison on the common denominator, report insufficient coverage instead. The threshold is descriptive and does not confer independent confirmation. Show all per-tag results regardless of verdict. A gain supports only that released depth movement and buzz presence reproduce some variation in the published label. Because regular echolocation, pitch and the paper's complete model are unavailable, a null result cannot rule out reconstruction from the full inputs and a positive result cannot prove label circularity.

## Replay

**Dated clarification before scoring (2026-12-23).** The source uses floating-point elapsed seconds. Interpret consecutive minute rows as an absolute difference from 60 seconds of at most 1 second; a larger difference is a gap. This tolerance is for the minute grid only and does not bridge missing rows.

**Dated implementation correction before corrected scoring (2026-12-23).** Review found the first scorer did not apply the planned post-phase exclusion. Its preliminary output is discarded as an implementation error. The corrected primary scorer and independent checker filter `experiment` labels starting with `post` before constructing adjacent-minute pairs. Features, comparator, threshold and grouping are unchanged; all final counts below use the corrected eligible denominator.

Run the standard-library-only, single-threaded scorer and independent checker from the worktree root:

```sh
python -I experiments/s23_state_readout.py PATH_TO_STAGED_S23_CSV
python -I experiments/s23_state_readout_check.py PATH_TO_STAGED_S23_CSV
```

**Replay note after review, 2026-12-23.** Added the previously omitted second command from the [result page](../theories/failed/s23-state-readout.md). The selection and scoring rules are unchanged.

Both programs verify the pinned SHA-256 before parsing and print the fixed denominator, confusion table, and per-tag and macro comparisons. No outcome score was computed before the first plan commit; the discarded implementation output and correction are documented above.
