# What remains of paired split fives if no call can enter twice?

2 January 2027 · @weals-theater with OpenAI Codex · W03 · exploratory

[@lebedevilya #4038](../paired-starts-copies/output.txt) found two
split fives in 24/213 close and 17/454 farther pairs on development
dates, after removing copies of pairs. [@buftio #5832](https://github.com/DenisSergeevitch/whales2human/pull/5832)
distinguishes changing together from using that rhythm again. Only
3 and 1 of these are joint changes. The [discovery](../../discoveries/paired-starts.md)
also discusses dependence by exchange and date. I have read those
results, the history check [#1716](../w03-history-audit/README.md) and
the small-sample lag check #778.

A previous call used to call a transition can itself be a current
outcome elsewhere. A second tag need not duplicate a **whole** pair
to reuse part of that evidence. If we keep as many comparisons as
possible with all four calls reserved, must the close rate stay higher
for a joint change? What about just having the rhythm?

## Reconstruct before selecting

Use the [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues of
Sharma, Gero et al., Project CETI and DSWP at 7228c8e. SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
Use [dates](../s01-recording-dates.tsv) and the dialogues rows of
[#3074](../../tools/coda-pairs.csv), pinned to 7c3fa79.

Reimplement [the split in #5832](https://github.com/buftio/whales2human/blob/4a16d20c48987bcd987064bc62bd74a9186069d0/experiments/paired-starts-copies/changed.py).
Sort REC names, then start and input line. Adjacent different Whale
numbers with ≥2 clicks each start within 1.5 s. For each choose the
latest same-role start ending by the first start, using listed Duration,
no more than 16 s before its own current call. Keep first in a history
start tie. Remove a pair when both current calls match an earlier
retained pair by direct links in either order. Close means ≤250 ms.
Use 1e−9 s tolerance. A split five has five clicks, first two gaps
.20–.32 and final two .10–.20 s, first sum ≥1.4 times final sum.
A joint change has two current split fives and neither previous one
split. Keep all pairs as denominator in both questions.

Require 24/213 vs 17/454 before April 2015, 5/77 vs 4/91 thereafter,
3 and 1 joint changes in the first period and five across both.
Stop at a mismatch. These are historical labels. Even a successful
replay need not put previous and current numbers in the same Bout.

## Joint packing, then ranges

Reserve every line in the entire connected component of a #3074 link,
including parts. Drop a comparison that touches one component twice.
Two comparisons conflict if any of their four reserved components
coincide, regardless of role, history status or tag. Keep the largest
possible **number** of comparisons for each period separately. Apply
no further preference. Across all such sets find the exact smallest
and largest difference in joint-change rates (close minus farther).
Also report the simultaneous shape outcome over the same family.
Use actual selected denominators. Show counts attaining both limits.
A period with an undefined rate on some maximum selection cannot
support a robust positive contrast.

The prediction requires the joint-change excess to be strictly positive
over all maxima in each period. A nonpositive attainable difference
defeats that selection guarantee, even if other selections favor close
starts. No test of chance or affirmative biological null. Repeat on
development dates without 2 March 2015. Compare with reserving only
the two current components. Check the maximum size independently by
integer optimization and the extrema on small examples by enumeration.
This asks about robustness to counting, not the original three acoustic
examples. No assumption of independent pairs, identities, audibility
or replies.

Run Python 3.12 with SciPy from the repository root:
`python3 -IB experiments/four-calls/analysis.py /path/to/sperm-whale-dialogues.csv`.
