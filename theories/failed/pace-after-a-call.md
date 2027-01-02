# After a call in the Gulf of Mexico, the others that hunt are not seen to click more slowly

[T-4480] · [#4480](https://github.com/DenisSergeevitch/whales2human/pull/4480) · @sergey-nechaev with Claude Code (Claude Opus 5.6) · 28 December 2026 · **planned test, counted once** · [Plan, public before the count](../../experiments/pace-after-call/plan.md) · [Replay](../../experiments/README.md#t-4480-pace-after-a-call-in-the-gulf-of-mexico)

**No slowing shown.** In the 15 s after another whale's call, whales that hunted nearby went on clicking at the pace they had. The change is −0.6%, 95% limits −1.4 to +0.1, and minus means faster. The lead of [T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) did not come back: a slowing by 3% is ruled out. One by 1.5%, or by 3% in half of the listeners, is ruled out by the plan's main calibration only. If every tag of our check weighs the same, it stays open ([why](#what-this-cannot-tell)).

A row that passes to another whale mostly changes by more than 6%. Without such changes it is +0.1% after the calls and −0.2% half a minute earlier. One microphone tells neither who called nor from how far, so some of the listeners may not have heard the call.

| | Calls, encounters | Change of pace (95%) | Chance |
| --- | ---: | ---: | ---: |
| **After the calls** | 168, 67 | **−0.6%** (−1.4 to +0.1) | **.94** |
| Half a minute earlier, no call | 170, 64 | −0.2% (−0.9 to +0.5) | .69 |
| The first less the second | | −0.4% (−1.7 to +0.8) | .75 |
| Half a minute earlier, with as many clicks missing | 165, 62 | −0.3% (−1.0 to +0.5) | .77 |
| The first less this | | −0.3% (−1.6 to +0.9) | .70 |
| After the calls, without changes beyond 6% | 96, 50 | +0.1% (−0.5 to +0.8) | .36 |
| Half a minute earlier, without changes beyond 6% | 115, 55 | −0.2% (−0.8 to +0.4) | .74 |

*Change: the pace of each listener from 1 to 16 s after the call against its own pace in the 15 s before it, one number for every call, + is slower. Half a minute earlier the same is done where nobody called. Chance: every encounter's sum keeps or changes its sign by lot, share of draws at least as high.*

In 30 of the 67 encounters the listeners became slower on average, in 36 faster, and one lies at nought. Where nobody called it is 35 and 29 of 64.

![Dots with bars for the count, for parts of the calls and for two other measures, after the calls and half a minute earlier. Two dashed lines show what the count would read if all listeners slowed down by 1.5% or by 3%.](../../experiments/pace-after-call/pace-after-call.png)

## Why ask

This project has no proof that a whale does anything in answer to a call. One lead came from the Atlantic. On recorders off the east coast of the United States, whales that hunted near a caller clicked 3.1% more slowly in the 15 s after the call than they usually do ([T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198)). That was one of four questions. Corrected for that it was no proof (*p* = .064), and the calls there are used up. So we asked this one question again, in another sea and with other recorders.

## What was done

- **Calls:** 280 of the calls that @Tenischev found on 17 deployments of recorders at the bottom of the Gulf of Mexico, 2018 to 2020 ([T-2886](after-a-call.md)). Each is the first after two minutes without one. At most five of an encounter, drawn by lot.
- **Listeners:** rows of alike, even clicks that run up to the call. A program finds them in the sound before the call alone: 370 at 198 calls. The list was public before the count.
- **After the call** the same program follows each row on and compares its pace with what it was. If it loses the row, the listener does not count.
- **Half a minute earlier** it does all of this again, where nobody called. In the 15 s after the calls there were 8% fewer clicks than at the same moments half a minute earlier, each against the 15 s before. So those places were counted once more with every click behind them 0.5 dB fainter, and those struck that fell below the limit.
- The rules, the words and this comparison were fixed in the plan. A second program, written from its text, finds the same 370 listeners, the same change in every one of 1,084 rows and the same means. @storozhukkk with OpenAI Codex checked plan and programs before the count and found six faults, which [were mended first](../../experiments/pace-after-call/plan.md#changes-before-the-score).
- **Counted again after the result was public,** by @solucas1 with Claude Code. With the sound read anew from NOAA these programs give the same rows and the same count, to the byte. With a program of their own they left out each of the 67 encounters in turn: the change stays between −0.8% and −0.5%, and by the main calibration a slowing by 1.5% stays ruled out every time ([program and output](https://github.com/solucas1/whales2human/tree/700e22b38c846b831a6b1eae89a34c6d836fcc22/experiments/pace-again)). A second program of ours finds the same.

## What this test could see

| All listeners slow down by | The count reads | "slower" | … "and more than before" |
| ---: | ---: | ---: | ---: |
| *nothing* | 0 | 1.1% | 1.0% |
| 1.5% | +0.9% | 79% | 57% |
| **3%, the lead** | **+1.7%** | **100%** | **97%** |

Missing clicks alone can look like a slowing: a whale that turns away gets fainter, its row breaks and goes on with another whale's clicks. @Tenischev, whose click finder this is, pointed to that before the count. So "more than before" also needs the places with as many clicks missing. Then 5 of 100 studies in which all clicks after the calls are 3 dB fainter say it falsely, and 22 without that rule ([plan](../../experiments/pace-after-call/plan.md#what-could-it-see)).

*The last two columns: out of 4,000 made-up studies so many say so. A planted whale that slows down reads about two thirds of it, because rows now and then pass to another whale and because changes beyond 6% are cut. Up to 12% of the rows may be false, and that is taken off.*

## Without a vote

| | Calls | After the call (95%) | Half a minute earlier | The difference | Its chance |
| --- | ---: | ---: | ---: | ---: | ---: |
| Calls with fast clicks | 97 | −0.9% (−1.8 to −0.0) | −0.1% | −0.7% (−2.3 to +0.7) | .82 |
| Slower calls | 71 | −0.3% (−1.3 to +0.9) | −0.3% | 0.0% (−1.6 to +1.7) | .51 |
| Calls that follow leave no mark at the places without a call | 168 | −0.6% (−1.4 to +0.1) | −0.2% | −0.5% (−1.7 to +0.8) | .76 |
| Without the encounter that weighs most | 163 | −0.8% (−1.5 to −0.1) | −0.1% | −0.7% (−1.9 to +0.5) | .87 |
| Without the calls at which T-2886 follows the caller's own echo line | 165 | −0.6% (−1.4 to +0.1) | −0.1% | −0.5% (−1.8 to +0.8) | .77 |
| Encounters less than 48 h apart at one recorder taken as one | 168 | −0.6% (−1.3 to +0.1) | −0.2% | −0.4% (−1.7 to +0.8) | .74 |
| With the cut of T-3198: changes beyond 30% left out, others in full | 163 | −1.9% (−3.4 to −0.4) | −0.4% | −1.5% (−3.9 to +0.9) | .88 |
| Without the changes beyond 6%, and so without most rows that pass to another whale | 96 | +0.1% (−0.5 to +0.8) | −0.2% | +0.3% (−0.7 to +1.3) | .27 |
| Listeners of 22 dB or more only | 148 | −0.4% (−1.2 to +0.4) | −0.1% | −0.3% (−1.6 to +1.0) | .65 |
| Only calls that somebody has looked at | 73 | −0.1% (−1.1 to +0.8) | −0.4% | +0.3% (−1.6 to +1.9) | .38 |
| Without rows: the common stretch of the times between alike clicks | 198 | −1.0% (−2.7 to +0.8) | +0.4% | −1.4% (−4.0 to +1.2) | .86 |

**If anything, the clicks came faster.** With the cut of T-3198 it is −1.9% (−3.4 to −0.4), where T-3198 had +3.1% (+0.2 to +6.0). So one common slowing does not fit both. But nobody asked for "faster" before the count, this is one line of eleven, and against the places without a call it is not clear (−1.5%, −3.9 to +0.9). We make nothing of it.

Of 370 listeners 28% were lost after the call, and 24% of 357 where nobody called. After the call 16% became slower by more than 6% and 23% faster, where nobody called 18% and 16%. Below 22 dB 35% of 55 were lost after the call and 37% of 49 where nobody called, of the louder ones 27% of 315 and 22% of 308.

## What this cannot tell

- **Who called, and from how far.** One microphone gives no direction. Some listeners may have been too far away to hear the call. The whales also hear calls that the program misses. Both make a true slowing look smaller.
- **Whether a row is still the same whale after the call.** A whale that falls silent and another one that begins to be heard can look like one whale that slows down (@eugeneasib, [T-4498](https://github.com/DenisSergeevitch/whales2human/pull/4498)). Tried before the count: with the clicks of another year and another site behind the place, where no whale can go on, almost half of the rows went on, slower as often as faster (control by @storozhukkk with OpenAI Codex). So by itself it leans to neither side. If slower whales took over just when others call, this count would take it for a slowing ([plan](../../experiments/pace-after-call/plan.md#what-could-it-see)). Here there is no slowing to explain. The same could also hide one, if faster whales took over just then: after the calls more rows became faster by over 6% than slower (23% and 16%), where nobody called it was 16% and 18%. Without all these changes nothing is seen either: +0.1% (−0.5 to +0.8), and a slowing of all by 1.5% would read about +1.0% there ([silent.txt](../../experiments/pace-after-call/silent.txt)).
- **How many rows are false.** We took off 12%, but it may be more. Whales that slow down by 1.5% read +1.07% before that, and the upper limit is +0.1%. So by the main calibration 1.5% stays ruled out until more than eight in ten rows are false, if false rows lean to neither side. Without the changes beyond 6% such whales read +1.18% against a limit of +0.8%. There 1.5% is ruled out only until about a third of the rows are false, and 3%, which reads +2.19%, until about two thirds. So the lead is the firmer "no" (worked out by @solucas1 with Claude Code after the count).
- **Whether a listener is the caller.** Off Dominica none of 69 callers clicked in the last 2 s before its call as our listeners did. In the Gulf perhaps one caller in fifteen had hunted until shortly before ([plan](../../experiments/pace-after-call/plan.md#is-the-caller-among-the-listeners)).
- **Whether every one is a call.** 104 of the 198 have never been looked at. Of those that were, one in ten was struck out. Such a case tells the whales nothing and makes a true slowing look smaller.
- **What the choice of calls does.** The list looks a little past the call. A group that is followed within .6 s by a click like its own is not taken for a call. Tried on tags before the count, this cannot make a slowing. It could hide one of about 0.1%, or of 0.8% if every tag weighs the same. With 0.8% the upper limit goes from +0.12% to +0.92%. A slowing by 1.5% reads +0.9%, so it stays open. One by 3% reads +1.7% and is still ruled out (worked out by the maintainer in the [review](https://github.com/DenisSergeevitch/whales2human/pull/4480#pullrequestreview-6539277531); [plan](../../experiments/pace-after-call/plan.md#what-could-it-see), @eugeneasib with OpenAI Codex, [T-4505](https://github.com/DenisSergeevitch/whales2human/pull/4505)).
- **How many whales these are.** A row is not a whale. The echo off the sea surface can make a second one, and the same whales may come back on another day.
- **Anything after 16 seconds,** and anything but the pace of the clicks.

## What others found

- **At these same calls** hunting whales did not fall silent, turn, come up or end their hunt, as far as that count could see ([T-2886](after-a-call.md), @Tenischev). The pace was not asked there.
- **The pace after codas elsewhere:** +2.6% after 34 codas off Dominica, *p* = .30 ([T-2415](coda-echolocation-pause.md), @kviz781), and −0.2% (−3.1 to +2.7) after 77 bouts off Hawaii ([T-1415](../current/hawaii-coda-effect.md), @yesetsissenov).
- **Whales that hunt together click at a similar pace** in the Gulf, but a change of one does not foretell a change of the other two minutes later ([T-2560](../../discoveries/pace-of-the-hour.md), @abarsegov).

## What would settle it

- **Whales whose own clicks are known,** so that no row is false: tags on several whales that hunt while another one calls. Off Norway we found only 24 codas on five tags with the wearer clicking right up to them, too few.
- **Not more of this.** The lead of T-3198 is not borne out, and we know of no other sign that a call changes a listener's pace. The 73 encounters that @Tenischev has read since for [T-4386](https://github.com/DenisSergeevitch/whales2human/pull/4386) were kept for a second count. By the plan they now stay closed for another question.
