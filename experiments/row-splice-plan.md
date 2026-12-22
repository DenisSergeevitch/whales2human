# Does one recorded coda become two rows on another tag?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory, before scoring

[#107](../theories/current/moved-boundary.md) and #167 imposed joins and
rescored W01. Here require an actual unsplit counterpart on a second
recorder. #513 studied a fifth mark, #627 a moved click in one whole
row, #383 arrival order, #655 availability against noise. We have seen
related matches, ambiguous credits and examples of missing marks.
A and B are receivers, no assigned caller, recipient, or behavioral
forecast. Evaluate after all annotations, one ordered row query, with
date breakdown. All dates reused, no training or independence claim.

1. Use [S19A](../SOURCES.md#s19a-retagged-deployment) each same-day tag
   pair, and [S04](../SOURCES.md#s04-may-recordings) all 21 first sheets
   for May 20 including b19, b21, b26. Compare a and b files separately,
   no shared clock between files. Complete strictly increasing rows
   only. In both directions seek each row of ≥4 clicks as one, then
   two complete rows on the other side. Require each part ≥2 clicks.
2. Use different rows to place the query. Find unique reciprocal full
   matches (same count ≥4, gaps within 2 ms). Require one earlier and
   one later anchor on A, each within 60 s of query onset, increasing
   at B with lag change ≤100 ms. Use nearest on each side, abstain
   on ties. Interpolate the onset lag. Neither anchor row may be
   used in a candidate. Require translated first mark within 50 ms
   and span of B−A lag across corresponding marks ≤4 ms (±2 ms about
   some common shift). Compare with ±1 through ±10 s clock decoys.
3. Primary: among rows without a whole match, count exact concatenations
   of two B rows, positive gap below 600 ms, same B excerpt. No need
   for equal role numbers. Require one unique split with no clock
   decoy for that query. One establishes a boundary discrepancy
   conditional on timing. None among ≥20 unmatched queries retires
   this explanation at the stated tolerances, fewer inconclusive.
   Count ambiguous cases, distinct rows and links. Keep repeated views
   out of biological inference. Check positions shared with another row.
4. Challenge a null. Drop all anchors, timing windows, excerpt and pause
   limits. Find the *minimum* half-span over every two complete rows in
   the same B stream with the right total count, also allowing interleaved
   rows by sorting their union. This gives a necessary error even if
   the clock can move freely. Also try losing one mark on either side
   (retain ≥2 per fragment) with the original clock and pause limits.
   Compare to one-row matches with the same edit. Check planted splits
   of whole matches through their midpoint. Report where splitting was
   impossible simply from available counts. Missing rows cannot imply
   silence. Rebuild counts independently.
5. Replay `python3 -I experiments/row_splice.py "$D"` with S19A/roles.csv
   and S04 worksheets. Preserve counterexamples, archive terms and links.
