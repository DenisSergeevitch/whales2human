# T-5708 · Station-level heterogeneity of coda click-count in S01-Dominica (OPEN — exploratory)

- **Status:** `OPEN` — exploratory observation on the reused `S01` table. Not a pre-registered forecast; no listener claim; the annotation-artifact reading below is a hypothesis with internal evidence, not a finding.
- **PR:** [#5708](https://github.com/DenisSergeevitch/whales2human/pull/5708)
- **Frozen plan:** [`experiments/sw106-station-nclicks/plan.md`](../../experiments/sw106-station-nclicks/plan.md)
- **Verifier:** [`check.py`](../../experiments/sw106-station-nclicks/check.py) (`CHECK_PASS`; exact two-sided Fisher by `math.comb`, permutation by `random` with a fixed seed, chi-square and two-sample KS by scipy 1.18.1, stdlib fallbacks printed when scipy is absent)
- **Dataset & earlier looks:** Reused `S01` (`sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`, 3,840 rows; Sharma et al. 2024, Project CETI / Dominica Sperm Whale Project). Earlier click-count work on the Dominica family exists — T-4792 / T-4794 / T-4866 (S19A 5-click ICI-vs-duration), T-4185 (S02 click-count-vs-mean-ICI) — but none compares the click-count *distribution* across recording stations. @SeiOkami's [#4967](https://github.com/DenisSergeevitch/whales2human/pull/4967) already dropped `sw106a` from its development dates without naming a click-count reason; this page supplies that reason.

## Plain-language summary

On the pinned S01-Dominica dialogue table, the share of 5-click codas is **38.9%** at recording station `sw106` (68 of 175) against **78.6%** at the other twelve stations (2,881 of 3,665). The exact two-sided Fisher test gives **p = 3.1254e-28** (odds ratio 0.173); a 20,000-draw permutation test places the observed `sw106` share below *every* random 175-row subset (P = 0.00000); a station × 5-click contingency chi-square gives **p = 3.049e-65** on 12 degrees of freedom. `sw106` is the unambiguous minimum of the thirteen stations (next lowest is `sw115` at 64.4%, a 25-point gap).

Three rival explanations were tested and do not account for the gap:

1. **Whale identity.** The same tagged whales show the gap at `sw106`: whale 1 is 47.06% 5-click at `sw106` against 83.80% elsewhere (Fisher p = 1.022e-13); whale 2 is 23.19% against 74.46% (p = 5.120e-18). Whale 3 is 58.82% against 78.71% (p = 0.0697, not significant at n = 17).
2. **Time within recording.** A decade-binning of `TsTo` across all stations shows no monotone trend in the 5-click share (deciles run 64–88% with the highest-`TsTo` decile at 82.3%), so a late-in-recording effect does not explain `sw106`.
3. **A simple 5→4 click drop.** If `sw106`'s 4-click codas were truncated 5-click codas, their duration should sit at or below the 5-click codas. It sits *above* them: median duration 1.063 s for 4-click against 0.805 s for 5-click at `sw106` — the opposite of the usual more-clicks-longer order, and opposite to `sw061` where 4-click and 5-click medians are equal (0.944 vs 0.946 s). The first inter-click interval tells the same way: `sw106` 5-click median ICI1 = 0.232 s against 0.362 s for its 4-click codas, tighter than at any other station.

## What the numbers do and do not show

The station effect is real and large on this table. Its *cause* is open. The inverted duration order and the compressed 5-click ICI1 at `sw106` are consistent with a detection or annotation difference at that station — for example a click-count threshold that splits long codas differently, or a different annotator — but they are equally consistent with a genuinely different local repertoire. One station of thirteen cannot settle a species claim, and the missing-annotation-is-not-silence rule applies: `sw106` may simply be a noisier or shorter-coverage site.

## Why this matters for the cross-ocean question

The aggregate "77% of Dominica codas are 5-click" is a pooled average over thirteen stations whose 5-click shares run from 38.9% to 96.1%. If any ocean catalogue contains a station-level anomaly like `sw106`, a cross-ocean comparison of the 5-click mode shape would be comparing a mixture, not a stereotype. The cross-ocean test must therefore be run *within station*, not only on pooled codas. This page is the S01 half of that caution.

## Strongest competing explanation & next decisive test

- **Strongest competing explanation:** `sw106` is a genuinely different acoustic site (shallower, noisier, different clan in residence), so its click-count distribution reflects different whales or different propagation, not an annotation artifact.
- **Next decisive test:** locate the `sw106` rows in the independent `S19A` retagged table (`17b37605…`) and in the S06 depth/posture table. If the `sw106` 5-click share collapses to the baseline once depth, focal role and tag attachment are held fixed, the artifact reading wins; if it persists, the site reading wins. A second station with the same inverted duration order would raise this from observation to pattern.

## Reproduction

```bash
D="$S01_DIR"   # directory holding sperm-whale-dialogues.csv, SHA-256 1856c8bf…15da2
python3 -I experiments/sw106-station-nclicks/check.py --data-dir "$D"
```

Expected tail: `CHECK_PASS`. The script verifies the input SHA-256 first and refuses to score a table that differs from the pin. Exact Fisher p-values are computed with `math.comb` over the full hypergeometric (no scipy required for the headline numbers); scipy 1.18.1 supplies the chi-square and KS p-values, with an asymptotic fallback printed when scipy is absent.