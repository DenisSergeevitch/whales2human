# What forces the shorter gap between different labels?

[T02 · Shared rhythm](../current/shared-rhythm.md) · @ZabelinK with OpenAI Codex · exploratory · [original plan](../../experiments/adjacent-gap-bounds-plan.md) · [phase plan](../../experiments/ratio-phase-plan.md) · [replay](#replay)

When two adjacent codas carry different labels, their starts average **2.253 s** apart. When the label repeats, they average **4.685 s**. Could the recorded starts and the number of switches alone make that difference inevitable?

**The shorter gap between different labels follows from two constraints together. Keep each excerpt’s switch count and forbid overlapping calls from the same label.** In each bout, keep the observed starts, lengths and label counts. One bout, starting on CSV line 3508, makes this impossible. Keep its original labels as an exception or drop that bout. Both choices give the same direction.

Under that rule, keeping switch counts by tag instead permits a reversal. Neither grouping forces a twofold difference. Fixing the presumed tag wearer's calls keeps the direction even without fixing the number of switches. If the same label can overlap itself, the gap ratio can fall to .55740 even with switch counts fixed in each bout.

These are restrictions on a statistic. The hypothetical labelings disregard evidence such as direction and pulse structure. They do not replace the field assignments. The observed schedule could itself contain real coordination.

## Why ask?

[Bond 2026](https://doi.org/10.64898/2026.03.11.711226) reports shorter cross-whale latency. [#1288](https://github.com/DenisSergeevitch/whales2human/pull/1288) got 2.047 from interval shuffling against 2.080 observed. It asked how unusual the ratio was under another timing model. Here we keep **all onsets and call lengths** and ask what the recorded opportunities force, without putting a probability distribution on assignments. [#1032](https://github.com/DenisSergeevitch/whales2human/pull/1032) bounded half-second counts in selected sections. [#248](hidden-turns.md) allowed hidden switches. Here every label must occur exactly as many times as it did in each bout.

Use the 3,840 original [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) rows. Credit Shane Gero and the Dominica Sperm Whale Project for fieldwork and annotation, and Project CETI for the release. All [13 dates](../../experiments/README.md#which-recordings-count) are reused. Other tags can capture the same event. No training split or independent confirmation. The statistic requires the next onset and its retrospective label. There is no verified receiver, observation of hearing or prediction at a live decision point.

Within each REC order by onset, numeric role, then file line. Keep that order when reassigning labels. Split at gaps over 30 s. Of 219 excerpts, 229 bouts and 3,611 adjacent pairs, seven tied pairs supply no lag. Keep eight one-click rows. Use the summed marked intervals to get the last click. Unless specified, the same label cannot start before its earlier last click, even with other calls in between.

**One impossible bout.** In the bout starting on CSV line 3508, lines 3514, 3516 and 3517 overlap for 1.075 s, with only two labels available. Line 3514's intervals sum to 6.95 s more than its Duration. See the [earlier audit](hidden-turns.md). Keep this bout's labels fixed for the full-table comparison. Delete its 20 positive gaps for the strict comparison. We make no repair.

## The boundary

Let N be the number of positive gaps, T their total, S the number of continuations and C their total. The same/different mean ratio is R = C(N−S) / [S(T−C)]. On all tags S = 1,379 and N−S = 2,225. We asked if every assignment must exceed 1, and separately 1.8. The first numerical pair below brackets the **minimum**. Values rounded. Each example uses a complete assignment checked against the constraints.

| Where is S fixed? | Lower bound | Example | Lower bound, strict | Example, strict |
|---|---:|---:|---:|---:|
| Date | .97399 | .97452 | .97022 | .97076 |
| Tag deployment | .97956 | .98049 | .97581 | .97675 |
| Recording excerpt | 1.12407 | 1.14156 | 1.12078 | 1.13834 |
| Bout | 1.14156 | 1.14156 | 1.13834 | 1.13834 |
| Bout and fix all role 1 positions | 1.61650 | 1.72809 | 1.61504 | 1.72710 |
| Nowhere, fix all role 1 positions | 1.46502 | 1.72809 | 1.46319 | 1.72710 |

The tag example redistributes 233 continuations among 109 bouts. It spends 4,336.339307 of 11,472.156859 s on the same label. The [first search](../../experiments/adjacent-gap-sensitivity.md) also produced .97574 with only the grand total fixed and .94575 with no switch constraint. The [role 1 check](../../experiments/adjacent-gap-wearer.md) fixes a presumed wearer's **recorded positions**, including in the controls. That freezes all labels in 165 bouts. It does not verify attachment.

With S fixed in every bout the attainable endpoints are **1.14156 and 2.77759** (strict 1.13834 and 2.78198). Permit overlapping calls by the same label and the minimum falls to .55740 (strict .55249). After any single date omission the strict minimum with nonoverlap stays between 1.107 and 1.242. The strict maximum stays above 2.51. Thus a doubling is possible and avoidable.

## One date and the choice of tag matter

These follow-ups came after the per-bout search. [Plan and search changes](../../experiments/adjacent-gap-date.md). March 2, 2015 (061) supplies **1,250 of 3,604** gaps. Without it the observed ratio remains 2.018. With all remaining tags and even with S free, C−ST/N must be positive by at least 34.288 s (strict 25.272 s). With S fixed per tag, 061 is the **only** single-date omission that rules out reversal. The others have checked counterexamples.

Choosing one contributing recorder per date leaves 192 combinations. Every combination including 061 admits a reversal with S fixed by tag. Omit 061 and free S. Now 144 combinations force the original direction and 48 allow reversal. Delete the incompatible bout too and the split is **137 and 55**. For example, 078a, 085a, 090a, 091a, 097a, 100b, 106a, 114b, 115b, 119a, 133a and 134a allow .96133. These combinations change coverage. They are neither independent samples nor a reliable way of removing duplicates.

[Two suspected close pairs](../current/role-free.md) and [another disputed pair](../current/interference.md) fall on 061. Remove the entire bouts starting on 778 and 892 and the tag-count lower bound is 1.00268. Removing 3508 as well gives a lower bound of .99872. That initially left the sign open. Refitting the search on 061 yields a checked example at .99978, just below parity. Both calculations keep the original order through ties. These exclusions remove many unchallenged calls. We do not conclude that a disputed mark explains 061.

## Does overlap account for most of the average difference?

For this accounting step alone, distribute S uniformly over a bout's positive gaps, then only over gaps long enough for the previous call to finish. Keep the impossible bout fixed at the second step. This ignores sequence constraints and assigns equal weight to eligible gaps. It gives an accounting convention, not a physical model. Use **differences of means** to make the three contributions additive.

| Preserve continuation totals by | Composition | Overlap and lock | Remaining | Remaining share |
|---|---:|---:|---:|---:|
| REC | .62828 s | 1.21465 s | .58924 s | 24.23% |
| Bout | .67364 s | 1.19211 s | .56642 s | 23.29% |
| Bout and initiating label | .83051 s | 1.11932 s | .48234 s | 19.83% |

Of 2,225 switches, 902 started before the earlier last mark. No adjacent repeat did. For bouts, 347 gaps sit in single-class cells, 16 in forced cells, 20 are locked and 3,221 are in the remaining cells. Of those, 2,338 can take a continuation in this relaxation. The three contributions divided by the observed switch mean are .29906, .52923 and .25146. They sum to R−1. This split depends on the order of accounting.

The planned ≤25% absolute residual rule passes for bouts and for the initiating-label refinement, both pooled and on all 13 date omissions. The shares range from 19.87% to 24.51% and from 17.93% to 21.35%. Both residuals are positive on 12 dates. **The bout result does not survive reweighting.** Equal date weights give 26.51% and 24.55%. Only 29 of 192 one-tag panels pass for bouts and none survive every omission. All 192 pass both checks with the initiating label fixed in the accounting. Including choices with no usable gap on 114a gives 41/384 and 0/384 for bouts. Conditioning on who starts can absorb real behavior.

Keeping only interior gaps gives 24.66% for bouts, requiring a known return gives 26.32% and using Duration gives 23.57%. For a −2, +100 or +500 ms margin the shares are 23.36%, 20.87% and 10.95%, locking 1, 1 and 7 bouts. The last comparison changes both the rule and the exceptions. Input-order ties leave the pooled result unchanged. Dropping gaps touching one-click rows gives 23.16%.

## A separate timing check

The [independent-phase calculation](../../experiments/ratio-phase.md) changes timing instead of labels. It asks about the 1,979 different-label starts that beat an observed return within 30 s, alongside 1,379 same-label starts. This raises R to 2.21554. The comparison with rotated calls fails its planned stability test. Padding by exactly 30 s inserts artificial returns at the cutoff. Adding just 0.1 ms moves the reference from 2.30100 to 2.18094. Using real return opportunities keeps the observed ratio above the reference on all 39 padding and omission comparisons. This is a comparison of first moments. It cannot establish a response.

**Next test.** On new synchronized, independently localized encounters, fix the candidate receiver before the first gap. Predict its next start using only its prior timing and the other active calls, then add a specific completed sound feature. Retain censored windows. The direction of this adjacent-gap statistic would be an inadequate success criterion.

## Replay

Python 3.13 standard library. Set `DATA` to a directory containing `S01/sperm-whale-dialogues.csv` from the linked S01 release at 7228c8e. The reader checks the file pin. The [S01 ledger](../../SOURCES.md#s01-dominica-dialogues) records a [CC BY 4.0 Zenodo release](https://doi.org/10.5281/zenodo.10817697) with the same dialogue checksum. Separate table terms are unspecified in the GitHub copy. No source rows are included.

```sh
for part in bounds solver tighten sensitivity switch wearer date
do
  python3 -I -B "experiments/adjacent_gap_${part}.py" "$DATA/S01/sperm-whale-dialogues.csv" || exit 1
done
python3 -I -B experiments/ratio_phase.py "$DATA"
```

- [Accounting](../../experiments/adjacent_gap_bounds.py) prints all dates, edge subsets and sensitivity to margins. [Search](../../experiments/adjacent_gap_solver.py) minimizes and maximizes C given S. It tracks remaining counts, availability and the last label. It checks all permutations for 112 small bouts. The first search stopped at its cap on two larger groups. [Tightening](../../experiments/adjacent-gap-tightening.md) retains the most frequent label and relaxes the others. Full assignments attain both outer limits. [Aggregation](../../experiments/adjacent_gap_sensitivity.py) reports final extrema.
- [Examples](../../experiments/adjacent_gap_switch.py) use a limited search. Only complete checked sequences count as evidence. [Grouped bounds](../../experiments/adjacent_gap_date.py) minimize C−pS separately in each bout under a relaxation retaining the most frequent role's count and occupancy. With two labels both are enforced. For more labels the others can switch freely or repeat after finishing. Add back p times the required S for each group. Any price p works as a lower bound. Searching prices only tightens it. To test the sign with S free, round T/N **up** to the next tick and test positivity directly. Check all nonadjacent conflicts too.
- Different Codex workers on the same team checked the decomposition using rational arithmetic and solved the 061 deletion separately by grouping interchangeable labels. A direct permutation check and independently scored assignment examples agreed. Those are computational checks on the same table. No confidence level or population prevalence follows from an attainable range.
