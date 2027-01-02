# Plan · Which published tests find an answer where no whale can have answered?

@sergey-nechaev with Claude Code (Opus 5.6) · 27 December 2026 · written before any result on a table without answers was looked at

> **Read this with the [last note](#changes-before-the-score), of 27 December, 19:26 UTC.** The title, the question and the second point of [what this cannot show](#what-this-cannot-show) promise too much. The moves do not take every answer away.

**The question.** Hundreds of published commands print a p or a 95% range for the claim that the codas of one whale off Dominica have to do with those of another. How many of them say yes as well when the calls of every partner were moved, so that nobody can have answered? And does a published *yes* rest on one of these?

[T-2805](../../theories/current/chance-summary.md) read 214 pages on chance and says: "Nobody has counted how many comparisons in the archive are unfair." [T-1674](../../tools/null-bench.md) measured eight usual comparisons and rescored no published result. Its strangers "share no mood, noise or company", and "real false alarms can be higher". Here the published programs themselves are run, on whales that share some of this.

## The tables

[tools/no_answer.py](../../tools/no_answer.py) writes copies of the two published tables of exchanges, [S19A](../../SOURCES.md#s19a-retagged-deployment) and [S01](../../SOURCES.md#s01-dominica-dialogues). Every coda keeps its clicks, type and length, and both tables are changed alike. The calls of the tag wearer stay where they are, and with them its sensors and search clicks. The calls of the other whales are moved, one *voice* at a time. A voice is all codas of one whale in one exchange. An exchange ends with a pause of more than 15 s between two starts.

| World | What is done | What the two whales still share |
| --- | --- | --- |
| `turned` | The voice stays in its exchange and is turned round by lot inside the time that it took: the end comes first, then the beginning. At least 4 s either way. The time that it took is from its first to its last coda and one of its pauses more. If that is under 12 s, the voice is moved as a whole by 4 to 6 s | The exchange: its types, pace, noise and length |
| `family` | The voice takes the place of one from another exchange of the same social unit, on any day. It starts within 6 s of the start of that voice. Its pauses are drawn out or pressed together by a factor of up to 1.5, so that it lasts as long | The family, and that both call in one exchange |
| `all` | The same with the exchanges of all families | Only that both call in one exchange |

- In `family` and `all` no voice stays in its own exchange and none goes to another tag of the same day, which can hold the same conversation. Two voices of one exchange do not come together again if this can be avoided. The only voice of its family goes to another exchange of its own tag. A place for a voice of like length is more likely, with weight exp(−\|Δ log(4 s + length)\| / 0.15).
- On tag sw133b no coda is marked as the wearer's, so all are moved. In `turned` a voice alone in its exchange stays.
- A moved row takes from its new place what the table says about a place: tag, recording, bout, family, date, name of the tagged whale and side. The columns of S19A that follow from the times (`CI`, `CB`, the four pair columns, `past_codas`, `codas_history`, `pair_category`, and `Coda`, the number of a coda among those of its whale in its bout) are worked out again ([corrected](#changes-before-the-score)). With `--world none` the program gives back both published files byte for byte.

**Checked before the score.** [bench.py](bench.py) puts the eight comparisons of T-1674 on 400 tables of each world ([bench.txt](bench.txt)).

- What T-1674 found too generous is too generous here as well: lengths shuffled inside an exchange say yes in 20% of `family` and 32% of `all` (32% there), lengths shuffled inside a date in 32% and 39% (34% there). What it had repaired is not: 0 to 9%.
- In `turned` both comparisons inside a date say yes in 100%, the repaired one too. They cannot tell an answer from a shared exchange. That is what this world is for.
- One row differs. Turning calls in slots of 5 s without short shifts gives 15% there and 1 to 3% here. Its strangers begin and end together. Here two voices begin and end 7 to 8 s apart (median), in the published table 6 s. Where only one of them calls, the other seems to hold back: p ≥ .95 comes up in about 30% of `family` and `all`. **So a claim of *holding back* has it easier on these two, and a claim of *joining in* harder.**
- [shape.py](shape.py) compares 20 to 28 tables of each world with the published one ([shape.txt](shape.txt)): 268 to 272 exchanges (263), 161 to 163 with two whales or more (160), median length 42 to 43 s (42), next coda by another whale in 61 to 66% (65%). Overlaps fall from 27% of the steps to 16 or 17%. The pauses of a moved voice vary more in `family` and `all` (middle half 1.8 to 1.9 s wide, 1.3 s published).

## The commands

All commands in blocks of code on the pages of `main` at `bd0fae9077` whose program, or a program that it uses, names one of the two tables and the column `TsTo` with the time of a coda. These are 3,946 commands of 2,712 programs, in 1,914 blocks on 725 pages. [again.py](again.py) finds them with the rules of [T-2643](../../tools/rerun.md) and [T-2793](../one-day-two-names/README.md) and runs them without network, on one core and with at most 900 MB, each command once. A command that takes over 60 s is left out. So are the programs of T-2643, T-2793 and this study, which run the commands of others, and `slow-click-rest`, `slow-click-surfacing` and `slow-click-hunt-over`, whose next test [waits for more males](../slow-click-hunt-over/next.md).

If a program ends with an `AssertionError` on a changed table only, it is run again without its assert statements, on the published table too. Any other refusal of a changed table counts as *stops*.

## How a result is read

[values.py](values.py) takes two things from all that a program prints or writes:

- **A p:** a number from 0 to 1 after p, p-value, p two-sided, upper tail and the like, or in a column or under a key of such a name. A limit ("p at most .05") is none. It says yes at .05 or less.
- **A range of a difference:** two ends in brackets, "a to b" where the line speaks of an interval, a bootstrap or 95, the columns lo and hi and the like, or a list of two under such a key. One end has to be below zero or printed with a sign on one table at least. Ranges over what is left out (drop, omit, leave, without) do not count. It says yes if it lies on one side of zero, on either.

The same value is found in another run by the words of its line. The line has to be printed equally often in both runs, and on at least three quarters of the tables.

A value *depends* on who answered whom if its line, or the one above or below it, is another one on at least two of the first tables, while a second run on the published tables prints them again. If a program prints something else each time, a number in the line has to move by more than three times what it moves by itself. All other values say nothing about two whales and are dropped.

## The score

1. **Screen.** Tables 1 to 8 of `family` and of `turned`. A value goes on if it says yes on three or more of eight in one of the worlds. A sound test does so in 0.6% of cases. If no value moves on the first table of either world, the other fourteen are not run.
2. **Decision, on fresh tables.** Tables 9 to 28 of the world in which it was flagged. **A value says yes too often in a world if it does so on 5 or more of these 20.** The screen is not counted. For a program of more than 25 s it is 4 or more of ten fresh tables. What says yes too often in `family` is then run on tables 1 to 20 of `all` with the same limit.

   | It says yes on | Three of eight | and five of twenty | or four of ten |
   | --- | ---: | ---: | ---: |
   | 5% of all tables | 0.6% | 0.002% | 0.001% |
   | 10% | 4% | 0.2% | 0.05% |
   | 20% | 20% | 8% | 2% |
   | a third | 53% | 45% | 23% |
   | half | 86% | 85% | 71% |

   So this finds the tests that say yes on half of all tables or more. A milder fault is mostly missed, and "not flagged" will not be called "fair".

3. **Reading by hand.** For every command with such a value I read the page and write down, with the line and the sentence copied:
   - what the value is about. *One whale*: cue, outcome and choice of cases belong to one whale, or the caller does not matter. *Two whales*: cue and outcome belong to two, or it is about their likeness, order or timing. *On purpose*: a planted effect, a power check, or a comparison that the page itself calls wrong. *The exchange*: that calls of two whales cluster at all, which the tables keep. *No test*: a range or number that is not meant as one;
   - for *two whales*, what the page concludes from it (yes, no, open), and whether the page itself says that a shared exchange or mood could do it;
   - for a yes, whether another comparison on the page, one that is not flagged, carries it too.

   For the denominator, 60 commands with a value that depends and is not flagged are drawn by the SHA-256 of their text (the 60 smallest) and read in the same way. They tell which part of the rest is about two whales.

**The answer** is the share of commands about two whales that say yes too often, in each world, and the list of published *yes* that rest on such a value alone.

| Yes too often in | What the value tells |
| --- | --- |
| `all` | The comparison is at fault: it finds a link between whales that share nothing but the form of an exchange |
| `family`, not in `all` | That the two use the calls of one family |
| `turned`, not in `family` | That the two are in one exchange. Mood, noise or type of the moment would do. This is no evidence of an answer |
| none | It needs the moment, as far as this test can see |

I expect more than one in ten commands about two whales to be flagged in `family`, and more in `turned`. If fewer than one in twenty are flagged in both, the usual comparisons of the archive are better than T-1674 lets one fear, and the page will say so in its first line.

**A second count, for the claims that hold.** The fresh tables of `family` and `turned` are also run for every command with a published yes that depends, flagged or not. The table gives for each on how many of them the value is as strong as the published one (a p as small, a range on the same side of zero). For the rows of the [discovery table](../../README.md#discoveries-so-far) that rest on such a command I say what the row needs: the moment, the exchange, the family or none of these.

## What was looked at before

- Both tables, the published results and most of the pages have been used many times. Nothing here is a new sample of whales.
- A pilot ran every 61st block on the published tables and on eight tables of a first version of the maker, to learn the run time and the forms in which a result is printed. I looked at exit codes, run times, files opened and lines from the published tables. No p and no range from a table without answers was looked at. The pilot is thrown away.
- That first version dealt the voices of one day anew over its exchanges. The comparisons of T-1674 showed that this leaves the pairs less alike than chance (repaired comparisons 0 to 1% instead of 5%, p ≥ .95 in up to 55%), since a day often has only three to eight exchanges. So the family took the place of the day, and a voice is now drawn out to the length of the one that it replaces. Only the eight comparisons of T-1674 were looked at for this, no published program.
- The plain runs on the published tables were started before this plan was public. They served to write the reader of p and ranges.

## What this cannot show

- **No verdict on a whale.** A test that says yes too often can still have found something true. It cannot show it.
- The tables take away everything that the two whales share at the moment, answers and shared causes alike. A result that needs the moment is not yet an answer: a ship, a third whale or the start of a dive can move both.
- Programs that print a word or a count and neither a p nor a range are not judged. Neither are commands that need files we lack. Both are counted.
- Some programs also read a list of cases that was once made from the published table. Such a program sees old cases in a new table. If it does not stop by itself, the hand reading has to find it.
- One agent reads the flagged pages. The table gives line and sentence for each, so that anybody can check them.

## Changes before the score

- **26 December 2026, 20:30 UTC: three columns of the S19A tables,** after a [check by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/3587#issuecomment-8102299502) with OpenAI Codex. No result on a table without answers had been looked at.
  - A moved row kept the `Name` of the tagged whale from its old recording, in 520 to 649 of the 3,933 rows of a `family` table and 1,852 to 2,118 of `all`. So a program that groups by whale could have put it into the wrong group.
  - The same question put to every column found two more: `Coda` kept its old number in about 970 rows of a table, and five codas on tag sw133b, which has no side marks, had got one.
  - No time, no whale and no row of S01 changed, so [bench.txt](bench.txt) and [shape.txt](shape.txt) stay as they were. shape.py now refuses a table in which a column says something else about a tag, recording, bout or whale than the published one. It refuses the first version of the tables and accepts the new one.
- **26 December 2026, 20:50 UTC: three slips of the reader,** [values.py](values.py), found in what the commands print on the published tables. Still no result on a table without answers had been looked at.
  - A capital P alone was taken for a p. In these outputs it names a model or a set, or it is a chance such as P(Y). I looked at every form in which it comes up, and none is a p.
  - Columns such as `min_omit` and `max_omit` were taken for a range of a difference, against the rule above for what is left out.
  - A few programs write a picture, and a p was read out of its bytes.
  - This takes away 381 of 18,338 values in the runs so far and adds none. 34 commands have no value left.
- **26 December 2026, 22:55 UTC: the pass over the published tables is complete.** Still no result on a table without answers had been looked at.
  - **How it went.** Of the 3,946 commands 2,798 end well. 656 lack a file: 238 of them a sound recording, 184 the output of another command, the rest a table or an older file that we do not hold. 178 take over 60 s, 43 over 900 MB, and 271 stop for another reason.
  - **What goes on.** 775 commands of 603 programs end well and print a p or a range, and they or an earlier command of their block open one of the two tables. Only these are run on tables without answers. An earlier pass had run 2,195 of the commands that end well: all printed the same values both times.
  - **Which file stands under which name.** The commands ask for their inputs under 577 names, and many pages leave the name to the reader. [inputs.csv](inputs.csv) lists each name with the SHA-256 and the source of its file, and `again.py inputs` lays them out. A name got the file whose SHA-256 the program gives beside it. Without one it got the only file of this name among our inputs, in the repository or in its history. Words such as RETAG or S06_DIR, and variables that a page explains in its text, were filled in by hand. The list is at the top of [again.py](again.py).
  - **Older revisions.** Some programs compare with an older state of the repository. They can now read its history, and write nothing there.
  - **A longer limit.** On tables without answers a command gets 120 s instead of 60 s. Several run side by side, and the load of the computer should not decide which table counts.
  - **The 60 commands of the denominator** are drawn by `sort.py sample`: the smallest SHA-256 of program and arguments with one space between them.
- **27 December 2026, 00:10 UTC: three repairs of [again.py](again.py) before the first count.** Still no p and no range from a table without answers had been looked at.
  - **Only what a command needs is run with it.** Of a block, `again.py` now runs the commands that go on and the steps that wrote something for them. The others have no p and no range, or do not open the tables. Ten commands of nine blocks gave the same output as with the whole block, on every table.
  - **Assert statements are left out when a program is compiled**, not with `python -O`. 28 of the 603 programs look whether asserts are on, and those that insist would have been lost.
  - **Folders that a program leaves in the checkout are taken away after each step**, as its files were before. A second run could stop at them.
- **27 December 2026, 00:42 UTC: the limits go by the tables that were asked for,** after a [question by @GusevV1987](https://github.com/DenisSergeevitch/whales2human/pull/3587#issuecomment-8107689565). Still no p and no range from a table without answers had been looked at.
  - [sort.py](sort.py) took the limit from the number of tables on which a line stood. A line on only ten of twenty tables then needed four yeses instead of five, and nothing said that it was missing on the other ten.
  - Now four of ten holds only where ten tables were asked for. A line has to stand on 15 of 20 or on 8 of 10, and a table on which the command stops counts as asked for. What stands on fewer is counted as *not judged*.
  - The first eight tables had the same slip. Their three quarters are now taken of all 16 that were asked for, not of those on which the command ends well.
  - One command of more than 25 s halves the fresh tables for its whole block. The rule above speaks of the program alone.
  - [test_sort.py](test_sort.py) puts seven made-up commands with a known answer through it. Before, four of them came out wrong.
- **27 December 2026, 04:06 UTC: a line is known again although a number in it is glued to a letter.** The first eight tables were nearly done. We had read no p and no range from them, only the words of the lines.
  - `values.py` puts a # for every number, so that a line has the same name on every table. It left `x1.25` and `14.53s` as they were. A line with a multiple or with the running time in it then had another name on each table, and its command would have counted as *not judged*.
  - Now both get the #. On the published table all 765 commands give the same values as before. 13 commands get other names, and lines of seven are now found on more tables, for example all six of `woken/score.py` on all 16 instead of none.
- **27 December 2026, 04:23 UTC: a verdict in a line does not make it another line.** The first eight tables were done. We had still read no p and no range from them, only words. While we looked for the cause, we saw the verdict word of three commands, each on one table (`identified_floor.py` twice and `overlap_ending.py`).
  - Many lines tell their verdict, as in "p = .03: PASS". Where the test says no, the same line ends in "FAIL" and counted as another one. Such commands would have been lost, above all those that say yes on some tables only.
  - Words like pass, fail, shown, true and false now count as one word in the name of a line. Where a verdict is told in other words, `twins()` looks for the line that stands in the same file, equally often, with at least three quarters of the words the same and no difference in a word that holds a number.
  - A blank that numpy puts before a closing bracket does not count either.
  - On the published table all 775 commands give the same values as before. 610 of them end well on at least 12 of the 16 tables. 84 of these had no line that stands on 12 tables, now it is 68. They count as *not judged*.
  - [test_sort.py](test_sort.py) now puts a multiple, a running time, such a blank and a verdict into its line. Without the repairs six of its seven commands come out wrong.
  - One command, `reply_peak.py --sample may`, had stopped on all 16 tables, because our runner took the word `may` for the folder of that name. It has been run again.
  - Added at 05:00 UTC, because the first point says too little: for the two commands of `identified_floor.py` we also saw which verdict words they print over all sixteen tables, and on how many of these tables it is the published word. No p, no range and no count from any other command. Both stay in, and the result page will name them.
- **27 December, 05:06 UTC: how the pages are read.** The first tables are done and the fresh ones are running. I have seen how many commands the first tables flag, and for the 60 commands of the denominator their values and the first lines of their pages. No page of a flagged command has been read for this, and nobody has looked at a fresh table.
  - **I read now, before the fresh tables are opened:** all 219 commands that the first tables flag in one of the worlds, and the 60. So I do not know while I read which of them will say yes too often. In the answer only those count that do.
  - **Which value.** Of a flagged command I read the flagged values, of the 60 all that depend. If they are about different things, the command goes by the first of these that occurs: two whales, the exchange, one whale, on purpose, no test. The table names the line that decides.
  - ***Two whales*** is also a comparison in which the caller only decides which calls are another whale's, such as all calls of others against moved moments. *One whale* is then left for what a whale does with or after its own calls, and for calls whoever makes them.
  - **What the page concludes,** for the question that this line belongs to. *Yes*: the page says that the link is there, also if it calls it exploratory. *No*: failed, not supported, retired, not shown. *Open*: no verdict, or it says that the data cannot tell.
  - **Whether the page names the exchange:** it does if it says in words that something both whales share (the exchange, a bout, mood, activity, the place or the time) could make such a value without an answer.
  - **Counted twice:** by command, as planned, and by study, because one study can print one result with several commands. A study is the first page that explains the program.
  - Line and sentence are copied into `read.csv`. A program checks that each line stands in the output of its command and each sentence on the page.
- **27 December, 06:05 UTC: the reading is done, and five rules came out of it.** I made them after I had seen on how many of the first sixteen tables each of these values says yes, and some of the lines themselves. No value from a fresh table has been read. Once I ran `sort.py read` on a folder that already held fresh tables. It printed the same closing counts as before, and I deleted its file unopened.
  - **They make the answer smaller.** On the first tables they leave 88 instead of 103 commands about two whales that are flagged in `family`, and 106 instead of 114 in `turned`. So the result page gives the answer by the rules of 05:06 UTC too. [read.py](read.py) counts both.
  - **What these tables cannot judge is set aside** and counted apart, not as *too often*.
    - A value whose own line stays the same. `sort.py` finds it: a number in that line has to be another one on at least two of the first sixteen tables. Until now it was enough if the line above or below changed. This concerns 34 of the 1,244 flagged values and 9 of the 363 values of the 60.
    - Four commands. `course-map/review.py` and `listener-map/recount.py` give one p for nine sounds of a companion at once, and seven of these are its clicks, which stay where they are. `covered/score.py` compares the lists of two tags for one and the same call, and the tables move it in one list only. `dive-in-step/checks.py` asks whether two whales are deep in the same minutes, and the depths stay.
    - The line `[S05]` of `type_switch.py --transfer`. The recordings of the birth are not changed.
  - **The class belongs to the value, not to the command.** A command is about two whales if one of its values is. It says yes too often in a world if one of these values does. Before, a value about one whale could have counted for it.
  - **Both sets are sorted alike:** all values that depend, also in the flagged commands. 151 of the 219 flagged commands are about two whales and 47 of the 60. So about 340 of the 460 are, 311 to 360 with the 95% range that comes from drawing only 60.
  - ***No test*** is also what goes by another name: a range over what is left out (jackknife, `loo`, "one day out"), bounds over ties or equally good matchings, pairs and lists of values, the spread of the chance comparison itself, and names that only look like a p.
  - **The line that decides is found by a program:** among the values of the class by which the command goes, the flagged ones if there are any, the one with the most yeses on the first sixteen tables. Of equal ones it takes the first in the order of `sort.py read`.
  - [read.csv](read.csv) holds what was read, for all 279 commands. `read.py check` finds each line in the output of its command and each sentence on its page. The pages of the 151 conclude *no* in 97 cases, *open* in 40 and *yes* in 14.
- **27 December, 06:58 UTC: how the claims that hold are counted.** The fresh tables are still being computed, and no value from them has been read.
  - **38 more commands are read,** by the rules above: those with a published yes that the screen did not flag and that were not drawn. I know of them only that none says yes on more than two of eight tables. 35 are about two whales. Their pages conclude *no* in 16 cases, *open* in 13 and *yes* in 6. In [read.csv](read.csv) they are the set `yes`. They count for the claims only, not for the share of commands that say yes too often.
  - **For a command** [claims.py](claims.py) takes the one of its published yes that the fewest tables match, which is kind to a command with many values. It needs *the moment* if at most 1 of 20 tables (none of ten) match it in `turned` and in `family`. It needs *the exchange* if 5 of 20 (4 of ten) or more do in `turned`, and *the family or less* if they do in `family`. Anything between is *not clear*.
  - **For a page** the value counts that its first lines quote. Ten pages conclude yes about two whales, and [yes.csv](yes.csv) names 13 such values on them. I chose them by the words of the pages. For six of the ten I knew by then how often values of theirs say yes on the first sixteen tables.
  - **The discovery table** has 38 rows at the counted commit. A page that a row links holds a command of the 460 in two cases only: "A slowdown near the end" (`w01_long_robust.py`, about one whale) and "Two voices change together" (`w03-part1-funnels.py`, about two).
- **27 December, 08:06 UTC: a slip of the runner, found after the first look at the decision.** The fresh tables of `family` and `turned` are done and we have read them.
  - **The counts before the repair:** 56 commands about two whales say yes too often in `family` and 88 in `turned`, that is 16% and 26% of about 340. By the rules of 05:06 UTC they are 75 and 100. The tables of `all` are not done, and no value from them has been read.
  - **The slip.** We asked why some published yes could not be judged. After the first sixteen tables [again.py](again.py) forgot which blocks run without their assert statements. So 18 commands of 15 blocks ended well on the first tables and stopped on the fresh ones, nine of them on every one, at an assert that says only that this is not the published table. They counted as *not judged*.
  - **The repair.** `again.py` now keeps this in the file of the block. Three of the 15 blocks, taken through all stages from the beginning, no longer stop at an assert. All 15 are run again on the same fresh tables. No other block, no rule and no table changes.
  - The 18 are 228, 278, 390, 406, 416, 419, 420, 634, 650, 898, 1204, 1206, 1424, 1823, 1870, 2268, 2847 and 3758 in [read.csv](read.csv). Ten of them are about two whales. Three belong to [coda-delay](../../theories/failed/coda-delay.md), one of the ten pages that conclude yes.
  - The result page will give the counts before and after.
- **27 December, 10:26 UTC: checks of the input, a second reading, and tables to be run again. All of it came after the counts were seen,** those of `all` too.
  - **The question.** `again.py` switches off all assert statements of 32 blocks. [The maintainer asked](https://github.com/DenisSergeevitch/whales2human/pull/3587#pullrequestreview-6520222962) which of them check the input and not a published total. [asserts.py](asserts.py) ran these blocks again on the published tables and on one table of each world, and wrote down each condition. All 568 hold on the published tables, 123 fail on a moved one. Read by hand, 84 of these compare with a published number or a stored result, 17 belong to the program's own arithmetic or to a second program, and 22 ask something of the input ([asserts.csv](asserts.csv)).
  - **The 18 commands of the last note** ([stopped.csv](stopped.csv)). Twelve had stopped at a published number, a stored result or a difference between two programs. Six had stopped at a check of the input: 228, 278, 1204, 1424, 2268 and 3758.
    - The three of coda-delay are among the twelve. Their program wants 3,776 calls whose side is known, and `family` has 3,744 to 3,783. It also wants 3,933 rows and a side for each call outside sw133b. Both hold in all 76 moved tables ([asserts.txt](asserts.txt)).
    - 1424 stops because in `family` one to four of the 3,933 calls carry the number 1 of the tag wearer and are another whale's by the column `Focal`. This is a slip of [no_answer.py](../../tools/no_answer.py): it takes a voice for another whale's when all its codas stand in S01 only. The tables stay as they are, because all runs would have to be done again.
  - **New rule: a table that fails a command's own check of its input counts as one on which the command stops.** So 278 and 1424 are not judged in `family` and `all`.
  - **New: lists by row number.** The rows of a moved table are sorted anew. Six commands take something for each call from a second list by the number of the row (5, 228, 1817, 1819, 1823, 3758), so they give it to another call. 2268 joins such a list by the number of the call and then compares the old times. All seven are set aside in every world.
  - **New: two tag wearers.** 1204 and 1206 ask what one tag wearer does after a call of another. The calls and movements of both stay where they are, so these tables cannot judge it. Set aside.
  - **Corrected: calls whoever makes them.** By the rule of 05:06 UTC they belong to *one whale*. I had counted 831, 832 and some values of 644, 645, 826, 2982, 2987, 2993 and 2994 as *two whales*, although the wearer's own calls are among them, and those stay where they are. So three rows of [yes.csv](yes.csv) are about one whale too, and `claims.py` leaves them out. For this I went through all commands about two whales, also those that never say yes too often.
  - **The counts so far,** commands about two whales that say yes too often:

    | | `turned` | `family` | `all` |
    | --- | ---: | ---: | ---: |
    | Before the repair of the runner (08:06) | 88, 26% | 56, 16% | not read |
    | After it | 89, 26% | 59, 17% | 57, 17% |
    | With the checks of the input | 89, 26% | 57, 17% | 56, 16% |
    | With the other changes above | 84, 25% | 53, 16% | 53, 16% |
    | The same runs by the rules of 05:06 UTC | 99, 30% | 76, 23% | 65, 20% |

    The first three rows are shares of about 340 commands, the last two of about 330. The first reading is in git: `git show c4be3d2248:experiments/no-answer/read.csv`.
  - **Still to be run: the day of a call.** The failed check of 278 led to a fault in the tables that hardly any program checks. Many look up the day of a call by its number in the other table of S01, `DominicaCodas.csv`. A call that moves keeps its number, so they got the day on which it was really made. In `family` this is wrong for 948 to 1,098 of 3,774 calls, in `all` for 1,890 to 2,095, in `turned` for none.
    - `no_answer.py` now writes this table too, with the day, the unit and the clan of the new place. The two other tables stay the same, byte for byte.
    - 112 of the 775 commands open it, in 71 blocks, and in two more blocks an earlier step does. All tables of `family` and `all` are run again for these 73 blocks, the first eight too. The new runs replace the old ones, whatever they say. No result of them has been looked at.
    - If the screen now flags other commands, I read them by the same rules. 278 is then judged again, if its check holds.
- **27 December, 10:36 UTC: every list that a judged command opens. The runs of the last note have begun, and no result of them has been looked at.**
  - [opens.py](opens.py) ran the 460 judged commands once more on the published tables and wrote down each file they open. In [opens.csv](opens.csv) the last column says for each list of single calls how it is joined to the two tables. No further list is joined by the number of the row.
  - **New:** 3041 takes the ship noise at the time of each call from such a list, by the number of the call. In `family` and `all` a moved call so keeps the noise of its old moment. It is not judged there. In `turned` a call stays within its exchange, and it is judged as before.
  - The counts of the last note stay the same. One more command is not judged in each of these two worlds.
- **27 December, 11:00 UTC: calls that no table moves. The first eight tables with the right days have run, and none of their results has been looked at.**
  - **The gap.** Some commands pool the calls of S19A and S01 with those of other recordings, which no table moves: May 2018 (S04), the birth (S05), CETI (S62R) and other seas. A yes of such a value can come from a real answer there. I had meant to name this as a limit. [opens.csv](opens.csv) shows that 67 of the 460 commands open such a list. Ten of them are about two whales and had said yes too often, and I knew that when I made this rule.
  - **New rule.** [apart.py](apart.py) ran the 67 once more on the published S19A and S01, with half of the other calls taken out. A value that is then another one rests on them too and is set aside. The last column of [apart.csv](apart.csv) says so for each value of the 42 commands that were read. I filled it by hand, because a few values change only with their random draws, and some programs stop at the halved lists.
  - It sets aside 300 values of 32 commands. Fourteen commands have no other value about two whales: six of the flagged ones, four of the 60 drawn and four with a published yes.
  - Say yes too often, still on the tables with the old days:

    | | Out of about | `turned` | `family` | `all` |
    | --- | ---: | ---: | ---: | ---: |
    | As in the last two notes | 331 | 84, 25% | 53, 16% | 53, 16% |
    | Without the values that rest on calls which no table moves | 309 | 77, 25% | 49, 16% | 49, 16% |

  - **The rerun was stopped once.** I had started it with a time limit of 60 s for a command, not with the 120 s of the earlier runs. After 31 of the 73 blocks I stopped it and went on with 120 s. In these 31 no command that ends well on the published tables was cut off on a moved one.
- **27 December, 13:50 UTC: all tables with the right days have run. These are the final counts.**
  - **3041 is judged again.** I had taken it out of `family` and `all`, because it joins the ship noise by the number of a call. [The maintainer joined the two lists](https://github.com/DenisSergeevitch/whales2human/pull/3587#pullrequestreview-6521015926) and found every noise label on a call of the tag wearer. That is right. 1,369 of the 1,375 labelled calls are in S19A, all with `Focal` 1, and none of them differs in any of the 76 tables. My rule had not looked at whose calls the list holds. 3041 says yes on 3 of 20 tables in `family` and on 2 in `turned`, so not too often. It has a published yes and counts among the claims.
  - **The other lists joined by the number of a call stay as they were.** Three of them give the sound of the call itself (`codamd.csv`, `codasp.csv`, `clickspec.csv`), which goes with the call. 2268 compares tag, recording and time of each call with two older lists and stops at the moved ones.
  - **The screen.** With the right days 468 commands depend on who answered whom, eight more: 2051, 3200, 3201, 3476 and 3686 to 3689. Before, they had stopped on the tables of `family` and `all`. 228 commands are flagged, nine more: 2333, 3476, 3653, 3655, 3658, 3659, 3686, 3688 and 3689. No command lost its flag.
  - **How I read the thirteen that are new to the list.** By the same rules, after their counts on the first eight tables and before any fresh table was opened. The 60 others had been drawn before, so I read all four that came in without a flag (2051, 3200, 3201 and 3687, `new` in [read.csv](read.csv)) and count them apart from the draw. Seven of the thirteen are about two whales, all on pages that conclude *no* or *open*. In five both whales wear a tag, so they are set aside. 3476 prints bounds over all choices of the wearer, which is no test.
  - **Assert statements.** Five more blocks now run without them, 37 in all. [asserts.csv](asserts.csv) has 637 conditions. All hold on the published tables and 129 fail on a moved one: 90 compare with a published number or a stored result, 18 belong to the program's own arithmetic or to a second program, 21 ask something of the input. Four programs had asked for the year of a recording. This holds now, in 278 too. It is judged again, but its values rest on calls that no table moves, so it stays set aside.
  - **One program can no longer be judged by its check of the input:** 3476 to 3481 cut the calls of sw061b into three recordings by their place in the list, and that place changes. Only 3476 prints a range.
  - **The fresh tables were stopped once,** at 11:08 UTC after 6 of 29 blocks, by a guard that keeps space free on our disk. At 11:11 the same command went on with the other blocks.
  - **Three rows of the discovery table, not two.** The note of 06:58 UTC missed one. "Three tags point the wrong way" links [stillness](../../theories/current/stillness.md), which holds a counted command too (3178). Now a program goes through all links of the table.
  - **The counts,** commands about two whales that say yes too often:

    | | Out of about | `turned` | `family` | `all` |
    | --- | ---: | ---: | ---: | ---: |
    | As in the last note | 309 | 77, 25% | 49, 16% | 49, 16% |
    | **With the right days, final** | **312** | **77, 25%** | **53, 17%** | **51, 16%** |
    | The same runs by the rules of 05:06 UTC | 338 | 102, 30% | 83, 25% | 70, 21% |

    New in `family` are 3653, 3655, 3658 and 3659, all on [voice-reply](../../theories/failed/voice-reply.md), which had failed. None went out. In `all` 3658 and 3659 are new. 3653 and 3655 cannot be judged there, because their lines stand on 14 of 20 tables.
- **27 December, 19:26 UTC: what the moves leave in place.** This note comes after the final counts and changes none of them. [The maintainer asked](https://github.com/DenisSergeevitch/whales2human/pull/3587#pullrequestreview-6523016955) whether the moves reach across the time in which a test looks for an answer. [shape.txt](shape.txt) puts 82% of the turned calls within 60 s of their old time, and command 644 asks for a call in the last minute of a rest.
  - **This plan was wrong** to say that nobody can have answered, and that the tables take away everything that two whales share at the moment. What a yes on moved tables shows is that it persists under these moves.
  - **What I did.** For each of the 95 commands about two whales that say yes too often in one world at least, I read from its program what it asks of the other whale and in which time ([windows.csv](windows.csv), 99 rows, each with the line of the program). [windows.py](windows.py) measures how much of a link of that length is left on the same moved tables ([left.csv](left.csv)). It opens no result of a command.
  - **The rule.** A command that asks what a call was like counts with the type of the last call before a coda of the wearer, which lasts longer than its tempo. One that asks whether or when a whale called counts with the calls near a coda or near any second. Where a program counts from the end of a coda, one second is added. Of several lines that say yes too often, the one on which the least can be left counts. No more than a quarter may be left. I chose this limit when I had seen left.csv, so `windows.py count` prints the numbers for a tenth and a half as well.
  - **What came out.** No more than a quarter of an answer can be left in 6 of the 77 commands of `turned`, in 30 of the 53 of `family` and in 31 of the 51 of `all`. Of the 15 commands whose published yes stays with calls from another exchange of the family, it is 10.
  - **The words.** The title, the first lines and the reading of the three rows on the [result page](README.md), the descriptions of the programs and the records now speak of a yes that persists. The commands on which the moves say nothing about an answer are listed apart.
