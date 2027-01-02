# Plan · Does the form of a coda tell who calls next, or only who is calling and where?

@rashevskiivv with Claude Code (Claude Opus 5.6) · 1 January 2027 · [NEW], the number follows with the draft · **exploratory**: the recordings were used many times, and the two printed numbers are known. Written before any score of ours.

A *coda* is a short pattern of clicks that sperm whales make among themselves.

## The published claim

Corentin Lachevre, *From Coda Categories to Temporal Operators*, preprint on Zenodo, June 2026, [doi:10.5281/zenodo.21152510](https://doi.org/10.5281/zenodo.21152510). The author says openly that a language model did the exploration. The preprint asks whether the inner timing of a coda changes who calls next, on the [S01](../../SOURCES.md#s01-dominica-dialogues) table of dialogues. Two results carry the answer yes:

| | Printed | Compared with |
| --- | --- | --- |
| **Forecast** (its section 7.8, Table 8). From the timing of a coda: is the next coda in the recording by another whale? | AUC **0.607**. An AUC is the chance that, of two codas, the one followed by another whale has the higher score | 0.5, a coin |
| **Long codas** (section 7.7, Table 7). Of the slowest quarter of `1+1+3`-like codas, those that put more of their time into the first two gaps | followed by another whale in **0.571** (282 codas), the others in **0.384** (281) | each other, no shuffle |

It reads this as a "handoff": the timing helps to pass the turn. Folds are kept apart by recording, and it names missing behaviour and distance as limits. [LITERATURE.md](../../LITERATURE.md#6-others-who-re-analysed-the-same-recordings) lists the preprint. No page here has replayed it.

## The rival, and the one thing that we change

**Rival: who is calling, and where.** A whale has its own way to space a coda. And in some recordings several whales call in turn, in others one whale calls nearly alone. If callers who load the front happen to be in lively recordings, both numbers come out without any coda passing a turn. Keeping the folds apart by recording does not remove this. What makes us suspect it: of the 563 long codas, all 72 of the two tags of 29 April 2014 are in the half with the lighter front, and 57 of the 63 of 2 March 2015 are in the other. We saw this, and not who called next there.

**The change.** Same table, same features, same model, same folds, same halves. But a coda is compared **only with codas of the same caller in the same recording**.

| If the preprint is right | If the rival is right |
| --- | --- |
| The form still tells who calls next when caller and recording are held: forecast about .557 (see below), long codas about +.187 | forecast .5, long codas 0 |

## Closest results here

- [T-366](../../theories/failed/local-turn.md) by @Waland2 (#366), and [T02](../../theories/failed/next-role.md) by @ilyavyukhin (#33): the opening gaps of another whale's coda do not help to forecast that the *tag wearer* calls next, beyond its history. Both made their own cue, on 174 to 870 chosen moments. [T02](../../theories/failed/next-gap-order.md) by @ERuban (#2102): the order of the first two gaps does not point to the next voice.
- [T-1288](../../theories/failed/turn-speed.md) by @solucas1 and [T-2626](../../theories/failed/coda-delay.md), same owner: replays of two other published claims on these recordings. In both a simpler comparison gave most of the number. [T-2468](../../theories/failed/whale-accent.md): a caller's spacing of `1+1+3` also shifts from day to day, so "same caller" alone would not be enough. We hold the recording too.
- [T-1268](../../theories/current/shared-pause.md) by @ashtukaturov: the *pause* tells who calls next. We do not use the pause.
- **Shared encounters:** all. S01 and [S19A](../../SOURCES.md#s19a-retagged-deployment) show the same dives of 2014 to 2016. This is a check of a published number, no new whales. It passes no check of the progress bar.

**What would differ:** the tests above asked if a cue adds to a history, and stopped at no. This one takes the published score as it is and asks where it comes from. If more than .5 is left inside one caller and recording, those failures missed something in the whole form of a coda.

## Inputs

`sperm-whale-dialogues.csv`, `rhythms.p`, `ornaments.p` at [7228c8e](https://github.com/Project-CETI/sw-combinatoriality/tree/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data), `retag.csv` is S19A at its pinned revision. SHA-256 in [score.py](score.py). The two label files are pickles: we read the list of 3,840 small numbers from the opcodes and unpickle nothing.

## Rules

1. **Order.** Sort by `REC`, then `TsTo`, then line. A coda counts if the next row has the same `REC`. *Changed* = the next row has another `Whale` number. This gives 3,621 codas, 203 recordings, 13 days, as printed (3,621). 0.618 of all are changes, as printed.
2. **Features** ("Timing without R"): `Duration`; `nClicks`; mean gap; clicks per second, `nClicks / Duration`; share of the first two gaps in the sum of the gaps; standard deviation of these shares divided by their mean (n, not n − 1); first share divided by last; the ornament flag; the shares one by one, filled up with 0 to 28. A number that cannot be formed gets the median of the training part, a coda without shares gets zeros in the last 28. All are scaled by mean and standard deviation of the training part. The preprint does not give these details (n or n − 1, zeros), they are our reading.
3. **Model.** Logistic regression, `class_weight="balanced"`, `solver="liblinear"`, C = 1, scikit-learn 1.9.1. Five folds of `GroupKFold` by `REC`. Printed number = mean of the five AUCs. We also rebuild the three other feature sets of Table 8 (.527, .589, .612).
4. **Long codas.** Rhythm number 2 in `rhythms.p`, with a next row, `Duration` at or above their 75th percentile (1.2741 s, 563 codas). Front-heavy = share of the first two gaps at or above the median of the 563 (282), the others 281. Both counts and the medians as printed.
5. **The same caller in the same recording** = same `REC`, same `Whale`, same conversation. In four files (`sw061b002`, `003`, `004`, `sw100b003`) caller numbers start again in each conversation. So we take the `Bout` of the S19A row of the same tag within .06 s (clock of `sw133a` less 7,446.3355 s). The 41 codas without such a row take the one of the nearest coda in their file. This gives 472 callers in a recording.
6. **Forecast, inside.** For each of them the AUC of its changed against its unchanged codas, from the same scores as in 3. Weight a·b/(a+b), with a and b the two counts. Weighted mean.
7. **Long codas, inside.** For each of them the share of changes after front-heavy less after the others. Weight a·b/(a+b) with the two counts of codas. 42 callers have both, 313 codas, weight 56.2 in all, 27.0 of it from 31 March 2015.
8. **Range.** Leave out one day at a time, jackknife, 95% with Student's t and days − 1. Days are the unit. Days without weight do not count.

## Decision, one for each of the two numbers

| Verdict | Condition |
| --- | --- |
| **The form tells something more** | the range lies above .5 (0), and the mean stays above without any one day. If it also ends below .557 (+.187): "a small rest" |
| **Caller and recording are enough** | the range reaches .5 (0) or less and ends below .557 (+.187): the printed size is not there inside one caller. A smaller effect stays possible, and we give its limit |
| **Undecided** | anything else |

- **The forecast leads the page.** It uses all codas. The long codas are the second result.
- **Gate.** If our rebuild of the four printed AUCs misses one by more than .02, or the shares .571 and .384 by more than .005, the page says that the verdict is about our rebuild and not about the printed number.
- .557 is what .607 comes down to in invented studies in which the form alone makes it ([power.py](power.py)): part of the form is fixed for a caller in a recording, and that part is taken out.

## Attacks, fixed now

1. `--strict`: every coda once ([coda-pairs](../../tools/coda-pairs.md)), without 14 rows with a click twice, a wrong gap or a missing click, without `sw106a` after 30,625 s, and folds by day. Rows left out stay as successors. 3,141 codas remain, 494 long ones. **A verdict "more" has to hold here too**, otherwise it is undecided.
2. `--turned`: 100 tables of [no_answer.py](../../tools/no_answer.py) (`--world turned`, tables 1 to 100), in which the calls of the other whales are turned round inside their exchange. A long coda leaves others more time to come in first, without any handoff. If 6 or more of 100 such tables give as much inside one caller as the real one, "more" becomes "more, but unrelated rhythms give as much".
3. Only for reading, without a verdict: the inside numbers by day, and apart for next codas that begin before the coda has ended (a listener cannot have heard its whole form) and after.
4. A second program, written from this text, recounts both numbers.

## What can it see?

[power.py](power.py) keeps the real codas and recordings and invents who called next. It never reads the real answer. 300 studies for each row, seed 20270101, [output](power.txt). In all of them callers differ in luck (standard deviation .8 in log odds) and a mood lasts for some codas (.6, .9 from one coda to the next).

| Invented world | AUC as printed | Inside | Forecast: more · enough · undecided | Long codas: more · enough · undecided |
| --- | ---: | ---: | --- | --- |
| Caller and recording only | .609 | .500 | 4% · **92%** · 3% | 4% · **65%** · 30% |
| The form, as strong as printed | .601 | .556 | **73%** · 6% · 22% | **68%** · 2% · 30% |
| The form, half as strong | .555 | .528 | 39% · 35% · 26% | 25% · 21% · 53% |
| The form, three times the pull | .738 | .642 | 88% · 0 · 12% | 97% · 0 · 3% |

So the first world alone gives the printed AUC. An effect of half the size can come out either way. False "more" is 4%, not 2.5%, for each of the two.

Five questions: 1 three times the pull passes in 88% · 2 nothing passes in 4% · 3 the printed size in 73% · 4 no baseline, the comparison is inside one caller · 5 days, the largest (2 March 2015) has a third of the codas, weights as in 6 and 7.

## Seen before this plan

The preprint and its numbers. Of the table: the counts above, the share of changes and of overlaps over all codas (as printed), and how the long codas and their halves spread over tags. **Not seen:** who called next by caller, recording, day or form. No AUC was computed on real answers.

## What this cannot show

- **Nothing about a listener's choice.** More inside one caller can also come from a mood that both whales share for some minutes. Less does not show that whales ignore the form.
- The caller labels are the annotators'. They may have used timing to tell callers apart.
- "Next" is the next marked coda on one tag, at any distance in time. Calls are missing near the surface.
- Other claims of the preprint (the gap alphabet, the classes as carrier, handoff or closure) are not tested.

## Notes before the score

1 January 2027, after the plan was public as [#5595](https://github.com/DenisSergeevitch/whales2human/pull/5595) and before any score. Plan and program were read side by side.

- **A wrong count in rule 7.** 313 codas, 56.2 and 27.0 were counted without the conversation of rule 5. With it, as the rule says and the program does, 42 callers have both kinds, 304 codas, weight 55.1, of it 26.7 from 31 March 2015. No rule changes.
- **Said more exactly.** Rule 5: if several S19A rows lie within .06 s, one with the same `Whale` goes first, then the nearest. Rule 3: at most 1,000 steps, `random_state=0`. Seven codas have the same start as the next row. The line in the file decides their order, as rule 1 says.
- **Attack 3 in numbers.** *Before the end:* changed codas whose next coda begins before `TsTo + Duration`, against all unchanged codas. *After the end:* the other changed codas, against the same unchanged ones. Scores and weights as in rules 6 and 7. The program is [more.py](more.py).
- **Attack 2 in numbers.** The inside mean of `--turned` against the real inside mean, one for the forecast and one for the long codas.

## Added after the score

1 January 2027. The planned score and attacks 1 and 3 had been run and read.

- **A fault in the program of attack 2, no change of its rule.** no_answer.py writes its rows in a new order. score.py gave the new times to the old lines, and all 100 tables came out equal to the real one. Now a coda is found again by all its entries but the time. Only then was attack 2 run again.

- **Attack 2, read after the repair.** 12 of 100 turned tables give as much inside one caller as the real one. By the rule above the verdict on the forecast is now "more, but unrelated rhythms give as much".
- **One more check, written before its run: the length alone.** We gave a reason for attack 2, that a long coda leaves others more time to come in first. [length.py](length.py) takes `Duration` as the score, without any fitting, and gives the inside AUC of rule 6 for the real table and for the 100 turned ones. If at least 95 of the 100 lie above .5, length makes an edge where nobody answers, and the reason stands. If not, the turned tables keep an edge for another reason, and the page says that we do not know it. It changes no verdict.

- **The length alone, read.** .4745 on the real table, .5101 on average on the turned ones, above .5 in 80 of 100. So the reason does not stand. What the turned tables keep comes from something else.
- **The recount found a soft spot.** Its first run ([check-first.txt](check-first.txt)) had the long codas and attack 1 exactly, but the forecast at .6033 for .6003, inside .5491 for .5422, and 0 of 100 turned tables for 12. The cause is the dealing of recordings to folds. 187 of the 203 recordings share their number of codas with another, and which of them goes first is a matter of the library: `GroupKFold` of scikit-learn 1.9.1 sorts in a stable way, our second program did not. Rule 3 had not said so. The numbers of score.py stay the planned ones.
- **One more check, written before its run: the dealing of the folds.** [folds.py](folds.py) gives the recordings 20 random orders (seed 20270102) before `GroupKFold` deals them, the same 20 for the real table and for each turned one. It prints the inside AUC and the count of attack 2 for each order, and for the mean over the 20. If on the mean 6 or more of 100 turned tables reach the real one, the verdict of attack 2 stays. If fewer do, that verdict hangs on the folds, and the page calls it **open** whether the form tells more than the turned tables keep. It cannot become a yes: we had seen both counts.

- **The folds, read.** On the mean of the 20 orders 1 of 100 turned tables reaches the real one (.5467 against .5219 on average), order by order 0 to 14. So the verdict of attack 2 hangs on the folds, and by the rule above the question is **open**. The first part of the verdict does not hang on them: inside one caller and recording the range lies above .5 in 20 of 20 orders.

## After the review

2 January 2027. Written and committed before these checks ran. @DenisSergeevitch and @solucas1 commented on the plan, and we had scored before we read them. So nothing here can turn the verdict into a yes. The program is [review.py](review.py).

- **A. Numbers that restart** (@DenisSergeevitch). Rule 1 compares the `Whale` of a coda with that of the next row. At the border of two conversations the same number may be another whale, and a new number the same one. So every coda whose next row stands in another conversation (rule 5) is left out, and nothing is joined over the gap. Once with all codas and once with the strict ones of attack 1. **If a range then reaches .5, the page says that the rest inside one caller hangs on these borders.**
- **B. Range with a new fit** (@DenisSergeevitch). Rule 8 leaves a day out of the mean, but the model had learnt from that day. So the planned range holds *for fixed scores*, and the page says so. Here each day is left out before the folds are dealt and the model is fitted. The range comes from these 13 means. **If it reaches .5, the page calls the rest undecided.**
- **C. Trained on departures** (@solucas1). The published forecast learns mostly what sets callers apart, and we then look inside one caller. In his invented worlds our rule misses a pull of the printed size in 44%, if callers differ in another direction than single codas do. So a second line: each feature less its mean over the codas of that caller in that recording, before the fit. A number that cannot be formed is then 0. The mean uses later codas too, so this tests a link and is no forecast. Counted on the real table, with A and B as well, and against the 100 turned tables on the 20 orders of folds.py.
- **How C is read, fixed now.** Range above .5 and 5 or fewer of 100 turned tables reach it on the mean of the orders: the lead holds in a second line, and stays a lead. Range above .5 and 6 or more: this line finds no more than the turned tables keep. Range at or below .5: the second line does not find what the published one finds. He proposed it as a second condition for "caller and recording are enough". We had not come to that verdict, so that use does not arise.

**Read, 2 January 2027** ([review.txt](review.txt), [review-turned.txt](review-turned.txt), the first also in [check.txt](check.txt)).

- **A.** 36 codas go. Left inside: .5502 (.5263 to .5742), strict .5379 (.5144 to .5614). The rest does not hang on these borders.
- **B.** With new fits .5093 to .5751 as planned, and .4810 to .5935 on the strict table. Attack 1 asks that "more" holds there too, so **the rest is undecided**.
- **C.** Departures alone: .5255 (.4883 to .5628), so the second line does not find what the published one finds. On the mean of the 20 orders .5337, with the range of rule 8 above .5 in 3 of 20, and 6 of 100 turned tables reach it.

```sh
python3 -I experiments/next-caller-form/score.py DATA            # counts only
python3 -I experiments/next-caller-form/power.py DATA 300
python3 -I experiments/next-caller-form/score.py DATA --score    # only after this plan is public
```
