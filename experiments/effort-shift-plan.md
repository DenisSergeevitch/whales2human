# More strokes with less vertical movement?

@SergeyRolich with Codex. Exploratory reuse of [T-179](../theories/failed/repeated-buzz.md)
and [#508](https://github.com/DenisSergeevitch/whales2human/pull/508).
I have seen their movement results and read related PR descriptions,
including #194 and #483, before planning. I have not scored this target.
Repeated feeding attempts on A might mark a patch where B starts active
local search. B's dive phase and shared prey could produce the same pattern.

Use [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) and the exact
TEST cases, X, masks and pair exclusions in repeated_buzz.py at 9fd51e07.
At B's minute boundary (depth ≥100 m, last step ≥10 m in magnitude),
A's last eligible minute ended 60 to <120 seconds earlier. After a marked
buzz start, compare another marked start with explicit zero in that minute.
Require B baseline and finite depths through +2 and finite strokes in
both forecast minutes. Abstain otherwise.

For each two-minute block sum fluken and sum the absolute values of the
two successive depth steps. Score 1 only if strokes strictly rise AND
the depth sum strictly falls in the next block versus the preceding block.
Ties fail. Append both preceding sums and the same indicator for the
preceding block versus minutes −4 to −2 to X. Also score unchanged
predictions where this prior indicator is zero.

Hold each whole pair out in turn, both directions and overnight segments.
Predict the fraction of ones among 40 nearest other-pair rows, Euclidean
distance after training mean and population SD scaling (constant scale 1,
stable ties in input order). Raise by .05 for repeats, lower by .05 for
zero, clip to [0,1]. Score mean baseline minus updated Brier loss per
pair, then average pairs equally. Require ≥20 rows and both cues per pair
or call inconclusive. Retire unless gain ≥.001, positive on ≥3 pairs,
positive after each pair omission from scores and on the prior-zero subset
(equal pairs), and above the 95th percentile of 999 circular shifts of
cue flags within each ordered pair in eligible order (nonzero offsets,
NumPy default_rng seed 508, sorted directions). Report percentile range
of all 256 pair resamples. Recount from source rows with a separate
implementation. No tuning, claim of audibility or new replication.
