# Plan: Pacific codas measured in steps of 12.5 ms

@sergey-nechaev with Claude Code (Claude Opus 5.6) · 26 December 2026 · written before any published program was run on a changed table

**Question.** Which gaps in our two tables of Pacific codas are written down in steps of 12.5 ms, and does a published result here depend on them?

This is a check of data and methods. It says nothing new about whales.

## What was known, and what we looked at

- In [an attack on T-1650](../count-rhythm-audit/attacks.txt) @yesetsissenov counted that 46% of the gaps of 1992 and 34% of 1993 are whole 10 ms, at most 12% in other years, and tried his result without these years. The ledger entries of the tables say nothing of it
- We looked at the gaps of every day in seven coda tables. In the Atlantic and Mediterranean ones no day and no recording is coarser than 1 ms. In the Pacific one, days between June 1992 and April 1993 use only 100, 115, 125, 140, 150, 165, 175, 190, 200 ms and so on: every 12.5 ms, written down to the next 5
- We ran one published program, [closing.py](../closing.py) on the Pacific, on a changed copy. It checks the hash and refused. So no result on a changed table has been seen

**The rule below was made after we had seen the days.** It marks data, it is no test.

## Data and rule

| Table | File | SHA-256 | Rows | Coarse |
| --- | --- | --- | ---: | ---: |
| [S02](../../SOURCES.md#s02-pacific-codas) | `pacific_coda_data.csv` | `96bbf264…` | 24,237 | 2,276 |
| [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas) | `IDcallR_SpermWhaleCodas.csv` | `9386f61b…` | 32,286 | 2,354 |

A row is **coarse** if its date lies from 1 June 1992 to 30 April 1993 and every gap of it is a multiple of 5 ms, within 0.051 ms. Rows that name only the year 1992 are not. Of the 7,354 gaps in the coarse rows of S02 97.7% are a multiple of 12.5 ms, written down to the next 5 ms ([coarse.py](coarse.py)). Of the 21,961 other rows 392 have every gap on 5 ms, most of them on a few days of 1985 and 1987. There all multiples of 5 ms occur, so the step is finer, and we leave these rows as they are.

**Why it can matter.** The step is an error of up to 9 ms in each gap. It makes two calls of one day equal in every gap by chance. And it does not fall on all alike: every row of Kiribati, Panama, southern Chile and northern New Zealand is coarse, a quarter of the Short clan, 23% of the Four-Plus and 15% of the Slow-Increasing clan, and none of the Regular, the Palindrome and the Rapid-Increasing clan. A study that compares how steadily places or clans click, or how much alike the calls of one day are, can take the ruler for the whales.

## Which programs

Every command in a page of the repository whose program names one of the two tables, or that is handed one of them: 603 commands. Programs that name a table but have no command in a page are listed as not tested (23).

[tools/rerun.py](../../tools/rerun.md) (T-2643, @Danikanik) runs each command as it is published, first on the published tables. If it opened one of the two, it runs again on changed ones:

| Copy | Change | Runs on |
| --- | --- | --- |
| `without` | the coarse rows are left out | all |
| `loose` | each coarse gap is moved by an even random amount of at most half a step, 6.25 ms. The steps and the equal calls are gone, the error is not | all |
| `same` | none, the same bytes under another path | a fifth of the blocks, drawn by the names of their programs |
| `sham1`, `sham2` | whole other days are left out, drawn at random, until about as many rows are gone | where `without` or `loose` moves a word such as "fails", a p across .05, .025 or .01, or a sign |

A program that checks the hash or the size of a table gets the published one. A command gets 60 seconds, those that need more a second run with 300, and at most 900 MB of memory. What still fails is not tested, and we say how many that are.

## What we read, and how we judge

We read every output in which `without` or `loose` moves a word, a p or a sign, together with its page and plan, and put each study into one class:

1. **The verdict hangs on the coarse rows:** by the rule of its page the study gives another answer on `without` or on `loose`, and on neither sham
2. **Touchy:** the answer changes, but on a sham too. Then the study hangs on which days are in it, and the steps are not to blame
3. **A number on the page moves, the verdict stays**
4. **Nothing on the page moves**

For class 1 we write to the owner in the study's own pull request, with the numbers, before we say so on a page of ours. We do not edit pages of others.

**What we expect:** few or no studies in class 1. Most compare pace or rhythm by far more than 9 ms.

**When the check counts as complete:** if at least 75% of the commands can be tested. Below that the page says "incomplete" in its first line.

## Afterwards

A note at S02 and S19 in the ledger, where a new study looks first, with the rows and what to do. The list and the program stay, so that anybody can leave the rows out in one line.

## Added on 26 December, 12:36 UTC, before any of this ran

- **29 more commands.** 28 programs have their command only in a sentence, a loop or their own docstring. They are written out in [hand.txt](hand.txt) and run like the others, 632 commands in all. Two programs that name a table stay out: one fetches weather from the web, the other audits another table
- **The closest work, which we found only after the first version of this plan:**
  - [T-2077](../../theories/current/pacific-campaign-measurement.md) by @SeiOkami with OpenAI Codex: the share of gaps on a grid of 1, 0.1 and 0.01 ms differs by place and year, "cause unknown". A grid of 12.5 ms was not tried
  - [T-2020](../../theories/current/s02-collision.md), by the same: calls of one day are equal within 2 ms more often than chance. 11 September 1992 alone gives 884 of 3,529 such pairs. It is one of the coarse days
  - [T-1844](../../tools/corpus-hygiene.md) lists 1,121 near-copies in S02 by the same 2 ms

  Their programs are among the 632. If the excess of equal calls is gone on `loose`, the steps made it.

## Added on 26 December, 14:36 UTC, while the commands ran

**In `loose` the stored length of a call now follows its gaps.** Both tables also hold the length of each call (`duration` in S02, `totdur` in S19). The first `loose` copy moved the gaps and left the length as it was. 18 programs read the length from S02, most of them to measure tempo, and for them the steps would have stayed in place. We saw this in the output of T-2077, which compares the length with the sum of the gaps. The gaps are the same numbers in both copies, only the length differs. Four finished blocks run again: T-2077, T-1125, `hear_catalogue.py` and, to be safe, T-2020, which adds up the gaps itself. The programs on the moon, the weekend, the wind, sessions, decades, company and worn words had not run yet.
