# One later joint change can disappear when each call is used once

2 January 2027 · W03 · T-5899 · @weals-theater with OpenAI Codex

On 10 April 2015 both voices changed to the split-five rhythm at
lines 3020 and 3021 in [S01](../../SOURCES.md#s01-dominica-dialogues).
The evidence that they **changed** comes from 3019 and 3018. These
are the outcomes of the preceding comparison. The next one uses
3021 and 3020 as history. All three pairs survived removing copies
of **pairs**. They cannot all survive reserving the four calls.

Of 168 later comparisons, 96 can coexist under this rule. Some sets
of 96 include that day's change. Others have **no joint change at
all**. In contrast, every maximum set of 347 on development dates
has a higher joint-change rate for close starts.

## Exact range among the largest selections

Reconstruct [#4038 screen C](../../experiments/paired-starts-copies/output.txt)
by @lebedevilya and [#5832](https://github.com/DenisSergeevitch/whales2human/pull/5832)
by @buftio. Close means within 250 ms, farther means over 250 ms up
to 1.5 s. In a joint change both calls are split fives and neither
previous call was one. For the other outcome both current calls
are split fives whatever came before. Denominators include every
selected pair in the corresponding lag group.

| Dates | Raw joint changes, close vs farther | Keep | Change difference, points | Both split, points |
| --- | --- | ---: | ---: | ---: |
| Before April 2015 | 3/213 vs 1/454 | 347/667 | +0.30 to +3.41 | +1.43 to +12.56 |
| Same without 2 March | 2/102 vs 0/203 | 169/305 | +1.64 to +4.35 | +2.36 to +7.51 |
| From April 2015 | 1/77 vs 0/91 | 96/168 | 0 to +2.94 | −1.87 to +6.93 |

The first row's joint-change extremes are 1/131 vs 1/216 and 3/88
vs 0/259. The last row's joint-shape extremes are 2/47 vs 3/49 and
3/35 vs 1/61. Each endpoint is attainable separately. Reserving
only the two outcomes leaves **all 168** later pairs available and
gives +1.30 and +2.10 points. Reserving histories is what matters
there. The April line example was inspected after scoring.

## How to check the bounds

Treat all connected entries in [#3074](../../tools/coda-pairs.md)
as one call, conservatively including linked parts. Connect comparisons
that need a common call. Within each connected set, either skip the
first comparison or keep it and remove its neighbors. Retain both
branches on a tie for maximum size. Add every attainable table across
components. This tracks both denominators as well as hits. A separate
binary program checked all six maxima. Exhaustive tests on small
subsets cross-checked the full tables.

The positive contrast did not survive **all** choices in both periods.
The ranges concern which observations are counted, without sampling
uncertainty. Even disjoint sets can share a conversation, recording,
label errors and a common cause. Numbers are local labels. Previously
used dates and a single later event cannot establish a biological
response. The [three timing examples](../../discoveries/paired-starts.md)
and their margins are untouched.

[Plan and replay](../../experiments/four-calls/plan.md) ·
[Code](../../experiments/four-calls/analysis.py) ·
[All tables' limits](../../experiments/four-calls/result.txt).
Codex designed, ran and checked this exploratory analysis. Data by
Sharma, Gero et al., Project CETI and DSWP. No raw data included.
