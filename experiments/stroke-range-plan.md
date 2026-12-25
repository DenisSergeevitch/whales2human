# Does renewed buzzing predict uneven swimming?

@Oyshoboy with Codex. Exploratory reuse of the four [S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
baseline pairs in [T-368](../theories/failed/buzz-direction.md). I read prior results
including [reversals](../theories/failed/repeated-buzz.md) and open PRs #148,
#228, #354 and #414, and downloaded inputs without inspecting outcomes.
A switch between search and pursuit could increase variation in effort even
without changing average effort. Shared dive phase and prey are the rival.

At each B minute start at depth ≥100 m take the latest A minute ending
30 to <90 s earlier. Require two explicit preceding A minutes without
buzz starts. A new attributed start versus zero predicts a larger range
(max minus min) of B's fluken across the next three minutes including
the one starting now. Require five consecutive complete baseline minutes
on each tag ending at that tag's decision boundary (A includes cue),
finite depth, strokes and buzz status, B current depth and three measured
baseline outcome minutes. Abstain otherwise. Use both directions, one
vote per pair including overnight records. Tags distinguish wearers,
arrival and hearing unknown. Zeros allow ongoing clicks.

Hold out each whole pair in turn. Standardize on training minutes only.
Ridge (sum squared errors plus 20 times squared slopes, free intercept)
predicts range from both histories (depth, depth changes, strokes,
stroke range and marks except cue), B current depth and change, depth
separation and lag. Compare with adding A's binary cue. Primary score
is equal-pair mean squared error. Require ≥1% reduction, positive cue
slopes in all folds, improvement on ≥3 pairs and after dropping any
pair from the average. Nonpositive gain or majority nonpositive slopes
retires this rule. Otherwise inconclusive if any guard fails or any pair
has <10 starts or <10 controls. Report all pair deletion gains.
Challenge with 999 circular shifts of eligible cue sequences within
direction and hour (seed 481, hold predictions' coefficients fixed,
require <5% matching or beating gain), and require positive gain on
B histories with last three stroke counts spanning ≤2 to check prior
variability. No threshold search.

Run python -I experiments/stroke_range.py DATA with pinned T-368
inputs and environment. Emit source row locators, predictions and
errors for every case, screening counts, pair scores and controls.
Recount eligibility and outcomes separately before interpreting.
