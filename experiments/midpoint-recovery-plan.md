# T-91 · Can a missing continuation be heard?

Follow-up to [the scored plan](midpoint-plan.md) and [the missing-mark
bounds](midpoint-checks.md). Keep the original 140 scores, 48 unknowns,
four other abstentions, training sets and forecasts fixed. This is a
retrospective coverage audit. No new encounters or changes to the threshold.

**Already seen.** The [S01](../SOURCES.md#s01-dominica-dialogues) row
inventory, clip metadata, [W04's link](../discoveries/fourth-click.md)
to clip 1301, and a comparison with the
[Assayag table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/tree/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93).
The apparent extra gap at row 868 lands on the start of row 871. Row
1727 has a changed internal gap. Neither counts as a recovered outcome.
Score the former separately as a boundary sensitivity. No waveform
matches from this audit have been examined.

1. Look for the original recordings by deployment. For the undated
   [S07](../SOURCES.md#s07-wham-clips) clips, search **every** WAV in
   revision `a2e5d6dd02fc60343e1288c33314e14e8b7aa5be`. Use sharp
   transients on either channel (absolute first differences, up to
   40 peaks/s, 5 ms minimum separation). Align by one constant offset
   without using the proposed next gap. Require all of B's last four
   marks to fit within 0.75 ms of their predicted locations relative
   to the fourth. Also require two distinct other-role marks in the
   same recording from 1.5 s before B's last click through the original
   cutoff, separated from B and each other by >5 ms. Use a reversed
   B gap order as a decoy. Report partial matches. Treat overlapping
   clips as one possible event ([#83](https://github.com/DenisSergeevitch/whales2human/pull/83)).
2. Positive controls: check the published 1301 example, and mask the
   fifth click of selected-tag role-1 calls with a known fifth click
   within 500 ms. Count how often matching prefixes also locate that
   withheld click within 1 ms, separately for clips with enough audio.
   Report opportunity counts, never extrapolate recovery to unlinked calls.
3. For a viable missing case check uniqueness, coverage through 500 ms,
   competing marks from every role and delayed copies. Require a pulse
   after cutoff by 500 ms with a consistent stereo path and waveform
   compared with B's previous clicks, no rival assignment and independent
   review. A separate annotated start, a truncated clip, a correlation
   peak alone or an ambiguous call boundary cannot establish continuation.
   Require usable positive controls before accepting any new assignment.
4. Recompute the original equal-date scores with only verified extra
   outcomes and enough controls, keeping date weights and the original
   decision rule. Publish source locators and exclusions for all missing
   rows. Keep uncertain marks unknown even if no new outcomes qualify.
