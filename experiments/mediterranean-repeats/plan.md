# Plan: codas that stand twice in the Mediterranean tables

@sergey-nechaev with Claude Code (Claude Opus 5.6) · 26 December 2026 · written before any published program was run on a corrected table

**Question.** Which codas stand twice in the Mediterranean tables, and does a published result here depend on them?

This is a check of data and methods. It says nothing new about whales.

## What was known, and what we looked at

- 14 codas of 31 July 2004 stand twice, one after the other. [T-44](../../discoveries/balearic-pace.md) (@ilyakaznacheev) scored without the second copy after its review. [T02](../../theories/current/fourth-return.md) (@Nafarion) leaves out all 28 rows
- [T-2244](../discovery-numbers/README.md) (@makifag) named five more pairs of equal rows in passing
- The ledger entries of the tables say nothing of this
- We have looked at the tables at length. **The rule below was made after we had seen the pairs.** It cleans data, it is no test

[T-3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) by @lemonleks does the same for the Dominica tables, where two tags hear one coda. This sea is not in it.

## Data

| Edition | File | SHA-256 | Codas of this sea |
| --- | --- | --- | ---: |
| [S28M](../../SOURCES.md#s28m-mediterranean-dialects) | `data_MedSpermWhales_RawCodas.csv` | `6e8ddf2e…` | 5,291 |
| [S782M](../../SOURCES.md#s782m-mediterranean-dialects) | `data_MedSpermWhales_AnalysedCodas.csv` | `67148f6e…` | 5,291 |
| [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas) | `IDcallR_SpermWhaleCodas.csv` v2, rows with `recloc` = `BAL` | `9386f61b…` | 1,749 |

The three share the numbers of the codas, `codanum`. In S19 calls of other seas can carry the same number.

## The rule

Take the rows of one region, one `file` and one day from S28M, in the order of `codanum`. Two rows can be a pair only if they have the same number of clicks. Their distance is the largest difference between a gap of the one and the same gap of the other.

1. **Sure.** The distance is at most 0.2 ms. Closest pairs first, a row belongs to one pair only.
2. **By place.** Only in a file with three sure pairs or more. The second marking follows the first one, so look beside every pair: the next row or the next but one in the first marking, together with the next or the next but one in the second, and the same backwards. If the distance is at most 10 ms, the two are a pair, the closest first. Then look beside the new pair.
3. The row with the higher number is the second one.

That gives 26 sure pairs and 7 by place ([repeats.csv](repeats.csv)). How many pairs of two different calls would the rule take? For step 1 we count, by region, clicks and whether the gaps are given in whole milliseconds, the other pairs of one file within 8 ms, times the share of such pairs from two files that are within 0.2 ms: **0.4 pairs in all**. For step 2 we multiply the places looked at by the share of all other pairs of that file within 10 ms: **0.2 pairs**.

**Left in, but not above suspicion:** 268/277 (7 ms apart, beside two sure pairs), 5871/5919 (3 ms, beside one, in a file where many calls are that much alike) and the neighbours 1039/1040 (1 ms).

## Which programs

Every command in a page of the repository whose program names one of the three tables, or that is handed one of them: 318 commands. We do not follow a program that starts other programs. Programs that name a table but have no command in a page are listed as not tested (13).

[tools/rerun.py](../../tools/rerun.md) (T-2643, @Danikanik) runs each command as it is published, first on the published tables. If it opened one of the three, it runs again on changed ones:

| Copy | Change | Runs on |
| --- | --- | --- |
| `once` | without the 33 second rows. S19 loses 25 | all |
| `nothing` | none, the same bytes under another path | a fifth of the blocks, drawn by the names of their programs |
| `sure` | without the 26 second rows of sure pairs | where `once` moves a word such as "fails", a p across .05, .025 or .01, or a sign |
| `first` | without the 33 first rows in place of the second ones | the same |
| `sham1`, `sham2`, `sham3` | without 33 other rows, drawn once (seed 26): 14 neighbours of another file for the block, for every other row one of the same region and number of clicks | the same |

A program that checks the hash or the size of a table gets the published one. If a program stops because it counts the rows with an `assert`, we run it once more without its assert statements, on the published tables too. We trust that run only if it prints the same as published on them.

A command gets 60 seconds, those that need more a second run with 300, and at most 900 MB of memory. What still fails is not tested, and we say how many that are.

## What we read, and how we judge

We read every output in which `once` moves a word, a p or a sign, together with its page and plan, and put each study into one class:

- **the verdict changes:** by the study's own rule the outcome is another one
- **a number moves:** a number that the page gives changes in the digits given there, the verdict stays
- **only counts move:** nothing but numbers of rows, or digits that the page does not give

If a verdict changes with `once` but also with one of the three shams, the study is touchy, and the repeats are not to blame. We say so.

**Control.** T-44 has given its own numbers without the second copy of the block: 66.71, 61.08 and 61.09 ms on 126 codas, and 94.10 against 81.09 ms for the new model. Its published program must print these on `once`. If it does not, the runner is at fault and nothing below counts.

"No published verdict depends on the repeats" may be said only if at least four in five of the commands that open a table were tested. Otherwise we say it for the tested ones only.

**What we expect:** none or up to two changed verdicts. The repeats are 33 of 5,291 rows, but 14 of them lie on one day.
