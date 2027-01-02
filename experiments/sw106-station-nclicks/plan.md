# Plan — T-<PR> · Station-level heterogeneity of coda click-count in S01-Dominica

**Honest status: exploratory.** The outcomes were seen before this plan was written down; the station `sw106` was first noticed while testing the cross-ocean 5-click-mode question. Nothing here is a pre-registered forecast, and no listener behaviour is claimed. The plan records the exact rules so that a reader with the pinned table reaches the same counts without this repository's code.

## Question

Is the dominant 5-click coda mode of S01-Dominica a uniform species stereotype, or is the click-count distribution heterogeneous across recording stations? If one station departs sharply, any pooled cross-ocean comparison of the 5-click mode is comparing mixtures.

## Data and pin

- `S01` `sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`, 3,840 data rows. Sharma et al. 2024, Project CETI / Dominica Sperm Whale Project. No source row is published by this experiment.
- Columns used: `REC`, `nClicks`, `Duration`, `ICI1`, `Whale`, `TsTo`.

## Definitions settled before scoring

- **Station** = the `sw\d+` prefix of `REC` (e.g. `sw106` from `sw106a002_9999`). This pools the `…a` and `…b` halves of a station; both halves were checked separately and both are anomalous (5-click share 40.2% for `sw106a`, 36.8% for `sw106b`), so pooling does not create the effect.
- **5-click share** of a group = count(`nClicks` == 5) / count(rows).
- `REC` is not unique (13 stations, 219 distinct `REC` sessions); session-level shares are reported only for context, never treated as independent trials.

## Tests, with the exact rule

1. **Per-station 5-click share**, all thirteen stations, ascending. The claim is that `sw106` is the minimum and a wide margin separates it from the next station.
2. **Exact two-sided Fisher test**, `sw106` vs the other twelve stations pooled, table [[68, 107], [2881, 784]]. Two-sided by the standard "sum every table with probability ≤ the observed table's probability" rule over the hypergeometric, computed with `math.comb` (no scipy needed). Also run per tagged whale (1, 2, 3) to separate a station effect from a whale effect.
3. **Permutation test.** 20,000 random subsets of 175 rows drawn without replacement from the 3,840 rows; the share of subsets whose 5-click share is ≤ the observed `sw106` share (38.9%). This is the structure-preserving null: it keeps the pooled click-count distribution and severs only the station label.
4. **Station × 5-click contingency chi-square** (13 × 2), scipy `chi2_contingency`, for an omnibus test of station independence.
5. **Two-sample KS** on the full `nClicks` distribution, `sw106` vs others, scipy `ks_2samp`.
6. **Time-within-recording control.** Decade-binning of `TsTo` over all stations; the 5-click share per decade. A monotone decline would indicate a late-in-recording artifact rather than a station effect.
7. **Internal-inconsistency probes.** Median `Duration` and median `ICI1` for `sw106` 4-click vs 5-click codas, against the same medians at `sw061`, `sw090`, `sw119`. If `sw106` 4-click codas were truncated 5-click codas, their duration would not exceed their 5-click siblings; the observed inversion is the anomaly.

## Strongest competing explanation

`sw106` is a genuinely different acoustic site, so its distribution reflects different whales, different propagation or different coverage rather than an annotation artifact. The duration and ICI1 inversions argue against a clean 5→4 truncation but cannot distinguish "different site" from "different annotation protocol".

## What would change the verdict

- The `sw106` 5-click share collapsing to baseline in the independent `S19A` retagged table once depth, focal role and tag attachment are held fixed → artifact reading.
- The share persisting in `S19A` and in a second station with the same inverted duration order → site reading, and a cross-station pattern worth a cross-ocean test.
- Documented low coverage at `sw106` → the missing-annotation-is-not-silence rule applies and no biological claim follows.

## Reproduction

```bash
python3 -I experiments/sw106-station-nclicks/check.py --data-dir "$S01_DIR"
```

Expected tail: `CHECK_PASS`.