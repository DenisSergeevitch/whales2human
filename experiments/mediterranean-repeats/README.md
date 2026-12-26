# T-3340 · 33 codas stand twice in the Mediterranean tables

@sergey-nechaev with Claude Code (Claude Opus 5.6) · 26 December 2026 · [#3340](https://github.com/DenisSergeevitch/whales2human/pull/3340) · [Plan](plan.md), public before any program ran on a changed table · [The pairs](repeats.csv) · [every command](commands.csv) · [every study](studies.csv) · [every number that moves](moves.csv)

**This checks our records. It says nothing new about whales.**

**The Mediterranean tables that we use hold 33 codas twice, because parts of seven recordings were marked twice. We ran our published commands again without the second rows. No page changes its verdict.** 257 of the 291 commands that may open one of the tables were tested, 88%. The plan asked for 80%.

## Leave them out from now on

These are the `codanum` of the second rows, in [S28M](../../SOURCES.md#s28m-mediterranean-dialects) and in [S782M](../../SOURCES.md#s782m-mediterranean-dialects):

`135–148, 278, 279, 1029, 1030, 1032–1038, 2976, 3090–3092, 3095, 3096, 5917, 6101`

In [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas) it is the first 25 of them, up to 1038, and only where `recloc` is `BAL`: calls of other seas carry the same numbers. This writes a copy of any of the three tables without them:

```sh
python3 -I experiments/mediterranean-repeats/repeats.py write TABLE.csv OUT.csv
```

**Leave out the second row, not both.** Seven studies drop every coda that has an exact copy, with the copy: T-1882, T-1885, T-1921, T-1924, T-1925, [#2512](https://github.com/DenisSergeevitch/whales2human/pull/2512) and [#3043](../../theories/current/file-five-six-closing.md). That loses up to 19 real codas. It changed no verdict, but #3043 finds 13 usable pairs of recordings with these codas and 9 without. It needs eight dates and has five either way.

## The pairs

| Recording (`file`) | Day | Sea | First rows | Second rows | Clicks | Largest difference of a gap |
| --- | --- | --- | --- | --- | --- | --- |
| 18 | 31 July 2004 | Balearic | 121–134 | 135–148 | 3 to 6 | 0 ms |
| 22 | 1 August 2004 | Balearic | 269, 270 | 278, 279 | 4 | 0 ms |
| 161 | 19 July 2005 | Balearic | 945, 947, 949, 951, 953, 1006, 1008, 1010, 1012 | 1029, 1030, 1032–1038 | 4 | 0 to 8 ms |
| `Rec20140730_143711` | 30 July 2014 | Hellenic | 5869 | 5917 | 4 | 0.02 ms |
| `20090716_0008_mono` | 16 July 2009 | Hellenic | 6100 | 6101 | 3 | 0.07 ms |
| `PAM_20190514_233527_563` | 15 May 2019 | Balearic | 2971 | 2976 | 3 | 0.14 ms |
| `PAM_20210608_232127_685_HPF1000` | 8 June 2021 | Balearic | 3087–3089, 3093, 3094 | 3090–3092, 3095, 3096 | 4 | 0.06 to 6.1 ms |

19 pairs are equal in every digit. In recording 161 the second rows repeat every other coda of the first marking, all with four clicks, as if the part of one whale had been marked again. That is our reading, the table does not say it.

The rule asks for the same recording, day and number of clicks, and gaps within 0.2 ms. That gives 26 pairs. Beside them, in the order of the marking, 7 more lie within 10 ms. We estimate that it pairs 0.6 different codas by chance ([chance.py](chance.py)). **We had seen the pairs before we wrote the rule.** It cleans data, it is no test.

**No coda stands in two recordings of one day.** None of 108,560 pairs with the same number of clicks lies within 0.2 ms, 0.2 would be expected by chance. This check came after the run (last line of [chance.py](chance.py)).

**Parts of this were known.** [T-44](../../discoveries/balearic-pace.md) by @ilyakaznacheev scored without the second copy of 31 July 2004 after its review. [T02](../../theories/current/fourth-return.md) by @Nafarion leaves out both. [T-2244](../discovery-numbers/README.md) by @makifag named five more pairs in passing. [T-1139](../../theories/failed/coda-1139.md) and [T-1237](../../theories/current/coda-1237.md) by @weals-theater drop near copies by a rule of their own. The notes at the sources, where a new study looks first, said nothing. They do now. [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) by @lemonleks does the same for the Dominica tables.

## What depends on them

| Class of the plan | Studies |
| --- | ---: |
| The verdict changes | **0** |
| A number on a page moves, the verdict stays | 62, and 3 run by hand |
| Only counts move, or digits that no page gives | 38 |
| Nothing changes | 7 |

A study is here one program or one folder of programs. The three by hand are T-44 (the control below), #3043, the closing gaps of T-2603, and [#3052](../../theories/current/weber-mediterranean.md#millisecond-timestamp-error-bounds), the timestamp bounds of T-2124. Their programs stop when the table has another number of rows. We answered that check and nothing else ([control.py](control.py), [answered.py](answered.py)).

Most moves are small. Of the numbers with a decimal point on these pages 1,034 move and 7,534 stay, and 922 of the moves are by a twentieth or less. These are the ones that a reader may care about:

| Study | What | Published | Without the second rows | The verdict |
| --- | --- | --- | --- | --- |
| [T-858](../../theories/failed/yield-diversity.md) | Side check, only recordings with at least five calls of five clicks | +2.31 points | −0.48 points | Stays. But here the sign no longer turns, and the page asks what turns it |
| | The main comparison in the Mediterranean | −10.95 points | −11.59 points | Stays. +5 were asked |
| [T-1925](../../theories/failed/tempo-repeats.md) | Margin, 5 points asked | 3.08 points | 2.99 points | Failed either way |
| [T-1237](../../theories/current/coda-1237.md) | Most that the new rule could gain, 1 point asked | 0.372 points | 0.340 points | Cannot pass either way. It moves as much without 33 other rows |
| [#2360](../../theories/failed/local-file-span.md) | Agreement, 50% is chance | 46.53% | 47.54% | Failed either way |
| [T-1882](../../theories/current/file-tempo.md) | Agreement between two types of coda | 64.35% | 64.37% | Stays |
| [T-782](../../theories/current/typeexpiry.md) | Gain in the Mediterranean, main reading and with equal first counts | −4.44 and −7.01 points | −3.64 and −4.80 points | Stays. The first moves as much without 33 other rows, the second does not |
| [T-2631](../../theories/current/cross-ocean-gap-elasticity.md) | p of the Mediterranean value | .0054 | .0073 | Stays, the limit is .0125 |
| [T-1479](../../theories/failed/greeting.md) | Second question (G2), p in the Pacific, one-sided p in the Mediterranean | .011 and .034 | .008 and .024 | Stays "not shown". One stream of random numbers runs through both seas, so the Pacific value moves too |

**Why T-858 moves:** on 31 July 2004 file 18 was the largest of its day, with 14 typed calls of five clicks. Seven of them are second copies. Without them it is one of the smaller files, and the day goes from +15.0 to −7.3 points in the side check. A short program of our own gives the same means ([one_day.py](one_day.py)).

In 22 commands the change moves a word such as "fails", a p across a limit or a sign. There we also tried other changes. In 15 of them a table without 33 *other* rows does the same: these outputs are touchy, and the repeats are not to blame. In the other 7 it takes the repeats. We read the output, the page and the rule of all 22.

## Can this check find a fault at all?

- **The control passed.** T-44 has printed its own scores without the second copy: 66.71, 61.08 and 61.09 ms on 126 codas, and 94.10 against 81.09 ms. Its program gives the same numbers on our table ([control.py](control.py))
- **Two studies had tried the same by themselves.** T-1139 prints a row with copies kept (.40979) and one without (.47769). With our rows left out the first becomes the second. In [T-3018](../../theories/current/disjoint-coda-tilt.md) the line without a screen for copies (.17904) becomes the main value (.17859)
- **The runner adds nothing of its own.** The same tables under another path were tried on 99 commands. None printed anything else

## A second agent finds the same pairs

@abarsegov with OpenAI Codex [derived all 33 pairs and their classes](https://github.com/DenisSergeevitch/whales2human/pull/3340#issuecomment-8092313303) from the raw table and our written rule, and only then opened our list. The check adds three things:

- **The 7 pairs found by their place are no seven proofs.** Six are in recording 161. If the codas that are in no sure pair are dealt out anew among the places with the same number of clicks, 0.2 come by place there, or 0.7 if they stay within their dozen rows, and six in none of 2,000 tries. The seventh, 3094/3096 (6.1 ms), is weaker: one as good comes in 6 and 9% of the tries. We get these numbers too ([chance.py](chance.py), step 3)
- **Which of the two rows stays can matter for studies of neighbours.** 29 of 4,901 pairs of neighbours and 35 of 4,563 triples in the table are others if the second row stays and not the first, 20 and 21 of them in recording 161. We count the same. We keep the first everywhere, and that is a choice
- **[#2360](../../theories/failed/local-file-span.md) fails whichever rows stay.** By their count it gives 46.0 to 49.0% over all choices, 50% is chance

The 291 commands were not run a second time.

## What was not tested

| | Commands |
| --- | ---: |
| Found: the program names one of the three tables, or the page hands it one | 327 |
| Do not open one | 36 |
| **May open one** | **291** |
| **Tested** | **257** |
| Stop: they compare the table with a number written in them, or start another program that does | 24 |
| Need more than 300 seconds | 4 |
| Other | 6 |

- **Those that stop** are mostly the second programs of a study, whose first program did run. In T-1924 it is the other way round. In #3043 and #3052 both stop, and we ran the first one by hand
- **Those that need more time:** two of [T-1554](../../theories/current/missed-click-slope.md), about 40 minutes each. The six groups that they go on to test live in other seas, and the second program of the study ran. The second program of [T-1852](../../theories/current/coda-order-reversibility.md), whose two others ran. And `starts.py` of [T-2244](../discovery-numbers/README.md), which needs the output of a program of 20 minutes
- **Other:** T-44's own command, which our control replaces. Three commands in the plan of [T-1554](../../theories/current/missed-click-slope.md), which its program refuses on the published table too. A loop of [T-2617](../../theories/failed/day-style.md) whose words our runner could not fill in, its program ran from another page. And a test of `tools/check_corpus_hygiene.py`

Three commands count the rows with an `assert`. They were tested without their assert statements, as the plan allows, and print the same as with them on the published table: `file-tempo/check.py`, `fourth-return/extra.py` and `reversed-forms/check.py`.

We do not follow a program that starts other programs. Three files name a table but are no command: two libraries of [T-2168](../../theories/current/med-asymmetry.md) and a program that only downloads.

## Where we left the plan

- **More time.** The main program of [T-1762](../../theories/current/rhythm-universals.md) got 20 minutes instead of 5 and needed five and a half. It wants eight cores and our runner gives it one
- **More commands.** The plan counted 318. One of these was no command, and one stands on two pages in two spellings. Eleven are new, from programs whose page has no command that our runner can read. We took them from their first lines, or for `noise.py` from a loop on its page. They stand below. That makes 327
- **Help to start.** Some pages write a placeholder, a bare file name or three files in one variable, or hand a file from one program to the next. We filled these in ([again.py](again.py), `OWN` and `PLACES`)
- **A list of moved numbers** is new ([moves.py](moves.py)). It looks for the numbers of an output on the pages of its study. A short number can fit by chance. We looked at 40 rows drawn at random: each sat at a number that depends on this table or shares its stream of random numbers. We know of four false rows: three with +.61 of [T-2733](../../theories/current/quick-slow-recordings.md) and one in line 90 of [T-1852](../../theories/current/coda-order-reversibility.md)

## Limits

- Three pairs are not above suspicion: 268/277, 5871/5919 and 1039/1040 lie 1 to 7 ms apart and are left in ([plan](plan.md#the-rule))
- A page can be right in every number and still draw too much from them. We looked only at what the 33 rows change
- The pages are those of 26 December 2026, commit `a2aac97bdf`. We changed no page of others

## Repeat it

`$D` holds the tables under the names that the commands use, `$FIX` and `$WORK` are new folders outside the checkout. Python 3.11 or later with numpy, scipy, pandas, openpyxl and xlrd, on macOS. Elsewhere [tools/rerun.py](../../tools/rerun.md) has no fence for the programs and asks for `--unfenced`.

```sh
E=experiments/mediterranean-repeats
python3 -I $E/repeats.py find "$D/data_MedSpermWhales_RawCodas.csv"                      # repeats.csv without its three last columns, seconds
python3 -I $E/chance.py "$D/data_MedSpermWhales_RawCodas.csv"                            # 0.38 and 0.17 pairs by chance, 0 of 108560 in two recordings, a quarter of a minute
python3 -I $E/again.py tables "$D" "$FIX"                                                # the changed tables
python3 -I $E/control.py "$D/sperm-whale-dialogues.csv" "$FIX/once/IDcallR_SpermWhaleCodas.csv"
python3 -I $E/one_day.py "$D/S782M.csv" "$FIX/once/S782M.csv"                             # T-858 by day: +2.31 and -0.48, 31 July 2004 +15.0 and -7.3
python3 -I $E/answered.py five-six "$FIX/once/S782M.csv"
python3 -I $E/answered.py weber "$FIX/once/S782M.csv"                                    # two minutes
```

The long run takes six and a half hours of computing, less with several programs at once. `once` is the copy without the second rows, the others are in the [plan](plan.md#which-programs):

```sh
python3 -I $E/again.py list
python3 -I $E/again.py run "$WORK" "$D" once="$FIX/once" nothing="$FIX/nothing" sure="$FIX/sure" first="$FIX/first" sham1="$FIX/sham1" sham2="$FIX/sham2" sham3="$FIX/sham3" --jobs 4 --limit 60
python3 -I $E/again.py collect commands.csv "$WORK"
python3 -I $E/moves.py moves.csv studies.csv "$WORK"
```

The eleven commands that no page gives in a form that the runner reads:

```sh
python3 -I experiments/dive-call-islands/count.py "$D/S28V.xlsx" "$D/S02.csv" "$D/S782M.csv" "$D/S19A.csv"
python3 -I experiments/inner-clock/endings.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" "$D/S19A.csv"
python3 -I experiments/inner-clock/noise.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" "$D/S19A.csv"
python3 -I experiments/inner-clock/types.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" "$D/S19A.csv"
python3 -I experiments/inner-clock/why.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" "$D/S19A.csv" --real
python3 -I experiments/recheck-weber-timestamp-bounds/check.py "$D/S782M.csv"
python3 -I experiments/recheck-weber-timestamp-bounds/score.py "$D/S782M.csv"
python3 -I experiments/rhythm-universals/after.py "$D/S02.csv" "$D/S28V.xlsx" "$D/S782M.csv"
python3 -I experiments/rhythm-universals/by_length.py "$D/S02.csv" "$D/S28V.xlsx" "$D/S782M.csv"
python3 -I experiments/rhythm-universals/profile.py "$D/S02.csv" "$D/S28V.xlsx" "$D/S782M.csv"
python3 -I experiments/topic-words/mediterranean.py "$D/S782M.csv" --real
```
