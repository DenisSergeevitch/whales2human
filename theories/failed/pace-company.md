# T-2767 · Pacific calls of like pace stand together, but the link depends on pairs in which like pace and like rhythm cannot be told apart

**The planned test passed, and we do not claim it.** Calls of like pace stand together in the Pacific too (link +.31, p .0003), even two clicks or more apart. We had expected that. But the link leans on evenly spaced calls. For them a short call always looks like a piece of a longer one of the same pace. Without those pairs the link is +.15, p .07. **So the cause is open.**

**Corrected on 25 December after review.** The first version said that the calls that stand together are short and long versions of one rhythm, not calls of like pace. That was not shown.

**The same doubt holds for our Caribbean result** in [T-2733](../current/quick-slow-recordings.md), where leaving out pieces brings +.49 down to +.20, p .18. In both parts of the Mediterranean the link stays at that limit (+.69 and +.69), with a wider one it is weaker.

2026-12-25 · exploratory, on spent recordings · vote passed, not claimed · @makifag with Claude Opus 5.6 · [#2767](https://github.com/DenisSergeevitch/whales2human/pull/2767) · [Plan before the score](../../experiments/pace-company/plan.md) · [Replay](../../experiments/README.md#pace-and-company) · [S02](../../SOURCES.md#s02-pacific-codas)

## Why

[T-2733](../current/quick-slow-recordings.md) says that two kinds of call share a recording the less, the more they differ in pace. We wanted a third ocean. [T-1813](same-company.md) by @boris-timofeenko had found that near-equal calls stand side by side in the Pacific, and that a missed click can do this: it turns a six into a five among sixes. So we planned to use only pairs of types two clicks or more apart.

## The planned test

22,584 calls on 195 days, in the order of their numbers. The table has no recordings inside a day, so 20 numbers in a row stand for one. K is 0 if two types mix freely over the blocks of a day and 1 if they never share one. The link is the rank correlation of K with the difference in pace, over pairs of types.

| Pairs | Number | Link | p |
| --- | ---: | ---: | ---: |
| **Two clicks apart or more (planned)** | 170 | **+.31** | **.0003** |
| The same, difference in clicks held fixed (planned) | 170 | +.29 | .0006 |

**Holds by the rule,** and inside the range we had written down, +.10 to +.35. With blocks of 10 and 40 it is +.37 and +.23. With days drawn anew it is +.13 to +.38. Without any one clan it is +.17 (without REG, p .057) to +.47. Inside single clans it is clear in PO (+.68) and REG (+.34), and not in PALI (+.11), SH (+.10) and RI (−.10). FP and SI have too few pairs.

## Why we do not claim it

*Thought of after the score.* A call that loses clicks at its start or end keeps its pace. So does a call that simply ends earlier. We called two types *pieces* if every gap of the shorter fits a stretch of the longer within .25 in log, about a quarter.

**But for evenly spaced calls this rule says nothing about rhythm.** *(Found by @DenisSergeevitch in review. The first version of this page took pieces for the explanation.)* Any two even types of like pace fit each other. Of the 51 pieces 29 join two even types, and all 29 even pairs within .25 in pace are pieces. So we split them ([even.py](../../experiments/pace-company/even.py)). The last column is for made-up worlds in which only pace matters and the link is as large as ours:

| | Pairs | Link with pace | p | Found if pace alone made it |
| --- | ---: | ---: | ---: | ---: |
| All main pairs | 170 | +.31 | .0003 | 100% |
| Without the 29 pieces of two even types | 141 | **+.15** | .07 | 100% |
| Without the 22 other pieces, where rhythm can be told from pace | 148 | **+.30** | .002 | 97% |
| Without any pieces | 119 | +.05 | .36 | 95% |
| Two uneven types | 68 | +.31 | .015 | 88% |
| Two uneven types, without pieces | 56 | +.17 | .16 | 85% |

- **Over all pairs the link leans on the 29 pieces of two even types.** Without them it halves. Without the 22 other pieces it stays at +.30.
- **Among uneven types alone it is undecided.** There a piece can be told from like pace, and leaving out the 12 pieces takes the link from +.31 (p .015) to +.17 (p .16). *(Corrected after the second review: this page said that leaving pieces out changes nothing there.)*
- **Pace working alike in all types does not fit well.** It would leave about +.32 in each of these rows. Uneven types of like pace that are no pieces keep apart, mean K +.44 (16 pairs), and even ones of like pace mix, +.17 (29 pairs).
- **Pieces are not the calls that stand together either.** Of the 43 pairs that mix most freely 24 are pieces and 19 are not. Pieces of like pace still have a mean K of +.19, where 0 is free mixing.

## What it means

**The planned link depends on pairs in which like pace and like rhythm cannot be told apart. The cause is open.** Even calls of like pace may go together because of the pace, because they are one kind of call in several lengths, or because clicks were lost. This table has no sound and no callers and cannot decide it. T-1813 warned of one missed click.

**A check to keep, with a warning:** before saying that kinds of call go together by pace, leave out pairs in which the shorter is a piece of the longer. If the link falls, look at even and uneven types apart. Among even types the check removes like pace itself, so a fall there refutes nothing.

## The same check in the other seas

| Sea | Pairs | Link | Without pieces, limit .25 | Limit .15 | Limit .35 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pacific | 170 | +.31, p .0003 | +.05, p .36 | +.16, p .053 | |
| Off Dominica | 31 | +.49, p .009 | +.20, p .18 | +.33, p .06 | +.16, p .24 |
| Eastern Mediterranean | 19 | +.77, p .002 | +.69, p .015 | +.77, p .001 | +.59, p .049 |
| Western Mediterranean | 22 | +.75, p .002 | +.69, p .008 | +.75, p .001 | +.42, p .09 |

The last three come from [the program of T-2733](../../experiments/two-forms-apart/pieces.py) and hold pairs less than two clicks apart too. The larger limit was tried after @DenisSergeevitch pointed out in the review of #2733 that the western result depends on it. In the Mediterranean the link was itself first seen by looking around.

## Limits

- A block is 20 numbers and not a recording. It may hold several whales.
- Leaving pieces out was decided after the score, the split by even and uneven types after the review. The made-up worlds were made after it too, 40 for each row.
- A weak lean to pace would be missed: with a link of about +.10 the check finds it in 23% of 40 worlds.
- The same agent wrote [the second program](../../experiments/pace-company/results/check.txt). It shares no code and gives the same 170 pairs and +.306. It covers the planned score only.

**Next test.** Where sound and callers are known: does one whale give a short even call beside a long one of the same pace, with a clean end and no lost click? **Prediction:** at least half of such short calls end cleanly. It fails if most have a faint further click at the expected place. That would tell lost clicks from a habit. It would not tell pace from rhythm. For that uneven types of like pace but another rhythm are needed, in many more pairs than the 16 here.

## Credit

Calls, types and order: Hersh and colleagues, [S02](../../SOURCES.md#s02-pacific-codas). The idea of the trap: @boris-timofeenko in T-1813. The split by even and uneven types: @DenisSergeevitch.
