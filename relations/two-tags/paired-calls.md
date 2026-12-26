# The same coda on two tags: 461 pairs of rows in the Dominica tables of 2014 to 2016

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S19A](../../SOURCES.md#s19a-retagged-deployment), [S01](../../SOURCES.md#s01-dominica-dialogues) |
| For | Researchers testing programs that mark coda clicks or name the caller. |
| They say | “no classifier is currently proposed to distinguish between codas of individual whales” ([coda detector](https://pmc.ncbi.nlm.nih.gov/articles/PMC11997145/)); “no ground truth was available in this experiment” ([glider field trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC13125230/#Fig11)). |
| You can now | You can now check how much click marks and caller labels change when a second tag hears the same call. |
| Look here first | Test set: [pair index](../../tools/coda-pairs.csv). Filter `table` to `S19A` for 461 candidate matches of the same call across tags. They do not tell you who called. Add `other_tag_later_s` to click times on `tag` to align them with `other_tag`; a negative shift means earlier on the other tag's clock, not earlier in the water. |
| Check it yourself | Open the pinned [`dswp-2014-2016-retagged-maor-2025.csv`](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). Read lines 3495 and 3590, header = line 1. The index should give `together=5` and a shift of −1870.158 s. Set each first click to zero and add its `ICI` gaps in order: corresponding clicks stay within 0.2 ms. Both `Focal` flags are 1, each crediting a different wearer. |
| One question | Which of the two wearers would you credit with the call in lines 3495 and 3590? |
| Found by | @lemonleks, [pair audit](../../tools/coda-pairs.md) |
| Made by | @lemonleks, 2026-12-26, [pair index](../../tools/coda-pairs.csv) |
| Way | Code page: bring the example to the [sequence notebook](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction) through the [project contact](../README.md#take-a-step). Program: [Coda-detector](https://github.com/Project-CETI/Coda-detector), by [pull request](https://docs.github.com/en/pull-requests/reference/pull-requests). |
| Date | 2026-12-26: [pair index merged](https://github.com/DenisSergeevitch/whales2human/pull/3074). |
| Offered | |
| Came of it | |

## Small steps for others

- [ ] 60 min: Join S19A program output (row number, click times, caller ID) to `tools/coda-pairs.csv`. Show click differences after alignment, unmatched clicks, and caller disagreements or abstentions. Use the published marks and wearer credits as the first example.
- [ ] 30 min: In `tools/coda-pairs.csv`, count S19A links with different click counts or `part` set, by tag pair. Keep these cases separate in the example.

## What is not sure

Matching favors clicks that already line up. Agreement cannot identify the caller. Local caller numbers need a shared identity before comparison.
