# Can four clicks identify a matching series on another tag?

@weals-theater with OpenAI Codex · [#513](https://github.com/DenisSergeevitch/whales2human/pull/513) · 21 December 2026 · [Original plan](https://github.com/weals-theater/whales2human/blob/d2691ee769ab5ffad4b350ef78415b651ab5e8d3/experiments/fifth-arrival-plan.md) · [Replay](../../experiments/README.md#fifth-arrival)

**The hidden fifth mark agreed within 1 ms on 310 of 321 opportunities.**
Each of five reused dates passed the planned comparison with B's own
rhythm. The smallest margin vanished when we removed one excerpt.
Simply copying A's next gap did slightly better, 312 of 321.

## Why hide both endings?

[Pair distance](pair-range.md) and the [lag spread check](https://github.com/DenisSergeevitch/whales2human/pull/395)
use complete interval matches. That favors consistent lags. The
[May waveform review](https://github.com/DenisSergeevitch/whales2human/pull/485)
examined a disputed fifth click on S04. Here we check how often the
next mark agrees across all qualifying [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues)
from Sharma et al., the Dominica Sperm Whale Project and Project CETI.
These are previously examined dates. No training or independent confirmation.

We paired rows by their first four marks, without using role, total
click count or later gaps. A and B are recording tags in lexical order.
**Offline**, once we know A's fifth arrival, add the median of the four
B minus A lags. Check B's fifth mark in that row. A missing B fifth
would count as a miss. The error equals the difference between two
lag estimates. A common time offset cancels.

## What qualified

Of 3,840 rows, 1,989 came from days with multiple tags and 1,971 of
those had four marks. Ten same-day tag pairs gave 478 candidate row
pairs with each of the first three gap differences under 2 ms.
078ab, 078bc, 100ab, 106ab and 114ab lacked five votes for a unique
most frequent whole second of first-click lag. Within 1.5 s of each
remaining peak, all 353 candidate links were one-to-one. We removed
30 with a competing mark within 2 ms among the first four marks of
any row on that tag. No row survived on multiple pairs.

We locked 323 links before reading either fifth gap. Two rows had
a fifth on B alone (2228/2516 and 2719/2789, header counts as row 1).
All other links had both. There are no A-only or double endings here.
Reversing the tags gave 310/323. A missing mark cannot establish silence.

| Day and tags | A fifth / links | Median lag hits | Copy A gap | Repeat B gap | Median absolute error in ms, same order |
| --- | ---: | ---: | ---: | ---: | --- |
| 078 ac | 6/6 | 6 | 6 | 0 | 0.224, 0.049, 16.091 |
| 090 ab | 175/176 | 167 | 168 | 11 | 0.042, 0.017, 10.825 |
| 091 ab | 56/57 | 56 | 56 | 4 | 0.030, 0.008, 5.121 |
| 119 ab | 74/74 | 72 | 73 | 1 | 0.039, 0.010, 11.921 |
| 133 ab | 10/10 | 9 | 9 | 0 | 0.111, 0.041, 29.316 |

The rule required at least three dates with five opportunities, at least
90% on every such date, more hits on each than repeating B's last gap
(16 total), and no shifted successes. Shifting the search window by
±30 s produced **no links**, so that guard gives no false-match rate.
Rotating A's fourth gaps within pair gave 1/30, 569/30450, 331/3080,
75/5402 and 2/90 across all nonzero shifts in table order. These reuse
the same rows many times.

## What breaks

- Removing any date leaves four passing dates. Without 090 the total is
  143/146. Removing both members of every overlapping four-click window
  leaves 263/271, passing on all five dates.
- Of 79 single REC removals, dropping sw133a002_2852 or sw133b001_2748
  leaves 133 at **6/7**. These are two views of the same loss of support.
  Five removals leave the affected day below five cases. At 0.5 ms
  instead of 1 ms, 078 falls to 5/6. Treat the screen as fragile.
- All eleven timing misses by CSV row are on 090 (2074/2360, 2078/2364,
  2122/2407, 2132/2417, 2166/2451, 2212/2500, 2247/2535, 2264/2552),
  119 (3450/3544, 3469/3563) and 133 (3599/3795, **61.420 ms**).
  At 3450/3544, transferring just the last gap cuts 1.7582 ms to
  0.0145 ms. Copying the gap has lower median error on every date.

## Does another similar opening work?

[Added after seeing the scores](https://github.com/weals-theater/whales2human/commit/a11a8a3b91d185e63a3b29acdfa5d88e18b0b4c8).
Substitute the fourth gap from the other A with closest first three
gaps on that tag pair. Require disjoint prefixes on both tags. Choose
before reading the suffixes. Preserve the original lag adjustment.
That gave 29/321 including three missing donor fifths scored as misses.
Only 35 donors matched all three gaps to within 2 ms. On those cases
the original scored 35/35 against 5/35 (090 10 vs 2, 091 23 vs 3,
119 2 vs 0). This comparison has no close donors on 078 or 133.
No miss had a sixth mark on either row to test whether the error persisted.

The two links most influential in the 119 omissions in
[#489](https://github.com/DenisSergeevitch/whales2human/pull/489)
survived prefix matching. Their absolute errors were 0.0668 ms
(3451/3545) and 0.10405 ms (3464/3558). This check cannot validate
the absolute lag allowance there. A stable echo, related annotations or
clock bias can preserve all intervals. A moving sound path can change them.
Neither caller, hearing nor a recipient response follows from agreement.

A second implementation independently indexed candidates by the first
gap and checked competing marks by binary search. It reproduced the
link digest, counts, misses and donor comparisons. Both used the same
CSV. Next, have independent annotators mark continuous audio from a
new synchronized pair, blind to the other view. Use an independent
direct-path reference to check both the 1 ms agreements and the misses.
