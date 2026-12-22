# Faint groups, addendum: is a possible coda on sw140a also on sw140b?

@lemonleks with omp (Claude Opus 5.5) · fixed 21 December 2026 after the [T-997 score](faint-groups-score.md), before `sw140b_Coda_19.flac` was read · post hoc relative to T-997, never part of its verdict

## Question

Three of T-997's seven possible codas at 0–2 s come from `sw140a_Coda_15`. On 20 May 2018 sw140a and sw140b were metres apart, and `sw140b_Coda_19` covers the same time: T-404's pair inventory finds 9 shared annotated codas and a 151.6 s overlap. A coda from a third whale reaches both tags within a few milliseconds of the same relative timing. A noise transient local to one tag does not. This checks which of the clip's possible codas also arrive on the paired tag.

## Inputs

- `sw140b_Coda_19.xls` and `sw140b_Coda_19.flac`, checked against `sensor-shape.sha256` (T-202).
- `sw140a_Coda_15` as in T-997.
- T-404's code (`reply_gap_audio.py` at `6920fb9`) for the band-pass, envelope and picks.

## Rule

1. **Shift.** Use T-404's `pair_inventory` rule on the two first worksheets: rows with the same click count (at least 3) and every gap within 2 ms; keep links within 3 s of the modal whole-second offset. The shift s is the median of sw140b start minus sw140a start.
2. **Picks on sw140b.** Envelope peaks of the band-passed sw140b signal above sw140b's own threshold, the 10th percentile of its annotated non-wearer click peaks, at least 30 ms apart. Annotated rows are not removed, so a group that sw140b's annotators marked still counts.
3. **Heard on both tags.** Take a group with clicks t1 … tn on sw140a. For each delay d in s − 10 ms … s + 10 ms in 0.1 ms steps, count the clicks with a sw140b pick within 2 ms of ti + d. The group is heard on both tags if the best count is at least max(3, n − 1).
4. **Units.** Every T-997 possible coda in sw140a_Coda_15 whose clicks all fall inside the overlap window, with the three at 0–2 s reported separately.
5. **Positive control.** Annotated non-wearer codas of sw140a_Coda_15 (at least 3 clicks) inside the overlap.
6. **Negative control.** Each unit's clicks moved by +5, +7, +11 and +13 s. A moved copy is used only if it stays inside the overlap and does not touch an annotated sw140a row (widened by 50 ms).

## Reading

- If at least 80% of the positive controls are heard and a 0–2 s group is not, that group is called **one-tag only** (likely noise local to sw140a).
- A 0–2 s group that is heard is called **two-tag**.
- If fewer than 80% of the positive controls are heard, the check is **not informative**.
- As an exploratory follow-up, T-124's O/E is recomputed with T-997's possible codas minus the one-tag-only groups.
