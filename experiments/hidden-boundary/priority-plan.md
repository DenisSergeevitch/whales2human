# Would a check of the gaps on one date settle the saving?

T-4557 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Follow-up after the original scores and the repair check.**
The first calculation found 340 vs 239 and 207 vs 195, with 32
of the 54 possible joins on sw061b, 2 March 2015. One example at
239 uses 24 bridges overall. Removing the whole date changes both
arms. Instead keep all its short gaps available. How much can
joining on the *other* dates achieve? Unlike
[#4238](https://github.com/DenisSergeevitch/whales2human/pull/4238)
and [#4286](https://github.com/DenisSergeevitch/whales2human/pull/4286),
every hypothesis here allows only isolated losses, one per listed
gap, with no additions beyond the listed span.

Use the full original 2,829-start [panel and rules](plan.md) after
the tag cut, before the later [row changes](repair-plan.md).
Use unrestricted spacing within those rules. At most 306 missing
starts gives the planned 10% saving against 340. Also check 239,
the smallest cost with rejoining. For each ceiling minimize the
number of sw061b bridges among all nonpositive reconstructions.
Predict that at 306 at least one such bridge is essential
**in number**, even allowing any combination of the 22 others
and all internal additions. One nonpositive example using none
defeats this prediction. Give the minimum score at the last failing
and first successful count. Find the erasure threshold if every
sw061b bridge is forbidden, searching through 340. Cross-check by
allowing only fixed blocks on sw061b and free joins elsewhere.

Distinguish that count from a unique location. Forbid each
sw061b bridge separately, leave all other options open and
count how often this forces a positive minimum. Name essential
gaps by ordinal in the 32 time-ordered eligible long gaps.
Check that the fully relaxed bounds agree with the original
program. For small synthetic chains compare all two-budget
minima to exhaustive insertion and role choices.

This asks what omission patterns one would need to exclude in
continuous audio. The tags and matching REC fields do not certify
coverage, and the short [S07 clips](../../SOURCES.md#s07-wham-clips)
alone cannot certify intervening silence. We do not infer silence,
read audio or assert any true bridge. No new encounters or
independent replication.
