# How many mistaken entries and missing starts together erase excess changes?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Before calculating the mixed boundary

[The fixed-list study](https://github.com/DenisSergeevitch/whales2human/pull/3974)
found 104 wrong assignments **or** 230 strictly internal additions.
[The extension with free ends](https://github.com/DenisSergeevitch/whales2human/pull/4036)
found 211 additions and studied the relation audit suggested by @lwroo,
including unknown assignments on genuine starts given an omission budget.
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
and [#4094](https://github.com/DenisSergeevitch/whales2human/pull/4094)
concern observation models. Their transition probabilities cannot
answer this question about a single finite roster. In particular a
two-channel check need not have independent misses.

Test whether the **joint** tolerance is as large as linear interpolation
of the separate tolerances suggests. I predict at least one pair with
E/104 + M/211 strictly below one where a nonpositive excess is possible.
At E=28 and M=144, roughly 1% and 5% of the recorded count, I predict a
positive minimum. Either prediction can fail separately. The intended
method must also handle entirely spurious recorded events at the same
unit price as a wrong role. I derived the possible reduction to role
edits before calculation. The forecasts above use known endpoint
scores on this same used panel. They are exploratory, without a new
holdout, chance test or claim of response.

## Fixed panel and error units

Use only [S19A](../../SOURCES.md#s19a-retagged-deployment),
[Assayag, Gero, Paradise and Diamant, DSWP recordings](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv),
SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Same selection as #3974. Take the first S19A view in each row of
[the encounter register](../../tools/encounters.csv) listing such
views. Sort per tag by decimal TsTo. Break at dropped entries,
changes of REC or gaps above ten seconds. Drop all starts tied in
that tag and nonbinary Focal. Keep singletons. Require 14 dates,
221 blocks, 2,888 recorded entries and 1,278 changes. Treat the
different versions of a date together. Repeat the boundary omitting
the date with the most entries, also replacing E,M in the second
prediction by floor(N/100),floor(N/20) in that subset. Retain every
other date. No animal identities, dates, source sequences or individual
fits in the outputs. See [known faults](../../tools/known-faults.csv).

Within these fixed blocks let E bound the total recorded rows that
have a wrong wearer/other assignment or must be deleted outright.
Let M bound all unlisted true starts, placed in any of the n+1 slots
of each original block, including its ends. Order of retained true
starts is fixed. Missing starts in adjacent slots can meet on deletion.
Counts, roles, error positions and rates may be arbitrarily dependent.
No joining, splitting or new blocks. No inference about unobserved
days or clock reversals. Score a completed block by its adjacent changes
less 2ab/(a+b) for completed binary counts a,b. Empty scores zero.
This statistic can be positive even for independent clocks.

## Verification

* Prove or disprove that a spurious entry need never be deleted in a
  minimizing explanation. Try restoring it with a neighbouring bit.
  Minimize over errors, retained composition and last bit, then place
  missing starts, treating constant retained words separately. Allocate
  costs across blocks by dynamic programming. Compare with direct
  enumeration including deletions through length five, up to two
  misses and two bad rows. Include empty completions and small
  multiblock cases. A mismatch fails the method.
* For every E through the first zero-miss failure find the **least**
  M admitting a nonpositive total. Check both sides with rigorous
  rounding bounds or exact fractions. Report all boundaries,
  worst discrepancy from the line joining endpoints, minima near
  both predictions and an independent computation of key thresholds.
  An ambiguous rounding interval counts as unresolved.
* Turn the mixed boundary into a prospective design assuming **neither**
  error count known. Independently sample each listed row with chance
  x and each original slot with chance y, each on the grid 0,.001,…,1.
  Require decisive verification of every selected row, including its
  existence. For each selected slot assume the chance all m omissions
  escape detection is bounded by q^m even conditional on earlier clean
  checks and the sample. Compare q=1/4 (two conditionally independent
  half-sensitive witnesses), 1/2 and 1 (shared blind spot possible).
  Any doubt or discrepancy stops the test. No retries.
* Bound the probability of passing when the true score is nonpositive
  by maximizing over the mixed boundary and the distribution of misses
  across slots. Compare externally warranted caps of 1, 3 and no cap.
  Try to disprove concentration as the worst case by enumeration.
  Minimize expected selected units Nx+(N+blocks)y on this grid at
  risk ≤.05, breaking ties by lower x. Verify feasibility and minimality
  by integer arithmetic. Predict the no-cap design requires y≥.95
  for q=1/4 even with perfect row verification. Compare to checking
  only the two pure-error endpoints. Count units selected before early
  stopping, without equating their effort. No row or gap verification
  has occurred. The bound can be conservative if score-minimizing
  placements differ from those hardest to detect.
