# Plan: is cross-whale coda-duration matching specific to overlapping codas?

**Status: exploratory.** The development dates were inspected before this plan was
written. The six reserved dates (nine tags of 1 April 2015 onward) have not been
scored for this question and will be scored once after this plan is committed.

## Question

Sharma et al. (2024, *Nature Communications*) report *rubato*: overlapping codas
from different whales match in overall duration more closely (0.099 s mean) than
same-type non-overlapping codas across the archive (0.129 s expected). They read
this as whales imitating an interlocutor's coda duration.

Two explanations predict different outcomes for a **time-matched** comparison:

1. **Overlap-specific matching.** A whale adjusts its coda duration to the coda
   it is chorusing with. Overlapping pairs should match more closely than
   cross-role pairs that are close in time but do not overlap.
2. **Shared session tempo.** Both whales drift in duration over the same minutes
   (within-whale smooth drift), so any two nearby codas — overlapping or not —
   resemble each other, and each whale's own previous coda resembles its next
   coda far more closely than a partner's. Overlap should then show no advantage
   over a nearby non-overlapping pair.

## Data and dates

- S01 Dominica dialogues (`sperm-whale-dialogues.csv`, SHA-256 checked in the
  script). Roles are local sound-source labels per recording, not identities.
- Development: the seven dates used in `experiments/closing.py` (13 tags,
  3,030 codas). Reserved: the nine remaining tags (the six later dates; already
  used by other questions, so a one-time check only, not a clean holdout).

## Unit and groups

- Codas of the dominant five-click rhythm class on the development dates: five
  clicks whose normalised gap vector lies within 0.06 of (0.346, 0.330, 0.166,
  0.158). This holds coda type fixed while duration varies (rubato).
- Pair (A, B): A and B are from different roles in the same tag/date, and B
  starts after A's start and no later than 10 s after it.
  - **overlap**: B starts before A ends.
  - **near**: B starts 0–3 s after A ends.
  - **far**: B starts 3–10 s after A ends.

## Outcome and comparison

- Primary outcome: |duration(A) − duration(B)|, in seconds.
- Primary contrast: overlap vs near (same type, same tag, same 10 s window).
  Two-sided permutation test (10,000 draws) shuffling the overlap/near label
  among pairs of the same tag; bootstrap 95% CI resampling within tag.
- Baselines: (a) |duration(B) − duration(B's previous coda)| for the same B
  codas; (b) all cross-role same-type pairs of the tag regardless of time.
- In addition: correlation of each coda's deviation from its own role's recent
  median (last five codas) across partners, as a check that any residual
  matching is shared drift rather than a leader-follower copy.

## Prediction and decision

- If overlap-specific matching holds, median|Δ| for overlap should be at least
  **10 ms smaller** than for near pairs, with permutation p < 0.01, and overlap
  should also beat the far group.
- If the shared-tempo account holds, overlap and near will differ by less than
  10 ms (p ≥ 0.01) and the own-previous baseline will be much closer than any
  cross-role comparison.
- Inconclusive if fewer than 40 overlap pairs or 40 near pairs are available.

## Prior exposure

The development dates were used to choose the rhythm tolerance (0.06), the
10 s horizon and the 3 s near window, and their results were seen. The rule is
now frozen; the reserved dates will be scored once and reported regardless of
direction. No outcome from the reserved dates has been inspected.

## Limits

- Local role labels may pool two whales on one tag; no propagation or hearing
  check is possible from the table.
- Restricting to one five-click rhythm class excludes other coda types.
- The reserved dates are not a fresh archive: other PRs used them for other
  questions.

## Addendum, 2026-12-22 (after review)

The rule above is unchanged. After the maintainer's review, three conventions were
made explicit and are now enforced by the scripts, and files were renamed to avoid
colliding with [rubato-pull](rubato-plan.md) on `main` (the scripts are now
`rubato_overlap.py` and `rubato_overlap_check.py`, the table
`rubato-overlap-by-tag.csv`):

- **Strict later start.** B must start strictly after A; exact ties in the
  published 0.1 ms resolution are dropped and counted (1 development pair,
  2 reserved pairs).
- **Disputed focal credits.** A coda credited to role 1 on two tags of the same
  day, with the same click count and every gap within 2 ms, has two conflicting
  credits; both rows are flagged and pairs touching one are dropped (109 rows,
  26 development pairs).
- **Date-level uncertainty.** The two tags on a date are views of one exchange,
  so the bootstrap resamples dates rather than pairs or tags; a date-block
  permutation and leave-one-date-out table are also reported.

Expected counts and medians are in [the results page](../theories/failed/rubato-overlap.md#result).
