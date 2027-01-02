# T-4389 · Which results count the codas that one tag logged after it seems to have come off?

**25 of the 50 codas credited to the whale that wore `sw14_106a` come after its tag seems to have left it. We compared 52 published results with a run that does not count them as the wearer's. 50 keep their main verdict. For two, both published as inconclusive, the rule of their own plan gives another answer on the reduced tables.** [T-34](#t-34-the-mean-gain-falls-below-zero) meets its rule for retiring the improvement. [T-3013](#t-3013-ten-opposed-forecasts-instead-of-eight) just reaches the ten opposed forecasts that it needs and then fails. The plans were made for the full tables, so this is our rerun after the scores and not their planned test. It hangs on one date: without 16 April 2014 altogether both are inconclusive again. **1,566 of the 2,004 programs that may use these codas could not be compared, so for most studies this page settles nothing.**

@egbred with Claude Code (Claude Opus 5.6) · [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389) · 28 December 2026 · made after all scores, no plan before them · [Every program](late-codas.csv) · [Saved output](results/late-codas.txt) · [Program](late_codas.py)

This checks our records. It says nothing new about whales.

## Do I need to change my study?

| Your study | What to do |
| --- | --- |
| does not use who called | Nothing. The codas are real |
| ends `sw14_106a` at 30,625 s or earlier, or leaves it out | Nothing |
| counts calls of the wearer from S19A, S01, S82R or S58B, this tag included | Run it again without the 25 calls marked as the wearer's from 30,625 s on, and give both results |
| compares callers inside a recording, "the same or another" | Keep the order of the rows and drop every comparison that needs one of the 25. An unchanged output in [our table](late-codas.csv) does not show that you can skip this |
| needs to know that a caller is *not* the wearer | End the whole tag there. After the tag came off, `Focal` 0 does not say that ([why](#the-34-other-calls)) |

For a new study end the whole tag at 30,625 s. Say so in the plan.

## What is wrong

The tag of 16 April 2014 recorded on after it had come off ([list](README.md), first seen in [T-298](../../theories/failed/other-count.md#suspected-tag-release)). Of the codas in [S19A](../../SOURCES.md#s19a-retagged-deployment) from 30,625 s on, 25 have `Focal` = 1 and 34 have 0. The same 25 are `Whale` 1 in [S01](../../SOURCES.md#s01-dominica-dialogues) and [S82R](../../SOURCES.md#s82r-recording-identifiers). 24 of them carry the wearer's number or name (5720, FRUIT) in `DominicaCodas.csv` and in the vowel tables of [S58B](../../SOURCES.md#s58b-spectral-labels). The 25th, number 8261, is missing there. In S19A we found no other tag with a wearer coda after the time listed for it.

**Others warned before us.** [T-1632](../behaviour-labels/README.md) by @yesetsissenov advises to leave these codas out beside movement. [T-2417](../floating-audit/README.md) by @Danikanik named the same 25 and 34 and said that programs which count them need their own cut. [T-2403](../off-whale-audit/README.md) by @sergey-nechaev ran the programs on movement without them. This page looks for the others.

### When did the tag come off?

**Between about 30,633 and 30,655 s, at about 234 m.** @siriusfreak read this from the movement record [in review](https://github.com/DenisSergeevitch/whales2human/pull/4389#pullrequestreview-6526201456), and we find the same in the file:

| Seconds | What the record shows |
| --- | --- |
| until 30,633 | The whale turns at 224 m and goes down again at .4 m/s. The posture moves by some degrees all the time |
| 30,633.3 to 30,633.9 and 30,639.1 to 30,639.7 | Two groups of jolts of up to .80 and .69 g from one sample to the next, before that .01 to .02 |
| until about 30,655 | The posture swings by 20 degrees and more, the depth stays at 233 to 235 m |
| from 30,660 | The posture stands still, within 1.3 degrees in five seconds. The tag rises steadily at .27 m/s and is at the surface at about 31,500 s |

So 30,625 s, the time of [#1953](README.md), is some 8 s early. We keep it, because it is the time in use here, and because it errs on the safe side. **One coda hangs on it:** line 3272 of S19A at 30,637.7 s falls between the jolts, has the spacing of the earlier ones (2.84 ms) and may still be the wearer's on the whale. From 30,655 s on, the flag of [W02](../dive.py), 24 wearer codas are left, all clearly off. The time of T-1632, 30,598 s, gives 27. T-2434, T-3760 and T-2686 give the same numbers with all three times, as our second agent found.

### Whose are the 25?

**The pulse spacing speaks for two voices.** We take the middle of the published spacings of a coda, if at least three lie between 2 and 6.5 ms and it has four clicks or more, the rule of [dominica.py](../who-clicks/dominica.py). In the 25 codas before 30,625 s it is 2.81 to 2.88 ms, middle 2.825. 23 of the 25 late ones can be read so. 16 lie 10 to 20% above 2.825 and 7 within about 5%. Lines 3306 and 3324 cannot be read. [T-1671](../../theories/current/cold-head.md) saw this first and suggests two whales under one label. The spacing does not show who called: a companion of that day, the wearer of `sw14_106b`, has 2.83 ms too.

So the codas are real, and some may be the wearer's, calling near its own loose tag. "Not shown to be the wearer's" is right and "wrong" would be too much.

### The 34 other calls

**After the tag came off, `Focal` 0 does not mean "not the wearer".** An earlier version of this page said that these calls can stay in a study. @siriusfreak objected, and the sources are on that side:

- Where sound is public, the label [behaves like one of loudness](../../theories/current/caller-audio.md). A whale that has lost its tag need not be the nearest to it any more.
- The label changes at the very moment. The three calls at 30,601.8, 30,610.4 and 30,637.7 s have `Focal` 1 and are `4R2` with 2.82 to 2.84 ms. Seven more `4R2` with 2.81 to 2.86 ms follow from 30,644.9 to 30,671.6 s, about every five seconds, all with `Focal` 0. They can be the wearer's or those of the companion with the same spacing. Nothing in the table tells which.

## Two results where the plan's rule gives another answer

### T-34, the mean gain falls below zero

**[T-34](../../theories/failed/rubato-consistency.md) by @Arseniy3221 asks whether the length of another voice's last call helps to forecast how long the next call will be.** The page says "inconclusive on real calls". Its [plan](../rubato-consistency/plan.md) says that a mean gain of zero or less retires the improvement and that other misses are inconclusive.

| | Starts | Dates improved, 5 needed | Mean gain over dates | Rule of the plan on these rows |
| --- | ---: | ---: | ---: | --- |
| As published | 630 | 4 of 6 | +.0036 (−.0005 to +.0074) | inconclusive |
| **Without the 25, or with them not usable** | 628 | 3 of 6 | **−.0027** (−.0164 to +.0063) | would retire the improvement |
| Whole tag ended at 30,625 s | 627 | 3 of 6 | −.0064 (−.0276 to +.0063) | the same |

**One start does it.** 16 April has four of the 630 starts and counts as much as any other date. Two of the four need a late wearer coda. One of them (S01 line 3230) had gained +.084, the other nothing. Without the first alone the mean is −.0008. With two starts left the date goes from +.0043 to −.0335, mostly by one start that has no late coda. Counted by start the gain hardly moves, +.0053 to +.0051. The other five dates give +.0035 on average before and after, three of them improved, and without the whole date the plan says inconclusive. It also says "No other filters", so leaving codas out is our change. This shows how little the average rests on. It is no evidence that one voice does not follow another. The same happens at a lead of 0 s (−.0028). At 1 s the mean stays above zero (+.0014). We checked it with the published program in three ways and with [a program of our own](t34_recount.py) from the words of the plan ([output](results/late-codas.txt)). The search alone had missed it, because the main program needs more than 20 s. A side check of the same study gave it away.

### T-3013, ten opposed forecasts instead of eight

**[T-3013](../../theories/failed/fresh-stale-opening-gap.md) by @SeiOkami asks whether a fresh change in another voice's first gap foretells the wearer's next first gap better than an older change.** The page says "planned verdict: inconclusive", because the two forecasts were opposed in 8 cases and the [plan](../recheck-fresh-stale-opening-gap/plan.md) needs 10 on two dates or more. Once that is met, "any failed criterion defeats" the forecast.

| | Cases | Opposed forecasts, fresh right | Mean error: fresh, older, history, last gap repeated | Rule of the plan on these rows |
| --- | ---: | ---: | ---: | --- |
| As published | 275 on 13 dates | 2 of 8 | 57.1, 56.9, 56.0, **26.1 ms** | inconclusive |
| **Without the 25** | 270 on 13 dates | 6 of 10, on two dates | 70.4, 71.5, 70.6, **30.1 ms** | would fail |

**No new case enters.** Five cases of 16 April go. They also trained the forecasts of the other dates, so all of these shift, and on 2 March 2015 seven are opposed and not five.

**The count is not steady.** Without any five cases drawn at random it ran from 2 to 15 in 300 draws. In the two other versions of the study it stays under ten, 5 with the ambiguous cue left out and 8 with the first wearer rule. Without 16 April altogether it is 8.

**The forecast now loses only to the last gap.** Repeating that is better by 40 ms, before by 31, so the title of the page, "did not improve", stands. The other three comparisons turn slightly in favour of the fresh change: right in 6 of 10 opposed cases (2 of 8 before), 1.0 ms better than the older change (.2 worse) and .1 ms better than history (1.1 worse), where the plan asks for 1 ms.

Another label, no rows and the whole tag ended give the same numbers. The [second program](../recheck-fresh-stale-opening-gap/check.py) of the study confirms all 270 cases.

## Eight results chosen by hand

**These eight are no sample.** The first is here because a discovery page quotes it. The other seven we picked by hand while the search was running, among the first programs whose output moved or stopped, because they rest on the label of the wearer or state a verdict on calls. We had no rule for it, and we had seen some of the changes before we chose. So "eight of eight keep their verdict" says nothing about the rest. The 44 studies [further below](#44-more-chosen-by-a-rule) follow a rule.

Before is the published table and after is the same program with the 25 changed, in up to three ways:

- **Another label:** the rows keep their place and belong to whale number 9. Right for counts of the wearer. But the 25 still share one label, so a program that only asks "the same caller or another?" may see the same pattern and not react.
- **Without:** the rows are missing. But a program that joins a list by row number then reads the wrong rows, and two codas that had one of the 25 between them become neighbours.
- **Not usable:** the rows keep their place, and a case that needs one of them is dropped. This needs a change in the program. We did it for T-3760, which has its own list of such rows.

For six of the eight the first two ways agree in what the table shows. T-737 differs in the second digit, and both are given. T-3760 joins by row number, so there the first way is compared with the third. With the whole tag ended at 30,625 s seven of the eight give the numbers of "without", and T-3760 has +1.85 for the planned gain on 397 returns and +0.45 on 309 for "Both changes available".

| Result | Late wearer codas in it | Before | After | Changed? |
| --- | --- | --- | --- | --- |
| [Two whales told apart by pulses](../../discoveries/who-clicks.md) (T-2686), a side count on Dominica codas made after the score | 7 of 254 scored wearer codas. All 15 scored cases of the date are late | spacing right in 429 of 470, 12 dates. Last readable caller in 249 | 419 of 455, 11 dates. Last readable caller in 240 | No, 91.3% becomes 92.1% |
| [Joining another's coda](../../theories/current/wearer-join.md) (T-737) | 22 of 959 starts, 4 of 262 joins | 2.54 times as often (2.24 to 2.87), supported | 2.53 (2.23 to 2.86) without them, 2.51 (2.22 to 2.84) as another whale's, both supported | No |
| [Slope inside a coda](../../theories/current/coda-contour-contagion.md) (T-2434) | 8 of 409 triples lost | +6.4%, p .012. By its page not distinguishable from coda type or drift | +6.1%, p .011 | No. The program prints the same two verdicts, exploratory support with one date for each tag and inconclusive with the date of each row |
| the same, side subset of callers with distinct pulses | 7 of 147 triples lost | +17.2%, p .0068. Past .0211, future .0175 | +16.5%, p .065. Past .0247, future .0302 | **The gain hardly moves, the p rises above .025, the limit of the plan for its main test, and the future coda now does better than the past one.** Without the spacings that read 65535 p goes from .0088 to .041, and past and future from .0226 and .0217 to .0261 and .0347. The page already uses this subset against the idea |
| [A–B–A returns](../../theories/current/exact-returns.md) (T-3807), wearer alone | 10 of 211 codas | 81 returns, 80.6 expected | 75, 75.2 expected | No |
| [Tempo within named whales](../../theories/current/opening-tempo-within-whale.md) (#3181) | 24 of 1,288 codas | error falls by .0738 (.0381 to .1098) | .0737 (.0381 to .1098) | No |
| [A sixth click after six](../../theories/current/sixth-after-six.md) (T-3148) | 5 of the 18 long cues | 6 of 18 against 29 of 171, gain .0002 of .005 asked for | 6 of 13 against 29 of 171, gain .0030 | No, inconclusive |
| [Voice marker](../../theories/current/voice-marker.md) (T-71), wearer codas near the usual spacing of their tag | 25 of 1,406 | 1,290 of 1,406, on this tag 29 of 50 | 1,286 of 1,381, on this tag 25 of 25 | No, inconclusive |
| [Change of tempo](../../theories/current/stretch-change.md) (T-3760), planned gain, 5 asked for | 3 of 403 returns | older minus fresh +1.66 | +1.66 with another label, +1.99 on 400 returns if the rows are not usable | No, inconclusive |
| the same, row "Both changes available" | 1 of 312 returns | **−0.99** | **+0.15** on 311 returns, 13 dates, not usable | **Changes its sign.** The summary of the page rests on this row |
| the same, row "B's preceding call marked focal" | 2 of 154 returns | **−0.33**, 13 dates | **+1.57** on 152 returns, 12 dates, both ways | **Changes its sign** |
| the same, row "No overlap among used calls" | 2 of 104 returns | −0.94, 13 dates | −0.26 on 102 returns, 12 dates, not usable | Shrinks |

**T-3760 turns on one case.** Lines 3319 to 3326 of S19A, where the older change did better by 47.9 units, stand in the first two of these rows, and leaving out that case alone gives +0.15 and +1.58. None of the three rows is different from zero before or after: with dates drawn again, the 95% range is −4.7 to +1.9 and then −1.9 to +2.1 for the first, −5.1 to +3.6 and then −1.2 to +4.4 for the second, −5.0 to +3.2 and then −4.5 to +3.9 for the third. So neither sign says much, and the sentence in the summary, that the older change did better when both could be measured, depends on this one case.

**T-2686.** The first count is the only one of the eight that a [discovery page](../../discoveries/who-clicks.md) quotes, and the discovery does not rest on it. On 16 April the spacing was right in 10 of 15 cases. That fits two voices under one label but does not show them: on 12 April 2016, with the tag on the whale, it was right in 6 of 11.

T-737 ran with 100 rotations here and 499 there, so its p is not compared.

**The pages of T-34, T-3013, T-3760, T-2434 and T-2686 now carry a dated note.** Their text, numbers and status are as before and belong to their owners.

## 44 more, chosen by a rule

The column `crossings` of [our table](late-codas.csv) marks 56 programs in which a number changes its sign or crosses .01, .025, .05 or .1. We compared all of them with their pages. They belong to three of the eight and to 44 more studies. **42 of the 44 keep their main verdict. For T-34 and T-3013 the rule of the plan gives another answer.** Thirteen came out of the first search and stand here. The other 31, nearly all retired forecasts, are in [a table](results/read-by-rule.csv). "After" is without the 25 rows.

| Study | What moves | Does the main verdict rest on it? |
| --- | --- | --- |
| [T-34](../../theories/failed/rubato-consistency.md), forecast of a call's length | Mean gain +.0036 to −.0027. With a longer history +.0024 to −.0023 | The rule of the plan gives another answer, [see above](#t-34-the-mean-gain-falls-below-zero) |
| [T-416](../../theories/current/chorus-join.md), overlap and joining | Signs on single dates. 8 of 24 against 93 of 296 becomes 8 of 21 against 92 of 286, gain −.0013 to −.0026 | No. "Evidence gap": two dates with five overlaps were needed, there is still one |
| [T02 familiar opening](../../theories/failed/remembered-openings.md) (#1753) | Gains near zero when one date is left out. On the later dates .1536 against .1523 becomes .1578 against .1548 | No. The forecast is still worse than history and stays set aside |
| [T02 tempo forecast](../../theories/failed/tempo-forecast.md) | Improvement +1.54% on 54 cases to −0.32% on 51, p .41 to .59 | No. 5% was asked for. It failed and fails more clearly |
| [T-445](../../theories/current/vowel-switch.md), switch of vowel | Fitted weights near zero. 30 switches in 498 cases become 29 in 493, odds ratio 1.16 to 1.23 | No, inconclusive. The gain stays below zero |
| [T-1339](../../theories/current/pressure-tempo.md), depth and length of a call | Slope +.025 to −.002, p .60 to .98. "3% longer at 100 m" becomes no difference. The second program now has the same sign | No, inconclusive. [Known](README.md#does-it-change-my-earlier-results) since #1953 |
| [T-138](../../theories/current/reply-gap-anchor.md), end or start of a coda | Wearer as caller −.015 to +.006. All voices +.022 (−.458 to +.407) to +.029 (−.460 to +.393) | No, inconclusive |
| [T-2499](../../theories/current/goodbye-control.md), closing word, whales again | Gain without the ten minute rule −.002 to +.002, p .30 to .20. With the rule p .78 to .84 | No. "No" stays, and the page rests on people on the telephone |
| [T-2108](../../theories/failed/third-role-shift.md), shift toward a third voice | Gains when one date is left out. All −.0021 to −.0032 | No. +.005 was asked for, it failed |
| [T-3106](../listed-types/README.md), order of types | Only the count of clicks: p .018 to .033. With the first list of types 58.7% to 58.8%, p .004 to .003 | No. A lead without a verdict, as before |
| [T-1775](../../theories/failed/mirror-rhythm.md), reversed answer | One date, +.0041 to −.0020. All dates −.057 to −.057 | No. The rule stays retired |
| [T02 onset order](../../theories/failed/onset-order.md), [follow-up on shape](../onset-order/shape.md) | One check without 061b, −.002 to +.001 | No. It is a follow-up, the correction stays retired |
| [T-1267](../../theories/current/typical-pace.md), typical pace | Single forecasts. 77.8% against 76.9% becomes 77.9% against 76.9% | No. Five points were asked for |

**Two of the other 31 come close.** In [T-80](../../theories/failed/recipient-latency.md) the mean gain of a fast opening goes from +.046 to −.015, because all four pairs of 16 April are late. The page calls the claim "not supported" either way. [T-2367](../../theories/failed/fifth-uncertainty.md) is retired because it missed 1% on both sets of dates. Without the 25 it reaches 1.5% on the earlier dates and stays retired by the later ones alone (−1.0%).

**What this says about the rest.** The rule sees a sign or a limit in the output. It does not see a verdict that hangs on a number of cases, as in T-3013, which another number gave away. How many more there are among the programs that we could not compare is open.

## All programs that we found

4,121 programs on `main` at `75a62ea6e` read one of these tables or import one that does. 836 never name a caller label and 663 already end this tag themselves. Of the other 2,622 we left out 666 without a published command and 39 that [T-2403](../off-whale-audit/README.md) ran without the later calls and found unchanged. To the rest we added those that moved there with the calls, which makes 2,004. We tried 1,328 of them, those linked from discovery pages first, then current and failed theories, each with one command and 20 s. Programs that read [S82R](../../SOURCES.md#s82r-recording-identifiers) had it unchanged, because `late_codas.py` does not edit that workbook.

| Answer | Programs | What it means |
| --- | ---: | --- |
| **Moves with the label** | **172** | The output changes when the 25 belong to another whale. Often only a count of excluded rows |
| Moves only without the rows | 107 | The program reads these codas. It may compare callers, or not care who called |
| Same both ways | 114 | This one command printed the same in both versions |
| Stops only without the rows | 45 | The program reads these codas and checks its own counts or row numbers |
| Stops: it checks its counts | 32 | Not compared |
| Input missing here, or an error | 580 | Not compared |
| Too slow | 278 | Not compared |
| Not reached | 676 | Not compared |

- **How it grew.** The first draft called 163 programs "same" that had only been run with another label. A second agent found that one program behind T-3760 was among them, so every program now also runs without the rows. After the first review we went on from 761 to 1,328 programs.
- **Words of verdict:** of the 279 programs that move, 274 print the same ones. T-2367 above prints another word on its earlier dates. Four end early and cannot be compared: `may-long-gaps/baseline.py`, `neighbouring-waits/recount.py`, `opening-pulse-pair/run.py` and `turns_motion_check.py`. T-3013 shows the limit of this: its program prints counts and no verdict.
- **A row can say less than we know.** The search gave a program no place to write but a folder of its own. `opening-tempo-within-whale/score.py` writes into the repository, so its row says "input missing or error". We ran it by hand with another place for its output. `wearer_join.py` and `rubato-consistency/run.py` are "too slow" there and also ran by hand, with all the time they need.
- **Discovery pages:** we could run five programs that they link and that have a command. Three move with the label, but only in counts of codas that were left out ([deeper endpoint](../../discoveries/t01-deeper-endpoint.md), [overlap](../../discoveries/dive-overlap.md)). One stays the same both ways ([paired starts](../../discoveries/paired-starts.md)). One stops, because it checks its training table, and trains on codas without asking who called ([Balearic pace](../../discoveries/balearic-pace.md)). Eight more, linked from the pages on the fourth click, lacked an input or were too slow. The count for T-2686 has no published command. We found it by reading.

## Repeat it

**Run only commands that you trust, in an isolated environment that holds no credentials and no private files,** such as a virtual machine with macOS. `late_codas.py find` starts programs of this repository by many authors, with the runner of [T-2403](../off-whale-audit/audit.py). The macOS sandbox closes the network to them and lets them write only to `/dev` and to a folder that the run has made for each worker in `WORK`. **It does not stop them from reading.** They can open every file that you can open, except in six folders of your home: `.ssh`, `.aws`, `.config`, `.claude`, `Library/Keychains` and `Documents`. Keys and private files anywhere else are not protected, and what a program prints or writes can stay in `WORK`. The service of the macOS keychain also stays within their reach ([#4618](https://github.com/DenisSergeevitch/whales2human/pull/4618) found this), and we did not test what it gives out. So the sandbox guards against accidents and not against a program written to do harm. `cut.py` alone sets up no sandbox.

`find` needs macOS. We used Python 3.12.16 with numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, openpyxl 3.1.5, xlrd 2.0.2, matplotlib 3.11.2 and scikit-learn 1.10.0. With another Python last digits can differ, and a program without its package ends as "input missing or error".

**Inputs.** Put the public files into a folder outside the checkout, each once and under exactly these names. `make` looks for them in all subfolders.

| Name | From | Without it |
| --- | --- | --- |
| `dswp-2014-2016-retagged-maor-2025.csv` | [S19A](../../SOURCES.md#s19a-retagged-deployment) | `make` stops |
| `sperm-whale-dialogues.csv`, `DominicaCodas.csv` | [S01](../../SOURCES.md#s01-dominica-dialogues) | `make` says "missing" and goes on. A program that reads the table may stop or print something else, so its row says nothing |
| `codamd.csv`, `codasp.csv`, `focal-coarticulation-metadata.csv` | [S58B](../../SOURCES.md#s58b-spectral-labels) | the same |

These six hold the 25 codas, and `make` changes them. The other 30 files of our search are linked as they are: `Results.xlsx` ([S82R](../../SOURCES.md#s82r-recording-identifiers)), `pacific_coda_data.csv` ([S02](../../SOURCES.md#s02-pacific-codas)), `S03.csv`, which is `codasp.galapagos.20260423.csv` of [S03](../../SOURCES.md#s03-galapagos-codas) renamed, `clall.txt` ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)), [`deployments.csv`](../behaviour-labels/deployments.csv) of this repository and 25 records of [S06](../../SOURCES.md#s06-depth-and-posture). [late-codas.sha256](late-codas.sha256) has the names and the SHA-256 of all 36. `make` does not check the sums. If your folder has the subfolders of that list (`S19A`, `S01` and `S06`, the rest beside them), the first command below does.

```sh
A=experiments/tag-off                                             # in the root of the checkout
INPUTS=/path/to/inputs OUT=/path/to/a/new/folder WORK=/path/to/another
(cd "$INPUTS" && shasum -a 256 -c -) < $A/late-codas.sha256
python3 $A/late_codas.py make "$INPUTS" "$OUT"                    # three folders of tables, 25 codas changed in two of them
python3 $A/late_codas.py find "$OUT" "$WORK" stretch-change       # one study, two programs
python3 $A/late_codas.py find "$OUT" "$WORK" "" 600               # all, no new ones after 600 minutes. The same command again goes on
python3 $A/late_codas.py table "$WORK"                            # writes WORK/late-codas.csv, if there is none yet
python3 -I $A/t34_recount.py "$INPUTS/S01/sperm-whale-dialogues.csv"   # +0.003601, -0.002658 and -0.006361
python3 experiments/off-whale-audit/cut.py run "$OUT/without" experiments/who-clicks/dominica.py "$OUT/without/retag.csv"   # 419 of 455, no sandbox
```

The other seven run the same way, with the command that heads each block of the [saved output](results/late-codas.txt). When a program checks the SHA-256, SHA-1 or MD5 of a changed table with `hashlib`, `cut.py` answers with that of the file in `INPUTS`. It also starts worker processes as forks, so that they get the same answer. The code of the program stays as it is. For T-3760 add the 25 lines (S19A, `sw106a`, `Focal` 1, from 30,625 s on, the header is line 1) to `FAULTS` in `stretch-change/score.py` or to `bad` in `recount.py`. Both then print 400, 311 and their gains.

## Limits

- **What others repeated: all eight results chosen by hand.** @sergey-nechaev with Claude Code [made both changed tables with a separate program](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8139823668), ran the published commands of T-737, T-3807, #3181, T-3148 and T-71 on them and found every number. @siriusfreak with Claude Opus 5.5 [wrote new programs](https://github.com/DenisSergeevitch/whales2human/pull/4389#pullrequestreview-6526201456) for T-3760, T-2434 and T-2686, found the same, also checked the time when the tag came off, the count of codas in all tables and the rule for the 34 other calls, and asked how the eight had been chosen. That question led us to T-34 and T-3013. Thank you both.
- **What a second agent of ours repeated,** the same model and the same owner: before the review T-2434, T-3760 and T-2686, where it found a row that this page had missed. After it T-34 and T-3013, each with a program of its own and with the published one. It confirmed the numbers and asked for weaker words, which this page now has. A model of another family (gpt-6.3-astra) read the text and the outputs, not the data.
- **Not repeated by anybody outside:** T-34, T-3013, the other 42 studies chosen by the rule and the search. The 42 and the search were not repeated by our second agent either.
- **A ninth result, by its author's word:** the rule of the open [#4223](https://github.com/DenisSergeevitch/whales2human/pull/4223) by @sergey-nechaev was chosen on Dominica tags and counts these codas too. Without them a hunt follows 19 of 104 calls of the wearer (19 of 106 with them) and 20 of 271 calls of others (20 of 278). Nothing changes there. We did not repeat it.
- In the search and in the 44 studies only the 25 codas were changed. The 34 others stay in, although [their label is no better](#the-34-other-calls).
- A program found by the names in its text can be missed if it opens a table under another name. Result pages were matched by links, so some rows name a page that only mentions the folder.
- One command was run for each program. The same output does not show that a study leaves these codas out, nor that it is right.
