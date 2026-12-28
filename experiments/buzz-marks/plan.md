# Plan · Are the marks of feeding complete?

@sergey-nechaev with Claude Code (Opus 5.6) · 25 December 2026 · **exploratory**

Written while the published programs were being run again. None of their new output had been opened.

**The question.** About 150 programs take a minute without a mark in [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) for a minute in which the whale chased nothing. Others take a run of fast clicks in [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) for a buzz. Is a missing mark a missing buzz? This tests data, not whales.

## What had been seen

- The sources compared with one another, recording by recording. On sw19_255b whole dives are full of listed buzzes and have no mark. Five dives of sw19_244a have no mark either, and that whale has no click list.
- The [plots of the field team](../../SOURCES.md#s300f-norwegian-depth-plots) (FFI 21/00688, Appendix B). They show the start of each buzz the team marked. They show 257 minutes with a buzz that S160W calls empty, all on these two whales.
- The click list named sw19_243a in S429C holds the clicks of sw19_241a.
- T-1387, T-1445, T-1492, T-1643, T-2061, T-2066, T-2082, T-2582 and checks A1 to A3 of T-429 with other buzz lists, and T-2004 with a first repair of sw19_255b.
- A run of all programs with that first repair, made from the click list, was stopped when the plots were found and deleted unread.

## The repair of S160W

1. **Read the plots.** A page counts if it has a depth panel and three clock labels. Its clock is the straight line through the labels, set on the grid line below each, and its depth scale likewise. A buzz start is a filled blue circle 4 to 14 points wide inside the depth panel.
2. **Name the page.** The tag and day whose minute depths (`depth_first`) lie closest to the drawn depth line, by the median difference. Used are pages with a clock error below 1 s, a depth error below 1 m and less than 9 hours. Pages 273 and 318 are left out: they share too few minutes with the table.
3. **Compare.** A minute is *lost* if it lies whole on such a page, at least one circle falls within its 60 seconds and `BUZZ_pres` is 0.
4. **Filled table, which decides.** `BUZZ_pres` becomes 1 in the 257 lost minutes. Nothing else changes.
5. **Dropped table, as a check.** Marks stay, but each dive (first depth of 15 m or more) that lost at least five leaves the baseline mask: 487 minutes.

`state`, `NF_prob` and `LRS_prob` come from the authors' model, which used the marks. They cannot be repaired. Studies that read them are run on the dropped table too.

## The repair of S429C

The rows of sw19_243a are taken out. Nothing else changes.

Where a person marked the wearer's buzzes ([S101B](../../SOURCES.md#s101b-buzz-tables), [S243C](../../SOURCES.md#s243c-individual-buzz-clicks) or the plots), a list is **whole** if it holds at least 80% of them. A listed buzz is ten gaps in a row below 0.1 s, runs less than 1 s apart joined, at a median depth of 100 m or more. Studies that need whole lists are scored again without the others.

## Which programs, and when a result changes

- Every published command whose program reads S160W on the filled table, and every one that reads S429C on the table without sw19_243a, with [tools/rerun.py](../../tools/rerun.md). Programs without a published command are run by hand where the inputs are at hand, else named.
- **A result changes when the study's own rule gives another word.** Numbers that move without changing the word are listed apart.
- A program that stops at its own check of counts or sums is run again without that check, or named as not repeated.
