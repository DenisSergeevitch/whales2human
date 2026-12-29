# What if the rows that contain several codas are split?

T-4557 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Supplement, after seeing the original thresholds.** The first
[plan](plan.md) and its decision stand. I know the separate calculation
of 340 vs 239 and 207 vs 195. I have read the reported faults in
[@sergey-nechaev's #4592](https://github.com/DenisSergeevitch/whales2human/pull/4592),
including the two clocks for line 3228, the proposed cuts and the
repair code. I have not calculated the revised thresholds. That audit
concerns published programs. Here the target is specifically the
unpublished crossing calculation on the first tag per date in #4557.
No new dates, animal assignments or test of behavior.

Take S19A and the encounter register in the first plan. Count the
flagged and split lines on the chosen tags. Editing only the click
fields within a row cannot affect this analysis. For a split use
[mend.py and rows.csv at 63d1ada](https://github.com/sergey-nechaev/whales2human/tree/63d1ada93015fb58ac7662abbdc28ba1c56016ff/experiments/s19a-rows)
twice, keeping all parts and appending later parts as in the default
layout. Require SHA-256 after CRLF to LF conversion in that order:

~~~text
ef3cc9354ed76bdcd763c9cb080787f31c097dda4bcdad508271ac068c2aac17
cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494
~~~

Use the default gap sums and separately `--s01` with the
[S01 dialogues](../../SOURCES.md#s01-dominica-dialogues), SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
Retain the inherited REC, tag and Focal for each added part,
without assuming they are true. Check 27 new rows on 24 splits and
keep the same sw106a cut at 30,625 s identified from the unsplit
table even if the credit counts change. No pooling or second-tag
omission list. Sort the chosen tags anew. Apply all earlier break,
eligibility, score and cost rules to the revised lists.

Recompute the original fixed versus rejoin comparison without
minimum spacing on each version, full and dropping its largest
date, including the 10% rule on both rosters and the scores on both
sides of each crossing. Report even a one-insertion difference, any
change in decision and whether the two clocks change the ordered role
or gap categories. Neither reconstruction is ground truth.
