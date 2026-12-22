# Do repeated feeding clicks predict backtracking?

T-508 · @SergeyRolich with Codex · [#508](https://github.com/DenisSergeevitch/whales2human/pull/508).
Original [plan at abe3e0b6](https://github.com/SergeyRolich/whales2human/commit/abe3e0b62be2195cd8ea9332c9bcd5c6d7902e75) from [#484](https://github.com/DenisSergeevitch/whales2human/pull/484) by @srindrive.
The following was recorded before scoring and is unchanged for this resubmission.

Exploratory reuse of [T-179](../theories/failed/repeated-buzz.md).
I saw its reversal results, examples, code and related PR titles before planning.
No three-minute scores examined. A whale searching a profitable layer might
double back over a few minutes without reversing immediately. Shared dive
phase and B's existing changes of direction could explain it instead.

Use only [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) at the
T-179 checksum. Reuse its TEST cases and X exactly, both directions per
pair, five complete baseline minutes on each animal. At B's minute boundary
(≥100 m deep, ≥10 m last vertical step), A's latest minute ending 60 to
<120 s earlier has a marked buzz start or explicit zero after a positive
minute. Require B baseline and finite depth through minute +3. No inference
about sound reception, no additional device pairs.

At successive minute boundaries from now through +3, sum upward travel
and downward travel separately. Predict that both reach 10 m. Score the
same indicator over the preceding three minutes to identify ongoing motion.
Append that prior flag to X (both movement histories, earlier buzz activity,
relative depth). Leave each whole deployment pair out, including overnight
and reversed roles. Baseline probability is the fraction positive among
40 nearest training rows by Euclidean distance after training mean and
population SD scaling (constant scale 1, stable input order for ties).
Raise it by .05 for a repeat and lower by .05 for zero, clipping to [0,1].

Require ≥20 rows and both cue states per pair or call inconclusive.
Retire unless equal-pair Brier reduction ≥.001, positive on ≥3/4 pairs,
positive after each pair omission from scores and above 95% of 999
independent circular cue shifts within each ordered pair in eligible
time order (nonzero offsets, NumPy seed 179). Report pair bootstrap
percentile range (all 4^4 draws), and require positive gain among rows
without prior backtracking. Check target counts independently from depths.
Run python3 -I experiments/backtrack.py DATA_DIR --details for every
forecast, including misses. No tuning or fresh confirmation on these dates.
