# Follow-up after scoring the 250 ms rule

[Plan](yield-turn-plan.md) · [Initial scorer](https://github.com/artkruglov/whales2human/commit/6c32fd2fe3e5b653184a77d857a3804857345031)

The S19A run gave 118 opportunities, 80 pairs, 75 overlaps and
38 cases where A covered B's due time with the required lead.
There were zero handoffs under both the actual and substituted
endings. No change to the primary verdict or thresholds.

Additional **descriptive** checks, chosen after these counts.

- Rebuild from the CSVs with a separate reader and truncated starts.
  Print all five non-overlaps and count late starts among the 38.
  Check how many other-tag matches could be copies of the same pair.
- Remove *all* waiting requirements except non-overlap. At fixed
  starts, how often could earlier lengths alone change even this
  classification? Report the same check in the strict subset.
- Could the starts themselves have spread apart? For the planned
  within-section rotations also count actual starts within 250 ms,
  with the same predictions but rotated Y errors. Compare rotating
  Y's observed time from the issue tick, which keeps all returns
  inside the scoring window. Show results on dropping a date.

These checks condition on both starts being annotated. They cannot
recover missing calls, distinguish suppression from missing marks
or establish anticipation.
