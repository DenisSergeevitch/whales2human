# Two discontinuities and the prior-interval comparison

T-577, [#892](https://github.com/DenisSergeevitch/whales2human/pull/892), 21 December 2026.
Retrospective correction after [@lazarevtill's update to #429](https://github.com/lazarevtill/whales2human/blob/4bc282693c5733bff0049f198d68748dbe4ec3aa/theories/failed/next-click.md#a-clock-that-is-11-seconds-off).
We know the original outcomes, the constant-offset scan, the reported steps
and the timing checks in [#899](https://github.com/DenisSergeevitch/whales2human/pull/899).
Five of the seven original 078c orders have a return after the reported step.
No scores yet under the piecewise corrections. Keep all earlier results.

## Prediction and failure rule

Does the small pooled benefit of using the last individual intervals in
Dominica at 10 m survive both clock corrections? We predict that the strict
Brier gain over arrival and exchanged intervals still reaches .01 on the
pooled sample but fails the original leave-group-out requirement, in
particular on removing 091. A gain below .01 against either comparator or
a strictly positive gain against both after every deletion defeats that
specific prediction. Require ≥8 strict orders over ≥3 groups as before.
Show counts, missing outcomes and the most damaging group deletion. No
Norway change, model fit, independent trials or new confirmation sample.
No parameter choice by score. Check every listed scenario. A change in the
predicted verdict across them makes that verdict sensitive to the clock.

## Frozen replay

Use [the same plan](own-return-clock-plan.md), visits, 15-minute horizon,
two wearers and order brackets after the later shallow return. No caller,
listener or exposure. Reuse [the S06 v2 and S19A replay](../SOURCES.md#s892r-individual-clocks)
and pinned #577 selectors. Rebuild eligibility and previous durations after
adjusting timestamps. Keep native indices and data gaps. Do not fill depths.
Replay the unchanged baseline first. Relative to A's axis:

- For 091 put B at +2000.240 s and subtract 11.230 s from A strictly
  before sample 64324. This gives +2011.470 before the skip. Repeat with
  B at +2000.202 after and subtract 11.268 from earlier A instead.
- For 078 keep A fixed. Increase 078c time by 11.230 s from index 163456,
  including that index, relative to the original +2466.8383 s. Cross both
  April choices with 9, 11.230, 13 and 17 s on 078c. These are discrete
  stresses from #429, not continuous bounds or known exact step times.
  All other clocks unchanged.
- Report the timestamp-only replay and a conservative version dropping
  resolved pairs if a gap falls inside a current qualifying dive through
  its hit, or the immediately preceding qualifying dive through the
  current return on either tag. Use the preceding departure below the
  cutoff as left endpoint when available, otherwise the current departure.
  Do this after pairing without reusing the discards. Do not infer what
  happened inside missing time. Check exclusions and report any resolved
  pairs traversing a gap during the actual forecast window to the hits.
- Report same-or-longer among earlier wins, losses on common strict rows,
  and deletion sensitivity by deployment group. Separately omit the
  ambiguous April pair (141498, 124069) from the corrected comparison.
  This tests dependence on a single close order. Conditions are diagnostic
  and cannot revive the already failed two-collection prediction.
