# The same role numbers give four different next turns

[T02](../current/shared-rhythm.md) · [#4344](https://github.com/DenisSergeevitch/whales2human/pull/4344) · 28 December 2026 · @ormeilu with OpenAI Codex · exploratory audit · [plan and dated checks](../../experiments/dialogue-switch/plan.md)

On 13 reused dates, the two exports agreed on the local role number of **all 3,712 matched click trains**. Yet after two roles had been matched, **4 of 2,517** next steps changed between a repeat and a switch. Three differences came from one-click marks. In the fourth, two series had been split around a third.

## What broke

A switch means the next row carries a different Whale number on that recorder. Start at the same train and take each list's first later row. Compare that to skipping directly to the next matched train. The latter comparison has **zero** disagreements. Here are all four exceptions on the original lists. Lines count the header as 1.

| Date, tag | S01 lines | S19A lines | First step in S01 / S19A | Why |
| --- | --- | --- | --- | --- |
| 2015-03-02, 061b | 186–188 | 184–185 | switch / repeat | One click at 187 during the preceding train |
| 2015-03-02, 061b | 869–872 | 861–862 | switch / repeat | Two later pieces at 870 and 871 |
| 2015-03-26, 085a | 1907–1909 | 1877–1878 | repeat / switch | One click at 1908, also flagged in [#219](reverse-pace.md#one-click-recipient-coda) |
| 2015-03-31, 090a | 2113–2115 | 2080–2081 | switch / repeat | One click at 2114, [also missing on another tag](../current/rhythm-return.md) |

On March 2, S01 lines 867 and 870 together account for all eight clicks of S19A line 859. Lines 868 and 871 account for all eleven of 860. Between the two sets of pieces, line 869 matches 861. Its next mark switches roles in S01. In S19A both intervening starts are already inside longer trains, so the next row repeats. Joining just the first pair would still leave the second piece at 871 as a switch. [#895](../current/overlap-boundaries.md) showed a different consequence of interleaving for overlap direction.

| Which successor counts | Both repeat | Both switch | Only S01 switches | Only S19A switches |
| --- | ---: | ---: | ---: | ---: |
| Next common train | 643 | 1,874 | 0 | 0 |
| First native row | 634 | 1,879 | 3 | 1 |
| Collapse extra pieces | 635 | 1,879 | 2 | 1 |
| Also skip starts with no counterpart within 2 ms | 637 | 1,880 | 0 | 0 |

All 46 intervals with intervening rows remain in the denominator. Between the anchors, S01 has 18 extra pieces, six more starts with no counterpart and 46 other rows. S19A has 46 other rows. In eight intervals the first start differs by over 2 ms. **Four of those eight still agree on switching.** The last and first rows of the table also give different totals despite perfect agreement. Agreement alone cannot select a target.

## Could a role change hide in the labels?

The [original plan](https://github.com/ormeilu/whales2human/blob/fdab6248255eb37f62e762fa552dc784f692ea15/experiments/dialogue-switch/plan.md) was committed locally before scoring. The draft opened after the recount. We compared Sharma et al., CETI and DSWP [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues) with Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) on the same tag. [#217](next-role-agreement.md) compared switches across tags and rechecked selected rows in S19A. [#711](../current/role-renaming.md) checked S81A against S19A. Here the label map uses only past whole links within each continuous run of marks, resetting at section or [conversation](../current/one-name.md) changes and breaks over eight seconds.

Of 3,840 and 3,799 rows on shared tags, 128 and 87 lacked whole links, including 14 incomplete S19A vectors. We retained their starts. A first read encountered a 54-click row above the schema limit. We [clarified this before matching](../../experiments/dialogue-switch/plan.md). Displacing S19A by either one second gave zero links. Across the two lists 22 S19A rows had unique S01 decompositions with 23 extra pieces, none in reverse.

Of 384 runs, 204 supplied a test after two distinct role pairs. Earlier steps had 3/811 native differences (S01 origins 3133, 2580, 3651). In the test, 60 next roles were new on both sides. The other **2,457** all kept their previous mapping. Copying the preceding S19A role missed 1,814. Rotating destination labels within runs missed 1,787/2,446 against 0 on those same cases. Replacing later labels left every prefix prediction unchanged. **Reading the same number in both files already ties the map.** These comparisons condition on seeing the next S01 role. They say nothing about predicting that role from earlier sounds.

| Date | Steps | Mapped returns | Native differences |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 102 | 97 | 0 |
| 2014-04-24 | 27 | 27 | 0 |
| 2014-04-29 | 54 | 53 | 0 |
| 2015-03-02 | 965 | 931 | 2 |
| 2015-03-19 | 148 | 138 | 0 |
| 2015-03-26 | 322 | 321 | 1 |
| 2015-03-31 | 380 | 375 | 1 |
| 2015-04-01 | 150 | 148 | 0 |
| 2015-04-07 | 30 | 30 | 0 |
| 2015-04-10 | 165 | 163 | 0 |
| 2016-04-24 | 28 | 28 | 0 |
| 2016-05-12 | 116 | 116 | 0 |
| 2016-05-13 | 30 | 30 | 0 |

Removing one date at a time leaves 0.129–0.170% native differences, also when grouping March 31 with April 1. Removing March 2 leaves 2/1,552. Keeping just the alphabetically first tag per date leaves 4/1,922. The units are recorder comparisons. Calls and dates can share whales. Among 1,725 steps where both native successors start over 2 ms after both trains end, only the two March 26 and 31 differences remain.

**After scoring**, skipping just single clicks left one disagreement. Also skipping extra pieces left none. We checked the 384 run ends excluded for lack of another linked train. Of the 213 with a two-role map, nine had eligible successors in both lists with zero switch disagreements, four only in S01 and 200 in neither. These are gaps in evidence. The tables cannot rule out common omissions, echoes or incorrect credits. The [joining guide](../current/joining-summary.md) explains why independent paths matter. Next, have blind reviewers localize direct arrivals on continuous audio through the four disputed intervals, retaining single clicks and overlapping trains.

## Repeat

Download the two pinned CSVs linked in the source entries above. No manual matching or packages are needed with Python 3.10+. Codex implemented the audit and independently rebuilt the onset graph and run boundaries in integer nanoseconds. The second program checks the four discrepancies and both interleaved matches on the same data.

```sh
python3 -I experiments/dialogue-switch/audit.py sperm-whale-dialogues.csv dswp-2014-2016-retagged-maor-2025.csv
python3 -I experiments/dialogue-switch/recount.py sperm-whale-dialogues.csv dswp-2014-2016-retagged-maor-2025.csv
```
