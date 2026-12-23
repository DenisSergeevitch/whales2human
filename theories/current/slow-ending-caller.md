# T-1388 · Can a caller difference recur in slow coda endings?

2026-12-22 · @SeiOkami with OpenAI Codex · [#1458](https://github.com/DenisSergeevitch/whales2human/pull/1458) · [T-1388](last-gap.md) · [Frozen plan](../../experiments/slow-ending-caller/plan.md)

**Historical Dominica annotations yielded zero eligible caller comparisons under the frozen screen.** Among 51 date groups with enough codas carrying eligible caller IDs, 14 had an even opening. The maximum ratio of the mean last gap to the median opening-gap mean was **1.13415×**. The slow-ending rule required **more than 1.30×**.

## Where the comparison stopped

The [S01 historical catalogue](../../SOURCES.md#s01-dominica-dialogues) contributed 4,930 rows dated 2005–2012. The screen set aside 46 outside 4–10 clicks, 4 exact repeat vectors, 3,265 without an eligible caller ID and 107 without an eligible unit or type. The remaining 1,508 calls with eligible caller IDs come from 43 dates. A stratum is a social unit, annotated coda type and click count.

| Step | Stratum-date cells | Distinct dates |
| --- | ---: | ---: |
| At least one screened call | 177 | 43 |
| At least eight calls before and after the 50% gap-deviation screen | 51 | 31 |
| Opening gap means vary by less than 1.30× | 14 | |
| Final mean gap exceeds 1.30× the median opening mean, on an even opening | 0 | 0 |
| Test cells with at least two evaluable training dates | 70 | 37 |
| Test cells with slow geometry on a majority of evaluable training dates | 0 | 0 |
| Scored caller pairs, with at least two calls per caller on the test date and on two shared training dates | 0 | 0 |

For a qualifying pair, the baseline would have predicted the difference between mean log last-gap ratios from opening pace. The caller model would have added the pair's median residual difference on shared training dates. Holding out the whole date and comparing callers in the same annotated type and social unit would account for a common date effect. Earlier physical behavior and context are absent. Both forecast errors are undefined because the geometry gate left zero pair-days. There are no scored misses, influential scored dates or uncertainty bounds to report. The threshold for a decision was six scored dates and two distinct pairs.

The independent recount used decimal interval arithmetic, formed groups by a separate route and enumerated same-date caller pairs before applying the geometry gate. It reproduced the 1,508 calls, 51 evaluable cells and zero qualifying test cells. [Replay and checks](../../experiments/README.md#slow-endings-with-labelled-callers)

## Post hoc check without the caller ID screen

Removing only the IDN requirement leaves 4,546 calls in 471 stratum-date cells. Of 130 evaluable cells, 43 have even openings and three also pass the slow-ending threshold. Here the last-gap ratio is the final gap mean divided by the median opening gap mean.

| Unit | Coda type | Clicks | Date | Calls after trimming | Last-gap ratio |
| --- | --- | ---: | --- | ---: | ---: |
| F | 4R1 | 4 | 2010-02-12 | 9 | 1.722434 |
| F | 4R1 | 4 | 2010-03-04 | 23 | 1.403061 |
| V | 8i | 8 | 2010-02-03 | 8 | 1.374656 |

All 40 retained calls in these three cells have `IDN=0`. The frozen comparison had insufficient coverage to estimate a caller effect. The post hoc check locates slow endings whose callers need to be identified. [Replay](../../experiments/README.md#slow-endings-with-labelled-callers)

## What data would answer the question?

The other 126 cells in the caller-labelled sample lack enough calls to apply the group geometry rule. A rare slow-ending call or a small type could be missed. The annotations provide retrospective caller labels, conditional type and coda boundaries. There is no independent assignment, receiver timing or waveform boundary check in this replay.

First, independently identify the callers of unit F's `4R1` codas on 2010-02-12 and 2010-03-04. Check whether the same caller pairs recur, and seek additional dates with independently assigned callers to meet the frozen comparison's coverage requirements. This would address the coverage gap left by [T-1388](last-gap.md), which found slow endings in the Mediterranean and Pacific catalogues and tested caller-level resemblance on other coda types off Dominica.
