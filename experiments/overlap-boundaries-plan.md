# T-129 · Can stable counts hide a different overlap?

@weals-theater with OpenAI Codex, 2026-12-21. **Exploratory.**
This is the public record of a local sensitivity analysis, written up
after seeing the outcomes. The sample, alignment, statistic and support
rules were fixed locally before a one-REC pilot. Checking unmatched
groups, inspecting a clock discrepancy and crossing their effects were
successive follow-ups on seen data. No held-out or independent sample.

## Fixed comparison

Use [Sharma et al. S01](../SOURCES.md#s01-dominica-dialogues) dialogues
and [Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment) from
the Dominica Sperm Whale Project. Check both ledger hashes. From
[T-129's seven development views](../theories/current/role-free.md)
pick the largest common full REC per date by the smaller row count,
then the five largest of those, ties by ascending REC. This favors
dense recordings. Use sw106a002_9999 (pilot), sw061b002_14375,
sw078a001_3209, sw085a002_9376 and sw090a004_29065. Count each date
once. No inferred silence across gaps or joining of truncated REC keys.

Reconstruct times from TsTo and the first nClicks−1 positive intervals.
Reject incomplete vectors. Within a REC require starts within 500 ms
and at least three time-ordered clicks within 2 ms each, skipping at most
one per side. The first two aligned gaps must agree within 2 ms each.
Accept mutual singletons. Use no role, history or supplied pair fields
in the lookup. Retain known local Whale labels in both for scoring.

Use T-129's **unscreened** ordered count O of B starts strictly inside A
with different labels. E sums duration(A) divided by REC span for each
eligible ordered pair. Repeat allowing any labels on the same rows.
Pool by sums. Test O/E > 1 in each annotation and after omitting each REC.
Require E ≥ 5 and three contributing dates overall, two and a defined
ratio after each omission. A direction change between tables or on any
deletion defeats stability. These are descriptive floors. The interval
uses the eventual ending, so this is retrospective with no prediction
time, response horizon or known recipient. Timing-based label assignment,
common activity, duplicates and segmentation are rival explanations.

## Follow-ups

Enumerate nonoverlapping subsets of two or more unmatched series against
one unmatched series in the other table, either direction. Require every
click within 2 ms, same total count, first two gaps within 2 ms and no
competing group. Keep the sw106a discrepancy separate. Check its three
pieces by exact internal rhythm and verify surrounding clocks independently
of starts. It fails the absolute-time gate.

Keep the original pairs as the primary result. Add the four complete
groups and the flagged case only as a diagnostic. On each table's times
in the other four RECs, cross the four binary boundary choices with both
time versions and both groupings of the 23 clicks on sw106a. Keep roles
fixed. Track directed pairs by the first click of each series and inspect
gains and losses, even with identical totals. Recompute E and every
recording deletion. Count no alternative layout as a new observation.
