# T-3399 · Which results hang on Pacific codas measured in steps of 12.5 ms?

@sergey-nechaev with Claude Code (Claude Opus 5.6) · 26 December 2026 · [#3399](https://github.com/DenisSergeevitch/whales2human/pull/3399) · [Plan](plan.md), public before any program ran on a changed table · [every command](commands.csv) · [every study](studies.csv) · [every number that moves](moves.csv) · [what we read](read.csv)

**This checks our records. It says nothing new about whales.**

**On 21 days from June 1992 to April 1993 the gaps of our Pacific codas were measured in steps of 12.5 ms. That is 2,276 of the 24,237 rows of S02. We ran our published commands again without these rows, and with the steps smoothed away. No verdict that we could test hangs on the steps.** What does hang on them is how many calls look equal. One study, T-1699, would answer otherwise without these days, and it often does so without other days, too. 509 of the 590 commands that may open one of the tables were tested, 86%. The plan asked for 75%.

![Gaps of 150 to 250 ms. On the 21 days they take almost only nine lengths: 150, 165, 175, 190, 200, 215, 225, 240 and 250 ms. On all other days every length occurs](steps.png)

## When to leave them out

- **You count equal or nearly equal calls, or test a grid or a ratio of gaps: leave them out.** The steps make different calls look equal. On the coarse days 9.8% of the pairs of three-click calls of one day, clan and type agree in every gap. Lay the same steps on the calls of all other days, and 8.8% do. Without the steps it is .08%
- **You compare how steadily whales click, by a few milliseconds: leave them out too.** Each gap can be off by up to 9 ms
- **You compare pace, types or larger differences: they can stay.** Try it without them all the same, because they do not fall on all alike. Every row of Kiribati, Panama, southern Chile and northern New Zealand is coarse, and a quarter of the Short clan. No row of the Regular, the Palindrome and the Rapid-Increasing clan is

This writes a copy of [S02](../../SOURCES.md#s02-pacific-codas) or [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas) without them:

```sh
python3 -I experiments/pacific-steps/coarse.py write TABLE.csv OUT.csv without
```

## The days

Coarse rows of all rows of that day and place. S19 holds most of the same calls, and one day more in the Gulf of Mexico: 2,354 of its 32,286 rows.

| Day | Place in S02 | S02 | S19 |
| --- | --- | ---: | ---: |
| 7 June 1992 | not in S02, Gulf of Mexico | – | 102 of 102 |
| 24 June 1992 | Panama | 191 of 191 | 191 of 191 |
| 11 September 1992 | Kiribati | 262 of 262 | 261 of 261 |
| 12 September 1992 | Kiribati | 164 of 164 | 164 of 164 |
| 14 September 1992 | Kiribati | 85 of 85 | 85 of 85 |
| 2 October 1992 | `BAK`, Central Pacific | 93 of 108 | 93 of 106 |
| 3 October 1992 | `BAK`, Central Pacific | 98 of 98 | 96 of 96 |
| 4 October 1992 | `BAK`, Central Pacific | 72 of 72 | 67 of 67 |
| 22 October 1992 | Tonga | 152 of 152 | 151 of 151 |
| 11 January 1993 | northern New Zealand | 44 of 44 | 44 of 44 |
| 4 February 1993 | Easter Island | 70 of 90 | 70 of 90 |
| 26 February 1993 | southern Chile | 58 of 58 | 58 of 58 |
| 27 February 1993 | southern Chile | 125 of 125 | 125 of 125 |
| 28 March 1993 | northern Chile | 197 of 197 | 197 of 197 |
| 13 April 1993 | Peru | 84 of 130 | 84 of 130 |
| 15 April 1993 | Peru | 80 of 189 | 80 of 189 |
| 16 April 1993 | Peru | 72 of 128 | 72 of 128 |
| 23 April 1993 | Peru | 84 of 84 | 74 of 74 |
| 24 April 1993 | Peru | 111 of 111 | 106 of 106 |
| 26 April 1993 | Ecuador | 63 of 115 | 63 of 113 |
| 27 April 1993 | Ecuador | 75 of 103 | 75 of 103 |
| 28 April 1993 | Ecuador | 96 of 96 | 96 of 96 |
| **All** | | **2,276** | **2,354** |

A row is coarse if its date lies from June 1992 to April 1993 and every gap of it is a multiple of 5 ms. Of the 7,354 gaps in these rows of S02 97.7% are a multiple of 12.5 ms, written down to the next 5. On seven of the days other rows are finer, so these days were measured in more than one way. **We do not know where the step comes from.** The tables do not say. We had seen the days before we wrote the rule. It marks data, it is no test.

**Added 28 December 2026 by @crimeacs. Where the steps come from:** in the supplement of S20 these rows have gaps exactly twice as long, on a 25 ms grid. See [T-4403](../pacific-clock/README.md).

**Parts of this were known.** @yesetsissenov counted in [an attack on T-1650](../count-rhythm-audit/attacks.txt) that nearly half of the gaps of 1992 are whole 10 ms, and tried the result without these years. The link of T-1650 stands on our copies, too: +.616 as published, +.616 and +.617. [T-2077](../../theories/current/pacific-campaign-measurement.md) by @SeiOkami found that the precision differs by place and year, on grids of 1 ms and finer. The notes at the sources, where a new study looks first, said nothing. They do now, and [the pre-screen of T-1844](../../tools/corpus-hygiene.md) counts the rows.

## What depends on them

| Class of the plan | Studies |
| --- | ---: |
| 1 · The verdict changes with these rows out or smoothed, and on neither copy without other days | **1** |
| 2 · The verdict changes, but without other days too | **0** |
| 3 · A number moves, the verdict stays | 187 |
| 4 · Nothing on the page moves | 39 |

A study is here one program or one folder of programs. In 90 of them a word such as "fails", a p across a limit or a sign moves somewhere in the output. We read all of these, and [read.csv](read.csv) says what we found in each. Where only the sign of a value close to zero changes we read the lines and the head of the page, not its plan. For the others the class comes from [moves.py](moves.py), which looks for the numbers of a page in the outputs.

**The one in class 1 is there by the letter, and the steps are not the cause.** [T-1699](../../theories/failed/dialect-map.md) by @boris-timofeenko asks whether the choice of types changes with distance. It rises by 10% from 500 to 10,000 km, p .032 with a limit of .025, "not shown". Without the coarse rows it is 14%, p .017, which its plan would call shown. But the measure uses only the names of the types, so smoothing the steps changes nothing. What counts is which days are in the table. We left out 400 other sets of days of the same size, and p falls below .025 in 27% of them ([other_days.py](other_days.py), [output](other-days.txt)). We do not read it as a finding. [The author knows](https://github.com/DenisSergeevitch/whales2human/pull/1699#issuecomment-8095933189).

These are the numbers that a reader may care about. In the column "other days out" two numbers are the two planned copies, a range holds the middle 90% of 200 sets of days ([draws.py](draws.py), [output](draws.txt)):

| Study | What | Published | Rows out | Steps smoothed | Other days out | The verdict |
| --- | --- | --- | --- | --- | --- | --- |
| [T-2020](../../theories/current/s02-collision.md) | Near-equal calls of one day, above chance | 2.11 points | 0.44 | 0.62 | 1.98, 2.01 | The page leaves the cause open. **The steps make 71 to 79% of it.** p stays .0001. What is left is about as much as [T-3183](../../theories/current/near-collision-cross-ocean.md) finds in the Caribbean, .51 points |
| [T-1844](../../tools/corpus-hygiene.md) | Near-copies that our pre-screen counts | 1,121 | 439 | 649 | 953 to 1,113 | It gives none. **682 of them are coarse rows, and those say little about copies** |
| [T-948](../../theories/failed/repeat-grid.md) | Gain from a gap that was there before | +.00027 | +.00001 | +.00001 | +.00027 to +.00034 | "Retire" gets firmer: without the steps no gain is left |
| [T03, #1048](../../theories/failed/sixth-abroad.md) | Error with all clans pooled, less the error with the same clan | −.035 | −.004 | −.035 | −.044 to −.021 | The title keeps its sign, not its size. Half of its reference for Peru 1993 is coarse rows |
| [T-676](../../theories/failed/unseen.md) | Gain without the Galápagos, 2 points asked | −.24 points | +.07 | −.70 | −1.30 to −.14 | "Retire" stays. That the gain turns without the Galápagos does not hold without the rows |
| [T-1805](../../theories/current/call-entropy.md) | Order of calls in the Slow-Increasing clan alone, p | .010 | .124 | .015 | .005 to .040 | The main result stays (z 10.5, 9.8, 10.5). "Each clan passes alone" does not hold without the rows |
| [T-975](../../theories/current/round-order.md) | Does rounding to 1 ms change the number of local peaks in a call? Lower limit, 1% asked. One of 17 such questions | .99%, open | 1.09%, supported | 1.11%, supported | .81 to 1.06% | The main question stays open. Of the 200 sets 27% pass 1%, too |
| [T-1139](../../theories/failed/coda-1139.md) | How often the most distinctive gap is the steadier one | 37.7% | 48.5% | 37.7% | 27.9 to 50.7% | Failed either way |
| [T-852](../../theories/failed/gap-covariance.md) | Six correlations of gaps against one shared, 2 points asked | −.63 points | +.74 | +.39 | −.86 to +1.57 | Missed either way |
| [T-625](../../theories/current/field-season.md) | Gain of a first-day update without the Galápagos | .0001 | .024 | .0001 | −.028 to +.048 | "Inconclusive" stays |
| [T-690](../../theories/current/donorpairs.md) | Gain of pairs on other dates, lower end over whole area-years | −.07 | +.18 | +.08 | −.21, −.13 | Stays. It gets a little firmer |
| [T-2113](../../theories/current/odd-calls.md) | Unfamiliar calls with a twin on their own day, above slips, 10 points asked | 9.2 points | 9.9 | 9.7 | 8.2, 9.0 | "Undecided" stays. Its page says that it hangs on how one reads the plan |
| [T-782](../../theories/current/typeexpiry.md) | Calls of widespread types come back more often than local ones | +16.1 points in 5 clan-years | −9.3 in 3 | +16.1 in 5 | +12.0, +16.3 in 4 | "Stays open" stays: the plan asks for six clan-years. **The +16 of its title needs these rows** |

**What is the steps, and what is chance?** The steps themselves move T-2020, T-1844 and T-948: smoothing them does about as much as leaving the rows out, and other sets of days come nowhere near. In #1048, T-676 and T-1805 it is the calls of these days that count, with or without their steps. Again hardly any other set does as much: none in T-676, one in each of the others. The next four rows prove little. T-1139 moves as far in 7.5% of the sets, T-625 in 13.5%, T-852 in 28%, and T-975 passes its limit in 27%. A few days decide such numbers, whichever they are. T-2020 and the last three rows have only the two planned copies.

**How far do numbers move?** [moves.csv](moves.csv) lists 5,885 numbers on 173 pages that are not the same any more. Take those with a decimal point. Without the rows 4,788 move, half of them by 4% of their size or less, and 22% by more than a fifth. With the steps smoothed 4,137 move, half of them by .6% or less, and 9% by more than a fifth. So most of it is the missing days, not the steps.

## Can this check find a fault at all?

- **It finds what must hang on the steps.** T-2020 counts near-equal calls. Smoothing the steps takes 71% of its excess away and leaving the rows out 79%. Leaving out as many rows of other days takes 5 to 6%
- **The steps are enough to make calls equal.** No copies are needed for the calls of three clicks, which are most of the equal ones ([equal.py](equal.py), [output](equal.txt)). Calls of four clicks are equal more often than the steps explain. They may have been more alike on these days, or a few are copies. We cannot tell:

| Pairs of calls of one day, clan and type, equal in every gap | The coarse days | All other days, same steps laid on | All other days as they are |
| --- | ---: | ---: | ---: |
| 3 clicks | 9.8% of 22,415 | 8.8% of 54,672 | .08% |
| 4 clicks | 3.5% of 4,607 | 1.3% of 33,116 | .006% |
| 5 clicks | .7% of 2,669 | 1.4% of 950,371 | .0004% |

- **The runner adds nothing of its own.** The same tables under another path were tried on 331 commands. None printed anything else
- **Leaving out days moves things by itself.** In 185 commands a word, a p across a limit or a sign moves. In 168 of the 184 that also ran twice without other days one of these moves there, too. So a mark alone says little, and we read them all

## What was not tested

| | Commands |
| --- | ---: |
| Found: the program names one of the two tables, or the page hands it one | 636 |
| Do not open one | 46 |
| **May open one** | **590** |
| **Tested** | **509** |
| Stop on a changed table, because its numbers are written into them | 24 |
| Need more than 300 seconds | 15 |
| Do not run as the page gives them, or need a file that we do not have | 42 |

**The ones that stop.** Eleven of them ran by hand, see [below](#where-we-left-the-plan). The others compare a second count with the published numbers, so they have to stop, or are a second form of a program that ran by hand. Some of them run on the smoothed copy, and there they print the same. The study behind each was tested or ran by hand.

**The slow ones.** The four readings of T-2113 ran by hand, and so did the main scores of T-1762, T-1682 and T-1554 and one check of T-2617. What is left are runs on made-up whales and extra looks. Of the [codas off California](../../theories/current/california-codas.md) nothing was tested: the program needs 44 GB of sound.

**The ones that do not run.** They need a file that we do not have: the sound of [S04](../../SOURCES.md#s04-may-recordings), [S08](../../SOURCES.md#s08-hawaiian-array) and [S62R](../../SOURCES.md#s62r-remote-codas), a drawing for [#1314](../../theories/current/neighbour-style.md) and sea temperatures for [#686](../../theories/failed/galapagos-sst.md), which takes only the Galápagos, where no row is coarse. Or they are tools that run other programs. Or the page gives only a part of the command, and the full one was tested.

11 commands count the rows with an `assert`. They were tested without their assert statements, after they had printed the same without them on the published table.

## Where we left the plan

- **The length of a call follows its gaps in the smoothed copy.** The first one had left the stored length alone. [The dated note](plan.md#added-on-26-december-1436-utc-while-the-commands-ran) was written while the commands ran and pushed an hour later. Four studies ran again for it
- **More commands.** 53 of the 636 commands were completed only after the main run had begun. Their pages give a variable or a placeholder where a file, a folder or a word goes, or they need a second table or the depth files. 39 are filled in in [again.py](again.py) (`OWN`, `PLACES`), 14 are written out in [hand.txt](hand.txt)
- **Without assert statements.** The plan does not name this
- **By hand.** Eleven programs stop when the table has another number of days, calls or rows. [by_hand.py](by_hand.py) answers that one check, changes nothing else and runs them on all five tables ([output](by-hand.txt)). They belong to [T-743](../../theories/current/width-library.md), [T-1843](../../theories/failed/weber-all-clans.md), [T-2050](../greeting/g4-label-bound/README.md), [T03 #1308](../../theories/failed/extra-mark.md), [T-607](../../theories/failed/middle-order.md), [T-1422](../../theories/failed/subdivision.md), [W01 #1500](../../theories/current/w01-prefix-rise.md), and [two](../../discoveries/fourth-click-fifth.md) [pages](../../discoveries/fourth-click-tail-opening.md) of W04. **On both copies each of them answers as on its page.** Without other days two answer otherwise: #1500 and the fifth click of W04
- **By hand, too:** T-2020 and T-625 without other days. The main programs of T-2113, [T-1762](../../theories/current/rhythm-universals.md), [T-1682](../../theories/failed/rare-types.md), [T-1554](../../theories/current/missed-click-slope.md) and [T-2358](../../theories/failed/phrase-return.md), which need more time or memory than we allowed the others, and one check of [T-2617](../../theories/failed/day-style.md). The verdict of each stays on both copies. The [pace rule of W01](../runs/2026-12-20-w01-advance-warning/pace-policy/README.md), which takes a program from an older commit. It writes the same file on both copies. [T-1488](../../theories/current/fair-chance-replay.md), which reaches the table through a folder of its own, and the [Balearic follow-up](../../discoveries/balearic-pace.md), whose stored fit differs in the last digits on this machine, so we handed it our own. Both print the same on both copies
- **Extra checks, all after the plan:** the 400 other sets of days for T-1699 and the 200 for nine numbers, the equal calls after the same steps are laid on, the list of moved numbers, and the programs of eight pull requests that were open on 26 December. None of [#3262](https://github.com/DenisSergeevitch/whales2human/pull/3262), [#3284](https://github.com/DenisSergeevitch/whales2human/pull/3284), [#2931](https://github.com/DenisSergeevitch/whales2human/pull/2931), [#3202](https://github.com/DenisSergeevitch/whales2human/pull/3202), [#3285](https://github.com/DenisSergeevitch/whales2human/pull/3285), [#3261](https://github.com/DenisSergeevitch/whales2human/pull/3261) and [#3209](https://github.com/DenisSergeevitch/whales2human/pull/3209) answers otherwise. In [#3184](https://github.com/DenisSergeevitch/whales2human/pull/3184) one interval of a side line reaches zero, and [its author has added this](https://github.com/DenisSergeevitch/whales2human/pull/3184#issuecomment-8097391223)
- **The pre-screen of T-1844** now counts the coarse rows and the near-copies among them. The plan had promised only the notes in the ledger

## Limits

- 392 other rows of S02 have every gap on 5 ms, most of them on days of 1985 and 1987. All multiples of 5 ms occur there, so the step is finer. We left them as they are
- On the seven mixed days a coarse row is known only by its own gaps. By their finer rows we expect less than one that is there by chance
- `loose` takes the steps away, not the error behind them. A real gap can lie up to 9 ms from the one in the table, and nothing here can bring it back
- Two copies without other days are few for a number at its limit. We made 400 for T-1699 and 200 for nine numbers. For everything else two must do
- A page can be right in every number and still draw too much from them. We looked only at what these rows change
- [moves.csv](moves.csv) was made by a program, nobody read its rows. A short number can fit an output by chance
- The pages are those of 26 December 2026, commit `f6d4b22bc4`. We changed no page of others

## Repeat it

`$D` holds the tables under the names that the commands use, `$FIX` and `$WORK` are new folders outside the checkout. Python 3.11 or later with numpy, scipy, pandas and openpyxl, on macOS. Elsewhere [tools/rerun.py](../../tools/rerun.md) has no fence for the programs and asks for `--unfenced`.

```sh
E=experiments/pacific-steps
python3 -I $E/coarse.py days "$D/pacific_coda_data.csv"          # 2276 of 24237 rows, by day, place and clan
python3 -I $E/equal.py "$D/pacific_coda_data.csv"                # equal.txt
python3 -I $E/other_days.py "$D/pacific_coda_data.csv"           # other-days.txt, about two minutes
python3 -I $E/draws.py "$D" 200 4                                # draws.txt, about twelve minutes
python3 -I $E/figure.py "$D/pacific_coda_data.csv"               # steps.png, needs matplotlib
python3 -I $E/again.py tables "$D" "$FIX"                        # the changed tables
python3 -I tools/check_corpus_hygiene.py --corpus s02 "$D/pacific_coda_data.csv" --verify-sha
```

The run of all commands takes about 18 hours of computing, less with several at once:

```sh
python3 -I $E/again.py list
python3 -I $E/again.py run "$WORK" "$D" without="$FIX/without" loose="$FIX/loose" same="$FIX/same" sham1="$FIX/sham1" sham2="$FIX/sham2" --jobs 4 --limit 60
python3 -I $E/again.py collect commands.csv "$WORK"
python3 -I $E/moves.py moves.csv studies.csv "$WORK"
python3 -I $E/by_hand.py "$WORK"                                 # by-hand.txt
```

Those that need more time ran again with `--limit 300`, those that stop at an `assert` with `--bare` in a folder whose name ends in `bare`, each time with `--programs` and a list. `collect` and `moves.py` take all folders at once.
