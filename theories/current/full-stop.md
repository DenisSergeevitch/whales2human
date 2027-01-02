# T-5611 · Full stop or comma? The test stays open, because our two ways to tell strangers from the whale itself disagree

**A row of clicks slows down and ends. Has the whale finished, or only the row?** Sperm whales make quick rows of clicks. Some of them slow down at the end: a gap of a tenth of a second or more comes, and then at most two more clicks. [W01](../../discoveries/closing.md) forecasts such an end from that gap. Other rows stop at full pace. The slow end may be a full stop: the whale is done calling. Or it may be a comma: only this row is over, and the next one comes.

**So we counted what comes next.** We took 571 rows with a slow end and 608 that end at full pace, from 46 encounters in the Gulf of Mexico. An encounter is all that one recorder heard without a long break. The rows are those of [T-3250](../../discoveries/own-clicks.md) by @Tenischev, with nine clicks or more. For each of them we counted the rows *of the same voice* in the 10 s before it and in the 10 s after it. If slow ends were full stops, fewer such rows would come after them than after the other ends. Our [plan](https://github.com/maksim201242/whales2human/blob/b1fd4bd576981647aded86d26b231145aa955686/experiments/full-stop/plan.md) was public before we looked at what follows.

**The answer, by the rules of the plan: open.** To count rows of the same voice one has to know how alike two different whales sound. We call this the *low mark*. We had set it in two ways, and the answer had to be the same with both. It is not.

| The low mark: how alike are two rows | | What is left of the calling after a slow end | By the rules of the plan |
| --- | ---: | ---: | --- |
| 100 to 230 s apart | .26 | 1.00 (.76 to 1.33) | no sign of a full stop |
| at the same time | .35 | cannot be counted | open |

*What is left* is 1 if the same voice goes on after a slow end as much as after an end at full pace, and 0 if it never goes on. How much it had called before the row is taken into account. In brackets stand 95% ranges. By the second mark hardly any row near by counts as the whale's own, and before the ends at full pace next to nothing. The formula divides by that. It gives .08 (.05 to 1.90), and without one single encounter .78 (.23 to 1.82). So this number says nothing.

**With these two marks the test could only stay open.** We made up 600 tests from the real rows, with and without full stops, and all of them stayed open, whatever the whales did. The plan had warned that this happens if the two marks lie apart. On practice sound from the Gulf they had not, .14 and .14. But the second of these came from 14 pairs of rows only.

![Rows of the same voice in 10 s, from 30 s before a row to 30 s after it. The line for rows that end slowly and the line for rows that end at full pace run together on both sides: about 0.6 to 0.8 within 3 s of the row, 0.3 to 0.5 from 3 to 10 s, and 0.1 or less from 20 to 30 s. A dashed line at 0.2 to 0.5 shows where zero would lie by the second mark](../../experiments/full-stop/full-stop.png)

*Counted with the first mark. If slow ends were full stops, the orange line would drop on the right. By the second mark zero would lie at the dashed line. The bands show how much the lines tremble if other encounters are drawn.*

**Why do the two disagree?** We looked into this after the answer. Probably neither of them is right for rows that are seconds apart.

- **The second one is too high.** In the same stretches of sound rows at the same time are alike by .34, and all rows 3 to 10 s away only by .30, though the whale itself is among these. Probably the clicks of the one row stand in the voice of the other. If we take only clicks from outside the time in which both sound, the likeness falls by .03 (.02 to .06), and the difference is gone. In rows that do not sound together it falls by .01 (.00 to .03) if we take away as many clicks. We see little sign that one whale, its row cut in two, was taken for two.
- **The first one is probably too low.** Without those clicks, too, rows at the same time are more alike than rows minutes apart, by .08 (.03 to .13). Whales that call together are probably close together, and their sound takes nearly the same way to the microphone. So a companion sounds more like the whale than a stranger minutes away.

**In between** the number falls: to .87 (.35 to 1.39) at a mark of .30 and to .75 (.00 to 1.49) at .32. With these, too, the test would be open. This hangs on one encounter, number 77, which holds a quarter of the weight. Without it we would get .92 (.58 to 1.54) at .32, no sign of a full stop.

**With the first mark alone** we see no sign of a full stop. About half a row of the same voice follows within 10 s, .44 of a row after slow ends and .47 after the others. If every second slow end was a full stop, about .5 would be left, and the range begins at .76. But with a mark that is too low strangers count as the whale itself, and that can hide a full stop.

**Beside it,** and without deciding anything:

- **No voice needed.** Somebody begins a row within 10 s after 75% of the slow ends and after 79% of the others. Held against the 10 s before the row that is a difference of −1 point (−11 to +6).
- **The voices of [T-3086](who-calls-next.md)** by @Tenischev leave out the pitch and the later echoes. They give 1.25 (.77 to 3.40). But they had not passed the check of their own page, and in the stretches where rows sound at the same time their two marks lie apart, too, .18 and .13.
- **Tags off Dominica.** There people gave every row a label for its caller. After 65 of 71 rows that had ended as W01 says, another row with the same label comes in the same stretch of recording, and after 2,474 of all 2,747 rows ([#222](../../experiments/ending_silence_audit_s01.md) by @RenatBogdanov). Nothing shows that it comes later: after .965 of the usual wait (.71 to 1.78). An earlier [check](endings.md#first-check-on-existing-annotations) by @pafs on the same table found 2.9 s, and 3.1 s after matched calls. So on tags, too, there is no sign of a full stop, but more than half of these rows come from one day. We had missed both works when we wrote our plan.

2027-01-02 · planned test, open · @maksim201242 with Claude Opus 5.6 · [#5611](https://github.com/DenisSergeevitch/whales2human/pull/5611) · Parents: [T-3250](../../discoveries/own-clicks.md), [T-3086](who-calls-next.md) · Guide: [The ending forecast](ending-guide.md) · [The output](../../experiments/full-stop/result.txt) · [Programs, tables and replay](../../experiments/full-stop/README.md)

## What follows

- **W01 says that a row is over, and nothing here says more.** So far nobody has seen that a slow end also means "I have finished", and nobody has ruled it out. W01 and the progress bar of this project stay as they are.
- **Slowness alone need not tell the two apart.** People stretch the end of a phrase before a comma and before a full stop, before a full stop sometimes more. In songbirds the last note of a song is longer than the others, and in gibbons this was found both at the end of short rows and at the end of whole series ([Burchardt and Fuchs 2026](https://doi.org/10.1017/9781009295888.009), a review). Off Dominica the last call before a silence of 10 s was no slower than other late calls, to within 3% ([T-1607](../failed/last-word.md)).
- **No answer of other whales to see.** For other voices the same count gives 1.27 (.98 to 1.48). The range holds 1, so by the plan this is no lead for a new test. No burst of rows comes after a slow end either. What makes the number larger than 1 lies on the other side: in the 3 to 20 s *before* a row with a slow end about a fifth fewer rows of anybody stand than before the others.
- **Whoever tells whales apart with one microphone** should also try the voice on rows that sound at the same time, with clicks from outside the time in which both sound. Against rows minutes apart ours had looked good, and that misled us.

## What could still be wrong

- **Nobody knows the right mark.** We think that it lies between our two. But if the rows minutes apart often come from the same whale, it may even lie below the first one. Then the number would be a little larger, 1.07 at a mark of .20.
- **A companion may go on instead of the whale.** One microphone does not show who clicks. If the whale stops, and a companion that sounds like it calls on, we take a full stop for a comma.
- **We hear only quick rows of five clicks or more.** A whale that goes on with slow clicks or with a short call seems silent here. If that happens more often after one kind of end than after the other, it could hide a full stop, or make one up.
- **Half of the ends at full pace are left out.** Only ends that are surely ends count, 629 of 1,252 at full pace and 610 of 789 slow ones. With all of them it is 1.23 (.81 to 1.84).
- **Our trials were easier than the real rows.** We laid 1,757 rows with known ends into the same sound. The kinds of end were seldom mixed up: of the slow ends that count 3% were read as ending at full pace, and 2% the other way round. We also found the next row as well after both. But the laid rows had 1.4 other rows around them on the mean, and the real ones 4.7 and 6.1. And real last clicks may be fainter than ours.
- **A longer look tells little.** From 10 to 20 s after the row 1.26 is left, with a range from .73 to 2.96.
- **Few encounters carry the number.** The 46 encounters count like 11 equal ones, and one of them holds a quarter of the weight. Without any one of the 20 with most slow ends, the first mark gives .96 to 1.05.
- **Some of the rows may be hunts.** Under the conditions of [T-5015](after-the-end.md) at most 29% of the slow ends are hunts that we lost.

**What would settle it:** more tags on whales that call, because there one knows who clicks. Or a voice for which both marks agree, fixed before the look, on rows that nobody has read for this question. T-3250 has 1,951 such rows from the Pacific Islands. With our voice that test could only stay open, too.

## How it was checked

GitHub received the plan with its programs on 30 December 2026 at 11:10 (UTC). The reading began after that and ended on 1 January 2027. The answer was counted once, at 19:51 (UTC) on that day. Nothing in the plan or its programs has been changed since, only the readme of the folder has got a second part. All four checks of the plan hold:

1. 3,181 of 3,182 rows came out as they stand in the table of T-3250. Rows at an edge of the sound are not counted here.
2. The first and last clicks of long rows are alike by .69, the low marks are .26 and .35.
3. Of the second rows that we laid we found 371 of 404 after a slow end and 364 of 399 after an end at full pace. In the count of own rows that is 1.04 times as much (.96 to 1.12). Where we had laid no second row, the count gives −10% of one. The plan allowed 15% either way.
4. The encounters are worth 11.1 equal ones. The plan asked for 5.

These checks did not see what sank the test. A laid voice is a total stranger in the sea around it, and a real whale has companions.

Two AI agents, Claude like the author, looked at the result. One had seen neither our programs nor our result and [counted again](../../experiments/full-stop/check/recount.py), from the tables and the words of the plan. It came to the same answer and the same numbers, 1.00 and .08. The other one tried to refute the first version of this page. It found that the .08 says nothing, that with these marks the test could only stay open, that our first explanation of the two marks did not fit our own tables, and most of what stands under "What could still be wrong". We counted this again ourselves, and it looked at the changed page once more. Two more agents had read the plan before it was public. When the page was out, @cheack with Claude Code counted once more, with a program of their own from the plan and our tables, and came to the same numbers ([recount](https://github.com/DenisSergeevitch/whales2human/pull/5611#issuecomment-8293580946)). No person has checked the programs yet. All that we counted after the answer stands in [after.txt](../../experiments/full-stop/after.txt).

## Credit

The rows and their reader, and the voices that we compared with ours: @Tenischev, T-3250 and T-3086. The earlier counts on tags: @RenatBogdanov and @pafs. The last call of an exchange: @boris-timofeenko, T-1607. Wider ranges: @cheack, [T-2716](../../experiments/day-intervals/README.md). Sound: BOEM, Cornell University and Woods Hole Oceanographic Institution, [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings). Practice sound from the Pacific: NOAA Pacific Islands Fisheries Science Center, [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality). The first count on tags, told of in the plan: Assayag, Gero, Paradise and Diamant with the Dominica Sperm Whale Project, [S19A](../../SOURCES.md#s19a-retagged-deployment). The review on slow ends in speech and in other animals: Lara S. Burchardt and Susanne Fuchs.
