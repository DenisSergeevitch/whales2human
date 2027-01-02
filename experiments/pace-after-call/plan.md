# Plan: when a whale calls, do the others that hunt click more slowly?

@sergey-nechaev with Claude Code (Claude Opus 5.6) · 28 December 2026 · T-4480, [#4480](https://github.com/DenisSergeevitch/whales2human/pull/4480) · public before the count. [What had been read by then](#what-we-have-seen) · **[Counted on 28 December 2026: no slowing shown](../../theories/failed/pace-after-a-call.md)**

## The question

On recorders in the Atlantic, whales that hunted near a caller clicked about 3% more slowly in the 15 s after the call than they usually do ([T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198)). That was one of four questions. Corrected for that it is no proof (*p* = .064), and the calls there are used up. So we ask this one question again in another sea, with other recorders and other whales: the Gulf of Mexico.

| | |
| --- | --- |
| The sound | the first call after two minutes or more without one |
| Time of the forecast | the last click of the call |
| Caller | some whale nearby. One microphone cannot tell which |
| Whales that are forecast | the *listeners*: rows of even clicks that run up to the call, found from the sound before it alone |
| Behavior and time | the pace of their clicks from 1 to 16 s after the call, against their own pace in the 15 s before it |
| Expected | slower |
| Compared with | the same count half a minute earlier, where nobody called |
| Unit | the encounter: calls less than 6 h apart at one recorder |
| The prediction fails | if chance alone gives such a slowing in more than 1 of 100 draws |
| Strongest rival | something else makes one whale call and the others slow down. If it lasts longer than half a minute, the comparison shows it. If it begins in the same seconds, nothing here can |

**Closest results.** @Tenischev asked whales at these same calls whether they fall silent, turn, come up or end their hunt ([T-2886](../../theories/failed/after-a-call.md)). Nothing was seen. The pace was not asked. We use those calls and that click finder. The pace after codas has been asked at two more places, in other ways, and neither showed a slowing: at tagged whales off Dominica (+2.6% after 34 codas, *p* = .30, [T-2415](../../theories/failed/coda-echolocation-pause.md) by @kviz781) and off Hawaii (−0.2%, −3.1 to +2.7, 77 bouts on four dates, [T-1415](../../theories/current/hawaii-coda-effect.md) by @yesetsissenov). @QuiltyVal asks in [T-2634](https://github.com/DenisSergeevitch/whales2human/pull/2634) (open) whether one whale's change of pace foretells another's. That needs no call.

## What we have seen

- **Next to nothing of the sound from the first click of these 280 calls on.** All rules were set on the half minute before the calls, in which nobody called, and on quiet moments of the training encounters of T-2886. *Corrected 18:35 UTC:* we had written "no sound". But our program read 0.1 to 0.7 s too far, into the call itself. No click from there was kept. The click finder, though, takes the noise at a moment from the second before and the second after it, so that sound went into the levels of the last clicks before a call. @storozhukkk with OpenAI Codex found this [in review](https://github.com/DenisSergeevitch/whales2human/pull/4480#discussion_r5077075276). Now the sound ends at the first click of the call before the click finder gets it (rule 2), and we have read the last seconds before all 280 calls again. The listeners are the same. Two of the 370 have one step more ([what changed](#changes-before-the-score)).
- T-2886 has looked at four other things after most of these calls. One is how strong the echoes of a whale are in the first 30 s. That would show a silence, not a pace that is 3% slower. 32 of our 74 encounters served T-2886 for training, 42 for its test.
- @abarsegov has measured the pace of whales at these recorders for half a minute to two minutes of every hour ([T-2666](../../discoveries/pace-hours-apart.md)), not around calls.
- **An earlier version of the rules was poor, and we threw it out before this plan.** We moved every click by about 0.1 s at random, so that no whale keeps a beat any more. That version still followed 40% as many listeners as in the real sound, so up to 40% of its rows may have been false. With the rules below it is 12%.

## Data

**Sound:** Rockhopper recorders of BOEM, Cornell University and the Woods Hole Oceanographic Institution near the bottom of the northern Gulf of Mexico, 19 May 2018 to 3 June 2020, one microphone each ([SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)). Files and MD5 sums stand in [calls.csv](calls.csv). Rules 2 and 7 need 3.3 GB before the calls and 1.35 GB after them. With all trials we have read 4.1 GB so far, 0.5 GB of it twice. None of the files is on the list of faulty ones (site S9 from 2 April 2020 on).

**Calls:** the tables of T-2871 and T-2886 by @Tenischev, [read again](../gulf-mended/README.md) after a fault in the click finder was mended.

## Rules

*ln is the natural logarithm. Changes of pace are given in it, + is slower. 0.03 is 3%.*

**1. Calls.** In [T-2886's list of moments](../gulf-mended/after-a-call/listeners.csv) we take the calls that begin a bout (120 s or more without a call before) while the echo line of a hunting whale could be followed up to them (`what` = bout, `delay` not empty). That list holds only calls that stand alone, with no click like their own in the .6 s before and after them ([T-2871](../gulf-fast-start/plan.md), rule 4), and leaves out a moment if the sound has a hole from 3 minutes before to 15 minutes after it ([T-2886](../after-a-call/plan.md), rule 1). [What that does](#what-could-it-see). Left out are 16 that T-2886 [struck out by eye](../after-a-call/looks.csv) (it looked at 172 calls), 5 that are no longer in the [mended](../gulf-mended/gulf-fast-start/) [tables](../gulf-mended/gulf-fast-start/) of calls, and 15 whose first click comes before second 40 of its file or whose last one comes after second 3,575. That leaves 535 calls in 85 encounters. At most five of each encounter are drawn by lot (numpy, `default_rng(3198)`, encounters in rising order, the calls of each sorted by recorder and name, the first five of `permutation`): **280 calls**, 171 with fast clicks and 109 slower ones ([calls.csv](calls.csv)). *c0* is the time of the first click, *c1* that of the last.

**2. Clicks.** The sound from 31.5 s plus the length of the call before *c0* up to *c0*, and not one sample more, goes through the click finder of [T-2871](../gulf-fast-start/plan.md) (its rule 2, with the [mended](../gulf-mended/mended.py) sum). It finds clicks of 18 dB or more above the noise and gives the time, the level in dB and the shape of each. The noise at a moment is a median over the second before and the second after it. Close to *c0* it comes from what is left of these two seconds. The version is that of 28 December 2026: [whale.py](../gulf-fast-start/whale.py) with SHA-256 `b620a180e6feab2e167a4a57ff9cf764acf3fe51ae4cfaf882f75aa0b1604164` and [mended.py](../gulf-mended/mended.py) with `9f16f58e463fea2e00e7e1a129d38f03fba182ccb75d1acb68ed0c6052d480da`. Our program stops if either is another one. We keep clicks up to 0.02 s before *c0*. Clicks within 4 ms of a click of any known call are struck, here and later.

**3. Likeness** of two clicks is that of T-2871, rule 3: the best correlation of their shapes (samples 10 to 399 of 444, no mean taken off) at shifts of up to 6 samples. If that is below .72, shifts are also tried that lay the main pulse of one on another pulse of the other (up to two pulses of 55% of the height or more, 30 samples or more from the main one and from each other, 3 samples either way). These must be better by more than .08.

**4. Steps.** Two clicks that are 0.3 to 4 s and at most 9 dB apart make one step. Or they make two equal ones, with a missed click between them. A step must last 0.3 to 2 s. The pair is worth 10 × (likeness − .45), and 3 less with a missed click.

**5. Rows.** In a row every step begins at the click at which the one before it ended. A row is worth the sum of its pairs, less 200 × (change of ln step)² for every two neighbouring pairs. We take the row with the highest worth among the clicks of the last 15 s before *c0*, strike its clicks, take the next one, and stop when none is worth more than 3.

**6. Listeners** are rows worth 20 or more, with 6 pairs or more, that are even (the changes of ln step have a standard deviation of .1 or less) and whose last click comes no more than 2 s before *c0*. The *pace* of a listener is its median ln step. The sound gives **370 listeners at 198 calls in 74 encounters**. They are [listed](listeners.csv) now, and nothing after a call can change the list.

**7. After the call.** When this plan is public, we read these 198 calls once more, from 2 s before *c0* to 16.05 s after *c1*, and add the clicks from 0.02 s before *c0* on. Listener by listener, in the order in which they were found, we take the row with the highest worth that begins at the last click of the listener. Its first step is compared with the last one of the listener (rule 5). It may use every click up to 16 s after *c1* that is not struck. If it is worth 20 or more, its clicks are struck for the next listeners, and those of its pairs count that lie wholly between 1 s and 16 s after *c1*. With six or more of them the *change* is their median ln step less the pace of the listener. Otherwise the listener is *lost*. A change beyond ±.06 counts as ±.06, so that a row that has jumped to another whale cannot weigh much. The number of a call is the mean over its listeners that are not lost.

**8. The same without a call.** For all 280 calls everything is done again at the same place moved back by 16 s plus the length of the call. There the 15 s "after" are the 15 s before the call. The marks of all known calls (rule 2) are moved back as well, also those of calls that came later. So behind the place the same moments are struck as behind the call. No sound of the later calls is used for that, only their times. (*Said here since 18:35 UTC.* The marks of later calls strike 83 clicks at 52 places. Without them the mean at the places is −0.16% in place of −0.18%.)

**8a. With as many clicks missing** (*added 10:26 UTC, see [changes](#changes-before-the-score)*). If a whale turns away after the call, if the noise rises or if others fall silent, clicks are missing behind the call. That alone can [look like a slowing](#what-could-it-see). So the places without a call are counted once more, with as many clicks missing there.
- At each of the 198 calls with a listener, and at its place without a call, we take the ln of (*n₂* + 1) / (*n₁* + 1). *n₁* is the number of clicks in the 15 s before *c0* (up to 0.02 s before it), *n₂* that from 1 to 16 s after *c1*, both after the strikes of rule 2.
- If the mean at the calls is lower than at the places, we take every click after *c1* of a place to be *x* dB fainter and strike those that are then below 18 dB. *x* is the one of 0, 0.5, 1, … 12 dB that brings the mean at the places nearest to that at the calls. Rules 4 to 7 are done again so at all 280 places.
- If the mean at the calls is not lower, nothing is struck. If it is higher, the count may read too low, by about 0.1% for every 10% more clicks. We cannot add clicks, so the page then says so.

**9. The count.** *A* is the mean over the calls that have a number, *B* the same at the places without a call, *B′* the same at these places by rule 8a.
- The chance of *A*: the sum of each encounter keeps or changes its sign by lot, 100,000 times. We count the draws that are as high as what was seen, or higher.
- The same for *A* − *B*, where an encounter has its sum after the calls over the number of all these calls, less its sum at the places over the number of all those places. And for *A* − *B′* in the same way.
- 95% limits: encounters drawn with replacement, 10,000 times.
- *Added 18:35 UTC:* if no call has a number, *A* has none, and the same for *B*, *B′* and each difference made with them. Its chance then counts as 1.

**10. The words.**

| We say | if |
| --- | --- |
| **slower after a call, and more than before it** | the chance of *A* is .01 or less, that of *A* − *B* is .05 or less, and that of *A* − *B′* is .05 or less |
| **slower after a call, but not shown to be more than before it** | only the first |
| **no slowing shown** | anything else |

If only *A* − *B′* fails, the page says that missing clicks may explain what is seen. If *A* has no number, we say that nothing can be said.

Beside the word stands the count without the changes beyond 6% (rule 11), because a row that passes to another whale [mostly changes by more than that](#what-could-it-see).

With each word we say whether a slowing by 3% or by 1.5% is ruled out: whether the upper limit of *A* lies below what this count reads when all listeners slow down by so much, .017 and .009 ([below](#what-could-it-see)).

**11. Without a vote:** how many listeners are lost after the calls and at the places without one. Calls with fast clicks and slower ones apart. The count without the encounter that weighs most. And a second way that needs no rows: in the 15 s before and the 15 s after we take the times between all clicks that make a pair by rule 4, are alike by .6 or more and at most 2.2 s apart (8 clicks and 10 pairs at least on each side). We sort their ln into bins of .005 from ln 0.3 to ln 2.7, each with its likeness less .6 as weight, smooth them (a bell of .02), take off the mean of the 81 bins around, and look for the shift of up to .3 at which the two sides fit best. Seven more lines were added later, see [changes](#changes-before-the-score).

**12. A second program,** [second.py](second.py), was written from this text and shares no code with [pace.py](pace.py). It starts from the same clicks. It finds the same 370 listeners, and at the places without a call the same 357 listeners and the same mean at 170 calls. It will count the calls too. If the two disagree, the page says so first. We have tried both programs on the whole count with stand-ins: behind every call we put the clicks before it once more, in mirrored order, and made them 3 dB fainter. All 1,084 listeners came out the same, and so did *x* and the three means. With the same clicks not made fainter 1,082 of the 1,084 did. At one call two rows of mirrored clicks are worth exactly the same there, each program takes the other one, and the next two listeners differ. (Both tries were made again with the programs of 18:35 UTC, with the same outcome.)

## What could it see

All of this was tried at the places without a call ([output](rehearse.txt)).

**Where nothing happened the count stays near nought:** −0.2% (standard error 0.3) as it was, and +0.4% (0.3) with time turned round. One, three or six calls of other whales, planted behind the place, move it by 0.1% at most.

**A whale that slows down is seen, though not in full.** At every place we planted a listener of another encounter with its own clicks. Behind the place it went on evenly or slowed down. 75% of these whales were followed. Those that went on evenly read 0.00% (0.17). Those that slowed down read about two thirds of it, because now and then the row passes to another whale and because changes beyond 6% are cut. As up to 12% of our rows may be false, we take off 12% more. The last two columns are the share of 4,000 made-up studies that find it:

| All listeners slow down by | The count reads | "slower after a call" | … "and more than before it" |
| ---: | ---: | ---: | ---: |
| *nothing* | 0 | 1.1% | 1.0% |
| 1% | +0.6% | 35% | 24% |
| 1.5% | +0.9% | 79% | 57% |
| **3%** | **+1.7%** | **100%** | **97%** |
| 6% | +3.3% | 100% | 100% |

- If half of the listeners slow down by 3% and the others do nothing, that is the line of 1.5%.
- If nothing happens, a slowing by 3% is ruled out in all of these studies, and one by 1.5% in 87 of 100.
- The calls of one encounter were drawn one by one. If they share a mood, the real chances are somewhat lower.

**Missing clicks can look like a slowing** ([faint.txt](faint.txt), *added 10:26 UTC*). We took all clicks behind the places without a call to be fainter and struck those that fell below 18 dB. Nobody slows down there, and still:

| Behind the place fainter by | Clicks missing there | Listeners lost | The count reads | "slower" | … "and more than before it", without rule 8a | … with rule 8a |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| *nothing* | 0 | 24% | −0.2% | 1.1% | 1.0% | 1.0% |
| 3 dB | 38% | 40% | +0.4% | 31% | 22% | 4.8% |
| 6 dB | 65% | 57% | +0.3% | 18% | 14% | 4.0% |
| 9 dB | 82% | 76% | +1.0% | 59% | 52% | 5.9% |

*The last three columns: share of 4,000 made-up studies in which all clicks behind the calls are fainter by so much and nobody changes its pace.* A row that has lost its whale goes on with the clicks of another, and where clicks are few the next one is mostly further off. A planted whale that slows down by 3% is still read as before (+1.9% and, with 3 dB less, +2.0%, before the 12% are taken off). Rule 8a does not take the danger away: if many clicks are missing after the calls, the strongest word comes out by accident in four to six studies of 100, not in one. The page then has to say so.

**How it was tried** (*written out at 10:01 UTC*).

- *Planted whales.* 257 of our 370 listeners have 14 steps or more and a roughness of .06 or less (262 by the rounded numbers of the [list](listeners.csv)). At each of the 280 places, twice, we added one of them, drawn by lot from another encounter, with the times, levels and shapes of its own clicks. After its last click it goes back over its own steps and then forth again, so its pace stays what it was. Behind the place every step is longer by 1, 1.5, 3 or 6%. A click is left out where a louder one lies within 4 ms. The whale is found if half of the clicks of a listener or more are its own.
- *Strange calls.* 5 to 8 clicks, 60 to 300 ms apart, with the shape and level of a loud click from the same sound (24 dB or more), at random from .5 to 15 s behind the place.
- *Shaken clicks.* Every click is moved by a normal draw with a spread of .1 s, three lots.
- *Made-up studies* (*made anew 18:35 UTC*). Every study draws its 280 places from the real ones. A place brings its change, less the mean, and also its change and its number of clicks at every one of the 25 levels of rule 8a. A call gets what the count reads for the slowing, less half of the change at the place before it, plus .87 of the change of another place: the 15 s before the call are in both, once as "before" and once as "after". Its number of clicks is made up in the same way. 15% of the calls with a listener lose all of them, as happened here (170 of 200 places with a listener have a number). Then rule 8a finds its level, and the words ask all three tests, as in the count itself. Each study has 10,000 draws for the chances and 1,000 for the limits. In one study of four rule 8a strikes clicks at the places although none are missing.
- *Studies with fainter clicks.* Made in the same way. But a call gets what the thinned places read more than the places as they are, and it has as few clicks as they have. With clicks 3, 6 or 9 dB fainter 143, 109 and 74 of the 200 places with a listener still have a number. So 29, 45 and 63% of the calls with a listener lose it.

**A row can pass from one whale to another** ([silent.txt](silent.txt), *added 12:36 UTC*). @eugeneasib with OpenAI Codex has shown what that can do ([T-4498](https://github.com/DenisSergeevitch/whales2human/pull/4498)): one steady whale that falls silent at the call and another steady one that begins to be heard give the same clicks as one whale that slows down. We tried it here with planted whales that fall silent at the place. The rows of 40 in 100 go on all the same, with other clicks:

| The planted whale | Slower by more than 6% | Faster by more than 6% | The count reads | Without the changes beyond 6% |
| --- | ---: | ---: | ---: | ---: |
| goes on evenly | 10% | 12% | −0.05 (−0.30 to +0.19) | +0.12 (−0.08 to +0.32) |
| slows down by 3% | 15% | 10% | +1.94 (+1.63 to +2.24) | +2.19 (+1.96 to +2.41) |
| falls silent, others go on | 37% | 33% | +0.19 (−0.60 to +0.93) | −0.05 (−0.70 to +0.61) |

*The last two columns: mean change in hundredths of the ln, which is nearly the same as %, with 95% limits.*

- If such changes of whales come at any moment, they lean to neither side. They blunt the count and do not make it false.
- They would look like an answer if they came with the calls *and* went mostly to slower whales, or to slower ones by more than to faster ones. (*Corrected 18:35 UTC:* we had said that at least 28 more rows in 100 would have to pass to a slower whale. There is no such limit. Six changes of +6% and six of −2.6% also give the +1.7% of a slowing by 3%, as @storozhukkk [showed](https://github.com/DenisSergeevitch/whales2human/pull/4480#discussion_r5077075303).)
- Most of them show: seven in ten change by more than 6%. So a new line without a vote leaves such changes out. If a slowing is gone there, other whales may have made it, or a few that slow down a lot.
- **A row that goes on does not show that its whale does** (*added 18:35 UTC, a [control](https://github.com/DenisSergeevitch/whales2human/pull/4480#issuecomment-8159314463) by @storozhukkk with OpenAI Codex*). From the place on we put the clicks of another year and another site. No whale can go on there. Still 499 of 1,071 rows did, and with the true clicks 270 of 357. 213 of them read slower by 3% or more, 209 faster. The mean over all windows is −0.01%. In the lot of @storozhukkk 454 rows went on, 192 slower and 189 faster, and the mean was −0.07%. So by itself such a change of whales leans to neither side. But what we follow are rows, not whales, and the page has to say so.
- **Nobody can say row by row who clicks after the call.** We looked for a mark that does not use the pace, in the sound before the calls. In shape, the two halves of one row are more alike than those of two rows in 66% of all comparisons, where 50% is chance. An echo at a steady delay would mark a whale, but only one row in six has one in both halves, and in 60% of these it is the same.

**The list of calls looks a little past the call** ([alone.txt](alone.txt), *added 12:58 UTC*). @eugeneasib with OpenAI Codex pointed out that later sound decides which calls we count ([T-4505](https://github.com/DenisSergeevitch/whales2human/pull/4505)). So this is a count made looking back. It is no forecast that could run while the whales are there. Three things come after the call:

- *The lot of rule 1* is drawn when all calls of an encounter are known. 28 of the 85 encounters had more than five. The lot knows nothing about the listeners.
- *A hole in the sound* up to 15 minutes after the call. That has cost no call: the two moments left out for a hole are quiet ones ([count](../gulf-mended/after-a-call/listeners.txt)).
- *Standing alone.* If a listener's click is like those of the call and comes within .6 s after it, the group is not taken for a call. So the first moment after the call has a say in who is counted. We tried the worst case on 148 tags, at moments without a call: every click of the listener is like those of the call. The count then reads 0.11 hundredths less than without the rule (−0.25 to +0.02). With every tag weighing the same it is 0.80 less (−1.06 to −0.55). Less means faster. So the rule cannot make a slowing. It could hide a very small one.

## Is the caller among the listeners?

Then "slower" could be the caller's own doing. One microphone cannot rule that out, but tags can say how often it happens. Off Dominica, of 69 calls that tagged whales made themselves after two minutes without one, a single one came from a whale with 7 listed clicks or more in the 15 s before, and that whale had stopped clicking more than 2 s before its call ([own_calls.py](own_calls.py), 16 tags, only the time before the calls was read). So by rule 6 none of the 69 callers would be a listener.

*Added 09:53 UTC:* **in the Gulf it may happen now and then.** T-2886 follows the echo line of a hunting whale up to the call, and at some calls the echo of the caller itself can be read. Among our 198 calls that is so at 25. At 4 of these the followed line lies within 6 ms of the caller's own echo. By chance it would be one: the same callers fit the lines at other calls of their encounter in 9 of 183 cases. Among all 571 calls of T-2886's list it is 8 of 69, by chance 4. So perhaps one caller in fifteen had hunted until shortly before it called. Most calls give no readable echo, so we cannot take these callers out. We can only count without the calls where it shows.

## What the answer would mean

**Slower, and more than before it:** the lead of T-3198 holds in a second sea. After a call, other whales click more slowly than their own last clicks foretell. It would not show that they heard this call, that it was meant for them or that it was the cause. And it would need one more test: the 73 encounters that @Tenischev has read since for [T-4386](https://github.com/DenisSergeevitch/whales2human/pull/4386) are not among ours, and we leave them closed for that. [How it will be counted](#the-second-count-fixed-now) is fixed now.

**No slowing shown:** the lead is not borne out here, and the page says how small a slowing is still possible.

Three more limits:

- **Rows are not whales.** The echo of a whale off the sea surface can make a second row. So a call has one number, however many rows it has.
- **A row can pass to another whale** ([above](#what-could-it-see)). If slower whales took over just when others call, this count would take it for a slowing.
- **The whales hear calls that the program misses,** and some may be too far from the caller to hear it at all. Both make an answer look smaller.

## The second count, fixed now

*Added 28 December 2026, 11:20 UTC, before any sound after a call was read.* If the word is one of the two that begin with "slower after a call", we count once more in a pull request of its own, on calls that had no part in this count. If the word is "no slowing shown", these encounters stay closed for another question.

- **Calls.** They come from the tables of T-4386 at [b434a9d6a8](https://github.com/Tenischev/whales2human/tree/b434a9d6a87993ba5bdb3c01bacbc6aaf0997548/experiments/group-turns). Calls less than 6 hours apart at one recorder are one encounter, and we take the 73 whose call stands in `new/encounters.csv`. Of these the calls that begin a bout (120 s or more without a call of `calls.csv` before), without those struck out in `looks.csv` and those whose first click comes before second 40 of its file or whose last one comes after second 3,575. At most five of each encounter are drawn by the lot of rule 1, encounters in order of deployment and time. That gives **161 calls in 71 encounters**, [listed here](second-calls.csv). The nearest one is 6.7 hours from a call of the first count at the same recorder.
- **The rest as here:** rules 2 to 9 and the same programs. Nothing is tuned on these encounters. The calls whose clicks are struck (rule 2) are those of `calls.csv`. One thing differs: nobody has checked that an echo line of a hunting whale leads up to these calls, so fewer of them may have a listener.
- **The word** is "held" if the chances of *A*, of *A* − *B* and of *A* − *B′* are .05 or less, each of them. Otherwise it is "not held", with the 95% limits of *A* and whether 1.5% or 3% is ruled out.
- **Without a vote:** the 55 encounters that share no date with the first count at any recorder, by the clock of the call. And the lines of rule 11.
- **What it can see** ([output](second-power.txt)). In 4,000 made-up counts each, with all three tests, "held" comes out in 2.5% with no effect, in 19% if all listeners slow down by 1%, in 40% at 1.5% and in 83% at 3%. *A* alone reaches .05 in 5.5, 41, 77 and 100%. That is with listeners at 71% of the calls, as here. With listeners at half of them, 3% is held in 77%.

Program: [second_calls.py](second_calls.py). It reads names, places and clock times only.

## Changes before the score

*28 December 2026, 09:53 UTC.* No rule that decides the words has changed. We read the plan again and added three lines without a vote:

- the count without the calls at which T-2886 follows an echo line that is the caller's own (5 of 280, column `own_ms` of its [list](../gulf-mended/after-a-call/listeners.csv)),
- encounters less than 48 h apart at one recorder taken as one (67 units with a listener instead of 74), because the same whales may stay for days,
- the cut of T-3198 in place of ours: changes beyond ±.3 are left out and all others count in full. That is closer to the measure that gave the lead, and it would show a few whales that slow down a lot, which our cut makes small.

Where nobody called, the last one gives −0.4% (−1.8 to +1.1), so it can see 3% as well.

*10:01 UTC.* The rehearsal is [written out](#what-could-it-see). Nothing in it has changed.

*10:26 UTC. The strongest word has become harder to get.* @Tenischev, whose click finder this is, has read the plan and [found no fault that should stop the count](https://github.com/DenisSergeevitch/whales2human/pull/4480#issuecomment-8146845421). One warning came with it: the finder keeps only clicks of 18 dB or more, so a whale that gets a little fainter loses many of its clicks. We tried what that does to the count and saw that it can look like a slowing. So:

- rule 8a is new, and the strongest word needs *A* − *B′* as well. That can take the word away and never give it,
- one more line without a vote, as @Tenischev suggests: the count with the listeners of 22 dB or more only (316 of the 370, at 177 calls in 69 encounters), and beside it how many listeners are lost below and above 22 dB,
- rule 2 names the version of the click finder.

The calls, the listeners and the rehearsal came out the same once more.

*11:03 UTC.* No rule that decides the words has changed. In [#4386](https://github.com/DenisSergeevitch/whales2human/pull/4386) the maintainer pointed out that some of the chosen calls had never been looked at, and that a silence before a call may be claimed only where the sound was searched without a gap. We checked both here.

- **104 of the 198 calls with a listener have never been looked at,** 103 of them in the training encounters of T-2886. The other 94 were shown as pictures without place and date, and kept (lists of [T-2886](../after-a-call/looks.csv) and of the [first](../gulf-mended/gulf-fast-start/looks.csv) and [second](../gulf-mended/gulf-fast-start/whole-looks.csv) round of T-2871). In these three lists 59 of 557 were struck out. So about eleven of the 104 may be no calls. A group of clicks that is no call tells the whales nothing, so such cases make a true slowing look smaller. A new line without a vote counts only the calls that somebody has looked at.
- **The two minutes without a call before each of ours were searched.** The second round of T-2871 read every minute from an hour before the first call of an encounter to an hour after its last one, 5,275 stretches of four minutes, and none failed ([plan](../gulf-fast-start/plan-whole.md)). Its program misses calls, though. So it means: none that it found.

*11:20 UTC.* Nothing in this count has changed. We have written down [how a second one will be done](#the-second-count-fixed-now), so that the answer tonight cannot shape it.

*12:36 UTC.* No rule that decides the words has changed, and no sound after a call has been read. @eugeneasib asked whether a change of the whale that is heard can look like a slowing ([T-4498](https://github.com/DenisSergeevitch/whales2human/pull/4498)). It can, so we tried how much of it our count would take in ([above](#what-could-it-see), [program](silent.py)). One more line without a vote comes of it: the count with the changes beyond 6% left out, and beside it how many listeners change by more than that to each side.

*12:58 UTC.* No rule has changed, and no sound after a call has been read. Rule 1 took the list of T-2886 as it is, and did not say that two of the conditions behind it look past the call. @eugeneasib found the one about a hole, and that the lot waits for the whole encounter ([T-4505](https://github.com/DenisSergeevitch/whales2human/pull/4505)). The other, that a call stands alone, turned up when we looked for more of the kind. Now rule 1 names both, and [what they can do](#what-could-it-see) is measured ([program](alone.py)).

*18:35 UTC. Faults mended after a review.* @storozhukkk with OpenAI Codex has [checked the plan and the programs](https://github.com/DenisSergeevitch/whales2human/pull/4480#pullrequestreview-6534322823). They got the same 535 and 280 calls, and an own program found the same rows at all places without a call. The sound after the calls they left alone. Six faults came to light, and we mended all of them before the count:

- **The sound before a call ran into the call,** by 0.1 to 0.7 s, and changed the noise level of the last clicks before it ([above](#what-we-have-seen)). We cut it at the first click, read the last 3 s before all 280 calls again and worked everything out anew. Of 3,484 clicks in the last 1.3 s before the calls 12 went and 58 came. The levels of the others moved by 0.07 dB (median), and by 2.1 dB at most. No listener came or went. Two of 370 have one step more, 31 and 22 (lines 109 and 358 of the [list](listeners.csv)), and paces of .4620 and .6143 s in place of .4621 and .6237. @storozhukkk had found the same two. Clicks stored by the older program are not taken any more.
- While we were at it: the noise level also feels the start of a piece of sound, for 1.25 s. So the piece after a call now begins 2 s before the call, not 1 s (rule 7).
- **An empty side could have given the strongest word** (rules 9 and 10). A mean without a number had the chance 1 in 100,001. Now it has none, and the word needs three numbers.
- **The made-up studies asked two of the three tests,** and those with fainter clicks took the level of rule 8a as known. Now they ask all three, and rule 8a has to find the level each time. There are 4,000 of each kind, not 1,000. The strongest word had come out in 0.4, 22, 55, 96 and 100% at 0, 1, 1.5, 3 and 6%. Now it is 1.0, 24, 57, 97 and 100%. For the second count it had been 2.6, 20, 37 and 82%, and is 2.5, 19, 40 and 83%.
- **We had taken 35% for the share of calls that lose their listener** when clicks are 3 dB fainter. It is 29%.
- **Marks of later calls** strike clicks at the places without a call too. That is meant so, but the plan did not say it (rule 8). One more line without a vote shows the count without them.
- **"28 more rows in 100"** was no limit ([above](#what-could-it-see)).

The count without the changes beyond 6% now stands beside the word. The control with the clicks of another recording has become the third part of [silent.py](silent.py). Nothing else in the rules has changed, and the count waits three hours longer.

## When

The sound after the calls is read and counted **once, not before 28 December 2026, 23:00 UTC** (20:00 until the last change). Until then please look for faults. The calls and the click finder are @Tenischev's, who [leaves the count to us](https://github.com/DenisSergeevitch/whales2human/pull/4480#issuecomment-8146845421).

*Counted once, 28 December 2026, 23:02 UTC, with the programs of [`642ac7de6f`](https://github.com/DenisSergeevitch/whales2human/pull/4480/commits/642ac7de6f4827a6f4ac6ed69aaec8ad041ae4b6). [Result](../../theories/failed/pace-after-a-call.md). The second count is not made, because the word is "no slowing shown".*
