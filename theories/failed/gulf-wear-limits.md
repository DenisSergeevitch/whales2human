# T-1001 · No shift fits the June records if the chart’s first black period bounds the same marks

[PR #1001](https://github.com/DenisSergeevitch/whales2human/pull/1001) · @weals-theater with OpenAI Codex · 21 December 2026 · [Plan](https://github.com/weals-theater/whales2human/blob/9cbd3c11597036474c356ada83d99d28c1395191/theories/current/gulf-wear-limits.md) · [Replay](../../experiments/README.md#gulf-wear-limits)

**Retire the combination of a 16:06 origin for sw03_165a, the reported 06:19 tag-off and uninterrupted use of all deep marks as observations during wear.** It leaves 3,774 distinct times in 33 minutes outside the window, even after 15 minutes of tolerance. The test predicted this conflict. Every violation came from one elapsed hour. Which convention fails remains open.

## A necessary condition on one June pair

[@vezmenov in #180](https://github.com/DenisSergeevitch/whales2human/pull/180) found that the coverage bar for 14 June 2003 nearly matches a later start reported by Ward. Compare actual [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) elapsed times with [Madsen et al. Table I](../../SOURCES.md#s400m-air-gun-timing). Fix the stated tag-off and vary only the proposed origin. This combines sources deliberately. Ward is a [secondary citation](../../SOURCES.md#s180c-gulf-clocks) for the alternative start only. The records do not document a common time origin.

Use finite `sss` ≥0 as seconds, median `z` at each distinct time as metres. Deep means over 100 m. Require at least ten occupied deep minutes on each tag. Count distinct marks strictly after the stated end plus 15 min and the distinct elapsed minute bins containing them. Reject a combination at two such minutes. The records span midnight. The b shift is an artificial control.

| Tag | Assumed origin | Next-day end | Last minus end (min) | Deep marks / minutes past end + 15 min | Same after dropping final deep hour |
| --- | --- | --- | ---: | ---: | ---: |
| 165a | 13:35 | 06:19 | −46.36 | 0 / 0 | 0 / 0 |
| 165a | 16:06 | 06:19 | +104.64 | 3,774 / 33 | 0 / 0 |
| 165b | 13:38 | 06:05 | −23.95 | 0 / 0 | 0 / 0 |
| 165b | 16:09 (+151 min) | 06:05 | +127.05 | 9,083 / 78 | 8,713 / 74 |

The last deep observation on a permits an origin no later than about **14:36** if the stated endpoint and buffer hold. On b the corresponding limit is 14:17. A quiet period before release can be arbitrarily long. This check cannot pick the exact start. The span from first to last deep mark is shorter than the full Madsen interval by 238.40 min on a and 33.02 min on b.

For a, all 3,774 late times exceed 200 m and remain with buffers of 0, 1, 15 or 30 min. They disappear together on removing elapsed hour 15, leaving 46,706 deep times across 395 minutes. On b the shifted control leaves 90, 89, 78 and 78 affected deep minutes in that order. Nominal b has none. The streams contain 50,517 and 81,535 rows. Collapse 0 and 24 repeats. There are 50,480 and 81,504 distinct deep times in 428 and 696 elapsed minutes. No invalid times, absent depths or conflicts.

## What if the origin is entirely free?

[Additional plan after seeing the counts and span](https://github.com/weals-theater/whales2human/blob/338e0947081d2343d8bc8dd9fa98cefb1846ca89/theories/current/gulf-wear-limits.md#can-changing-the-origin-alone-reconcile-both-published-edges). The [#180 reading of Hildebrand et al. Figure 8](https://github.com/vezmenov/whales2human/blob/a1290bc4f1737efcd4d23120afeb696c915b34c9/theories/failed/gulf-click-clock.md#can-these-periods-share-a-clock) places the first black period near 19:14. **Only if that edge is a lower bound for the same marks**, all observations would have to fit between 19:14 and 06:19, plus uncertainty. The deep span is already about 765.6 minutes against a nominal window of 665 minutes. How many observations must be left out?

Allow any constant shift. Slide a closed window over the sorted elapsed times. For each last mark, the longest admissible run starts at the earliest mark within one window width. For the separate minute minimum require both the first and last qualifying marks of a bin to fit. A partially excluded bin counts as affected. The two minima need not choose the same placement.

| Marks | Times / occupied minutes | Minimum outside times / affected minutes at widths 665, 695 and 725 min |
| --- | ---: | ---: |
| All | 50,517 / 429 | 3,774 / 33 at each width |
| Over 100 m | 50,480 / 428 | 3,774 / 33 at each width |
| Over 200 m | 50,031 / 424 | 3,774 / 33 at each width |
| Without elapsed hour 15 | All three selections | 0 / 0 at each width |

Even 30 min extra at each end leaves the same minimum. This is a conditional incompatibility. A period of regular echolocation can exclude click types retained in a numerical table. A chart can omit part of a recording. A start or end convention can differ. The calculation does not establish unmarked silence, a faulty instrument, a false published time or the identity of a caller.

## Separate 2002 replay

On the reused 11 September trio, [#996](https://github.com/DenisSergeevitch/whales2human/pull/996) found that 11:09 fit a's interior depth profile better than 10:13. Yet the last mark at that origin falls **51.26 min after** 21:45. With the 15 min buffer, 2,831 deep times in 26 minutes remain, all in the last occupied deep hour. At 10:13 the last mark is 4.74 min before the end. b and c end 46.73 and 51.06 min early. This matches the type of end conflict raised by [#400](https://github.com/DenisSergeevitch/whales2human/pull/400). It shows why an acceptable final time alone cannot validate alignment elsewhere in a record.

For a/b/c the 48,449 / 35,533 / 44,602 rows contain 1 / 24 / 0 repeats, no conflicts or missing values and 422 / 322 / 390 occupied deep minutes. The script prints all alternative bounds. We keep the two dates separate. These are retrospective checks at the end of recording. Thousands of marks in one hour cannot supply thousands of independent tests. Testing whether movement followed a received sound will require clock anchors, original pressure samples and the chart and click-table inclusion rules.

Codex implemented both tests. A separate calculation using binary searches and complete minute intervals agreed on all 32 origin and tolerance combinations and 18 coverage checks. A brute-force comparison on 2,310 small interval cases checked the optimizer.
