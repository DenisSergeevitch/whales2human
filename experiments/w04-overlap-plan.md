# Plan · W04 overlap and boundary audit

Owner: `@zom-2018`. This is an **exploratory methodological reanalysis**: the published W04 outcomes and related PRs were already inspected. It reuses the seven Dominica development encounters and is not independent biological replication.

## Question and rival

Does the W04 sharp-fourth-click association with reaching seven clicks survive when overlapping annotated rows are removed and when nearby rows are rejoined? The strongest rival is that overlapping voices or researcher-drawn boundaries turn two shorter annotated rows into an apparent seven-click call. A genuine continuation cue should remain after these readings; an annotation artifact should lose the matched advantage.

## Frozen data and selection

Use the original S01 dialogue CSV and the retagged S19A CSV as two annotation views of the same seven development dates. Verify SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` and `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, respectively. Keep raw inputs outside the checkout.

Before looking at any newly computed seven-click outcome, select rows with at least four clicks, all internal ICIs present and positive, and the W04 opening gates: ICI1 and ICI2 at least 220 ms, ICI3 in `[15,160)` ms. Sharp is `3*ICI3 < mean(ICI1,ICI2)`; all other eligible openings are mild. Use the existing cross-tag duplicate-view screen: within a date and click count, reject a later view when every gap differs by less than 2 ms from an already retained view on another tag. The date map is the one used by the W04 cross-annotation work; the six F04-spent dates and sw103a are not scored.

## Readings and comparison

1. **As annotated:** reproduce the frozen opening, matching and outcome calculation separately for S01 and S19A.
2. **Disjoint (primary):** compute first-to-last click intervals for every valid row in the same `REC`; exclude an eligible sharp or mild row if any other valid row in that `REC` has a strictly overlapping interval. Remove these rows from both pools before matching. This is deliberately conservative: overlap with a row outside the W04 gates still counts.
3. **Rejoined sensitivity:** without changing the opening or peer selection, replace each outcome by the number of unique click times obtained by chaining later rows in the same `REC`. A next row joins when its first click is less than 600 ms after the current chain end; overlaps also join. Compute separate same-`Whale` and any-voice chains. This tests whether hidden continuation changes the annotated outcome, not whether a whale was the caller.

For each reading, match every sharp row to up to three mild rows from the same date. Peers must have each of the first two gaps within a factor of 1.15 of the sharp row; rank by the sum of squared log differences, stable by source row. Expectation is the mean peer fraction reaching seven. Abstain when no peer exists. Report eligible, excluded-overlap, matched and abstained counts, raw sharp/mild fractions, observed/expected, per-date results, leave-one-date-out results and exact whole-date sign-flip p for the disjoint reading.

## Frozen verdict

For the disjoint reading, call the result **annotation-robust** only with at least ten matched sharp cases on at least four dates, `O-E >= 3`, `O >= 2E`, and a positive O−E after removing the date with the largest O−E. Call it **annotation-sensitive** when `O-E <= 1` or `O <= 1.25E`; otherwise **inconclusive**. The rejoined readings are sensitivity analyses, not additional opportunities to choose a favorable threshold. No result will be described as hearing, a recipient response, or biological replication.

## Reproduction

```sh
python3 -I experiments/w04_overlap.py \
  --s01 "$D/S01/sperm-whale-dialogues.csv" \
  --s19a "$D/pr78/dswp-2014-2016-retagged-maor-2025.csv" --details
```

A small synthetic test file will check the opening gates, strict interval overlap, 600 ms chaining and peer ranking before the real input is scored. A separate implementation or direct row audit will check the decisive counts and every changed outcome.
