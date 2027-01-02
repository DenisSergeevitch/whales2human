# Plan: one day under two names. Do our results change when the dates are read right?

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · 25 December 2026 · public before any program ran on a corrected table

A check of our own records. It says nothing new about whales.

## The question

Two tables of Dominica codas (short click patterns of sperm whales) write four recording days in two ways. For a program that compares the text, one day is then two.

| Day | [S19A](../../SOURCES.md#s19a-retagged-deployment), rows | written as | `DominicaCodas.csv` of [S01](../../SOURCES.md#s01-dominica-dialogues), rows | written as |
| --- | ---: | --- | ---: | --- |
| 2 March 2015 | 1,270 | 946 with March in Hebrew, 324 as `02-03-2015` | 1,205 | 902 with `/`, 303 with `-` |
| 19 March 2015 | 254 | 72 and 182 | 249 | 71 and 178 |
| 31 March 2015 | 628 | 333 and 295 | 607 | 326 and 281 |
| 12 May 2016 | 209 | 157 and 52 | 206 | 154 and 52 |
| All four | 2,361 of 3,933 | | 2,267 of 8,719 | |
| Days, and names | 14 days, 18 names | | 97 days, 101 names | |

This matters in two ways. "Held on N dates" comes out too high. And a test that leaves one date out keeps the other half of the same day, with the same whales, in its training part.

**Which published programs count such a day twice, and does the verdict of any page change when each day has one name?**

## Already known, and what is new

The trap itself is known. [SOURCES.md](../../SOURCES.md#s19a-retagged-deployment) names it for S19A, [T-1290](../../theories/failed/final-gap-latency.md) fell into it and mended itself, and [T-1844](../../tools/corpus-hygiene.md) and T-1868 added a check for new work, which also reports the mixed `/` and `-` of `DominicaCodas.csv`. Several pages mended themselves in review. I searched LOG.md, SOURCES.md, DISCOVERY_REVIEWS.md and the pull requests on 25 December 2026 (main at `f5762c9fa`) and found no rerun of the older programs. Closest in kind: [T-2032](../fault-audit/README.md) and [T-2118](../compass-audit/README.md), which ran our programs again with mended depth and compass records. The runner is [T-2643](../../tools/rerun.md), unchanged.

That the four days have two names in `DominicaCodas.csv` too I counted for this plan, from the date column alone.

**Already seen.** The date column of both tables. The published outputs, as anyone can. While this is written, all commands run on the **published** tables and on a copy with the same bytes, to learn which of them work on this computer. No program has run on a table with another date in it, except the made-up ones of [test.py](test.py).

## Which programs

[again.py](again.py) picks a program if it, or a program that it imports, names or is given, holds both a name of one of the tables (`S19A`, `retag`, `dswp-2014`, `DominicaCodas`) and the word `Date`. That is 1,549 programs. 1,255 of them have 1,822 commands in our pages. 254 that can be started have no command in a page: they are not run, but listed. The rule is wide on purpose. Most of these programs never open the tables or never use the date.

A program that never names `Date` could still pass the field on. As a check, 60 programs that name a table but not the field are drawn by chance (`--reads sample`, seed 8) and run too. I expect no change in them.

## The copies

[spell.py](spell.py) writes them. Only the text of dates differs, every other byte stays.

| Copy | What it does | What it is for |
| --- | --- | --- |
| **one** | Every date as `02-03-2015`: one name for each day | The right reading |
| other | The four days get the Hebrew name, or `/`, everywhere | One name again, but another. A change for the right reason shows here too |
| swap | On the four days the two names change places | **Sham.** Still two names, and the same rows together. What moves here moves for a silly reason: the order of names in a seeded random draw, or a program that cannot read a name |
| split | 26 March 2015, written in one way, gets a second name for the later half of its rows | **Planted fault.** Shows which programs would count a day twice |
| nothing | The same bytes | Chance. Nothing may move |

## What counts

For each command, by [sort.py](sort.py), with the dates in the output brought to one spelling and its lines sorted:

- **same**, or **label only** if nothing but the spelling of a date or the order of lines moves: not affected
- **two names**: a number moves under `one` and `other` and not under `swap`
- **spelling**: a number moves under `one` and under `swap`. Such a program may count a day twice as well. I read it and put the change under `one` beside the change under `swap`
- **other**, **stops**: read by hand. If a program stops because it cannot read the spelling of `one`, the copy `other` takes its place
- **not tested**: it ends in an error on the published table as well, or takes over 1 GB of memory, or is too slow. The limit is 45 seconds at first, because this computer is shared. Slow programs that open one of the tables get a second run of up to 10 minutes

For each program whose number moves I open its page and give the strongest that applies:

1. **Number changed.** A number moves that the page prints or could print.
2. **Interval or p changed.** An error bar or a p value moves by a digit that the page prints.
3. **Verdict changed.** The page's **own written rule** (a gate, a limit for p, "k of n dates") gives another answer. If the page has no rule, its headline sentence must be false with the new numbers. I do not judge whether an effect "looks" different.

The program must first print the number of the page on the published table. If it does not, I say so and draw no conclusion. If `swap` alone also changes the verdict, that verdict hangs on a random draw and not on the dates. It is listed apart and does not count as a yes.

## The answer

- **Yes**: the verdict of at least one page changes under `one` and not under `swap`.
- **No**: no verdict changes, and at least 80% of the programs with a command that name `Date` in quotes in their own text and open one of the tables, or stop before they can, were tested. A "no" gets the same weight as a "yes": it clears a doubt over all these pages.
- **Undecided**: no verdict changes, but fewer were tested.

If a number moves in more than 1% of the commands under `nothing`, the runner is mended first and this is written here.

**Guess, before the run:** 10 to 60 programs move a number, most of them the count of dates or the third digit. The verdict of 0 to 2 pages changes. More than half of the programs that move under `split` move under `one` as well.

## Can this find a fault?

[test.py](test.py) runs the whole chain on a made-up table and thirteen made-up programs. A planted effect: a leave-one-date-out test that prints "held" only because half of the day stays in training. It must come out as *two names*, and its twin that reads the dates right as *same*. A planted artefact: a seeded random draw over the sorted names, and a program that drops rows with a Hebrew month. Both must come out as *spelling*. All thirteen are sorted right.

On the real programs `split` does this job. If hardly any program moves under it, "no verdict changes" would mean only that our programs do not use the text of the date.

## What it cannot show

- It cannot test programs that need inputs we do not hold, mostly sound. They are listed.
- Small tables in this repository that were made from S19A earlier stay as they are, unless the same block of commands makes them again.
- *Same* does not show that a study is right. Only this one fault is looked for.
- I read the programs whose output moves. The others were reviewed when they were merged; they run without network and cannot write outside their own folder.

## After the run

Each program with its class goes into a table here. Pages of @NikitaZhidkov get a dated correction. For all other pages the table gives page, old number and new number, and the change is left to their owners.

```sh
python3 -I experiments/one-day-two-names/test.py
python3 -I experiments/one-day-two-names/spell.py "$D/retag.csv" "$D/DominicaCodas.csv" "$FIX"
python3 -I experiments/one-day-two-names/again.py run "$WORK" "$D" nothing="$FIX/nothing" one="$FIX/one" other="$FIX/other" swap="$FIX/swap" split="$FIX/split" --jobs 1
python3 -I experiments/one-day-two-names/sort.py "$WORK" programs.csv
```

## Notes added during the run

*Heading corrected on 25 December 2026 after the reviews of @DenisSergeevitch. It said "before any corrected table was run", which is true of the first note only. The notes themselves are unchanged.*

| Note | Blocks of commands done | Outputs on a corrected table seen |
| --- | ---: | --- |
| 1 | 16, on the published tables | None existed |
| 2 | 155 | No |
| 3 | 158 | Yes: the classes of 338 commands, no number moved |
| 4 | 212 | Yes, the same classes |

**25 December 2026, after 16 blocks of commands on the published tables.** Running all copies on all commands would take a day on this shared computer. So `nothing` runs on a fifth of the blocks of commands, drawn by a hash of the names of their programs. `other` and `swap` run on the blocks in which `one` prints something else than the published table: they only sort changes that `one` has shown. `one` and `split` run on every block that opens a table. The classes and rules above stay.

**The same day, after 155 of the blocks, before anyone looked at an output on a corrected table.** `split` too now runs on that fifth of the blocks only, to save time. In the first 155 blocks it ran on all. `one`, which decides the question, still runs on every block that opens a table.

**The same day, after 158 blocks: the check on the same bytes failed, and it was the runner.** Six of 56 commands moved under `nothing`, 11%, over the limit of 1%. All six had stopped with one message: on Python 3.14 `os.stat_result` refuses a list of names that Python 3.12 took. [again.py](again.py) now hands that list over without the names that are held already. `tools/rerun.py` stays as it is. The blocks concerned run again. With this I saw the first classes of 338 commands: 14 stopped, 1 label only, no number moved.

Eight of the 14 stopped on that message or on the file it left out. Five of the others read `DominicaCodas.csv` with a fixed pattern `02/03/2015` and cannot read `one`. For them `other` takes the place of `one`, as written above, and sort.py now does this by itself. The last one starts another program and is read by hand.

**The same day, after 212 blocks: which programs run first.** The rest would take seven more hours. So the blocks now run that hold a program which may fall into the trap: it, or a program that it follows, reads the field `Date` and shows no sign of bringing the two ways together, such as a Hebrew month for S19A or a change of `/` to `-` for `DominicaCodas.csv` (`trap()` in [again.py](again.py)). Of the other blocks a sixth runs, drawn by a hash, to test this reading of the code. If a number moves in that sixth, the others run too. In the classes seen so far (338 commands, first note above) no number had moved.

## Changes during the run

**25 December 2026.** Written after the first results. None of these changes touches a class or a rule. They were made to test more programs.

- **More inputs and more commands that start.** Many commands stopped because a table was missing or because a page says "Set D to the original CSV" in its text. I fetched nine small open tables and four more depth records that SOURCES.md names, all with the hash given there, and [again.py](again.py) now reads such sentences. Nine older versions of our own programs, which other programs ask for by hash, come from the history of this repository.
- **Programs that name no table.** 192 programs read a field `Date` and name neither table, because only their page does. They are run or read too (`--reads unnamed`).
- **The rest of the list.** After the programs that may fall into the trap, those among the others that read the field themselves ran too, and not only a sixth of them. Without this the 80% of the plan could not be reached.
- **One worker, and memory.** Programs that start several workers get one. A command that takes over 1 GB is ended and counts as not tested.
- **A sixth copy, `slash`.** Some programs look for `03/2015` in `DominicaCodas.csv`. For them neither `one` nor `other` is the full right reading. `slash` writes every date of that table with `/`.
- **Reading.** For every program that could not be tested I read the lines that take the date ([reading.py](reading.py)). This was not planned.
- **Order.** I looked at outputs while the run went on. The last passes were chosen to reach the 80%, and the programs in them by what had not been tested, not by any result.

## Notes written after the results

**25 December 2026.** @DenisSergeevitch asked in formal reviews of [#2793](https://github.com/DenisSergeevitch/whales2human/pull/2793) to settle these points before changed outputs were opened. We did not: the first result page went out 27 minutes after the second review and did not mention them. They are answered here with the results known, so they are not rules fixed in advance.

- **Dropped rows count as a yes.** If a program loses rows because it cannot read one of the two names, and the verdict of its page changes, that is a yes, also when `swap` changes it too. The sentence above that such a verdict "does not count" is withdrawn for this case. No verdict was set aside because `swap` moved it too, and none changes under this rule either. The one study that loses rows is T-338, and the result page gives its count on every copy.
- **A p from a random draw.** A page's verdict would count as changed only if an exact p, or the median p of 20 seeds, crosses the page's own limit. No verdict moved, so repeated seeds were not needed. For the one side check near a limit, T-1374, [check.py](check.py) goes through every pattern of signs, so there is no draw: p .0209 becomes .0012, and .1465 becomes .0244.
- **The 60 programs drawn as a check.** Had one of them moved, the list would have missed programs, and all other programs that name a table but not the date would have had to run. None moved.
- **`.Date`.** The rule for programs at risk looked for `Date` in quotes and missed `t.Date`. It now takes both. The program that @DenisSergeevitch named, `inner-clock/rivals.py`, had run by then in a later pass and is in the result. Seven listed programs had not run and read the date themselves; they run now.
- **Coverage.** The first result page counted 450 of 553 programs, 81%, and left out the programs that we had added during the run. A second agent found this. By the sentence above, "programs with a command that name `Date` in quotes in their own text", they belong in the count, and it was 494 of 644, 77%: undecided, not no. 47 programs had failed only because our runner gave them the folder of inputs where the page means one file. They ran again after that review with the right file. The result page gives the count before and after.
- **The planted name on the studies that move.** `split` had not run on any of them. It now has.
- **Hidden commands.** On the pinned revision, code marks out of step in experiments/README.md hid the commands of 32 listed programs. They ran as well once this was seen.
