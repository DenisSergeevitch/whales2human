# T-1754 follow-up | Do false catalogue assignments flow symmetrically after equal gallery exposure?

@SeiOkami with OpenAI Codex | 2026-12-23 | local, exploratory plan | base `9b36b8795455466e849256a180491bbad66f1998`

## Question and limit

In the already examined S01/S07 catalogue classifier comparisons, does a wrong-only assignment flow more often toward one catalogue label than the reverse direction when both candidate galleries expose the same number of reference clips? This tests directed asymmetry in the classifier and retrospective annotations. It does not validate caller identity, establish that any whale was falsely identified, or support a causal or global claim about individuals.

Closest work is [T-1754 / #1754](../theories/failed/id-pooledlag.md), where the pooled earlier-only classifier had 14.81% wrong-candidate acceptance and all chronological wrong acceptances occurred in pair 5560/5561. [T-1802 / #1802](../theories/failed/id-tailgate.md) tested rejection on six two-name galleries and reported different nonmember errors by gallery. This plan adds an exposure-matched, directed known-label error flow; it reuses the same encounters and classifier outputs' underlying profile rows. The strongest rival is pair/date-specific acoustic similarity or gallery construction, compounded by S01 catalogue labels being partly acoustic. Those alternatives can make a candidate look attractive without any general label-attraction property.

## Inputs, provenance, and scope

Use only the tracked derived profile table `experiments/id-pooledlag-features.csv` (231 rows, 9 dates, fields `clip,day,label,type,clean` plus 70 frozen features), generated from the 231 aligned mono clips cited in T-1754 from S01/S07, and the original T-1754 plan/implementation to reproduce its model. The historical T-1754 decision table is a comparison reference only and is not an input to new scores. No audio or raw external table is read. These S01/S07 records and outcomes are reused, not independent replication. Catalogue assignments are retrospective and partly acoustic. Same-day/across-file exact waveform matches flagged by `clean=0` remain in the primary analysis to reproduce the full historical opportunity set; the fixed `clean=1` sensitivity removes all flagged rows from training, gallery, and query. Report that sensitivity even if it leaves too little support.

SHA-256 at plan commit base `9b36b8795455466e849256a180491bbad66f1998`:

- `experiments/id-pooledlag-features.csv`: `3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8`
- `experiments/id-pooledlag-decisions.csv` (comparison provenance only): `fce5fe3c3de135dd31c0b345afb5de63ff4446455ec873ca500f25d0dd19647a`
- `experiments/id-pooledlag-plan.md`: `4f88763b8a7c7659c701ac536155117d2074a0445208ebed114a8cf7b7e47c4b`

## Frozen analysis

Use all catalogue labels in sorted string order, all unordered label pairs, and every ordered pair of calendar dates `(d,e)` shared by both labels with `d < e`. For each fold, use both labels' eligible rows on `d` as the candidate gallery and both labels' eligible rows on `e` as queries. Use all types. Fit only rows with a different label pair from the candidates and a date earlier than `e`, excluding both candidate labels and dates `d` and `e`, exactly as T-1754's `past-all` split. Unsupported fits lacking both same-label and different-label training pairs are reported as unsupported and omitted; do not substitute another split.

Rebuild T-1754's pooled score on the 70 feature columns: pair features are `log(1 + absolute difference in x39)`, one minus centered cosine similarity for x9-x38, and one minus centered cosine similarity for c0-c29 (zero-norm centered vectors have cosine zero). Train weighted logistic regression with intercept, L2 `C=1`, `lbfgs`, 2,000 iterations, tolerance `1e-9`; use the T-1754 equal-class, then equal-unordered-label-pair, then equal-observation weights and weighted-population standardization, mapping constant features to zero. Candidate/query scores are mean predicted same-label probabilities over the reference clips for each candidate.

**Exposure match:** in each fold let `m = min(n_d,A, n_d,B)`. Retain exactly the first `m` gallery clips per label by ascending integer clip key. This deterministic equal-count gallery is used for the two candidate means; it does not alter the training set or query rows. A fold with `m=0` is unavailable. Every test query is scored against both equally exposed candidate galleries.

For the exposure comparator, match the existing `past-all`, `pooled` T-1754 decision rows by unordered label pair, enrollment date `d`, test date `e`, integer clip key, and true label. Recount its unbalanced directional wrong-only rates with the same `>=0.80` rule and denominators. This is a historical comparison only; it does not enter training, candidate scores, or balanced-gallery eligibility. Report, for each matched pair/date direction, the unbalanced rate, equal-gallery rate, and their difference.

The query unit is one eligible S07 clip in one candidate-pair/date fold; repeated clips across folds are not independent. For each candidate label A in a pair (A,B), a wrong-only A assignment is `score_A >= 0.80` and `score_B < 0.80` on a query whose catalogue label is B. The reverse is defined analogously. A score exactly 0.80 counts accepted. If both candidates are accepted, neither is wrong-only; if neither is accepted, it is an abstention. Both cases stay in the denominator of all eligible query clips for the true label. For every pair/date fold report the two directional numerators and denominators and rates, and `delta(A<-B minus B<-A)`, where the arrow runs from true query label to accepted label. Average rates equally within each candidate-pair/date stratum, then equally across supported strata; show counts and leave-one-test-date-out ranges. Also report each label's incoming wrong-only rate (when it is the false candidate) minus outgoing wrong-only rate (when it is the query's true label), averaged equally across the pair/date strata in which it appears. Do not pool raw clips as independent observations and do not use p-values; pair/date folds overlap.

## Decision and adverse outcomes

Describe a repeated label-directed asymmetry only if one label has positive incoming-minus-outgoing rate in at least two distinct candidate pairings and at least three candidate pairs, five distinct query dates, and both directions' query denominators are available overall. Report every label and pair/date block, not only the largest difference. If the direction is balanced, reverses across pairings/dates, or fails the criterion, report no systematic attraction in this reused classifier sample. If support falls below the stated pair/date minimum or exact-overlap exclusion removes the required support, call the test inconclusive with the precise missing denominator. Any positive pattern remains classifier/annotation asymmetry only; gallery-size matching does not remove repertoire, channel, or label-construction differences.

## Replay and check

The scorer will write one derived decision row per query clip per candidate-pair/date fold to `experiments/id-attraction-decisions.csv`, including both scores, both original gallery counts, the balanced count `m`, and the true label. A standard-library independent checker will read this output and the feature CSV, independently reconstruct the cohort, fold gallery sizes, deterministic clip selection, per-direction numerators/denominators, and duplicate-exclusion sensitivity from the committed rule. It will assert exactly 231 primary rows before fold expansion, verify balanced reference counts in every scored fold, and independently recount the directional numerators/rates from the saved query scores. Planned commands from the repository root:

```sh
python3 -I experiments/id_attraction.py
python3 -I experiments/id_attraction_check.py
```

No score was computed in preparing this plan. The first scoring run must follow a draft clearance.


## Post-score implementation correction (2026-12-23)

The first implementation did not follow the frozen pair-cell weighting rule: it counted each training comparison as a class cell instead of counting distinct unordered label-pair cells, as the referenced T-1754 implementation does. The frozen plan already specifies equal class weights followed by equal label-pair-cell weights; no analysis rule changed. Corrected `id_attraction.py` now counts cells with `Counter(i == j for i, j in sizes)`. The first output is superseded. After correction, an independent Newton refit reproduces the 206 historical full-gallery query scores and threshold decisions (maximum absolute score difference 7.39e-06), matches corrected equal-gallery scores within 4.18e-09, and gives 2/101 on the clean queries with full-data training and clean-only candidate galleries. Replay includes `python -I experiments/id_attraction_refit.py`.
