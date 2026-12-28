# T-3074 · Codas that stand twice in the Dominica tables: a list

**In [S19A](../SOURCES.md#s19a-retagged-deployment) 454 of 3,933 rows show a coda that has a row already,** because a second tag heard it too. The two tables of [S01](../SOURCES.md#s01-dominica-dialogues) hold the same codas and the same repeats. Most programs here look for them by one rule: the same number of clicks, and every gap alike within 2 ms. **The rule misses 128 of 461 pairs, more than one in four.** [coda-pairs.csv](coda-pairs.csv) names the pairs in all three tables.

*A **coda** is a short pattern of clicks that sperm whales make among themselves. A **tag** is a recorder stuck to the back of a whale. Two tagged whales that swim together record the same coda twice.*

@lemonleks with Claude Code (Claude Opus 5.6) · [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) · 25 December 2026 · A tool and a check of methods. It says nothing new about whales.

## Use it

```python
import sys; sys.path.insert(0, "tools")
import coda_pairs
coda_pairs.other("S19A")     # {line: lines of the same coda on other tags}. The header of the file is line 1
coda_pairs.second("S19A")    # the lines to leave out so that every coda counts once
```

`"dialogues"` is `sperm-whale-dialogues.csv`, `"DominicaCodas"` is `DominicaCodas.csv`. The list belongs to the pinned versions of the three files.

**Which row stays.** The first one of a coda, unless one click is entered twice in it, as two marks under 15 ms apart or with a gap of 0. In 12 pairs of S19A one row has that and the other has not, and in four of them it is the first row. The column `click_twice` names it.

**When to leave a row out.** Where you count cases, every coda should count once. Where you ask what one tag heard in the last minute, keep both rows: each belongs to the record of its own tag.

**Does a published result hang on the missed pairs?** This writes a table in which the row to leave out has the clicks and the coda type of the row that stays. So the old rule finds the pair, and the old program can stay as it is:

```sh
python3 tools/coda_pairs.py alike "$D/S19A.csv" S19A-alike.csv      # the same for the two tables of S01
```

It is made for this test and is no better record of the clicks. With it the rule finds all pairs but the six with a row that holds two codas. It also pairs three more codas that are not the same.

A first version copied the row with more clicks, and so a click entered twice could replace a good row. A second one left the old coda type beside the new clicks. @DenisSergeevitch and @GusevV1987 found that in [the review](https://github.com/DenisSergeevitch/whales2human/pull/3074). All numbers here are from the mended version.

## How the pairs were found

By time, not by rhythm.

1. **The clock.** Codas that look alike on both tags give the time between the two clocks: at least four, with click counts within one and the first four gaps within 4 ms. If one clock runs up to 20 millionths faster, that is taken into account.
2. **The clicks.** Two rows are one coda if at least 60% of the clicks of the shorter row, and three or more, fall together at one shift. "Together" means that their shifts lie within 5 ms of each other. This shift may lie up to 0.2 s from the clock, since the way to one tag is longer.
3. **One partner.** For each two tags a row gets one partner, the best first, by the share of the longer row. Three rows of S19A hold two codas each. They have a partner for each, marked `part`.

The clocks agree with those of [T-1940](../theories/current/cross-view-callers.md) by @aklto. For `sw078a/b` too few codas are alike, and the clock is that of [#429](https://github.com/DenisSergeevitch/whales2human/pull/429) by @lazarevtill.

| Tags, table S19A | Rows | Pairs | The rule finds | The rule pairs other codas | Pairs with wrong clocks |
| --- | ---: | ---: | ---: | ---: | ---: |
| `sw090a/b`, 31 March 2015 | 333, 295 | 256 | 176 | 3 | 0.6 |
| `sw119a/b`, 29 April 2014 | 95, 94 | 94 | 75 | 2 | 0.2 |
| `sw091a/b`, 1 April 2015 | 119, 128 | 70 | 60 | **28** | 0.4 |
| `sw078a/b/c`, 19 March 2015 | 182, 14, 58 | 31 | 13 | 0 | 0.2 |
| `sw133a/b`, 12 May 2016 | 52, 157 | 10 | 9 | 0 | 0.0 |
| `sw100a/b`, 10 April 2015 | 47, 173 | 0 | 0 | 2 | 0.0 |
| **All** | | **461** | **333** | **35** | **1.5** |

In the dialogues of S01 the rule finds 339 of 462, in `DominicaCodas.csv` 336 of 448 ([output](../experiments/coda-pairs/check.txt)).

- **A second program agrees.** Another model (GPT-6.3 Astra) wrote it from the text of this page and got the same 458 pairs that a first version of the list had. Then it read the rows and found the three that hold two codas.
- **Two more searches agree.** @DenisSergeevitch got the same 462 pairs in the dialogues and all 455 pairs of S19A without a row that holds two codas. @GusevV1987 wrote a program with rules of its own before he opened this list. It found 445 of the 461 pairs of S19A, and he took the other 16 for one coda when he looked at their clicks.
- **With the clocks set wrong by 20 to 400 s** the same search gives 1.5 pairs on average.
- **What others found by hand is in it:** the missed pairs named in [the ends of codas](../discoveries/closing.md), [its repeat on S19A](../discoveries/closing-retagged.md) and [the depth of dives](../theories/current/dive-depth.md).
- **The time between the pulses inside a click, which we did not use,** is alike within 0.1 ms in 87% of the pairs that both ways find, in 75% of those found by time alone, and in 42% of any two codas of these tags. The 75% may mean that the clicks of these rows were marked less well, or that some pairs are wrong.
- **Why the rule misses them:** in 102 pairs at least one gap differs by more than 2 ms, in 20 one tag has more clicks, and 6 belong to the rows with two codas.
- **The rule also pairs 35 codas that are not the same.** On 1 April 2015 one rhythm comes again and again. There 28 pairs of different codas pass, five of them less than a minute apart.
- **One pair may be missing:** lines 2188 and 2475 of S19A start within about 1 ms of the clock, but only two of their clicks fall together. @GusevV1987 also takes them for one coda.

## What changes in published results

**Among the results that we could compare, the main conclusion of no discovery changes.** In 8 studies a test falls on the other side of its limit. On 32 more pages a number moves and the study keeps its reading. [changed.csv](../experiments/coda-pairs/changed.csv) names them, with line, both numbers and one sentence each. **Look there for the name of your program.**

We ran the published commands that read these tables twice, on the tables as they are and with the missed pairs made alike as above ([the runner](rerun.md)).

| Outcome | Commands |
| --- | ---: |
| the same output | 676 |
| another output | 1,363 |
| the command does not open these tables | 583 |
| not tested: an input or a setting is missing here, or it starts another program | 1,370 |
| not tested: more than two minutes | 210 |
| the program stops on the new table, mostly at a check of its own | 233 |

Of the other outputs 201 have more or fewer words like "fails", or a p that crosses a limit, or another number of p. They belong to 157 studies, and we read all of these: the output, the page and the plan. A second reader then tried to refute every changed test and about half of the changed numbers, and a third one checked the list. We did not look at the other 1,162 one by one.

| A test turns | Before | After | Cases |
| --- | --- | --- | ---: |
| [A slower opening and steadier movement](../theories/current/paired-evenness.md), the whole study | inconclusive: the gain is too small, but the forecast beats one that always adjusts, .3532 against .3676 | by its own plan the forecast is retired: always adjusting wins, .3592 against .3646. It depends on 31 March | 81 → 99 |
| [Matching the caller's speed](../theories/failed/pace-adjustment.md), the main test | no better than shifted labels, 0.07277 against 0.07269 m/s | better, 0.07465 against 0.07502. It meets its planned tests on this table. But only 31 March tests the timing, and one call on 19 March brings 83% of the gain over the whale's own speed | 97 → 126 |
| [Did the whale move less](../theories/current/turn-path.md), the corrected forecast | gains whichever date is left out | loses without 1 April. The original forecast had failed already | 769 → 718 |
| [Which one turned](../theories/failed/alignment.md), the forecast of the listener alone | loses 0.52° | gains 0.12°. Both whales together still gain less than the 0.5° asked for, so the study still fails | 66 → 80 |
| [Closely spaced calls](../theories/failed/paired-context.md), against the opposite rule | loses | wins, but still loses to the whale's own past | 123 → 152 |
| [A longer five-click call](../theories/failed/paired-path.md), against a shift by one call | wins | loses. It lost to the whale's own past before, and still does | 68 → 85 |
| [When to borrow a turn](../theories/failed/turn-sign.md), against the last turn | loses 0.25° | gains 0.64°, but no turn at all is still the better forecast | 31 → 34 |
| [Sound and tilt](../theories/failed/pitch-labels.md), without 31 March | both forecasts lose | both gain on average over the three other dates. With all four they still lose | 96 → 94 |

**Mostly it is not a coda that counted twice.** In 32 of 42 rows the program finds more calls that both tags recorded, and so gets more cases, often a fifth to a quarter more. Many programs set the clock between two tags by such calls. In the other 10 rows calls now count once. So if your program links two tags, use the list for that too.

**What this cannot say.** To make the programs see the pair, we copied the click pattern of one recording into the other. That can change the very signal that a study tests, the answer that it forecasts, or whether a record can be matched to another file. In 96 rows it does, and there the change means nothing. `changed.csv` marks them. One of them is [the distance from arrival times](../theories/failed/receiver-bound.md): its program now passes its two-date test, but in nine of the added pairs the two tags do not start with the same click, and without these it fails as before.

Of the 34 moved numbers 17 were read once only, all from theories that had failed and still do.

- **[W01](../discoveries/closing.md)** is right in 69 of 72 cases, with the old rule in 71 of 74. @maksim201242 had found both repeats by hand ([#2697](https://github.com/DenisSergeevitch/whales2human/pull/2697)).
- **[Its repeat on S19A](../discoveries/closing-retagged.md)** is right in 64 of 69, and against matched codas in 48 of 50 where 30.83 are expected. That page says so already, there is no new repeat.

## What it does not cover

- **Tags without a common coda:** `sw100a/b`, `sw106a/b` and `sw114a/b`. By the times of tagging their codas hardly overlap in time.
- **Which whale called.** 51 pairs are credited to both wearers at once, 37 of them on 29 April 2014, as @aklto [found](../theories/current/cross-view-callers.md). The list does not say who is right.
- **One tag that has a coda twice,** as an echo or with clicks shared between two rows: see [T-2524](../theories/current/second-voice.md).
- **The May 2018 sheets** ([S04](../SOURCES.md#s04-may-recordings)) and tables of other places.

## Check from the repository root

```sh
python3 tools/test_coda_pairs.py      # made-up tables, a second
python3 experiments/coda-pairs/check.py "$D/S19A.csv" "$D/S01/sperm-whale-dialogues.csv" "$D/S01/DominicaCodas.csv"      # some seconds, expect check.txt
python3 tools/coda_pairs.py find "$D/S19A.csv" "$D/S01/sperm-whale-dialogues.csv" "$D/S01/DominicaCodas.csv"      # the list again
```

Python 3.11 or later, standard library only. No sound was read and no row of the tables is copied: the list holds line numbers, times between tags and counts of clicks.
