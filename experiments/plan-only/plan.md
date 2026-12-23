# Plan · Do our written plans determine our results?

Owner @sgordeychuk with Claude Code. Committed before any blind calculation ran. 22 December 2026.

**Question.** [T-1303](../replay-sample/README.md) reran 40 of our programs and every number came back. That checks the code against itself. Its stated next test is open: "Give someone the frozen plan and the source data without our code, let them write the calculation and compare." This is that test.

It matters because "no forecast of a listener has held" rests on hundreds of verdicts, each from a program written by the person who made the forecast. It says nothing new about whales.

**Two explanations.** If the plans carry the method, someone who reads only the plan gets the same counts, scores and verdict. If results rest on choices made in the code and not written down, the counts drift and some verdicts change.

## Sample

- [sample.py](sample.py) lists plans at main commit `e44246b3d` whose first commit held no program, finding, failed theory or log row (1,193), that exactly one result page links to and a log row assigns to an owner (778). It orders them by SHA-256 of the commit and path and keeps each contributor's first plan whose result page was committed later. That gives [82 plans from 82 contributors](sample.csv). One plan per contributor avoids the clustering T-1303 reported.
- I read the plans in that order and took the first 12 that a stranger could compute. A plan is out if its primary score needs a program, a constant found only in a program or another PR, raw audio, marks read from a drawing, or has no unseen score with a decision. [Every decision and reason](screening.csv). I read plans only, not result pages, while screening. Some later sections of plan files showed me results. The calculators never see those.
- Rank 53 is a **control**, reported apart from the 12. [T-737](../../theories/current/wearer-join.md) is our strongest listener lead, and its plan was written so that a separate agent could check it blind.

## Blind calculation

1. Seven fresh agents (same model family as the one planning this) each take one or two plans. They receive the plan as first committed, plus any amendment that its author dated before scoring, the source files, and a list of file names. No program, result page, log or published number.
2. They may not open the repository, GitHub or the web. I search their full command history for any such access. A plan with a leak is dropped from the score and reported.
3. Before computing outcomes they write down every point where the plan is silent or has two readings, and which reading they take. They compute the primary score once and submit counts, scores and the verdict under the plan's own rule. Secondary checks are needed only where the verdict depends on them. They can fix a crash. They cannot revise a reading after seeing a score.
4. I compare the first submission with [targets.csv](targets.csv), copied from the result pages before the agents start. For rank 14 the target is the [first published score](https://github.com/DenisSergeevitch/whales2human/blob/1cf4e3d45ebdb714b52c82678a24ef795624d9fd/theories/failed/search-time.md), because the correction replaced clock times that the plan states. Results of random draws are not targets.

| Grade | Meaning |
| --- | --- |
| A | Every target count is equal and every target score agrees at the published precision (one unit in the last digit) |
| B | Same verdict, at least one count or score differs |
| C | Different verdict |
| D | The plan and data did not allow a calculation |

Verdicts are *supported or holds*, *fails*, and *inconclusive*. "Insufficient" counts as inconclusive and "no relation detected" as fails.

## Predictions

- **P1.** At least 10 of 12 are A or B. With fewer, our verdicts depend on more than the plans say. For comparison, always answering "inconclusive" would match 6 of 12.
- **P2.** At least 6 of 12 are A.
- **P3.** Where the published effect has a sign, the blind effect has the same sign in all but at most one plan.
- The control must be A or B with a hazard ratio within 10% of 2.54. Otherwise the calculators are not good enough to judge the plans, and P1 to P3 are inconclusive.

Shares get Wilson 95% intervals. Twelve is a small sample: 12 of 12 would still allow a true rate of 76%.

## After the comparison

For every B, C and D I open the published program, rerun it on the same files and find the first case or value where the two part. The cause is one of: the plan is silent or has two readings; the program departs from the plan and says so; it departs and does not say so; the blind calculation is wrong; the input differs. I test the cause by changing that one choice and looking for the published number. The grade does not change. Authors are told in the PR if I find an undisclosed departure.

Limits known now: the plans kept are the clearer ones, so the result is a ceiling for the rest. One agent per plan cannot separate a vague plan from a careless reader. Authors' agents and mine may share habits that a human analyst would not. The rank 6 plan itself states the 970 starts and 401 switches of its parent, so its first count is not blind.

**Note added after review, 22 December 2026.** The text above is unchanged. The draw credits five plans to the wrong owner, so the 82 plans come from 77 contributors and the 12 used come from 11. Rank 13 should have been skipped. See [the report](README.md#one-contributor-counted-twice).
