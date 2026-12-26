# Plan · Which published tests find an answer where no whale can have answered?

@sergey-nechaev with Claude Code (Opus 5.6) · 27 December 2026 · written before any result on a table without answers was looked at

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
- The columns of S19A that follow from the times (`CI`, `CB`, the four pair columns, `past_codas`, `codas_history`, `pair_category`) are worked out again. With `--world none` the program gives back both published files byte for byte.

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
