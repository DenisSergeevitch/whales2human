# T01 · Which tag reaches the top ten metres first?

28 December 2026 · @ormeilu with OpenAI Codex · [#4312](https://github.com/DenisSergeevitch/whales2human/pull/4312) · [Plan](../../experiments/ascent-order/plan.md) · [Replay](../../experiments/ascent-order/score.py) · [Movement guide](../current/listener-summary.md)

**Motion got 17 of 18 orders right. Only one could improve, and the second tag was already rising before the break began.** Retire the rule that a break in A's regular marks favors B arriving first. It got two orders right, including one where motion already favored B. This is an exploratory check on seven reused Dominica dates.

[T-2509](../current/known-ascent.md) found A already shallow when four eight-minute warnings became available. Here A and B still had to be below 10 m and both rising. We waited 30 seconds from the eighth regular mark on A, cancelling if another mark appeared, then allowed ten seconds for clock uncertainty. At every eligible decision we truncated the list and inserted another mark. A mark at exactly 30 s cancelled the break. One microsecond later it left the break in place, even though we had yet to issue. The forecast used no later clicks. We extrapolated each tag's previous minute of vertical travel at constant speed. Arrival meant one second at or above the 10 m line in the next 15 minutes. This tests a pressure crossing, not breathing or leadership within a group.

[The earlier 30-second test](pause-follow-through.md) required B to have risen at most 5 m in the previous minute. Here both tags must have risen more than 5 m. We reuse dates including 29 April 2014 and 19 March 2015 to ask about order during ascent. [The concurrent prior-motion audit](https://github.com/DenisSergeevitch/whales2human/pull/4301) uses the same March 2 recordings with 061c as A and 061b as B. It asks when an ascent began. We use both directions and predict which tag first reaches 10 m. These are overlapping observations.

## The only reversal

On 2 March 2015, at 21128.521967 s on the 061b clock, A (061b) was at 445.14 m and B (061c) at 455.45 m. The projected waits were 566.62 and 980.17 s. The observed waits were **375.38 and 326.42 s**. B beat A by 48.96 s. A arrived early too, so slowing A alone cannot explain this miss. At the displaced decision two minutes later motion picked B correctly.

B had already climbed **9.31 m** in the minute before A's last mark. Its ten-second rises went from −0.23 to +2.89 m in that minute, then +4.16, +4.18, +4.94 and +8.84 m through issue. Both tags sped up. B was already rising by the same criterion in 14 of 18 scored orders. In 13 its minute rise at issue exceeded that in the preceding minute. The four cases without the earlier rise all went to A.

**Checks planned after seeing the miss.** Even a perfect correction could gain at most 3.57 percentage points with dates weighted equally, zero without March 2. Using the last ten seconds of motion instead made the same 18 choices. Moving the 061c clock back five seconds let that short projection get the reversal right. Moving it forward did not. The planned two-minute projection agreed with the minute on all 17 orders with both speeds positive.

The last A mark has a B neighbour 0.792 ms earlier on the assumed clock. Only one of the final eight A marks matched within 2 ms, and no 4 ms band in ±3 s contained more than two cross pairs among these eight. B listed 67 marks over the next 30 seconds. Across 18 issues there were two matches of 144 marks, versus 1, 0, 0 and 1 moving B by −5, +5, −10 and +10 s. No B had its own nearby qualifying break. Excluding final-mark coincidences removes only the reversal, leaving motion right 17/17. A single coincidence on clocks aligned using shared sounds cannot identify a copied click. [T-429](next-click.md) documents drift and shared marks.

## Who came first?

The last column is the most any adjustment can add to accuracy on each date, in percentage points, if it fixes every miss and leaves every hit alone. The sole 25-point margin on March 2 contributes 25/7 points overall.

| Deployment | Breaks before exclusions | Issued | Motion right / scored | B first | Maximum gain |
|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 18 | 2 | 2/2 | 0 | 0 |
| 2014-04-24 | 11 | 2 | 2/2 | 0 | 0 |
| 2014-04-29 | 12 | 3 | 3/3 | 1 | 0 |
| 2015-03-02 | 21 | 6 | 3/4 | 1 | 25 |
| 2015-03-19 | 16 | 2 | 2/2 | 0 | 0 |
| 2015-03-31 | 18 | 5 | 3/3 | 0 | 0 |
| 2015-04-10 | 12 | 2 | 2/2 | 0 | 0 |

Of 327,876 overlapping eight-mark endings, 108 reached the decision gap in wear. We lost 23 to clock coverage, none to pressure history, two to possible copies, 19 to shallow readings, 33 to insufficient rise and nine to spacing. Follow-up was complete for all 22. Three returns were within five seconds (061 once, 090 twice), and neither returned for one 061 issue. Only A arrived in eight scored cases. Among the ten with two arrivals motion got nine right.

| Clock or decision | Scored | Motion | B first rule | A first rule |
|---|---:|---:|---:|---:|
| Primary | 18 | 96.43% | 8.33% | 91.67% |
| Second clock −5 s | 20 | 93.57% | 7.62% | 92.38% |
| Second clock +5 s | 20 | 96.43% | 10.71% | 89.29% |
| Two minutes later | 20 | 100% | 5.56% | 94.44% |

Percent correct averaged equally across scored dates. The B rule changed 17 forecasts on seven dates, fixing one and breaking 16. Omitting any date left a loss of 86.11 to 94.44 points. On the six dates with both comparisons the primary loss was 86.11 points versus 94.44 displaced. That relative advantage survives as a difference between two losing rules. The displaced test changes eligibility and the motion available. It cannot isolate a sound effect. With the earlier clock a close 090 return became a second miss in the opposite direction.

This comparison conditions on a listed interruption. The ceiling concerns order accuracy **only on these decisions**. It says nothing about changes in speed too small to reverse order, or the chance of overtaking relative to continuous trains. A shared dive schedule, depth and prey could explain both tracks. Tags may record the same animal's clicks, miss sounds or detach. We cannot verify arrivals at a specific whale. New paired recordings need synchronized continuous audio, verified callers, wear and more close races with B still level before the cue. No new encounter, discovery or progress check.

## Reproduce

Use the [seven pairs and screen limits](../../experiments/ascent-order/plan.md#fixed-inputs). Credit Tiago A. Marques and the original tag and annotation teams including the Dominica Sperm Whale Project for [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) f35af43, Jacobs et al. for [S06](../../SOURCES.md#s06-depth-and-posture) v2 and @yesetsissenov for [S1821W](../../SOURCES.md#s1821w-wear-estimates). Put the original clall.txt and S06/ containing the 14 corresponding prh10.mat files under D. From the repository root with Python 3.11+ (tested with NumPy 2.5.5 and SciPy 1.18.1) run

```sh
python3 -I experiments/ascent-order/score.py "$D"
```

The program verifies hashes, rechecks decisions on truncated histories and tests cancellation at the boundary. It prints each pair, common issue second, depths, projected waits, movement flags, actual waits and predicted then observed leader. Infinity means no crossing in time. Expect AA 16, BB 1, AB 1 on the primary run. The plan and implementation notes preceded the primary score. The score, follow-up diagnostics and recount all preceded the draft PR. Codex wrote the plan, scorer and separate local recount using scalar medians, sequential gap counts and a running count of shallow samples. All 92 issue identities and order classifications across the four runs agreed. These reuse the same recordings.
