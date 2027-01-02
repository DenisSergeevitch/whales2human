# Plan: why does one public test see a "turn-by-turn response" between two whales where tests here do not?
@rashevskiivv with Claude Code (Claude Opus 5.6) · 2 January 2027 · written before the score · **exploratory**, every recording here was used before
**In one sentence.** On the same table of codas a public project finds that one whale's coda changes the length of the next coda by another whale, and [#4](https://github.com/DenisSergeevitch/whales2human/pull/4) finds that the coda just before tells no more than one 10 to 40 s away. We repeat the public number, take two faults of the table out of it, and count how often its test says yes when nobody answers.
A **coda** is a short pattern of clicks. Its **length** is the time from its first to its last click.
## The claim
[CodaLab](https://github.com/raj921/codalab/tree/717ce4bed7e1) by raj921 (2026) is a program with a web page. It calls itself "a replication and stress-test, not a new discovery" and leaves the response to the paper it follows, [Sharma and others 2024](https://doi.org/10.1038/s41467-024-47221-8). It takes 1,957 pairs of neighbouring codas by two whales off Dominica and forecasts how much longer or shorter the second whale's coda is than that whale's own coda before.
- **First count.** With the second whale's own past the forecast explains 13.3% of the spread, with the other whale's last coda 19.0%. This **gain of +0.057** falls to +0.037 if the other whale's coda is exchanged for one 1 to 3 turns away, the **local move** (p .001).
- **Second count.** Where the second coda starts 0 to 2 s after the end of the first (394 pairs) the gain is +0.125, and +0.041 after the local move (p .011).
- Both are called a "turn-by-turn response". For the **pace**, the mean gap between clicks, the same project finds +0.005 (p .066) and says "slow co-drift only". So the claim is about length alone. The gain also stays without the 1, 3 and 5 files that add most (p .002, .002 and .021), there against a wider shuffle and not against the local move. One file, `sw061b003`, carries 47% of it.

Our [literature map](../../LITERATURE.md#6-others-who-re-analysed-the-same-recordings) lists the project since [T-2664](https://github.com/DenisSergeevitch/whales2human/pull/2664) by @makifag, **the parent of this plan**, with the remark that a coda some turns away is also further away in time. No pull request but #2664 names the project (search of 2 January, 17:35).
## Three explanations
- **A. An answer.** The whale fits its coda to the one it has just heard.
- **B. Mixed whales.** The program takes a number, such as "2", for one whale through a whole file. Numbers begin again in each conversation ([T-2595](../../theories/current/one-name.md) by @NikitaZhidkov), and `sw061b003` holds 31 conversations. So "its own coda before" can belong to another whale, minutes earlier. The partner's last coda is then the better guess, with no answer at all. In the published pairs this happens 44 times, 43 times if only directly linked rows count (rule 6).
- **C. The test says yes by itself.** Both whales slowly change what they do. A coda 1 to 3 turns away also lies further away in time (a middle 8.6 s, one in ten more than 34 s), so it is less alike. Then the local move finds "more at the last turn" though nobody answers.

| What separates them | A | B | C |
| --- | --- | --- | --- |
| The gain over the local move, each number read inside one conversation | stays | goes | stays |
| The same gain beside made-up worlds in which nobody answers and both whales drift | higher than they reach | as high | as high |

**What stays open in any case.** A drift shared by both whales that is faster than a few turns looks like A in both rows. The tape played backwards does not help either if whales fit their codas to each other ([T-34](../../theories/failed/rubato-following.md), [T-12](../../theories/current/heard-coda.md)). So a *yes* here would be no proof of an answer.
## Closest work, and what it measured that we do not
- **[#4](https://github.com/DenisSergeevitch/whales2human/pull/4), @neurogen-dev, the closest result.** The length of B's next coda goes with A's coda just before (partial correlation +0.396 on 1,495 turns) as much as with an A coda 10 to 40 s away (+0.414), difference −0.000 (−0.106 to +0.106). It measures the fall over *time*, up to 80 s. We do not. It also reads a number through a whole file. **If our gain goes away, #4 and CodaLab agree after all, and we can say why they did not.**
- **[#950](https://github.com/DenisSergeevitch/whales2human/pull/950), @hstlx, nearly as close,** found in a last search before this plan went out. A's change of *pace* adds nothing to B's own past in a forecast of B's next change of pace (757 cases without overlap on 7 dates, gain +0.0003, p .29), and nothing on 217 later cases. That fits what CodaLab says about pace. We take the length, where a change of rhythm or clicks counts, we keep the overlaps, and we ask why one public test says yes.
- [T-34](../../theories/failed/rubato-following.md), @ikorfale: a coda *not yet heard* matched at least as well as the heard one (546 codas). That is the second half of the next step that T-2664 names, "beside the coda not yet heard of T-34 on recordings neither has used". **We do only the first half, the few-turn control, and on the same recordings.** No new recording with two named whales is at hand.
- [T-2068](../../theories/current/tempo-agreement-windows.md), @lebedevilya: tempo within one rhythm class, 0 to 5 s against 5 to 15 s, no extra step shown. With us a change of rhythm counts too.
- [#317](https://github.com/DenisSergeevitch/whales2human/pull/317), @hege17: whether B copies the *type* it has just heard (582 cases, no). [T-5543](../../theories/failed/own-last-type.md), ours: the type beyond the own last one, undecided. We take the length, not the type.
- [#422](https://github.com/DenisSergeevitch/whales2human/pull/422), @kulakov: the exact *number of clicks* where own and other count differ (105 cases, own 60, copied 12). With us the count is only one of 22 columns.
- [#104](https://github.com/DenisSergeevitch/whales2human/pull/104), @vdor: *when* B starts after A's end (0.55 times chance). We ask nothing about when.
- **Shared encounters:** all. The 13 dates are those of the Dominica tags of 2014 to 2016 that all these works use. No new animal.
## Checked before choosing
Papers and public projects with a number on two whales, from the literature map and a web search of 2 January. **Settled here already:** Bond 2026 ([turn speed](../../theories/failed/turn-speed.md)), Gapar 2026 (T-5543), Lachevre 2026 ([#5595](https://github.com/DenisSergeevitch/whales2human/pull/5595)), Assayag and others 2026 ([T-2626](../../theories/failed/coda-delay.md)), Sharma and others 2024 on overlaps of like length ([T-177](../../theories/failed/rubato-overlap.md)) and extra clicks ([T-1034](../../theories/current/ornament-change.md)), dwarf sperm whales by Austin and others 2026 ([T-2381](../../theories/failed/kogia-turns.md)). **Cordivari 2026:** that the missing quick replies are more than the overlaps told twice is answered by the [common clock](../reply-wait/README.md) of @rocketmandrey. Its open number, more overlap in one direction (47% against 31%), is mostly answered by the even ratios of [T-124](../../theories/current/reply-gap.md), 1.71 and 1.66. **No open data:** WhaleLM, Haas 2025, Schulz and others 2008.
## Data

| File | Source | SHA-256 begins |
| --- | --- | --- |
| `sperm-whale-dialogues.csv`, 3,840 codas | [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma and others 2024 | `1856c8bf` |
| `rhythms.p`, one of 18 rhythm classes for each of these rows, [same repository](https://github.com/pratyushasharma/sw-combinatoriality) | S01 | `cd204bef` |
| `retag.csv`, only for the conversation and the date | [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag and others 2026 | `17b37605` |

`rhythms.p` is a pickle. We read its 3,840 numbers from the byte codes and never unpickle it. The first two files have the checksums that CodaLab prints. We read CodaLab's program as text, wrote our own and did not run theirs. It names no licence, so nothing of it is copied here. From this repository: [coda-pairs.csv](../../tools/coda-pairs.md).
## Rules
1. **Codas.** As CodaLab: at least 3 clicks, and the gaps add up to `Duration` within 1 ms. 3,825 stay. Sorted by `REC` and `TsTo`, ties by line.
2. **Pair.** As CodaLab: the coda just before in the same file has another `Whale` number, the second coda starts at most 10 s after its end (overlaps count), and the second number has an earlier coda in the file. The pairs of one file, one first and one second number form a **group**, in order of time. Groups of one pair leave.
3. **Forecast.** As CodaLab: the natural log of the second coda's length minus that of the own coda before. Ridge regression with penalty 1, each column set to mean 0 and spread 1 on the training rows. For the own coda before 22 columns: rhythm class (18), clicks, log length, log of length over number of gaps, and its change of log length against the own coda before *it* (0 if none), found in the same file or conversation as the pair. For the other whale's coda the same 22.
4. **Gain.** The fall in squared error from adding the other whale's 22 columns, as a share of the spread of the outcome. Each part of the pairs is forecast from the other parts.
5. **Local move.** As CodaLab: each group is cut in blocks of four pairs from a start drawn among 0 to 3, and in each block the other whale's codas turn by 1 to 3 places, never by 0. 9,999 moves, seed 20270104. The **height** is the real gain minus the mean of the moves, over their standard deviation.
6. **Conversation.** `Tag` and `Bout` of S19A, inside one file. A row is linked by tag, clicks, first gap within 2 ms and start within 0.05 s, the nearest if several (`sw133a` stands 7,446.3355 s late and is set back). A row without a partner (89 of the 3,825) takes the conversation of the next linked rows of its file on both sides if they agree or if only one side has one. Two rows stay alone, and one file without any partner counts as one conversation.
7. **Lines.**
   - `published`: rules 1 to 5. The five parts are whole files, the largest first, each to the part with the fewest pairs so far, as scikit-learn's `GroupKFold` does it (like sizes by name, last first).
   - `quick published`: of these, only pairs in which the second coda starts 0 to 2 s after the end of the first, both included. Groups of one leave, the parts are made anew.
   - `renamed`: as `published`, but the coda just before, the own codas before and the groups all lie inside one conversation.
   - **`repaired`: as `renamed`, and a coda that two tags recorded is forecast once (`coda_pairs.second("dialogues")`), and the parts are the 13 dates.** Groups that fall to one pair leave.
   - `without`: `repaired` without 2 March 2015, which holds 43% of its pairs.
   - **`quick repaired`: `repaired`, only 0 to 2 s,** as above, parts by date.
8. **Chance.** For each line p is the share of 600 **worlds without an answer** (below) whose height is at least the real one, the real one counted in. A world has 99 moves. The p by the moves alone, CodaLab's way, is printed beside it and has no vote.
9. **Nearness, for the limit only.** On the `repaired` pairs, without any fit: the distance in log length between the two codas, at most 0.2 (22%), averaged, and its height over the same local move.
## Decision
p of a line is **low** at .03 or less and **high** above .07. Between lies the error of 600 worlds around .05 (two standard errors).

| First count | When |
| --- | --- |
| **The gain holds** | `renamed` and `repaired` both low, and `without` p .20 or less |
| **No excess detected** | `renamed` and `repaired` both high |
| **Undecided** | everything else |

| Second count | When |
| --- | --- |
| **The quick gain holds** | `quick repaired` low |
| **No quick excess detected** | `quick repaired` high |
| **Undecided** | between |

| Limit | What it says |
| --- | --- |
| **Copies from a share of X on are excluded** | X is the smallest planted share, 5 to 50%, of which, as of all larger shares, at least 97.5% of worlds lie nearer than the real table. The same for pulls of 25 and 50% |
| **Nothing is excluded** | no share meets this |

- **The limit is the part that can say something about whales.** Nearness never votes *for* an answer, because it rises without one. A drift can only raise it, so a low value does exclude copies, and a drift that the worlds lack makes the limit too high and never too low.
- **"No excess detected" says little by itself.** The gain misses most answers (table below), so it will be printed with that sentence and never as "no answer".
- **If the first count holds,** the "turn-by-turn response" stays as a description, with a fast shared drift as its rival, and it speaks against #4.
- **Mixed whales are named as a cause** only if the height falls from `published` to `renamed` by more than in 19 of 20 worlds with 20 to 50% copies. There it falls by a middle 1.1, and by 2.9 or more in one of 20, so a fall alone proves nothing.
- **A test that says yes by itself is named as enough** if the real `published` or `quick published` height is high (p above .07) among the worlds without an answer.

## Worlds without an answer, and with one
In each world every conversation of the real table is played backwards by lot inside its own time, from its first start to its last end. Then the codas of each number in it, with class, clicks and length, change places among themselves by the local move: blocks of four from a start drawn among 0 to 3, turned by 1 to 3. Start times, callers and their order stay. So each whale keeps its habits, and the two keep the drift they share over more than a few turns. The last turn is broken.
**What these worlds do not hold:** a slow change of length inside one to three turns of a whale, and a drift that both share at that speed. The real table may have both. So the real height can lie above these worlds with nobody answering, and "the gain holds" can still be drift. "No excess" does not have this weakness.
**Why nearness lost its vote.** In a first draft it was to say "nearer at the last turn". It said so in 35 of 100 worlds without an answer. We looked for the reason before fixing this plan, 200 worlds of each kind, 199 moves (`why`):

| What a world keeps of the drift inside a conversation | "Nearer" at p .05 by the moves |
| --- | ---: |
| Nothing, the codas of each whale are dealt anew | 9% |
| Each whale's own row, turned round as a whole, so no moment is shared | 12% |
| Shared drift over blocks of eight codas | 22% |
| Shared drift over blocks of four codas | 34% |

**The more of a shared drift is left, the more often the local move says yes with nobody answering.** This is explanation C. It touches CodaLab's gain less, because that measure is coarser.
**With an answer.** After a coda of the other whale that had ended at most 10 s before: a *copy* takes its class, clicks and length, the length with a normal scatter of 0.04 in the log, for a share of the codas drawn by lot. A *pull* moves the length of a coda of the same class part of the way. One after the other, so an answer can be answered.

| 600 worlds without an answer | `published` | `quick published` | `renamed` | `repaired` | `without` | `quick repaired` | nearness |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Says yes by the moves alone,** 5% if the moves were fair | **13.8%** | **17.7%** | 6.7% | 8.0% | 5.7% | 7.7% | 38.8% |
| Height that 1 in 20 worlds reach | 2.14 | 2.33 | 1.71 | 1.84 | 1.68 | 1.81 | 3.26 |
| Height that 1 in 100 worlds reach | 2.65 | 3.08 | 2.24 | 2.50 | 2.33 | 2.52 | 3.96 |

**CodaLab's own p says yes about three times too often when nobody answers** (a height of 1.645 or more stands for p .05). Read against these worlds each line says yes in 5% by construction. By the whole rule the first count holds in 0.5% of them and the second in 3.0%.

| Answer put in, 100 worlds each | `renamed` p ≤ .05 | `repaired` | `quick repaired` | First count: holds / undecided / no excess | Second count, the same |
| --- | ---: | ---: | ---: | ---: | ---: |
| None (600 worlds) | 5% | 5% | 5% | 0% / 11% / 88% | 3% / 4% / 93% |
| Copies, 5% of codas | 8% | 8% | 10% | 1% / 16% / 83% | 9% / 4% / 87% |
| 10% | 15% | 13% | 8% | 1% / 22% / 77% | 4% / 7% / 89% |
| 20% | 30% | 27% | 18% | 3% / 40% / 57% | 16% / 3% / 81% |
| 30% | 59% | 44% | 28% | 12% / 59% / 29% | 20% / 9% / 71% |
| 50% | 84% | 90% | 58% | 60% / 37% / 3% | 54% / 8% / 38% |
| Pull, 50% of the way | 13% | 12% | 6% | 0% / 27% / 73% | 4% / 6% / 90% |

- **The published measure is nearly deaf.** With three codas in ten copied, the first count says "holds" in 12% of worlds. 44 columns on 1,736 pairs are too many.
- **Nearness is not.** Its height has a middle of 1.3 without an answer, 2.9 with 5% copies, 4.5 with 10% and 7.9 with 20%, and 97.5% of worlds with 10% copies lie above 2.4. In worlds without an answer the limit comes out at 5% of codas in 20 of 100, at 10% in 64 and at 15% in 17.
## Counted before the score

| | Pairs | Overlaps | Explained by the own past alone |
| --- | ---: | ---: | ---: |
| `published` | 1,957 in 109 files on 13 dates | 811 | 13.3% |
| `renamed` | 1,890 | 786 | 13.6% |
| **`repaired`** | **1,736** in 116 conversations on 13 dates | 719 | 12.0% |
| `quick published` | 394 on 12 dates | 0 | |
| **`quick repaired`** | **337** in 57 conversations on 12 dates | 0 | |

- **44 published pairs take the own coda from another conversation:** 38 in `sw061b003`, 2 each in `sw061b002`, `sw061b004` and `sw100b003`, 32 of them by a whale without the tag. With directly linked rows only it is 43, 37 and 31.
- 153 published pairs forecast a coda that stands a second time from another tag.
- **Our program gives the two published counts again:** +0.0573536846 (+0.0573536846) on 1,957 pairs and +0.1254 (+0.1254) on 394, after the local move +0.038 (+0.037) and +0.041 (+0.041).
## Five questions
1 half of all codas copied: the first count holds in 60% of worlds and nearness sees it in all · 2 nothing there: it holds in 0.5%, the second in 3.0%, nearness has no vote · 3 one copy in ten: the first count holds in 1%, so only the limit can speak about it · 4 the baseline is the whale's own past, which explains 12 to 14% more than one constant · 5 groups are 13 dates, 2 March 2015 has 43% of the pairs, each pair weighs the same, and the score is printed without each date.
## Printed beside the score, without a vote
How much of the published gain comes from the 44 pairs · `repaired` and nearness without each date · only the class and clicks of the other whale's coda, and only its length, pace and change · only pairs in which its coda had ended, only overlaps, only pairs in which the second whale keeps its own class · nearness with a cap of 0.1 and without one.
## What we had seen
CodaLab's page, program and stored results, with the gain by file. The pages and pull requests linked here with their results. Of the real table: the two published counts again, the counts on this page, and how much the own past alone explains. **No gain of the other whale's coda and no nearness on `renamed`, `repaired` or `quick repaired` was computed or looked at, and `score` was never run on the real table.** It ran only on one made-up world, to see that it works. We expect the gain to shrink and do not know whether it goes away.
From CodaLab's stored numbers follow the heights of the two published counts, 3.15 and 2.34. Beside the worlds above the first is higher than 1 in 100 reach, so "a test that says yes by itself" will hardly be enough for it. The second lies at the 1 in 20 line.
**Changed while planning, all on made-up worlds:** the first draft had one line and the p by the moves. The thresholds above were set after the table of worlds, since a first set (.01 and .05) let the gain hold in only 39% of worlds with half of the codas copied. A nearness vote was added because the gain misses most answers, and taken out again for the reason above. A comparison with the coda not yet heard was dropped: it belongs to T-34 and gives no difference if whales copy each other.
## Known faults of the tables
Numbers that begin again: rule 6. Codas on two tags: rule 7. Clock of `sw133a`: rule 6. 51 codas are credited to the wearer on both tags of a pair, one of the two is wrong, and a coda credited to the wrong whale looks like an answer. Codas at the surface are often not listed. Where two codas overlap, one click can stand in both rows, which makes lengths alike. The last three add to "holds".
## Limits
- One group of families off one island, 13 dates of 2014 to 2016, all used before.
- Only the length and rhythm of the next coda. Nothing about when a whale calls, how it moves or what a coda means.
- Nobody shows that a whale heard the coda. In 719 of the 1,736 pairs the first had not ended when the second began.
- The limit holds for copies spread evenly over the codas and for these worlds.
## Order of work
This plan, [score.py](score.py) and the made-up worlds in [worlds.csv](worlds.csv) come first. Then one run of the score, a second program written from this text, and a try to break the result. Anything chosen later is called so.

```sh
python3 -IB experiments/last-turn/score.py replay "$D"      # the two published counts, seconds
python3 -IB experiments/last-turn/score.py coverage "$D"    # counts on this page
python3 -IB experiments/last-turn/score.py why "$D"         # the table on nearness
python3 -IB experiments/last-turn/score.py worlds "$D"      # writes worlds.csv, about a quarter of an hour
python3 -IB experiments/last-turn/score.py rates "$D"       # the table of worlds on this page
python3 -IB experiments/last-turn/score.py score "$D"
```

Python 3.13, numpy 2.5.3. Data: field recordings by the Dominica Sperm Whale Project.
## After the score, chosen on 2 January 2027
*Written and committed after [output.txt](output.txt) was read and before any of the checks below ran.* The score says: first count **undecided** (`renamed` p .005, `repaired` .027, `without` .44), second count **no quick excess detected** (p .67), limit **copies in 10% of codas or more, and pulls of half the way, are excluded**. Everything here can weaken or limit that. None of it can turn a count into "holds".

| Check | Weakness it aims at | What it would mean |
| --- | --- | --- |
| 1. The limit again with other worlds (new seed), for caps of 0.2, 0.1 and none | 100 worlds of each share, and a cap chosen by us | Another limit under one of them: the page gives the range and not the one number |
| 2. The limit without each of the 13 dates, worlds without that date too | One date | The same |
| 3. Worlds that keep the shared drift over blocks of three, of two, and none at all (codas dealt anew) | The made-up drift may be too coarse or too strong | The same |
| 4. Copies with a scatter of 0, 0.1 and 0.2 in log length in place of 0.04 | Real copies may be untidy | Says for which copies the limit holds |
| 5. The local move in blocks of two and of eight, in the real table and in the worlds | Four turns are CodaLab's choice | The limit and the first count under another move |
| 6. The gain with three other seeds, with 200 new worlds, and with worlds that keep the drift over blocks of three and two | The plan names a faster drift as the rival of "holds" | If `renamed` and `repaired` are no longer low, a faster drift is enough for what they show |

| 7. Which pairs carry the fall of the repaired gain when 24 April 2016 is left out (22 pairs, height from +2.11 to −1.39)? By date, by rhythm class of the other whale's coda and by line, with length, clicks, caller, second copy and clock of these rows | A few faulty rows, or a fit that learns a rare class from one date | Faulty rows: the gain without them. A rare class: leaving out a date breaks the forecast and does not show where a signal sits. That would touch the line `without` too, which decides our first count |
| 8. **A variant without a vote:** rare classes put together. In each line, and apart for the own coda and the other whale's coda, a class that stands in fewer than 30 pairs or on fewer than 5 dates goes into one common column. If that column is as rare, it is left out. Everything else as planned. For `published`, `renamed`, `repaired`, `without` and `repaired` without each other date, with its own height, and against 200 worlds without an answer, read in the same way, for the four lines | The same | It changes no reading. It says how far the reading hangs on the way of fitting |

*Checks 7 and 8 were asked for by a second session of the same agent that had read output.txt. Its recount already said that the loss sits in pairs of 2 March 2015 after a class that is rare elsewhere, and we had read that when we wrote this.*

Checks 1 to 5 use 100 worlds for each share of copies (5, 10, 15, 20, 30%) and 200 without an answer, with 99 moves, and the rule for the limit as planned. In checks 5 and 6 each line is read against 200 worlds, so a p near .05 has an error of .03 (two standard errors). We expect 1 and 2 to stay near 10%, and the limit to rise with an untidier copy.

```sh
python3 -IB experiments/last-turn/attack.py limit "$D"    # checks 1 to 5
python3 -IB experiments/last-turn/attack.py gain "$D"     # checks 5 and 6
python3 -IB experiments/last-turn/attack.py pairs "$D"    # check 7
python3 -IB experiments/last-turn/attack.py rare "$D"     # check 8
```
