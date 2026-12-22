# T-NEW · Does the coda type a tagged whale just heard predict its own next type, when whales are held out?

Frozen before any outcome of this question was computed. Owner @cheack. Agent: Claude Code. Analysis code: [wearer_heard_type.py](wearer_heard_type.py).

## Question

If a tagged whale (the **wearer**) copies or follows what it has just heard from another voice, the heard coda's type should improve a forecast of the wearer's next coda type beyond the wearer's own last type. **Rival:** the wearer continues its own repertoire, and both whales share the same bout state, so the heard type adds nothing once the wearer's own last type is known.

Earlier tests of related cues split by date ([T-257](../theories/failed/matched-repeats.md), [T-135](../theories/failed/type-switch.md), the `cross-transition` item in that series). The [ledger](../SOURCES.md#which-recordings-overlap) notes that a date split does not separate wearers who were tagged on several dates (FORK, TBB, SOPH, LAIUS, JOCASTA). This plan holds out whole groups of connected wearers and dates, scores a full transition table instead of a single match flag, and adds a placebo cue that the wearer could not yet have heard.

## Definitions

- **Data.** [S19A](../SOURCES.md#s19a-retagged-deployment) retagged table, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Columns used: `Tag`, `TsTo`, `Duration`, `guy_coda_type`, `Focal`, `IDN`, `Date`. Wearer coda = `Focal` 1. Other-voice coda = `Focal` 0. Rows with blank `Focal` (sw133b) are excluded, as is sw114a (1 row).
- **Dates.** The table writes March and May in Hebrew on some rows (`02-מרץ-2015` and `02-03-2015` are one date). These are mapped to numbers before grouping, a data-handling decision made from the date column alone.
- **Type classes.** `1+1+3`, `5R1`, `4R2`, `10i`, `5R2`, and `other` (chosen from overall type counts, which contain no sequence information).
- **Opportunity.** Two consecutive wearer codas P then X on one tag, with gap start(X) − end(P) in [1, 20] s. Heard coda H is the last other-voice coda that starts after end(P) and ends no later than start(X) − 0.5 s. Abstain if no such H, if any other-voice coda overlaps [start(X) − 0.5 s, start(X)], or if P, H or X lacks a type.
- **Prediction time.** Start of X. Its type is unknown then. P and H are known.
- **Outcome.** The class of X.
- **Baseline M0.** Class distribution of X given class of P, from training groups only, additively smoothed (pseudo-count 1 per class).
- **Test M1.** Class distribution of X given class of P and class of H, from training groups, shrunk to M0 with weight α = 5: (n(P,H,c) + 5·M0(c|P)) / (n(P,H) + 5). M1 equals M0 when H carries no information.
- **Groups.** Connected components of tags joined by a shared wearer `IDN` (Focal rows) or a shared `Date`. All views of an encounter and all dates of one wearer then stay together.
- **Score.** Held-out log loss in bits per opportunity. Gain = M0 loss − M1 loss, leave one group out. Report the pooled gain and the equal-group mean.
- **Shuffle control.** Permute H's class within tag 2,000 times (seed 20261222), refit and score. p = (1 + shuffles with gain ≥ observed) / 2,001.
- **Placebo cue.** The first other-voice coda that starts after start(X) and within 10 s, which the wearer could not have heard. Same model and shuffle. A real hearing effect must exceed the placebo gain.
- **Power.** Plant a copy effect on training data: with probability q replace X's class by H's class, q in {0.05, 0.10, 0.20}, 100 runs each, and apply the decision rule below.

## Decision rule (frozen)

- **Support** needs all of: pooled gain > 0, positive gain in at least two thirds of groups with 20 or more opportunities, shuffle p ≤ 0.05, and real gain greater than placebo gain.
- **Fail** if the pooled gain ≤ 0 or shuffle p > 0.20.
- **Inconclusive** otherwise.
- Uncertainty: per-group gains, drop-each-group range, shuffle distribution. Codas are not independent trials. Report the largest group's share.

## Status of the data

Every S19A date has been used before and is spent or development ([encounters.csv](../tools/encounters.csv)). Related type forecasts on these tags failed by date. This is therefore **exploratory on spent data**: a sensitivity check of the date split, not an independent replication. Support could not promote any check on the translation bar. I have computed only counts of types and tags, not the outcome of this model.

## Data already examined

Type frequencies and tag row counts in the pinned table.
