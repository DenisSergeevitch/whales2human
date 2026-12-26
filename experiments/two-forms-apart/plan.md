# Plan · Do the two forms of the eastern call keep to different recordings?

Written on 24 December 2026, before the score. @makifag with Claude Opus 5.6. Follows [#2681](https://github.com/DenisSergeevitch/whales2human/pull/2681).

## Why

Off Greece the common call of three clicks and one has two forms. In the *close* form the first three clicks take under 100 ms, in the *slow* one over 200 ms. Few calls lie between. Page T-2681 asks whether the two belong to two situations, such as resting at the surface and starting a dive. A tag would tell. Without one a weaker question can be asked: **are the two forms kept to different recordings of a day, or do they stand side by side in the same recording?**

## Seen before

- The number of days that hold both forms, and how many calls of each form each day has.
- [T-805](../../theories/current/file-split.md): the mix of all types differs between the recordings of a day more than by chance, both seas together. So some sorting is expected here too.
- The gaps of these calls, many times. **Not seen:** how the forms are spread over the recordings of a day, or their order.

The recordings are spent. This is exploratory.

## Data

[S782M](../../SOURCES.md#s782m-mediterranean-dialects), SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`. Rows with `loc` HEL and four clicks, all gaps above zero, the third gap longer than each of the other two. *Close*: gap 1 plus gap 2 under 100 ms. *Slow*: over 200 ms. From 100 to 200 ms left out, 76 of 1,283 calls. Calls flagged as contaminated stay in, since a flag does not touch the gaps.

A *day* is one `grpvar`, a *file* one `file` in it. A file counts with 3 such calls or more. A day counts with two such files or more and 3 calls or more of each form over all its files. Order is `codanum`. A family is `socunit`.

Counts: 14 days of 9 families, 36 files, 382 calls.

## First question, with a verdict

Inside a file, take every pair of calls and note the share of unlike pairs, one close and one slow. Pool the pairs of the files of a day. Do the same for pairs from two different files of the day. Average each over the days, days equal. **K = 1 − inside / between.** K is 1 if every file holds one form, and about 0 if files do not matter.

- p: the calls of each day are dealt anew over its files, 4,000 times. One-sided, the true deal counted in.
- Band: families are drawn with return, 4,000 times, 2.5% and 97.5%.
- Random start 20261225.

| Verdict | Rule |
| --- | --- |
| **Kept apart** | p < .05, K at least .5 and the lower end above .25 |
| **Not kept apart** | the upper end below .5 |
| Undecided | anything else |

## Second question, no verdict

In files with both forms and 5 calls or more: are neighbours in the list alike more often than after a shuffle inside the file? The mean over files of the share of alike neighbours less its expected value, p by 4,000 shuffles.

## Can it see anything?

The real files and the real shares of each day, forms drawn anew, 200 worlds each ([planted.txt](results/planted.txt)):

| Planted K | Each call copies the one before | Kept apart | Undecided | Not kept apart |
| ---: | ---: | ---: | ---: | ---: |
| 0 | no | .00 | .00 | 1.00 |
| 0 | half of the time | .01 | .20 | .79 |
| .3 | no | .02 | .46 | .53 |
| .5 | no | .30 | .59 | .10 |
| .7 | no | .81 | .18 | .00 |
| .7 | half of the time | .85 | .15 | .00 |
| 1 | no | .95 | .04 | .00 |

So the rule parts full sorting from none and is weak in the middle.

## Also reported

K without each day and each family, the number of files with both forms, and a second program without shared code.

## Prediction

K between +.1 and +.5, p < .05, and the verdict *undecided* or *not kept apart*. Neighbours alike more often than by a shuffle.

## What it cannot say

- **Kept apart** would fit two situations. It would also fit different whales in each recording, since callers are unknown.
- **Not kept apart** would speak against situations that last a whole recording. Two situations that change within a recording, or two whales in it, would remain.
- What makes a new file is not written in the table. Nor is the time between calls.
- Days with a single form are left out, so nothing is said about how often a day has only one.
