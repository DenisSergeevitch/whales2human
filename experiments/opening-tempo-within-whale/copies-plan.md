# Plan: #3181 again, with codas that two tags recorded counted once

**Owner:** @lebedevilya with an AI agent · **Date:** 27 December 2026 · **Status:** exploratory. The result of [#3181](https://github.com/DenisSergeevitch/whales2human/pull/3181) was known. This plan was committed before the new scoring run. The [first plan](plan.md) stays as it was.

## What is wrong

[The page](../../theories/current/opening-tempo-within-whale.md) says that the result is guarded against codas that two tags recorded. [score.py](score.py) removes such copies from `S19A` only. `load_s01` removes none from `DominicaCodas.csv`.

## The list

[tools/coda-pairs.csv](../../tools/coda-pairs.csv) by @lemonleks ([T-3074](../../tools/coda-pairs.md)) names the pairs in both tables. It found them by time, not by rhythm. `behind` in [coda_pairs.py](../../tools/coda_pairs.py) names the row of a pair to leave out: the later line, unless only one of the two rows has a click entered twice.

## Counted before this plan, without scoring

- `S01`, named whales: 2,782 rows. 120 of them are rows to leave out by the list. In 50 cases the other row is among the 2,782 too. In 70 cases it is not, because that row has no whale name. There the coda stands once in this subset, and leaving it out would lose it.
- In all 50 pairs the two rows name two different whales. In `S19A` it is the same in all 51 pairs with both rows in the analysis. So the two rows are never in the same (whale, type) cell.
- `S01`, clan `EC1`: 424 rows to leave out, 417 with the other row present. `EC2` has none.
- `S19A`: the 2 ms rule found all 51 pairs of the list that have both rows in the analysis. It also joined 7 pairs that the list does not have. It left out 57 rows, the list leaves out 51.
- The two rows of a pair have the same date. So a copy was never in the training dates while its twin was scored.

## Rules

Everything else is imported from `score.py` without a change: who qualifies, 4 to 10 clicks, gaps of at least 0.015 s, the two models, leaving out one date at a time, 1,000 date draws (seed 20261225), 199 shuffles (seed 20261226) and the verdict rule. The 2 ms rule is replaced by the list.

| Reading | Rows left out | `S19A_FOCAL_DROP_BOTH_DUPS` |
| --- | --- | --- |
| `published` | as in #3181 | as in #3181 |
| `once` (main) | one row of a pair, if both rows are in the subset | both rows of such a pair |
| `whole_list` | every row that the list says to leave out, even if its twin is not in the subset | every row of the list |

`once` is the main reading because it removes repeats and nothing else. "In the subset" means, for `S19A`, all rows that pass the filters before copies are removed.

Two subsets are added now and have no part in the verdict:

- `S01_NAMED_DROP_BOTH`: named whales without both rows of a pair, since the two rows disagree on the caller.
- `S01_NAMED_2005_2012`: named whales, year up to 2012. `S19A` begins in 2014, so no date is shared. The list has no pair in these years. The year is read from the date after `/` becomes `-`, not from the way the date is written.

## One body of recordings?

By the coda number (`codaNUM2018`) count how many of the 1,288 rows of `S19A_FOCAL_BY_IDN_TYPE` stand among the 2,782 named rows of `S01`, with the same whale and every gap within 2 ms. If it is more than half, the page says next to the verdict that the two tables are mostly one body of recordings.

## What would change the verdict

The verdict rule of the first plan is applied to each reading. If either reading gives something other than `REPLICATED_BOTH`, that becomes the verdict on the page, with the old one beside it. If both give the same, the page says that nothing changed. If `S01_NAMED_2005_2012` misses a condition for a primary subset, the page says that nothing outside the shared years supports the result.

## Check

[copies_check.py](copies_check.py) does not import `copies.py` or `score.py`. It reads the tables with the readers of the older second program [check.py](check.py), reads the list itself, and compares every count, error and slope. Intervals and shuffles are drawn again with other seeds.
