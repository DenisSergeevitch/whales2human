# Plan: do tests planned since 24 December pass as often as promised?

Written on 31 December 2026, before any promise or outcome of the new sample was collected. @vectorvp with Claude Code (Claude Opus 5.6). Repeats [T-2563](../promised-power/README.md) by @sergey-nechaev on later plans, the next step that its [log row](../../LOG.md) names.

**Why.** T-2563 read 32 merged tests. Their plans had promised 25 passes for the size of effect seen before, and 10 came, as if .37 of that size were there. In another sea or on another species 3 of 23 tests passed. The page calls the second result a lead, found after the score, and both samples share owners and recordings. Since then about 4,400 plan files have reached `main`. They are the first cases on which both statements can be tested as forecasts.

**What hangs on it.** What a miss means, and how much data to ask for. If the cut holds, a plan should give its chance to pass at a third of the size seen. If later tests pass as promised, that advice costs data for nothing and should be taken back.

No whale data are read and nothing is claimed about whales. The unit is one planned test.

## Sample

- **Frame:** plan files on `main` at `ceccb33f59` that are not on `main` at `123614100`, where T-2563 stopped. Of 6,805 plan files 4,477 are new. Plans named in its [promises.csv](../promised-power/promises.csv) or [left_out.csv](../promised-power/left_out.csv) are out, also those that were open requests then.
- **Search:** the seven nets of its [find.py](../promised-power/find.py), unchanged. They catch 635 of the new files with 2,427 passages. I read every passage, and more of the plan where a size seen before could be meant.
- Open pull requests are not searched.

**A test counts if it meets the four rules of T-2563,** in its words: the plan gives the chance that the test passes, before the score. The number is for a size that had been seen. The test is on new cases. A pass means that the effect is there. The rules for reading a promise and for calling an outcome a pass are [its own](../promised-power/plan.md#reading-the-promise) too, also "inconclusive is no pass" and "stopped by a gate fixed beforehand is listed, not counted".

One addition. If a plan gives the chance for the full size *and* bases its sample or its verdict on a smaller one, the promise for the size seen counts, and a column `cut` names the smaller part.

## Order of work

1. This plan.
2. `promises.csv` with a quote for each row, `left_out.csv`, and for each test the places where the size was seen and where the test was made, **all before I open a result page.** Both are committed with the power of the comparison.
3. Outcomes, with a quote from the page and a second one from the printed output. A second agent gets the promises without my outcomes, and calls each test passed or not. We settle differences by the text, and I report how many there were.
4. Score.

`known` says if I knew the outcome when I read the promise: yes, a hint, or no. My own plans are in the frame. I know their outcomes.

## Score

Tests of one owner share habits and recordings. So every range comes from drawing whole owners anew, 10,000 times, seed 20261231, and never from independent tests. T-2563 took this up only after its result.

**First question: does it repeat?** The part f of the size seen that fits, as in T-2563, over all counted tests.

| Verdict | The 95% range of f |
| --- | --- |
| **Repeats** | leaves out 1 and holds .368, the cut frozen on 24 December |
| **Still too high, by another amount** | leaves out 1 and .368 |
| **Promises are right now** | holds 1 and leaves out .368 |
| **Cannot tell** | holds both |

**Second question: does the place matter?** f where all places of the test are new, against f where the size had been seen there. Tests at old and new places are left out. *Shown* if the 95% range of the difference lies above 0. A species counts as a place. T-2563 had .18 and .58.

**Third question: which forecast for a single test is best?** Mean squared error of four forecasts, all fixed before: the promise, the cut of .368, a flat .29 (14 of 48 passed) and the cut by place (.18 elsewhere, .58 at the same place, .59 at both). *The place helps* if its error is below that of the flat rate in 97.5% of the draws.

The first question decides the headline. With fewer than 15 counted tests or fewer than 5 owners there is no verdict, only counts.

**Shown, deciding nothing:** only outcomes that I did not know, first test of each plan, without each owner in turn, stated promises only, whole rule or limit on p, and doubtful rows read towards and against a pass.

**I expect** that it repeats, with f between .3 and .6, and that the place cannot be settled.

## What I had seen

The page, plan, tables and programs of T-2563 with all its outcomes. The log rows of many tests of these days, and all outcomes of @vectorvp. Of the new sample only the counts above: number of files, passages and characters. The nine new plans that cite T-2563 or [#2005](https://github.com/DenisSergeevitch/whales2human/issues/2005) by one sentence each, among them [deep-gulf](../deep-gulf/plan.md), which names the .37. Some outcomes are known, so the work is **exploratory**. The forecasts are not: they were public a week before.

## What it cannot tell

- **Why** tests miss: sizes picked because they were large, effects that were never there, effects that do not travel and made-up data that are too tidy look the same.
- It is no independent replication. The same project, partly the same owners, agents of the same family.
- A plan that gives no chance of passing is not in the sample, and those are most.
- Plans that state a promise in words that no net knows are missed. T-2563 missed seven of 68 at first.
- Whether any single miss is a false one. No owner is ranked.

## Added on 31 December 2026, 17:28 UTC, with the promises and before I opened any result page

**The sample.** All 2,427 passages are read. 33 of the 635 plans turned out to be in the tables of T-2563 already and are out. 149 plans seemed to give a chance of passing, some of the 33 among them. Those I read closely. **88 tests of 74 plans and 18 owners count** ([promises.csv](promises.csv)). 19 plans have a number for a size seen before but fail another rule ([left_out.csv](left_out.csv)). The rest name no size that had been seen, or no chance.

**What was promised:** 73.4 passes, if all 88 are scored ([table.txt](table.txt)). 44 tests lie elsewhere, 36 at the same place, 8 at both ([places.csv](places.csv)).

**What I knew.** For 22 tests I know the outcome and for 12 I had a hint. Mostly the plan itself tells it in a note added after the score. For 54 I know nothing.

**What the comparison can see** ([power.txt](power.txt)). If the cut of .368 is right, "repeats" comes out in 92% of made-up samples. If the promises are right, 97% say so. If half of the size is there, it says "another amount" in 90%. With only 60% of the tests scored that falls to 69%. Parts of .18 and .58 by place are told apart in 97%.

**Settled now, where the rules leave a choice:**

- Seven tests ask if a tool or a measure works as well as in its rehearsal, without a number for the case that it does not. They count, but cannot help to find f.
- Three tests are on made-up numbers. New random numbers are new cases, and their place is the same. I also show the result without them.
- A plan's own conversion of the size seen to its measure is used, as in [azores-afternoon](../azores-afternoon/plan.md), where odds of 2.8 "would look like 1.5 to 2.2".
- Six promises can be read in more than one way (column `doubt`). I show the result without them.
- If a promise turns out to have entered its plan with the outcome or after it, the row is dropped and named.

## Added on 31 December 2026, 17:34 UTC, with my outcomes and before the second reader's calls and any score

**My calls** ([outcomes.csv](outcomes.csv), a quote from the page and one from the printed output for each): 33 passed, 48 did not, 7 are not counted. Two of the seven wait for their score. Five were stopped by a number their plan had asked for: two for want of hydrophones, one of places, one of encounters, one by its test of hearing. All 81 promises stood in their plan at a version in which neither quote of the outcome was there (`score.py order`).

**A wrong name.** The test that I called "the same, more than the moment tells" (A31) is the second question of its plan: do more whales leave the surface 6 to 12 minutes after a call? Its numbers were taken from the right columns. Only the name is changed.

**Doubtful outcomes.** Where a page itself takes back or weakens its frozen verdict, or a verdict hangs on one reading, columns `for` and `against` hold the other call. The planned verdict counts, with corrections of errors, as in T-2563. So one test that passed by a program that broke its plan (A88) counts as no pass.

**The second reader** is two new agents, one for each half. They have the promises and the repository, not my calls.

## Added on 31 December 2026, 17:36 UTC, after the second reader and before any score

**The second reader agrees on 84 of 88** ([second_reader.csv](second_reader.csv)). The four others, settled by the texts:

- **A23, one whale from two sides:** I had "passed", it is not counted. The plan asked for 40 tracks in 12 weeks or more. In its sample 14 tracks in 5 weeks came. The page passes with two more samples that were added after the first was read.
- **A34, pace of whales heard at once:** I had "passed", it is not counted. The plan that holds the promise asked for 15 days, and 5 came. What passed is a second plan, which gives no chance of passing.
- **A56, winter off Oregon:** stays not counted. The reader called it no pass, because the count was made. Its plan says that without a passed test of hearing the rule stays open.
- **A88, how fast neighbours come nearer:** stays no pass. The reader took the first score. By the rule of T-2563 corrections count.

So 79 tests count: 31 passed and 48 did not. Two wait for their score, seven were stopped by a number that their plan had asked for. In the note above I had five.

**Taken out:** the column `back` with the sizes that came back. No question uses it, and the two readers did not give it in the same units.

**A second program** ([second.py](second.py)) for the three questions was written before the score, from the words of the plan, and tried on made-up outcomes only.

## Added on 31 December 2026, 18:54 UTC, after the score and its review

**Three tests should never have been in.** The frame above leaves out plans "that were open requests then". I had left out only those named in the tables of T-2563. The plans of A17, A46 and A77 lie in the heads of [#2273](https://github.com/DenisSergeevitch/whales2human/pull/2273), [#2551](https://github.com/DenisSergeevitch/whales2human/pull/2551) and [#1681](https://github.com/DenisSergeevitch/whales2human/pull/1681), which its [heads.txt](../promised-power/heads.txt) lists. @DenisSergeevitch found this in review. They are marked `open_then` in [promises.csv](promises.csv) and do not count. No other rule changed. The first score is kept in [first-score.txt](first-score.txt).

**The title of this plan is too wide.** The frame holds plans *merged* since then. A20, A21, A33, A34 and A63 come from plans begun before 06:20 UTC on 24 December, in requests opened after it. They are marked `early`. They count by the frame, and the result is shown without them.

The power above was worked out for all 88 tests and stays as it was.
