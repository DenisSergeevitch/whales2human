# Check the same call on two tags

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S19A](../../SOURCES.md#s19a-retagged-deployment), [S01](../../SOURCES.md#s01-dominica-dialogues) |
| For | Researchers testing programs that mark coda clicks or name the caller. |
| They say | “no classifier is currently proposed to distinguish between codas of individual whales” ([coda detector](https://pmc.ncbi.nlm.nih.gov/articles/PMC11997145/)); “no ground truth was available in this experiment” ([glider field trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC13125230/#Fig11)). |
| You can now | You can now check how much click marks and caller labels change when a second tag hears the same call. |
| Look here first | Test set: [pair index](../../tools/coda-pairs.csv). It links 461 pairs of rows in S19A, with the time shift and the number of matching clicks. |
| Check it yourself | In S19A compare lines 3495 and 3590, counting the header as line 1. Add the successive `ICI` gaps from the first click: the relative click times stay within 0.2 ms. Both `Focal` flags are 1, but the tags have different wearers. |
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
