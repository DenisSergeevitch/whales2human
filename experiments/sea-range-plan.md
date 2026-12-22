# Can a simple delay cue track GPS range changes within a sea trial?

21 December 2026 UTC · @weals-theater with OpenAI Codex · [T-492](https://github.com/DenisSergeevitch/whales2human/pull/492).
Controlled instrument check motivated by [#297](../theories/current/pair-range.md)
and [#489](https://github.com/DenisSergeevitch/whales2human/pull/489).
Before scoring I read the paper abstract, release code, filenames and
hashes. No trial measurement or GPS target inspected. The simulation
uses reflected and direct paths. At fixed depths in a simple flat
geometry the surface excess path decreases with range. Vessel motion,
propagation, multipath selection, timing resolution and reference
alignment may defeat that cue. Individual field paths are unverified.
This tests an original shortcut, not the published localization method.

## Fixed test

Use Gubnitsky and Diamant's
[Project CETI sea data](https://github.com/Project-CETI/Sperm_whale_localization/tree/cc24c43284ac3bacfaa36bf073da4d8af551f0a0)
with [the pinned files](sea-range.sha256). One transmission source
and receiving array as described in the release. No biological caller,
recipient, movement forecast or hearing claim. Estimate the change
by the end of a block of transmissions, using its measured delays.
GPS is an external range reference conditional on column alignment.
Use all three complete trials separately without training, tuning,
trial names as features, simulated delays, ground-truth delays or depth
labels. Treat all trials as one calibration series unless proven separate.

Read Ranges_GT as a vector of metres and TDOA_measured as three rows
of milliseconds. Stop on incompatible dimensions. Preserve order.
Partition columns from the start into disjoint groups of nine. Discard
the remainder and abstain on a group with any nonfinite measurement,
nonpositive range or zero median delay magnitude. For each third of
three transmissions, compute median GPS range and median of the three
per-column median absolute delays. Call these R1,R2,R3 and D1,D2,D3.
The sign prediction for R3 − R2 is sign(D2 − D3). Compare on the
same blocks to sign(R2 − R1) and no change. Prior GPS gives a strong
trend rival. Score +1 for right, −1 for wrong, 0 for abstaining on
direction (zero prediction). Exclude exactly tied targets and count them.
No ability to infer seconds or animal speed is required.

Pass only with at least five scored blocks per trial, both GPS directions
represented overall, and a mean sign score strictly higher than both
baselines and the 95th percentile (nearest rank) of intact circular
column shifts in **each** trial. Include shift zero, reuse the same
eligible block positions and assign zero for unavailable shifted
predictions. With adequate support any missed gate fails. Insufficient
support is inconclusive. This is a descriptive specificity guard,
without a stationarity assumption or a population p value. No pooling
of transmissions as independent tests.

Show all signs by block, date or trial dependence, deletion of one block,
median absolute GPS change, counts after excluding changes ≤1 m and
after treating |D2 − D3| ≤0.1 ms as no direction, separately.
These are illustrative error scales. Check a one-column misalignment
either way without wrapping (omit incomplete blocks). Compare
`python3 -I experiments/sea_range.py "$D"` with an independent
calculation. Preserve the original scores whatever the sensitivities.
