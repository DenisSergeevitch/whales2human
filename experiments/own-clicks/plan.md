# Plan: does a rapid call end as W01 says when we hear its caller alone?

26 December 2026, 03:31 UTC · @Tenischev with Claude Code (Claude Opus 5.6) · written before any sound of the test was read for this question

## The question

[W01](../../discoveries/closing.md) says: when a rapid call of a sperm whale reaches its first gap of a tenth of a second, at most two more clicks follow. It was right in 154 of 162 calls off the Caribbean islands and in 268 of 285 in the Pacific. But all these calls had been cut out by people or programs, click by click. So the page itself leaves two doors open: the cut could make the ending, and "whether the forecast counts the caller's own clicks stays open".

[T03](../../theories/current/endings.md) asks for the test that closes them: take W01 unchanged, take new sound that goes on after the supposed end, let a second reader check, show the range where a click cannot be assigned, compare with calls at the same click number, time and pace. **This is that test, in raw sound from two seas.**

@Tenischev set the goal and gave the tool: whoever accounts for the echoes should read the pattern better. A microphone near the ground hears every click again a moment later by way of the ground. What follows a click there is the same for all clicks that come from one place ([T-2975](https://github.com/DenisSergeevitch/whales2human/pull/2975)). So the ground can say which clicks belong together, and where a call goes on.

**Before us.** @meowfield tried W01 on raw sound and could not decide, because with one microphone the calls of several whales run together ([T-1564](../../theories/current/blind-audio-w01.md)). @ponikarovskii counted it in the Gulf on every click that was found: 15 of 31 right ([T-1765](../../theories/current/gulf-codas.md)). Others looked at the sound of 16 endings ([T-2698](../../theories/current/ending-sound.md)), listened past 18 endings ([#619](https://github.com/DenisSergeevitch/whales2human/pull/619)), and asked by the pulses of the head whether the last clicks are the caller's own ([closing-voice](../../theories/current/closing-voice.md)): in 26 of 30 cases a companion had the same pulses. Nobody has followed one caller through the raw sound to the end of its call.

## The sound, and what we have seen of it

| | Gulf of Mexico | Pacific Islands |
| --- | --- | --- |
| Archive | [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), 2018 to 2021, 197 kHz | [SPIPAN](../../SOURCES.md#spipan-pacific-islands-seabed-recordings), 200 kHz |
| **Practice.** All rules and numbers were chosen on it | dep01_s6: 31 stretches | phr_a_04, Pearl and Hermes Reef 2011: 135 stretches |
| **The test** | 1,081 stretches of 17 recorders, 120 encounters | 803 stretches of 20 recorders, 100 encounters |

A stretch is four minutes. The Gulf list is every stretch in which our finder had met a call ([gulf-mended](https://github.com/Tenischev/whales2human/tree/gulf-mended/experiments/gulf-mended)), the Pacific list every stretch with a call in [T-3086](https://github.com/DenisSergeevitch/whales2human/pull/3086). Both are in [test.csv](test.csv), the practice in [practice.csv](practice.csv). An encounter is a run of stretches of one recorder less than six hours apart. The calls off American Samoa stay unread for a later test. [recordings.csv](recordings.csv) has size, MD5 and SHA-256 of all 603 recordings.

**The recordings are not new to us, the endings are.** The finder behind the lists stops at nine clicks, and W01 only begins to count at click nine. So the lists do not show how a call goes on. On 25 December, about 20:50 UTC, we counted W01's first gap in them, and we know this much of the test recorders: in the Gulf 50 calls of nine clicks pass the opening of W01 and 6 of them have a gap of 100 ms at click nine, in the Pacific 55 and 29.

## How one caller is followed

[ear.py](ear.py) does it, [listen.py](listen.py) feeds it with the sound. **It knows no rule about rhythm beyond its first step, and nothing of how a call ends.**

1. **Arrivals.** The sound is thinned to about 50,000 samples a second and cleared of everything below 2.5 kHz. An arrival is the loudest place within 4 ms, 12 dB or more over the noise of the second before and after it.
2. **A row to start from.** Five or more arrivals, 15 to 120 ms apart, each like the next (.6 or more), as loud (within 5 dB), at a steady pace (neighbouring gaps differ by a factor of 1.6 at most, the middle gap is 20 to 100 ms). The best row comes first, and an arrival belongs to one row only.
3. **Whose click is it?** Each arrival gets odds from five signs:
   - how like it is to the five own clicks next in time, from .4 ms before the peak to 4.4 ms after it;
   - how much fainter or louder it is than the own clicks beside it;
   - how like it is to another whale around (an arrival within 1.5 s and 6 dB that is less than .6 like the caller);
   - whether it lies where the echo of an own click off the surface comes;
   - **the ground's word:** what follows the own clicks from 2.4 to 20 ms has to follow this one too. We take the middle of the five loudest among the nine own clicks next in time. Where that lets expect 5 dB or more, we count how many dB are missing (12 at most).
4. **On and on.** Within the call every arrival with odds of −1 and more is an own click. Beyond both ends we walk on click by click: the first arrival within .6 s with odds of 1 and more is the next one. No such arrival, and the call has ended. All this is repeated until nothing changes, six times at most.
5. **A second look at the holes** ([holes.py](holes.py)), for rows of nine clicks and more and 20 dB and more. A hole is a gap 1.6 times as wide or more as the pace before it and as the pace after it, so the call comes back to a quick pace. (The pace is the lower middle one of the four gaps on that side, and there have to be at least two.) The pace asks for clicks in it, at equal distances. We lay the nine own clicks nearest in time over the sound (matched filters, .4 ms before to 2.6 ms after the peak; likeness with the third best) and take the best likeness within 15 in 100 of the pace around each of these places, and around the places halfway between them. If the first are better by .10 or more on average, the clicks are put in. If not, the hole stays.

The weights of the signs come from 400 made-up calls (see below) on practice sound. They stand in ear.py with every other number. A new fit on made-up calls beside real ones read no better, so we kept them. A second set of weights, **by the voice alone**, leaves out the ground's word. The difference between the two is the test of the idea.

**Which calls count.** Those that pass the opening of W01 (nine clicks; the first eight gaps 15 ms or more, the first two 230 ms at most, the middle of the first six 30 to 60 ms, or of the six after the larger one of the first two if that is 100 ms or more), with a middle loudness of the first nine clicks of 22 dB or more over the noise. Two kinds are left out: dolphins (more sound at 25 to 60 kHz than 7 dB below that at 6 to 16 kHz, the middle of the first nine clicks) and echoes of a louder call (five clicks or more, six of ten, at one delay up to .45 s). All of this is known at click nine. The length of a call plays no part in the choice.

**When a call is open.** A click that goes unheard makes a false wide gap. [words.py](words.py) reads each call in every way in which it can be read:

- as it is;
- with a hidden click put into the first three gaps where one could hide. The gap has 60 ms or more, the click would split it in a natural way (the first part .75 to 1.8 times the gap before, the rest .75 to 2.2 times the first part), and within 4 ms of that place lies an arrival at least as loud as the fainter one of the two clicks beside the gap, less 3 dB. We try every set of these three;
- with every hole that is left filled by as many clicks as the pace asks for.

None of the 115 calls off Dominica that pass the opening of W01 has a hole. In raw sound there are many, most of all in long even rows like those of a hunting whale, where a faint click now and then goes unheard.

If W01 says the same each time, the word is sure. If not, the call is *open*, and we show the range.

**W01 is taken unchanged:** from the gap that ends at click nine on, the first gap of 100 ms or more makes the forecast. *Right:* 0, 1 or 2 more clicks. *Wrong:* more. *No forecast:* the call ends without such a gap.

**The same calls in four more ways:** every click that is heard, as one would without this work; every click but the copies (none within 20 ms after one that is 3 dB louder, none where the surface echo comes); own clicks by the voice alone; and the second reader.

## How often does the reader misread?

[made_up.py](made_up.py) lays 1,200 made-up calls into the test sound of each sea, each within 1.5 s of a real call, where other whales call too. We know their true ends. There are 400 of each kind:

- **in Dominica's order.** The times of the clicks are those of one of the 115 calls off Dominica that pass the opening of W01;
- **in an order drawn by lot.** The same, but the gaps after click nine are shuffled, so that the first wide gap foretells nothing;
- **going on.** A call with a forecast, but instead of ending it goes on for 3 to 8 clicks, each gap .8 to 1.6 times the first wide one.

The clicks are real ones of one practice call each, in their order, with that call's own last two at the end, because the last clicks of a real call sound a little different. The way in which the call swells and fades is that of a real one too ([donors.csv](donors.csv), [contours.csv](contours.csv)). Each has a copy off the ground and an echo off the surface.

This gives a table of misreadings: how many of the truly right, truly wrong and truly silent calls are read as each of the three. **We take this misreading out of the real count.** We look for the true numbers which, sent through that table, come nearest to what was read (least squares, none below zero; the idea is from [Rogan and Gladen 1978](https://doi.org/10.1093/oxfordjournals.aje.a112510)). For this table we take the calls in Dominica's order and those that go on. In the calls drawn by lot the pace often comes back after the wide gap, which it never does off Dominica. They serve for rule 1. The limits come from 2,000 draws in which whole encounters and made-up calls are drawn again.

## What could fool us

| What else could make W01 look good or bad | What we do about it |
| --- | --- |
| **The reader stops at wide gaps by itself.** Then every first gap of 100 ms would look like an ending | It has no rule about gaps except that .6 s of nothing end a call. And we let it read made-up calls whose first wide gap foretells nothing. What it finds there it could find in real calls too, so rule 1 has to beat it |
| **The call fades** and its last clicks cannot be heard | The made-up calls fade as loud real calls do. Nobody can say more about a real call that ends below the noise |
| **A strange click after the end** makes a call without a wide gap look like a right forecast with nothing left | The made-up calls without a wide gap show how often. They lie beside real calls, where the strangers are |
| **Two whales side by side** share the ground's echo | Then the voice alone has to tell them apart. Made-up calls that come from the place of a real caller would be needed to measure this, and we do not have them |
| **A real call that comes back to a quick pace** after its wide gap. W01 would be wrong, but we would take the gap for a hole | The second look puts clicks in only where the sound shows them. What is left is open, and we show the share of right forecasts if W01 were wrong in every open call that can be read so |
| **Many calls are short anyway** | The comparison with calls that had not slowed at the same click |

## A second reader, and the eye

- [second.py](second.py) works in another way. It is told when the first nine clicks came, and nothing else. It lays the last nine clicks over the sound one by one (matched filters, .4 ms before to 2.6 ms after the peak). The next click is the first place 22 to 600 ms later that is .76 like at least three of them and lies within −12 and +8 dB of the last three. It skips places where an echo off the surface would come (a delay that four of the first nine share). It has its own table of misreadings.
- [look.py](look.py) draws calls by lot, with only the first nine clicks marked. In each sea: 10 read as right, 10 read as wrong, 10 that end at another click once the ground's word is left out, and 4 made-up ones, all shuffled. Claude writes down where the whale clicks on before the key is opened, and how sure it is.

## The rules

1. **Does the first wide gap tell more than counting?** This is the heart of W01. For every forecast we take up to three calls of the same encounter that had not slowed at that click, with the same time since the first click (within 100 ms) and pace (within 10 ms), the nearest first (difference in time and four times the difference in pace), and see how many of them end within two clicks. All this is as in [closing.py](../closing.py). A hunting whale clicks in long even rows. They would lose this comparison and tell nothing about calls. So rows of more than 25 clicks, the most in any of the 115 calls off Dominica, do not serve as comparison, which can only make the rule harder to pass. Every forecast counts as it was read, also the open ones, so no choice of ours can help W01. The same comparison is made with the made-up calls in an order drawn by lot. *Held:* the forecasts are right more often than these calls let expect, and by more than in the made-up calls drawn by lot, both with a lower 95% limit above zero, for both readers. *Not held:* for neither reader. *Undecided:* for one only.
2. **Is W01 as good here as it was published?** Here only sure words count, with the misreading taken out. *Held:* the share of right forecasts is .80 or more with a lower limit of .70 or more. *Fails:* its upper limit lies below .80. Either has to be true for both readers. All else is *undecided*. There is no verdict if a reader cannot tell: of the truly right made-up forecasts it must read at least 50 in 100 more as right than of the truly wrong ones.

Rules 1 and 2 are asked twice, **in the Gulf and at the Pacific recorders**. That makes four verdicts. A sea needs at least 30 sure forecasts in 8 encounters. If the eye gives the other word in more than one of four of the calls it is sure of, both verdicts there are undecided. All limits come from drawing whole encounters again.

3. **Does the ground help to find the end?** In the made-up calls of both seas together, is the last click that can be heard also the last one read? *Held:* more often with the ground's word than by the voice alone, lower limit of the difference above zero. The ground's echo of these calls is our own work. So we also show, without a verdict, what happens in the real calls that end at another click once the ground's word is left out: with which of the two readings the second reader ends, and with which the eye.

We will also show: every call in one table, the count without the encounter that has most forecasts, each encounter counted alike, each recorder by itself, the range with the open calls, and what is left of W01 if one takes every click that is heard.

## What practice says, so what we expect

All numbers here come from the two practice recorders on which the rules were chosen. They prove nothing.

| On practice ([output](practice/count.txt), [made-up calls](practice/made-up.txt), [every call](practice/calls.csv)) | Gulf, dep01_s6 | Pacific, phr_a_04 |
| --- | --- | --- |
| Calls that pass the opening of W01 | 120 in 7 encounters | 449 in 5 encounters |
| **Every click that is heard:** calls in which W01 can start at all | 1 | 55 |
| Every click but the copies: the same | 9 | 129 |
| **The caller's clicks:** W01 right, wrong, no forecast, open | 12, 1, 94, 13 | 131, 25, 257, 36 |
| The second reader: the same | 21, 1, 93, 5 | 107, 21, 271, 50 |
| Rule 1: forecasts that are right, and how many the calls that had not slowed let expect | 16 of 17, 12.7 | 92 of 120, 52.2 |
| The same for the second reader | too few to compare | 74 of 111, 56.5 |
| Rule 2: share of right forecasts, misreading taken out | .97 (.59 to 1.00) | .83 (.37 to .97) |
| The same for the second reader | 1.00 (.00 to 1.00) | 1.00 (.66 to 1.00) |
| Rule 3: last click found in 100 made-up calls, with the ground's word and by the voice alone | 70 and 59 | 52 and 50 |

- **The clicks as they are heard are of no use to W01.** In 119 of 120 Gulf calls the echoes come so soon after the clicks that it cannot even start.
- **The ground helps.** In both seas together it brings 7 of 100 last clicks (3.8 to 10.3, 513 made-up calls).
- **The reader can tell.** It reads 95 (Gulf) and 100 (Pacific) of 100 truly right made-up forecasts as right, and 11 and 11 of 100 wrong ones.
- **At the reef it depends on the day.** 78 of 80 sure forecasts are right on 6 July 2011, but 50 of 71 on 18 June.
- **Holes are often real.** Of the 369 holes in these calls the second look fills about half. Before we had it, 19 of the 44 calls at the reef that seemed to break W01 were rows with holes.

**What we expect.** Rule 3 should hold, and rule 1 at the Pacific recorders. In the Gulf only one call in nine gives a forecast, so there may be too few calls to compare with. About rule 2 we do not know. On 18 June 2011 the whales at Pearl and Hermes Reef often used another kind of call: four or five quick clicks, a wider gap, then a steady row at 75 to 100 ms. Such a call passes the opening of W01, but its first gap of 100 ms says little about its end. How common these calls are at the other recorders we have not seen.

## Commands

```sh
S=sperm-whale-dialogues.csv   # S01 of SOURCES.md
python3 listen.py test.csv KEEP 4                                  # about 80 minutes, reads 0.5 TB of recordings in pieces
python3 donors.py KEEP
python3 made_up.py read gulf test.csv $S KEEP 0 400 4 made-gulf.csv
python3 made_up.py read pacific test.csv $S KEEP 0 400 4 made-pacific.csv
python3 made_up.py made-gulf.csv made-pacific.csv > made-up.txt
python3 count.py collect KEEP test.csv calls.csv others.csv
python3 count.py calls.csv others.csv made-gulf.csv made-pacific.csv > count.txt
python3 look.py draw calls.csv others.csv test.csv $S KEEP          # then looks.csv is written by eye
python3 look.py count calls.csv others.csv KEEP > look.txt
```

The practice tables were made by the same programs from [practice.csv](practice.csv), with made-up calls number 700 to 799:

```sh
python3 listen.py practice.csv KEEP 4; python3 donors.py choose KEEP; python3 donors.py KEEP; cd practice
python3 ../count.py collect ../KEEP ../practice.csv calls.csv others.csv
python3 ../made_up.py read gulf ../practice.csv ../$S ../KEEP 700 800 4 made-gulf.csv
python3 ../made_up.py read pacific ../practice.csv ../$S ../KEEP 700 800 4 made-pacific.csv
```

## Added at 03:42 UTC, before any call of the test was counted or looked at: a fourth rule

The test sound is being read since 03:32 UTC, with the programs of the first commit ([4c320cf](https://github.com/Tenischev/whales2human/commit/4c320cf102ac52ed430f190cf173122d918e1e5c)). None of its calls has been counted or looked at. Meanwhile we asked the calls of the practice what sets the wrong forecasts apart.

W01 takes any gap of 100 ms. But in the calls off Dominica, on which it was found, this gap was a **jump**. We measure it in times of the pace just before it, the middle of the four gaps before (the mean of the two middle ones). Off Dominica it was 1.5 times that pace or more in 73 of the 74 forecasts. On practice 39 of the 169 sure forecasts come without a jump, because the call was slow already:

| Sure forecasts on practice, right ones ([output](practice/jump.txt)) | after a jump | without one |
| --- | --- | --- |
| The caller's clicks | 121 of 130 | 22 of 39 |
| The second reader | 110 of 122 | 18 of 28 |

Nearly all of those without a jump come from one day, 18 June 2011. On that day alone it is 30 of 36 against 20 of 35.

4. **Is the sign a jump, and not a length?** Among the sure forecasts of both seas together, are those after a jump (1.5 times or more) right more often than those without one? *Held:* the lower 95% limit of the difference lies above zero for both readers, and with the misreading taken out the difference is still above zero for both. *Not held:* the lower limit lies above zero for neither reader. All else is *undecided*. It takes at least 30 forecasts in 8 encounters after a jump and 15 in 5 encounters without one, for each reader. The limits come from drawing whole encounters again, 2,000 times, for the misreading the made-up calls, too.

If this rule holds, W01 can be put more sharply: a rapid call ends soon after its pace breaks, and a tenth of a second only marks the place where it does so off Dominica. If it does not hold, the other three rules stand as they are.

**The misreading.** The made-up calls so far have the times of Dominica, so they all jump. [jump.py](jump.py) lays 400 more into the test sound of each sea, as before, with the times of the 37 practice calls of up to 25 clicks that have a sure forecast without a jump. The table of misreadings now has five kinds of calls: right or wrong, after a jump or without one, and no forecast. On practice we did this with 100 calls in each sea. The caller's clicks tell right from wrong as well without a jump as after one: of 100 right ones 43 are read as right and 3 as wrong, of 100 wrong ones 4 as right and 43 as wrong. The rest is open, or has no forecast, or is not found. So the difference on practice is not made by the reader.

We will also show, without a verdict: each sea by itself, the difference within the encounters that have both kinds, the share of right ones by the size of the jump and by the pace before it, and both kinds against the calls that had not slowed.

```sh
python3 jump.py read gulf test.csv KEEP practice/calls.csv 0 400 4 slow-gulf.csv
python3 jump.py read pacific test.csv KEEP practice/calls.csv 0 400 4 slow-pacific.csv
python3 jump.py calls.csv others.csv made-gulf.csv made-pacific.csv slow-gulf.csv slow-pacific.csv > jump.txt
```

**Every call in which W01 is not right gets a reason,** the first one that fits ([reasons.py](reasons.py)). No verdict hangs on it. Wrong ones: a row of more than 25 clicks; no jump; a jump, and then the call goes on slowly; a jump, and then the quick pace comes back (the middle of the gaps after the wide one is less than 1/1.6 of it). Open ones: a hole that the sound does not settle; a click that could hide in a wide gap.

## Added at 16:09 UTC on 26 December, after the count and because of a review: the forecast at its moment

**What was wrong.** This plan says of the opening of W01 that "all of this is known at click nine". It is not, as the [review](https://github.com/DenisSergeevitch/whales2human/pull/3250#pullrequestreview-6515226953) by @DenisSergeevitch shows. [ear.py](ear.py) goes back and forth over the whole row, so later clicks help to choose the earlier ones, and [holes.py](holes.py) asks for the pace after a gap. In the call `20190810_015712` at 420.3 s (dep03_s6) a click was put into the eighth gap because the quick pace came back after it. Without that click W01 would have spoken there, with four clicks still to come, and been wrong. With it W01 speaks four clicks later, at the end, and is right. So rules 1 to 4 judged **rows that were put together afterwards**. We leave their numbers and call them that. What W01 would have said at the moment itself is counted here.

**What we had seen.** All calls of the test and their count, and the one call from the review. This is a check on calls that were counted before and no new test. The programs were written and tried on the practice recordings only. When this note went online no call of the test had been read in this way.

**How.** [live.py](live.py) reads the 1,884 stretches of the test once more.

1. **The sound ends 21 ms after an arrival,** because the copies of a click come up to 20 ms after it. The programs of the test, with every number as it was, read this piece from nothing: arrivals, rows to start from, own clicks, copies, holes whose pace has come back, loudness, dolphins, echoes of louder calls. The noise is that of the sound so far, and another arrival within the 21 ms is not used yet. Then the sound ends 21 ms after the next arrival, and all is read again. We do this around every row that was read afterwards with seven clicks or more, 20 dB or more and no more than 3 dB on the dolphins' side of the limit, from its fifth click until .6 s after its last one. If a row does not begin like a call of W01, neither afterwards nor so far, we stop at its 14th click. Each time the last 12 s are read, and 5 s before the row if it is longer.
2. **The first time that the row so read has a gap of 100 ms or more,** counted from the gap that ends at click nine, W01 speaks. The forecast is made with the clicks that the row has at that moment, and it is never taken back. It is *in time* if the gap ends with the click just heard. If more clicks have come before the gap is seen, it is *late* and no forecast. It is *sure* if every way to read the row so far ([words.py](words.py)) speaks at the same gap, else it is *open*.
3. **Right** means as before: at most two more clicks. They are counted in the row that was read afterwards (the one that shares at least half of the clicks). So the end of a call is still read with all the sound, only the forecast is not.
4. **With a look into the gap.** The second look at the holes needs the pace after a gap, and at that moment there is none. So we also show what happens if the same look goes into the wide gap with the pace before it alone (the lower middle one of the last four gaps), before the forecast is made. If the places that this pace asks for are more like the caller by .10 than the places halfway between, the clicks are put in, and W01 stays silent.
5. **The second reader** is told the nine clicks that our reader has when the call first counts. It walks on with the sound cut off 21 ms after each click that it takes. Its noise is that of the sound from 4 s before the call to the ninth click. Its forecast is held against its own row to the end.
6. **The made-up calls,** whose end is known, are read in the same way, the same 2,400 as before. They tell how often the word is wrong because our reader is.

**What we show, for each sea.** How many of the sure forecasts of the test stay as they are, change their word, come late, are open or are not made, and which ones are new. For each one that is not made we write down what was missing at the moment at which it should have come. How many live forecasts are right, with ranges from drawing whole encounters again, as read and with our misreading taken out as in rule 2. And rule 1 once more, with nothing that was not known at the moment: for every forecast up to three other calls of the encounter that had not slowed when they had as many clicks, with the same time since the first click (within 100 ms) and pace (within 10 ms), of 25 clicks or less in the end.

**When we would say that W01 holds at its moment:** only if all of this is true in a sea.

- With nothing added and nothing taken out (point 4 left aside), 80 of 100 or more of our reader's sure forecasts in time are right, with a lower limit of 70 or more.
- The same is true for both readers once their misreading is taken out, with the made-up calls heard live (rule 2 again).
- Both readers are right more often than those other calls let expect, and more often than in made-up calls whose gaps are in an order drawn by lot, both with a lower limit above zero (rule 1 again).

If any of this fails, the live forecast stays open. For the Pacific Islands there is no verdict in any case, because the eye did not agree with our reader there.

**On practice** ([output](practice/live.txt)): with the sound that comes after a call [live.py](live.py) gives the row that was read afterwards, click by click, in all 583 rows. So it is the same reader. Of the 169 sure forecasts that were read afterwards 132 have the same word live, at the same click, 1 has the other word, 4 are open, 12 come too late and 20 are not made. In 8 of these 20 the call is fainter than 22 dB over the noise so far, in 7 the click that ends the gap is not taken for the caller's yet, in 3 the row has another click in the gap, and in 2 it does not begin like a call of W01. In time and sure, our reader is right in 113 of 139 forecasts at the Pacific recorders and in 10 of 12 in the Gulf, the second reader in 112 of 180 and in 26 of 33. The look into the gap changes little (109 of 133 and 10 of 12). For the made-up calls we tried numbers 700 to 729 only.

```sh
python3 live.py read test.csv KEEP LIVE 4                         # about two hours, KEEP as listen.py wrote it
python3 live.py collect test.csv KEEP LIVE calls.csv live.csv
python3 live.py made gulf test.csv $S KEEP 0 400 4 made-live-gulf.csv
python3 live.py made pacific test.csv $S KEEP 0 400 4 made-live-pacific.csv
python3 live_count.py live.csv calls.csv others.csv made-live-gulf.csv made-live-pacific.csv > live.txt
```

## Added at 16:45 UTC on 26 December, while the sound was being read live and before anything of it was counted: an ear that is always open

[live.py](live.py) asks only around the rows that were read afterwards. So it could miss forecasts that a listener without the later sound would also make: on rows that hold together for a moment and that later sound dissolves. Two things are shown for that. The bar stays as it is.

1. **Near the rows that we follow** such forecasts are noted anyway, as rows "that cannot be found again". Nobody can say how those calls went on. So the share of right forecasts is shown a second time, with every one of them as a wrong one. A row that begins in the stretch before or after, or that stands in the list of that stretch, belongs there and is not counted here, and a row that was noted twice counts once. The first version of `collect` did not do that.
2. **Everywhere else** we take 100 stretches of each sea by lot, 13 hours of sound, and ask at every arrival in them. We show how many sure forecasts come on top, and what became of them.

If the share with all these as wrong ones falls under 80 of 100, the page says so beside the verdict.

On ten practice stretches drawn by lot ([list](practice/drawn.csv), [rows](practice/everywhere.csv)) all 55 rows that we had followed came out the same. Two more turned up that cannot be found again, and W01 did not speak in either.

```sh
python3 live.py draw test.csv 100 drawn.csv
python3 live.py read drawn.csv KEEP EVERYWHERE 4 everywhere            # about 25 minutes
python3 live.py collect test.csv KEEP EVERYWHERE calls.csv everywhere.csv
python3 live.py why test.csv KEEP live.csv calls.csv silent.csv 4
python3 live_count.py live.csv calls.csv others.csv made-live-gulf.csv made-live-pacific.csv silent.csv drawn.csv everywhere.csv > live.txt
```

## Added at 20:26 UTC on 26 December, after the count: which calls a live forecast is held against

@antonakulov read [live.py](live.py) and [live_count.py](live_count.py) and [saw two things](https://github.com/DenisSergeevitch/whales2human/pull/3250#issuecomment-8102276878). Both are right.

1. **The note of 16:09 contradicts itself.** It wants a comparison "with nothing that was not known at the moment", but with calls "of 25 clicks or less in the end". Nobody knows at the moment how long a call will get. And `live.py` wrote what was known at each click only for calls that stayed that short, so nobody could count it in another way. Now it writes this for every call, however long. In the tables only these cells changed: for our reader in 1,029 rows, 160 made-up calls and 123 rows of the stretches drawn by lot, for the second reader in 972, 154 and 96.
2. **Ties went against W01.** Of calls that are equally near to a forecast, the ones that went on were taken first. Now they count in equal parts.

**The verdict stays the one that the note of 16:09 asks for,** with calls of 25 clicks or less: the live forecast stays open. The second reader misses the same three points in the Gulf as before. Beside it [the output](live.txt) shows the same count with calls of any length, and with those alone that had begun a minute before or earlier, so that a listener could know how they had ended. There the second reader still misses one point, 80 of 100 with its misreading taken out. The practice output stays as the program of that time wrote it.

Rule 1 of the test, for the calls read afterwards, leaves out the same long rows. [slowing.py](slowing.py) now shows it with rows of any length, too ([output](slowing.txt), added at 20:33 UTC). Its verdicts stay as they are.

`live.csv` now comes in three parts, because it got longer:

```sh
{ cat live-1.csv; tail -n +2 live-2.csv; tail -n +2 live-3.csv; } > live.csv
```
