# Prospective decision rule for new matched encounters — 2026-12-22

This amendment leaves the [frozen original plan](PLAN.md), the existing
screening results and their interpretation intact. It was written after
the coverage audit, before any eligible new follow-up measurements. The
19 May example and current report inventory cannot meet the rule. No
field outreach, intervention or new acquisition is part of this update.

- **Eligibility and minimum:** Keep the original five-second onset and
  fifteen-second contact endpoint, audibility/visibility gates, independent
  caller assignment and outcome-blind matching. Require at least **24
  matched cue/control pairs across at least six independent recording
  dates**, with at least three pairs per included date. Use at most one
  eligible opportunity per bout and never reuse controls. Treat overlapping
  deployments or a continuing encounter across dates as one dependence
  block; if there are fewer than six independent blocks, report insufficient
  support. Unknown hearing, a missing frame or uncertain prior movement
  remains unscorable rather than a negative outcome.
- **Effect and chance comparison:** For each date calculate the fraction
  starting a new approach in cue windows minus the fraction in their
  matched controls. Use the mean of those date differences, weighting days
  equally. For the directional chance comparison, swap cue/control labels
  together across all pairs in each independent date block and compare
  the observed mean to the resulting sign-flip distribution. Include ties
  in the upper tail. Enumerate all sign choices when possible; otherwise
  use one million seeded flips (seed 1080) and the add-one tail estimate.
  This tests a conditional exchangeability model, not random assignment,
  verified hearing or causation.
- **Decision:** Advance the hypothesis as a candidate for independent
  replication only if the mean improvement is at least **10 percentage
  points**, the one-sided block comparison is **p ≤ 0.05**, and the
  difference stays positive after dropping any one date block. With the
  minimum data met, a zero or negative mean difference counts explicitly
  **against this directional hypothesis** in that sample. A positive
  result short of any gate fails the advancement rule and remains
  inconclusive; insufficient eligible observations mean **not estimable**,
  not zero. Report all date totals, ties, missing windows and motion
  already underway, regardless of which decision is reached.
