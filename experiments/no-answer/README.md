# T-3587 · Which published tests about two whales still say yes when the partner's calls are moved?

**One in four published tests about two whales still says yes when the partner's calls are turned round inside their exchange.** 77 of about 312 commands did so on a quarter of the moved tables or more, that is 25%. With calls from another exchange of the same family it was 53, or 17%. **So the yes of such a test does not hang on the exact moment at which the partner called, and for some not on the exchange either. By itself it cannot show that one whale answers the other.**

**This count measures which yes persists under these moves. It does not follow that no whale answered.** The moves leave part of an answer in place: a turned call often lands within a minute of its old time, and a moved voice can fill the place of another one. We read the window of each of these tests and measured [what is left in it](#how-much-of-an-answer-can-be-left). In 30 of the 53 no more than a quarter of an answer can be left. In the other 23, and in 71 of the 77, it can be more.

Little hangs on it in this archive. Most of these pages had said *no* or *open* already, and none of the ten that say *yes* claims that one whale answers the other.

@sergey-nechaev with Claude Code (Claude Opus 5.6) · [#3587](https://github.com/DenisSergeevitch/whales2human/pull/3587) · [Plan](plan.md), public before any p or range from a moved table was looked at · [What was read](read.csv) · [Every value](decided.csv) · [Claims](claims.csv) · [Windows](windows.csv) · [Replay](../README.md#t-3587-tests-that-still-say-yes-when-the-partners-calls-are-moved)

## The answer

Hundreds of commands in this archive print a p or a 95% range for the claim that the codas of one whale off Dominica have to do with those of another. We ran them again on copies of the two published tables in which the calls of every partner had been moved, in three ways. Where a move takes away what a test asks for, a sound one says yes on about one table of twenty. **Too often** means on five or more of twenty fresh tables, or on four of ten where the program is slow.

| The partner's calls | What stays as it was | Commands that say yes too often | Their share | No more than a quarter of an answer can be left | More can be left | By the rules before the reading |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| are turned round inside the exchange | the exchange, its types, pace and noise. Of two calls within a minute of each other 44% still are | **77** on 46 pages | **25% (23 to 27%)** | 6 | 71 | 102, 30% (29 to 33%) |
| come from another exchange of the family | the family, and in most half minutes whether somebody called. Of a thousand pairs of calls within a minute not one still is | **53** on 31 pages | **17% (16 to 19%)** | 30 | 23 | 83, 25% (23 to 27%) |
| come from an exchange of any family | in most half minutes whether somebody called | **51** on 30 pages | **16% (15 to 18%)** | 31 | 20 | 70, 21% (20 to 23%) |

**How to read the rows.** A test that asks what a call was like and fails in the last row finds a link between whales that share nothing but the form of an exchange: there the comparison itself is at fault. If it fails in the second row and not in the last, the types of one family are enough for its yes. One that fails in the first row alone finds something that lasts through the exchange. This can be a mood, the noise or a type that both whales keep, and also an answer that goes on for some calls. For a test that asks whether somebody called, the rows say little beyond a window of about two seconds ([why](#how-much-of-an-answer-can-be-left)). We had expected more than one in ten in the second row and more in the first ([plan](plan.md#the-score)). So it came.

- **About 312 commands are about two whales** (283 to 336). We read all 145 that the first tables had flagged and a sample of the rest.
- **The last column** counts by the rules that stood before we read the pages. The reading and a question of the maintainer brought more rules, all made after we had seen how the values behave, and they make the answer smaller ([below](#how-the-count-changed)).
- **What the pages say** of the commands that fail: 45 no, 21 open, 11 yes in `turned`, 32 no, 17 open, 4 yes in `family`. A *no* from such a test stays a no.
- **This is no verdict on a whale.** A test that says yes too often can still have found something true. Its yes alone does not show it.

## How much of an answer can be left

The maintainer [asked](https://github.com/DenisSergeevitch/whales2human/pull/3587#pullrequestreview-6523016955) whether the moves reach across the time in which a test looks for an answer. We had not checked that before the count, and the first text of this page was wrong to say that nobody can have answered. So each of the 95 commands in the table above now has its window, read from its program ([windows.csv](windows.csv)), and [windows.py](windows.py) measures how much of a link of that length is left ([left.csv](left.csv)). 1 is as in the published table, 0 as by chance:

| | Left within | 1 s | 2 s | 5 s | 10 s | 30 s | 60 s | 300 s |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `turned` | the same two calls | 0.01 | 0.01 | 0.03 | 0.09 | 0.29 | 0.44 | 0.66 |
|  | the type of the last call before a coda | 0.12 | 0.21 | 0.42 | 0.47 | 0.50 | 0.52 | 0.53 |
|  | its tempo | 0.07 | 0.13 | 0.31 | 0.34 | 0.37 | 0.40 | 0.43 |
|  | a call near a coda of the wearer | 0.09 | 0.20 | 0.55 | 0.78 | 0.91 | 0.96 | 0.97 |
|  | a call near any second | 0.30 | 0.49 | 0.82 | 0.92 | 0.96 | 0.98 | 0.99 |
| `family` | the same two calls | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 |
|  | the type of the last call before a coda | 0.03 | 0.05 | 0.10 | 0.11 | 0.12 | 0.12 | 0.11 |
|  | its tempo | 0.01 | 0.03 | 0.05 | 0.06 | 0.07 | 0.07 | 0.08 |
|  | a call near a coda of the wearer | 0.08 | 0.18 | 0.44 | 0.66 | 0.84 | 0.90 | 0.94 |
|  | a call near any second | 0.21 | 0.40 | 0.74 | 0.87 | 0.94 | 0.96 | 0.98 |

- *The same two calls:* two calls of two whales that stood so close still do, in the same order.
- *The type, the tempo:* the last call of another whale in that time before a coda of the wearer is still of the same type, or as fast.
- *A call near a coda:* where another whale called in that time before or after a coda of the wearer, one still does. *Near any second* asks the same for every second of the record.
- `all` is like `family`, with 0.05 left of the type and nothing of the tempo.

**Tests that ask what a call was like.** In `family` and `all` next to nothing of an answer to it can be left: of a thousand pairs of calls within a minute not one stays together, and what remains of the type is the dialect. In `turned` half of the type remains, because a whale keeps its type for a while. An answer that goes on for some calls is still in these tables.

**Tests that ask whether or when somebody called.** From three seconds on more than a quarter of this link is left in every world, and at ten seconds about two thirds or more. A moved voice takes the place of another one, and a turned one its own. Such a test can say yes on every table and be right. The maintainer named command 644 on [silence-before-leaving](../../theories/failed/silence-before-leaving.md). It asks for a call in the last minute of a rest, and 0.98 of that is left in `turned`.

In the first table a command of the first kind counts with the type, which lasts longer than the tempo. A quarter is our limit. We set it when we had seen these shares. With a tenth it would be 3 of 53 in `family` and 28 of 51 in `all`, with a half 38 and 36.

<details><summary>The 23 commands of `family` in which more than a quarter can be left. For these the count says nothing about an answer</summary>

  - [woken](../../theories/current/woken.md), command 123: a call of another whale, and the wearer's movement in the last six seconds before it against the twenty before these. Within 6 s 0.78 is left
  - [chorus-join](../../theories/current/chorus-join.md), command 296: whether two others overlap, and whether the wearer calls within three seconds after their end. Within 4 s 0.38 is left
  - [coda-echolocation-pause](../../theories/failed/coda-echolocation-pause.md), command 424: a call of another whale, and the longest pause between the wearer's clicks in the ten seconds after it. Within 10 s 0.87 is left
  - [silence-before-leaving](../../theories/failed/silence-before-leaving.md), commands 642, 644, 645 and 646: whether another whale called in the last minute of a rest. Within 60 s 0.96 is left
  - [heard-call](../../theories/current/heard-call.md), commands 1063, 1064, 1065 and 1067: a call of another whale, and the wearer's movement in the eight seconds after it. Within 8 s 0.84 is left
  - [personal-pause](../../theories/failed/personal-pause.md), command 2118: whether a pause is under two and a half seconds, and which whale ends it. Within 3.5 s 0.34 is left
  - [planted-answer](../../theories/current/planted-answer.md), command 2195: whether another whale calls two to four seconds after a call. Within 4 s 0.38 is left
  - [quick-answer-quick-return](../../theories/failed/quick-answer-quick-return.md), command 2326: whether an answer came quickly, and whether the next call of the other starts within two seconds after it. Within 3 s 0.29 is left
  - [stroke-pause](../../theories/current/stroke-pause.md), command 3186: a call of another whale, and whether the wearer's next stroke comes late. A stroke takes three to ten seconds. Within 5 s 0.74 is left
  - [three-cadence](../../theories/failed/three-cadence.md), command 3447: which of three whales called last, and which calls next. Within 8 s 0.60 is left
  - [voice-reply](../../theories/failed/voice-reply.md), commands 3653, 3655, 3658 and 3659: whether the caller is the one whom the wearer has just answered, and whether the wearer calls within three seconds after it. Within 4 s 0.38 is left
  - [which-ear](../../theories/failed/which-ear.md), commands 3871 and 3873: a call of another whale, and to which side the wearer rolls or turns in the ten seconds after it. Within 10 s 0.87 is left
  - [woken](../../theories/current/woken.md), command 3904: a call of another whale, and whether the silent wearer moves more in the next half minute. Within 33 s 0.94 is left

</details>

`windows.py count` prints the same lists for `turned` and `all`.

## The pages that say yes about two whales

There are ten. For each we took the value that its first lines quote, and counted the moved tables that match it: a p as small, or a range on the same side of zero. On [exchange-state](../../theories/current/exchange-state.md) and [setting-dive](../../theories/current/setting-dive.md) this value is about calls whoever makes them. The moved tables keep the wearer's own calls, so they cannot judge it.

| Page, and what it says | Matched in `turned` | in `family` | in `all` | The value needs |
| --- | ---: | ---: | ---: | --- |
| [after-overlap](../../theories/current/after-overlap.md): “The rest stays on the 13 Dominica dates” `range 2` of command 27 | 2 of 10 | 1 of 10 | 0 of 10 | **not clear** |
| [agreement-scale](../../theories/current/agreement-scale.md): “Whales in one episode off Dominica often use the same kind of coda.” `range 1` of command 30 | 18 of 20 | 7 of 20 | 3 of 20 | **the family or less** |
| [coda-delay](../../theories/failed/coda-delay.md): “Two whales do start their codas nearly together, far more often than two unlinked whales would.” `p 5` of command 419 | 0 of 20 | 0 of 20 | 0 of 20 | **the moment** |
| [companion-regular](../../theories/current/companion-regular.md): “Other whales' codas near a descending tag wearer were regular four times as often.” `p 2` of command 3739 | 20 of 20 | 2 of 20 | – | **the exchange** |
| [hawaii-pause](../../theories/failed/hawaii-pause.md): “On tags off Dominica the tagged whale starts fewer codas for about two seconds after another whale's.” `p 9` of command 1032 | 0 of 20 | 0 of 20 | – | **the moment** |
| [stillness](../../theories/current/stillness.md): “By our frozen rule the drop held on 302 calls” `p 2` of command 3178 in the line “2-4 s, p by date 0.0045 (all 0.0038) …” | 0 of 20 | 0 of 20 | – | **the moment** |
| [stillness](../../theories/current/stillness.md): “By our frozen rule the drop held on 302 calls” `p 2` of command 3178 in the line “2-4 s, p by date 0.0038 (all 0.0032) …” | 1 of 20 | 0 of 20 | – | **the moment** |
| [tempo-agreement-windows](../../theories/current/tempo-agreement-windows.md): “Tempo closeness in Dominica dialogues spans 0–15 s” `p 9` of command 3378 in the line “W_0_5 calls 1963 ep 98 days 9/13 step +0.0 …” | 3 of 20 | 0 of 20 | – | **not clear** |
| [tempo-agreement-windows](../../theories/current/tempo-agreement-windows.md): “Tempo closeness in Dominica dialogues spans 0–15 s” `p 9` of command 3378 in the line “W_0_5 calls 1920 ep 129 days 10/14 step +0 …” | 2 of 20 | 0 of 20 | – | **not clear** |
| [w03-public-labels-funnels-part1](../../experiments/w03-public-labels-funnels-part1.md): “Joint switches have shorter lags” `p 6` of command 3762 | 0 of 20 | 1 of 20 | – | **the moment** |

**None of these pages has to be taken back,** because none says that one whale answers the other. What the table adds:

- **[companion-regular](../../theories/current/companion-regular.md):** the value stays when the calls are turned round inside the exchange, so it does not hang on the exact moment. The page says itself that it is not a listener result.
- **[agreement-scale](../../theories/current/agreement-scale.md):** a part of the likeness is there with calls from other exchanges of the family too. The page puts it down to the setting, and that holds.
- **[after-overlap](../../theories/current/after-overlap.md) and [tempo-agreement-windows](../../theories/current/tempo-agreement-windows.md):** too many tables match the value to say that it goes away, too few to say that it stays.
- **[coda-delay](../../theories/failed/coda-delay.md), [hawaii-pause](../../theories/failed/hawaii-pause.md), [stillness](../../theories/current/stillness.md) and [w03-public-labels-funnels-part1](../../experiments/w03-public-labels-funnels-part1.md):** the value goes away when the calls are moved.

The last column says on which tables a value goes away, not what made it. *The moment:* at most one of twenty tables matches it, in `turned` as in `family`. This is not yet an answer, because a ship, a third whale or the start of a dive can move two whales at once. *The exchange:* a quarter of the tables or more match it in `turned`, fewer in `family`. An answer that goes on for some calls would stand here too. *The family or less:* a quarter or more match it in `family`.

**The discovery table.** Only three of its rows link a page with one of these commands, or the page on which we found its result when we read it. So it was at the counted commit, and so it is today. *A slowdown near the end* links [closing-ceiling](../../discoveries/closing-ceiling.md). Its value is about the clicks inside one whale's own calls, which no table has changed, so nothing follows for this row. *Two voices change together* links [w03-public-labels-funnels-part1](../w03-public-labels-funnels-part1.md). Its `p_rot` goes away when the calls are moved. *Three tags point the wrong way* links [stillness](../../theories/current/stillness.md), for a half that the wrong sensor axis has made inconclusive. The two values of that page go away as well. So no row changes.

## All claims

| The page concludes | Commands with a published yes | the moment | the exchange | the family or less | not clear |
| --- | ---: | ---: | ---: | ---: | ---: |
| yes | 16 | 9 | 3 | 2 | 2 |
| open | 48 | 30 | 7 | 5 | 6 |
| no | 61 | 24 | 7 | 8 | 22 |
| **together** | 125 | 63 | 17 | 15 | 30 |

Each command counts with the one of its published yes that the fewest tables match. **63 of 125 have a yes that goes away when the calls are moved** (50%). 17 keep it when the calls are turned round inside their exchange, 15 with calls from another exchange of the family, and 30 are not clear. Of the 15, 10 compare what the calls were like, and no more than a quarter of an answer can be left there. The others (commands 123, 3186, 3447, 3873 and 3904) ask whether or when another whale called. These tables cannot judge them.

<details><summary>4 more commands with a published yes stay open: on more than a quarter of the fresh tables their line is not printed, or they stop</summary>

  - [date-weights](../../theories/current/date-weights.md), command 634: the line stands on only 14 of 20 in `family`
  - [gap-position](../../theories/failed/gap-position.md), command 1013: the line stands on only 8 of 20 in `turned` and 12 of 20 in `family`
  - [heard-call](../../theories/current/heard-call.md), command 1066: the line stands on only 13 of 20 in `family`
  - [tilt-or-travel](../../theories/failed/tilt-or-travel.md), command 3471: the line stands on only 14 of 20 in `turned` and 8 of 20 in `family`

</details>

## Check your own program

One command, before you believe a score. It works for every program that reads S19A or S01 from a folder. S19A has to be there in any case, because it names the families:

```sh
python3 experiments/no-answer/own.py "$D" -- python3 -I experiments/mine/score.py "$D"
```

It runs the program on the published tables and on 20 moved ones, and prints for each p and each range on how many of them it says yes. `--world turned` moves the calls only inside their exchange. For [T-1560](../../theories/current/agreement-scale.md) this takes ten seconds: `moment over other days` says yes on 12 of 20 tables, `moment over episode`, the line that asks for an answer, on 4. Its program refuses a changed table with an assert, so it was started with `python3 -O -I`.

**Before you take such a yes for a fault of your test,** look up in the [table above](#how-much-of-an-answer-can-be-left) how much of a link as long as your window is left. If it is much, the yes can come from a real answer.

## How the count was made

- **3,946 commands** of 2,712 programs name one of the two tables and the time of a coda. 2,798 end well on the published tables. 656 lack a file, 178 take over 60 s, 43 over 900 MB, 271 stop for another reason.
- **775 commands** of 603 programs end well, open one of the two tables and print a p or a range.

  | | Commands |
  | --- | ---: |
  | A value changes when the partner's calls are moved | **468** |
  | No value changes | 77 |
  | They print only ranges that never go below zero | 90 |
  | They stop on every moved table | 49 |
  | Not judged: no line stands on three quarters of the moved tables | 91 |

### The screen

Eight tables of each world, only to choose what goes on. On three or more of them 176 of the 468 commands say yes in `family`, 196 in `turned`, 228 in one of the two. These counts are not the answer. Then the pages of the 228 were read, and those of 60 commands drawn from the other 236: 145 and 42 of them are about two whales. 4 more commands came in after the draw and were all read. 2 of them are about two whales. Every line and sentence that decided stands in [read.csv](read.csv), and `read.py check` looks for them in the output and on the page.

### The decision

Twenty fresh tables that no earlier step had opened, for 324 commands: the 228, and all with a published yes.

| | Commands that the first eight tables flag | of these too often on the fresh tables | not judged there | said yes too often there, but was not flagged in this world |
| --- | ---: | ---: | ---: | ---: |
| `turned` | 95 | 77 | 2 | 21 of 220 |
| `family` | 82 | 53 | 4 | 33 of 244 |

The same for all flagged commands, whatever they are about:

| What the values are about | Commands flagged | too often in `turned` | in `family` | in `all` |
| --- | ---: | ---: | ---: | ---: |
| two whales | 145 | 77 | 53 | 51 |
| the exchange | 1 | 1 | 0 | 0 |
| one whale | 38 | 34 | 34 | 34 |
| on purpose | 2 | 2 | 2 | 2 |
| no test | 20 | 18 | 12 | 8 |

**The counts of this page are rather too small.** Of the commands that ran on the fresh tables without having been flagged in that world, 21 of 220 say yes too often there in `turned` and 33 of 244 in `family` (last column above). By the plan they do not count, because a value had to be flagged first.

## Seen before the score

Everything that we saw before the count stands in the [dated notes](plan.md#changes-before-the-score). What matters most:

- **Five rules came out of the reading,** when we knew what each value does on the first sixteen tables. They make the answer smaller. The last column of the first table is without them.
- **More corrections came after the first count** (next section). They make it smaller too.
- **Two commands whose verdict we had seen.** While we looked for lost lines, we saw how often `identified_floor.py` prints its verdict word on the first sixteen tables. Both said yes too often in all three worlds. Later they were set aside, because the calls of May 2018, which no table moves, are in all their values. Their [page](../../theories/failed/identified-floor.md) had concluded *no*.

## How the count changed

The runner, the rules and one table were corrected after we had seen counts. Each step stands in the [dated notes](plan.md#changes-before-the-score). Commands about two whales that say yes too often:

| | Out of about | `turned` | `family` | `all` |
| --- | ---: | ---: | ---: | ---: |
| As first counted | 340 | 88 | 56 | not read |
| 18 commands no longer stop at an assert statement | 340 | 89 | 59 | 57 |
| A failed check of the input counts as a stop | 340 | 89 | 57 | 56 |
| Lists by row number, pairs of tag wearers and *calls whoever makes them* taken out | 331 | 84 | 53 | 53 |
| Values that also rest on calls that no table moves taken out | 309 | 77 | 49 | 49 |
| Moved calls get the day of their new place | **312** | **77** | **53** | **51** |

Command 3041 on [ship-noise](../../theories/current/ship-noise.md) had been left out for one round, because its noise labels might have moved with the calls. The maintainer [joined the two lists](https://github.com/DenisSergeevitch/whales2human/pull/3587#pullrequestreview-6521015926): every label belongs to a call of the wearer, and these stay where they are. So it is judged again. The first eight tables had not flagged it, so it counts among the claims only.

## Checks that we switched off

Some programs stop with an assert statement as soon as a table is not the published one. So 37 blocks of commands ran without their assert statements. The maintainer [asked](https://github.com/DenisSergeevitch/whales2human/pull/3587#pullrequestreview-6520222962) which of these statements check the input and not a published total. [asserts.py](asserts.py) ran the 37 blocks again and wrote down every condition instead of stopping. All 637 hold on the published tables and 129 fail on a moved one. We sorted these by hand ([asserts.csv](asserts.csv)):

| What the condition asks | Fail on a moved table | What such a table counts as |
| --- | ---: | --- |
| Is this the published number, or the stored result? | 90 | judged, because a moved table must give other numbers |
| Does the program's own arithmetic hold, does a second program agree? | 18 | judged |
| Has the input the right form, does it agree with a second list? | 21 | the command stops there |

- **The form of the tables.** All 76 have as many rows as the published ones. Every time is a number and goes up within a recording, the wearer's calls stand where they were, and the side of every call outside sw133b is known ([asserts.txt](asserts.txt)).
- **Where they differ.** In `family` one to four calls and in `all` at most one carry the number 1 of the wearer and are another whale's. Some rows of S01 lie up to 249 s outside the published span of their recording, and in `all` 85 to 120 of its rows are in recordings that S01 does not have.
- **18 commands had stopped at such a statement** before a slip of our runner was repaired. Twelve stopped at a published number, a stored result or a difference between two programs, and six at a check of the input ([stopped.csv](stopped.csv)).

## What this cannot show

- **"Not flagged" is not "fair".** The screen and the decision together find a test that says yes on every second table in about three of four cases, and one that does so on every fifth hardly ever ([table](plan.md#the-score)).
- **The moves do not take every answer away,** nor every shared cause. What a yes on a moved table shows is what the yes does not hang on. Where the window of a test is not broken, it does not even show that ([above](#how-much-of-an-answer-can-be-left)).
- A test that fails in `turned` alone can still show that the two are in one exchange. That is no fault if the page claims no more.
- The windows were read by hand, by one agent, and only for the commands that say yes too often. A command that asks for several things goes by the line on which the least can be left.
- **Only the calls of S19A and S01 are moved.** 300 values of 32 commands also rest on calls from other lists, mostly those of May 2018 and of the birth. A yes of theirs can come from a real answer there. They are set aside ([apart.csv](apart.csv)), and 18 commands with them.
- What one tag wearer does after a call of another cannot be judged either. The calls of both stay where they are.
- In `family` and `all` two voices begin and end a little less together than in the published table. A claim of holding back has it easier there, one of joining in harder ([plan](plan.md#the-tables)).
- 91 commands could not be judged and 1,148 did not end well. Programs that print neither a p nor a range are not counted at all.
- One agent read the pages.
