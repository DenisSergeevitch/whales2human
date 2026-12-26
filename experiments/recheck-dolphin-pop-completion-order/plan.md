# Which male completed the matched dolphin pop interval first?

2026-12-25 · @SeiOkami with Codex · Exploratory timing audit on spent S2526P data.

[Moore et al. (2020)](https://doi.org/10.1098/rspb.2019.2944) and [T-2526](https://github.com/DenisSergeevitch/whales2human/pull/2526) paired same-index interpulse intervals (IPIs) from allied male bottlenose dolphins. An IPI could change the other male's next pop only once its ending pop was emitted and heard. The observation unit is one published paired IPI, scored in each direction, with the target being the ending pop of the putative recipient's paired IPI. The question is which directions are still possible in the interval between the two animals' ending pops. The strongest rivals are shared activity and selection for interleaving, which can produce a correlation without a same-index cue. An older IPI may also be the effective cue. T-2526 compared same-index correlation with alternation-conditioned nulls and printed shifted correlations. Its review bounded nearest-pop timing for train 14 under exact alternation. This audit reconstructs the order for each paired IPI under the observed direction-label sequence. [T-2332](https://github.com/DenisSergeevitch/whales2human/pull/2332) is the closest cue-availability comparison in sperm whales. It classified coda starts and left adjustment during the coda open. It shares no recordings with this audit.

## Inputs and source assignment

Use the [S2526P release](https://zenodo.org/records/4943486), CC0 data by Bronte L. Moore, Richard C. Connor, Simon J. Allen, Michael Krützen and Stephanie L. King, Dryad [10.5061/dryad.r2280gb9h](https://doi.org/10.5061/dryad.r2280gb9h). The article is separately licensed. Verify SHA-256 before reading either file. Work offline and publish no source rows.

| File | SHA-256 |
| --- | --- |
| Multi_male_pop_analysis.csv | 91c07b8798378ca399f3f566ab4828ffa23b46fc8322e89b5a660ebcec73369e |
| Moore_et_al_localised_pop_data_for_Proc_B.xlsx | 43ef72e826876e0ba4a49ff9b94926316bf70fab9ed8dbbe02288d2c79e64ffc |

The frame is the 96 IPI pairs in 21 prior trains, RR 10, KS 4, PB 3, SB 3, AC 1. Use the CSV's Alliance and trains columns as keys, first-appearance train order and row order within each train. Maintain the published male 1 and male 2 column order. The workbook's third sheet contains the published direction sequence. Read numerical spreadsheet row IDs. A row contributes a mark when column B has a finite number and C is A or B. Split blocks at a missing or ineligible row, including missing row 155, or when a nonempty alliance in A changes. Use a block's first row to identify it and require a known alliance at its start. The directions are independent evidence of two labeled emitters at the annotation level. Their assignments and direct paths are not independently verified from audio here.

Use the same within-alliance positional join that T-2526's review used for SB and RR, extended to all alliances. Pair by rank only when the two alliance block totals match. Require both labels to have exactly one more mark than their respective interval counts. Any mismatch remains unresolved, including the two known discrepancies. Evaluate both mappings from workbook letters to the CSV roles, since the release has no independently verified role key in this procedure. As a join sensitivity, for each train pool all same-alliance blocks with the required counts, ignoring rank and keeping all feasible mappings. Also give the count of compatible alternatives by train. Results that change across these analyses are conditional on the rank join. The count-only panel makes no claim about unique attribution. It may classify a row only if every retained reconstruction agrees. No other multi-male trains, solo trains or unspent encounters enter.

## Timing rule

Require finite positive IPIs on both sides. Use exact decimal values from the CSV. Give male 1 the initial recorder time zero. Give male 2 an unknown offset d. Each later recorder time is its first time plus the cumulative IPIs. In the chosen direction word, assign each role's marks their chronological pop indices. Require each adjacent pair of marks in the word to have strictly increasing recorder time. Each cross-role inequality bounds d from one side. Intersect all such inequalities with no extra terminal-gap requirement. Reject an empty intersection, retaining the train as unresolved if all its mappings fail. Disallow guessing offsets, treating omissions as silence or repairing the doubled IPI. Same-role order follows from positive IPIs.

For every same-index paired IPI and each direction, let the recorder lead be target ending time minus cue ending time. Take its infimum and supremum over each feasible interval for d and then over all retained mappings. A lead that is always strictly negative is **too late**. A lead that is always strictly positive is **earlier on the recorder**. A strict sign that only approaches zero is sufficient in the nominal analysis. Otherwise the row is **unresolved**. Reapply the sign rule with an explicit 1 ms margin on each side of zero as a resolution sensitivity, treating absolute leads at or below 1 ms as unresolved. This is a margin stress check, not a calibrated error bound.

Assume the compared times are direct-path arrivals on a shared recorder clock with common sound speed. Under the direct-path triangle inequality, if the cue arrived after the response on that clock, it could not have reached the responder before emission of the response. A positive lead gives at most that much reaction time and cannot show reception. A jointly decidable pair must allow at most one earlier direction. Contradictory results from swapping roles, counting terminal marks or reversing the direct-path inequality are implementation failures to resolve.

For the comparator, find the latest recorded other-male IPI that ends strictly before the target ending pop, considering only the observed intervals. Mark its ordinal as identified only if the same latest IPI exists in every feasible mapping. Only the indices of candidate marks and their order are used for this choice. Count cases where it is the paired IPI, an older IPI, no completed IPI, or unresolved. For each identified comparator, report whether it was already complete before the preceding target pop, completed during the target IPI, or is unresolved at its opening. Earlier on the recorder remains distinct from heard. This comparison inventories possible cues, with no fitting or causal forecasting.

## Outputs and decision

Report counts for both directions overall and by alliance with the full denominators, recorder lead intervals for resolved rows and a tally of each exclusion reason. Use the T-2526 within-train statistic to describe leverage. Center log IPIs separately for each male within every train, including timing-unresolved trains with valid IPIs. The signed product per pair divided by the common pooled normalization is its additive contribution to the original correlation. Report sums by timing class separately for each queried direction so they are not counted twice. Do not interpret a class share as the proportion caused by following. Repeat the summaries with the count-only join, with the 1 ms margin, with each alliance omitted in turn and with the train at first-appearance position 14 omitted. Recompute the normalization on each omission panel. Report deterministic feasible intervals and leave-alliance-out ranges. The five alliances and unknown encounter/date links cannot support independent trial inference.

A strictly late result rules out the completed same-index IPI as a cue in that direction under the stated timing model. It leaves prior acoustic cues, shared context, source errors and alternate paths open. If joins or feasible orders cannot resolve direction on a row, report that coverage gap. Even if every row is resolved on the recorder, hearing and reaction cannot be established without calibrated timing, localization or waveform evidence. This audit can refine the prerequisites for a listener test; it cannot advance a translation milestone. Before drafting, the published pooled and within-train scores, the corrections to the end rule, the direction-sheet boundary and the doubled-IPI dispute were already known from T-2526. No new outcomes were read.

Run from the worktree root, with DIR holding the two original release files:

```text
python -I experiments/recheck-dolphin-pop-completion-order/score.py DIR
python -I experiments/recheck-dolphin-pop-completion-order/check.py DIR
```

The independent check will reparse inputs, compare the half-space intersection to a separate offset-order reconstruction using the cross-role timestamp differences as breakpoints, and verify the classification, comparator and contribution totals.

### Before-score implementation clarification (2026-12-25)

The latest earlier completion can have a higher ordinal than the published paired interval when one role is ahead by more than one pop. Report that case separately, without calling it the paired cue or dropping it. A strict feasible offset interval that merely approaches either resolution margin does not contain the equality case.
