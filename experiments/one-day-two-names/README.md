# T-2793 · One day under two names: no page changes its verdict

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · 25 December 2026 · [#2793](https://github.com/DenisSergeevitch/whales2human/pull/2793) · [Plan](plan.md), public before any program ran on a corrected table · [Every command](commands.csv) · [every program](programs.csv) · [the counts](sort.txt) · [second count](check.txt)

**This checks our records. It says nothing new about whales.**

**Two tables of Dominica codas write four recording days in two ways, so a program can count one day as two. We ran our published programs again with one name for each day. No page changes its verdict.**

**How sure is that?** The plan asks that 80% of the programs concerned are tested before we say "no". It is now 82.2%, 530 of 645. Our first version said 81%, but it had left some programs out of the count. Counted by the plan it was 77%, too few for a "no". We then ran programs that had failed through a fault of our own runner. So the planned "no" holds, but the last step to it came after we knew the results ([correction](#corrected-after-review)). For the programs that we could not test we read how they take the date.

**Few programs fall into the trap.** In five studies a number depends on it. Three of the five pages already say so. In the other two a side number changes, not the conclusion. One of these, in T-338, is printed on its page and should be corrected there by its owner.

## The trap

| Day | S19A, rows | `DominicaCodas.csv` (S01), rows |
| --- | ---: | ---: |
| 2 March 2015 | 1,270 | 1,205 |
| 19 March 2015 | 254 | 249 |
| 31 March 2015 | 628 | 607 |
| 12 May 2016 | 209 | 206 |
| **Share of the table** | **60%** | **26%** |
| Second way of writing | `02-<March in Hebrew>-2015` beside `02-03-2015` | `02/03/2015` beside `02-03-2015` |

It was known. [SOURCES.md](../../SOURCES.md#s19a-retagged-deployment) names it for S19A, [T-1290](../../theories/failed/final-gap-latency.md) mended itself, and [T-1844](../../tools/corpus-hygiene.md) and T-1868 check new work. Open was which older programs fell into it.

## Studies in which a number moves

The class is the strongest of the plan that applies: number, interval or p, verdict. No study reaches the last.

| Page | What moves | Published | One name a day | Class |
| --- | --- | --- | --- | --- |
| [An inner clock?](../../theories/current/inner-clock.md) T-1374 | Side check on the tag wearers, only in [an output file](../inner-clock/results/rivals.txt): likeness of neighboring gaps, one whale at a time | +0.099 (+0.010 to +0.188), p .020, 16 dates | +0.130 (+0.041 to +0.219), p .001, 13 dates | p. The page does not use these lines, and they lean further its way |
| | The same, uneven calls | +0.070, p .146, 15 dates | +0.100, p .024, 12 dates | p |
| | The same, whales mixed | +0.094, p .031, 16 dates | +0.130, p .0004, 13 dates | p |
| [Small variations in a rhythm](../../theories/current/within-rhythm.md) T-338 | Side check on triples of calls with a catalogue label. **Printed on the page** ("On 95 early triples") | 95 triples. Error 2.755 for Repeat, 4.315 for Copy, 6.863 for Local | 117 triples. 3.166, 3.581 and 6.116 | Number. Verdict stays "inconclusive". Repeat still does better than Copy, by less |
| [Distant groups](../../theories/failed/distant-groups.md) T-1090 | Interval of the ratio on the tags | Program: 1.26 to 1.61, against far groups 1.08 to 1.84 | 1.24 to 1.64, and 1.07 to 1.85 | Interval. **The page already prints the right ones** |
| [Width of a forecast](../../theories/current/width-library.md) T-743 | The withdrawn first analysis: dates in the library, and the gain over a fixed width | 98 dates, 0.0325 (0.0097 to 0.0554) | 94 dates, 0.0331 (0.0102 to 0.0562) | Interval. **The page already says 94** |
| [Vowels and length](../../theories/current/vowel-length.md) | Codas credited to two whales | The planned check missed 10 of 29 | | **The page already corrects it.** Not run here: no command in a page |

@DenisSergeevitch rebuilt T-1374 and T-338 from the source tables in his reviews ([one](https://github.com/DenisSergeevitch/whales2human/pull/2793#pullrequestreview-6507911350), [two](https://github.com/DenisSergeevitch/whales2human/pull/2793#pullrequestreview-6508331841)) and got the same effects, dates and triples. He also asked for the "whales mixed" line. No random draw decides the p here: with every pattern of signs counted out they are .021 to .0012, .147 to .024 and .030 to .0002 ([second count](check.txt)).

[T-1290](../../theories/failed/final-gap-latency.md) and [the joining test](../../theories/current/near-join.md) met the trap too and mended it before. Their programs print the same now. We changed no number on the pages of others. T-338 and T-1374 have a dated note that links here. No page of @NikitaZhidkov is concerned.

**T-338 is a fragile side check.** Its program looks for the ending `03/2015`, so 762 rows of March 2015 written `03-2015` lose their label. It does not count a day twice, it drops rows. What it prints depends on how the days are written:

| Copy of the table | Triples | Repeat | Copy |
| --- | ---: | ---: | ---: |
| Published | 95 | 2.755 | 4.315 |
| Every day with `-` (the planned copy "one"). Even more rows are lost | 10 | 0.594 | 1.110 |
| The four days with `/` (planned as "other"), or all days with `/` | 117 | 3.166 | 3.581 |
| Sham: the two names change places | 73 | 4.188 | **3.793** |

We take the row with 117 as the right one, since no label is lost there. That choice came after the run. In the sham, with fewer labels, Copy does better than Repeat.

## All programs

The list holds 1,549 programs that name one of the tables and the date, and 192 more whose page hands them a table. 1,441 of these 1,741 have a command in a page.

| | Programs |
| --- | ---: |
| Print the same with one name for each day | 745 |
| Only the spelling of a date or the order of lines moves | 10 |
| **Something moves**, see below | **16** |
| Stop on the changed table, see below | 5 |
| Ran, but opened neither table | 142 |
| Could not be tested, read instead | 330 |
| Not started. None of them reads the date itself, and the text of the programs that they use shows how the two ways are brought together | 214 |

21 programs of the table are extras: not on the list, but run with the others.

The class "something moves" holds the four studies above that we ran and these, which we read one by one: programs that count the ways of writing on purpose ([the check for new work](../../tools/corpus-hygiene.md), a recount), checks that print a hash, a cut date or how many dates are written in numbers, one label of a row count (901 or 1,203 of the 1,270 rows of 2 March), and two programs that cannot read the new spelling and print the same with the other one.

"Stops" are second programs that compare their result with the published one, or that start another program which refuses the changed file.

**Why some could not be tested**

| Reason | Programs |
| --- | ---: |
| A file that we do not hold, other than sound | 127 |
| Sound that we do not hold | 97 |
| Too slow, or over 1 GB of memory | 38 |
| A Python package that we did not install | 16 |
| Other: an older Python, an argument to fill in by hand, a check inside the program | 52 |

We read every line in them that takes the date ([list](reading.csv)). Nearly all bring the two ways together first, or use only the year. @DenisSergeevitch read the date lines of the ones without a sign of it in the first version and found no further fault. Five group by the text, but only on days up to 2012, and those have one name. For 254 more programs our runner found no command in a page (some turned up later, [see below](#corrected-after-review)). Among them only the one of the vowel study groups by the text of these days.

**Coverage.** The plan counts programs with a command that name `Date` in quotes in their own text, without those that opened neither table.

| Count | Tested |
| --- | ---: |
| First version, only the first list | 450 of 553, 81% |
| First version with the programs that we had added, as the plan asks | 494 of 644, 77% |
| Now, by the plan | **530 of 645, 82.2%** |

Why 645 and not 644: with the right file 12 programs turned out to open neither table, one left the list, and 14 with [hidden commands](#corrected-after-review) came in.

## Can this test find a fault?

- **A second count.** Another agent wrote [check.py](check.py) without our code. It finds the same rows and names, the same three lines of T-1374 and the same programs that move, and one more in which only the spelling of names moves.
- **It finds the known ones.** For T-1090 it gives the interval of the page's own recount to the last digit, and for T-743 the 94 dates of its own correction.
- **A made-up case.** On a made-up table a test that leaves one date out prints "held" only because half of the day stays in training. With one name it prints "failed", and the chain reports it. [All 13 made-up programs](test.txt) are sorted right.
- **A planted second name for a clean day** (26 March 2015). 329 commands got it, 10 of them moved or stopped. It works where it matters: in all four studies above that we ran, a number moves (T-1374 goes from 16 to 17 dates, T-338 from 95 to 72 triples, the interval of T-1090 from 1.079–1.836 to 1.086–1.825). These four got it only after the review. In the part drawn by chance only two programs moved, those of the joining test. So few of our programs group by the text of a date, and this is why so little changes.
- **The same bytes again** moved nothing in 202 commands. At first 11% moved. That was a fault of our setting, a newer Python, and is mended ([note](plan.md)).
- **A sham**, where the two names change places, showed what moves for silly reasons. In T-1374 it moves p by 0.004 at most, the right reading by 0.12. In T-338 it turns the order round, see above.
- **A check of the list.** 60 programs that name a table but never the date were drawn by chance. 27 opened a table and nothing moved, 8 opened none, 25 did not run. They are in the tables with the mark "drawn". Had one moved, we would have had to run all programs of that kind.

**Two of our three guesses held.** We expected 10 to 60 programs with a number that moves: it is 16, most of them trivial. We expected 0 to 2 changed verdicts: it is none. We also expected that more than half of the programs that move with the planted name would move with the right reading. In the part drawn by chance neither of the two did: joining the two halves of 2 March happens to change nothing in the joining test. The programs that got the planted name later were picked because they move, so they cannot count here.

## Limits

- **The 80% was reached late.** The first passes gave 54% and 71%, the first version 77% by the plan's count. Each time we added files, time or the right paths until it was reached. We chose the added programs by what was untested, not by results, but we had seen outputs by then. The reading of the rest does not depend on this line.
- "Same" is about what a program prints. It does not show that a study is right.
- Small tables in this repository that were once made from S19A stay as they are.
- The run is about main at `f5762c9fa`. Since then 95 pull requests were merged (to `528b0854f`). We did not run their programs. We read the date lines of the 32 that would be on the list now: none groups by the text of these four days. Open pull requests were not looked at.
- One of the ten run folders of the first version was lost. The two programs that hung on it ran again, with the same result.
- One reader judged the pages. We did not read every program that ran, only those whose output moved or that did not run. They ran without network and could not write outside their own folder.

## Corrected after review

25 December 2026. The first version is in `5cdd9066b`, its tables in `5d36cd362`, and its [second count](check-first.txt) is kept.

- **Coverage.** The count had left out programs that we added during the run, and did not say so. A second agent found it. 47 programs had failed only because our runner gave them the folder of inputs where the page means one file. It now gives the file, and they ran again.
- **`.Date`.** @DenisSergeevitch found that our rule for programs at risk missed dates taken as `t.Date`. We had written that of the programs not started "all but one do not read the date themselves". It was seven. All seven ran now and print the same, but for a label in one. 15 more programs with `.Date` name neither table; we read them, and those that take a date from a table bring the two ways together.
- **Hidden commands.** Code marks out of step in experiments/README.md hid the commands of 32 programs from our list. Main has repaired this since. They ran too: 14 print the same, 2 change only a label, 1 opened neither table, 15 could not be tested and were read.
- **Programs not started and the 60 drawn ones** were missing in the tables. They are listed now, as he asked.
- **Coverage has a committed count** now, [sort.txt](sort.txt), printed by `sort.py`. @DenisSergeevitch had counted 451 of 552 from our first tables, against our 450 of 553.
- **Rules asked for in his reviews**, on dropped rows, random draws and the 60 programs, are [answered in the plan](plan.md#notes-written-after-the-results), after the results. A heading in the plan was wrong and is corrected.
- **T-338**: the table of copies, and that the number stands on the page.
- **The planted name** had not run on any study that moves. It has now.

## For new work

Bring the date to one form before you group by it, or take the day from the name of the tag. [`normalize_s19a_date`](../../tools/check_corpus_hygiene.py) does it for S19A. For `DominicaCodas.csv` replace `/` by `-`. We add no new helper.

## Repeat it

Start in the last commit of this pull request. The lists hold only programs that were on main at `f5762c9fa`, but a command in a page can still be added or taken away later, and the counts then move a little. `$D` holds the inputs under the names that the pages use, `$FIX` and `$WORK` are new folders outside the checkout. Several hours. Python 3.14, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2.

```sh
E=experiments/one-day-two-names
python3 -I $E/test.py
python3 -I $E/spell.py "$D/retag.csv" "$D/DominicaCodas.csv" "$FIX"
python3 -I $E/again.py run "$WORK" "$D" nothing="$FIX/nothing" one="$FIX/one" other="$FIX/other" swap="$FIX/swap" slash="$FIX/slash" split="$FIX/split" --jobs 1 --limit 120
python3 -I $E/again.py run "$WORK-2" "$D" nothing="$FIX/nothing" one="$FIX/one" other="$FIX/other" swap="$FIX/swap" slash="$FIX/slash" split="$FIX/split" --jobs 1 --limit 120 --reads unnamed
python3 -I $E/again.py run "$WORK-3" "$D" nothing="$FIX/nothing" one="$FIX/one" other="$FIX/other" swap="$FIX/swap" slash="$FIX/slash" split="$FIX/split" --jobs 1 --limit 120 --reads sample
python3 -I $E/sort.py "$WORK,$WORK-2" commands.csv programs.csv --drawn "$WORK-3" > sort.txt
python3 -I $E/reading.py programs.csv reading.csv
python3 -I $E/check.py "$D/retag.csv" "$D/DominicaCodas.csv" "$WORK" "$WORK-2" > check.txt
```

`--all` runs every copy on every command. `--reads FILE` runs the programs named in a file, one a line. We ran in parts with limits from 45 to 400 seconds, so a single run can test a few programs more or less. `test.py`, `spell.py` and parts A and B of `check.py` take a minute and need only the two tables.

The two tables: Assayag, Gero, Paradise and Diamant with the Dominica Sperm Whale Project ([S19A](../../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605…`) and Sharma et al. with Project CETI ([S01](../../SOURCES.md#s01-dominica-dialogues), `53dd44fb…`). The runner is [T-2643](../../tools/rerun.md) by @Danikanik. The programs also opened the other tables that their pages name, each credited in [the use log](../../SOURCES.md#use-log). No rows of the tables are published here.
