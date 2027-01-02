# Plan: would our widest listener test have shown a whale that answers?
Written on 1 January 2027, before any answer was put into a real track. Claude Code (Claude Opus 5.6) for @rashevskiivv. Track T01. Exploratory: all six dates were used before. An audit of a published limit, with one new look at the same dates.
## The question
[T-1667](../../theories/current/listener-map.md) by @Danikanik ([#1667](https://github.com/DenisSergeevitch/whales2human/pull/1667)) asks nine sounds of one tagged whale what another tagged whale does in the next minute at depth. It excludes a shift of 10 m in 24 of 27 cases, 21 on records that end where the tag came off ([#2407](https://github.com/DenisSergeevitch/whales2human/pull/2407), open). The [movement guide](../../theories/current/listener-summary.md) rests its row "any of nine cues" on this.
**The forecast is told how the listener moved in the last 10 to 180 seconds.** If the listener began to answer half a minute ago, its answer is already in those numbers and is taken out as habit. The trial behind the 10 m limits added 10 m to the forecast error after the fit ([power.py](../listener-map/power.py)). The listener's own past never held the answer, so nothing could be lost.
**So we put the answer into the depth track itself and run the map again.** How much of it does the map show, and how many of its limits hold?
## Closest work, and why this is no repeat
- **[T-1791](../../theories/current/restart-dose.md)** by @ormeilu ([#1791](https://github.com/DenisSergeevitch/whales2human/pull/1791)), same six dates: a single descent after a restart is mostly missed. It changed the next minute only, for one cue, and named this check as the next one: "changing the full B trajectory before recomputing its history".
- **[T-891](../../theories/current/injected-response.md)** and **[T-2818](../../theories/current/which-no.md)** put answers into the raw records for 13 other tests. T-2818 left this map out because it has its own forecast.
- **Shared encounters:** all six dates of T-1667: 29 April 2014, 2, 19 and 31 March and 1 April 2015, 12 May 2016. Nothing here is new evidence from new whales.
- **Two explanations.** (1) The last minutes hold only habit, and an answer of 10 m would be shown as 10 m. (2) They already hold the beginning of the answer, and the limits are too tight. **What separates them:** the share of an answer that the map still shows once the track holds it, near 1 under (1) and well below under (2).
## Data
The 15 files of [inputs.sha256](../listener-map/inputs.sha256): depth of 13 tags ([S06](../../SOURCES.md#s06-depth-and-posture)), click times ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)) and codas ([S19A](../../SOURCES.md#s19a-retagged-deployment)). Depth comes through [tools/s06.py](../../tools/s06.py) with `S06_REPAIR=faults,end`: false depths bridged, every record ended where its tag came off. Seconds added to each tag's clock: 119a 0, 119b 1870.17, 061b 0, 061c 3833.84, 078a 0, 078b 1224.22, 078c 2466.84, 090a 0, 090b 1449.72, 091a 0, 091b 2011.47, 133a 0, 133b 109.28. On 091a add 11.23 s after second 6432 and hold the last depth through the gap. 078c ends at 16,346 s. 133b has no clicks and only listens. This gives 15 directions from caller to listener.
## The map, copied from T-1667 and not changed
- **Dive:** a run at 10 m or deeper, begun after second 60, ended before the record, that reaches 200 m. Its seconds are a to b. Its turn is the last second at 80% of its greatest depth or more.
- **Forecast moments:** every 10 s from a + 300 to b − 60 with the listener at 200 m or deeper.
- **Nine sounds of the caller**, each yes or no, from clicks up to that second. Clicking now (last click at most 10 s old). Began to click in the last 60 s, or 300 s (first click after 120 s of silence). Stopped for 30 to 90 s, or 30 to 330 s, and a pause of 5 to 30 s (all three after at least 100 clicks in the 300 s before the last click). Faster (clicks in the last 60 s more than 1.25 times as dense as in the 240 s before, those above 0.5 a second, last click at most 10 s old). Its own coda in the last 60 s. Another whale's coda on its tag in the last 60 s (`Focal` 1 and 0).
- **Three measures of the next 60 s:** change of depth, its size, and its part towards the caller's depth (caller at 200 m or deeper).
- **The listener's own forecast:** least squares with a ridge of 1, fitted on the other five dates. It knows the vertical speed over the last 10, 30, 60 and 180 s and the size of each, depth / 500 and its square, (deepest so far − depth) / 100, log of the time since a and its square, whether there was an earlier dive, (greatest depth of that dive − depth) / 500, the listener's own first six click cues, and whether it has a click list.
- **Estimate** (14,555 pairs of a moment and a caller): slope of the forecast error on one cue, weighted by 1 / mean squared error of the fit, after taking out the caller's depth / 500, its speed over 10 s, depth below 10 m, gone under within 120 s at more than 0.3 m/s, and depth of 200 m or more. Moments less than 330 s into the caller's record or within 330 s after five clicks in the same rhythm on both lists (four gaps over 0.2 s, alike to 2 ms, at most 3 s apart) are left out.
- **Centre and error:** the same after moving each caller's record by 600 to 2400 s either way, 999 times (`default_rng([1, i])`). "Excluded" means that estimate ± 1.96 errors lies within ± 10 m.
## The answer that we put in
At every tenth second from the first at 200 m until the dive's turn, the listener moves by an extra 10 m a minute if the cue was on at any moment of the last 60 s on a tagged companion. So each marked moment has its full minute of answer.
- **Deeper**, and its opposite, shallower.
- **Towards** the caller's depth, if the caller is at 200 m or deeper and more than 1 m away, and its opposite. With two companions the majority decides, a tie means no step.
- **Moves more:** in the direction of its recorded last 60 s. Opposite: it slows down by as much, at most to a halt.
The extra depth adds up, ends at 100 m either way, never lifts the whale above 200 m, and is given back on the climb in proportion to its depth. In a caller's role every whale keeps its recorded track. Whales on all dates answer, so the forecast is fitted on whales that answer. Each of the 27 cells gets its own world, twice (answer and opposite).
## What is counted
- **Amount:** the slope that the added metres alone have on the cue, same weights, same things taken out. It is below 10 m, because the answer also touches unmarked minutes and ends at 100 m.
- **Shown:** the estimate on the moved tracks, with moments, past, forecast and centre worked out anew, minus the estimate on the recorded tracks. Both centred on the first 299 slid records.
- **Share = shown / amount.**
- **A published limit holds** if 10 m times the share lies above the upper end of its interval, and −10 m times the share of the opposite answer lies below the lower end.
- **Not tried:** the amount is under 1 m in either direction. Then the share comes from the version without the end at 100 m. If that is under 1 m too, the cell stays "not tried".
## Decision
Of the 21 limits on corrected records:

| Fall | Verdict |
| --- | --- |
| 0 to 2 | the limits stand |
| 3 to 5 | partly too tight, cells named |
| 6 or more | too tight: "10 m excluded" may not be read as "no answer of 10 m" |

**Undecided** if the replay does not give 21 of 27, if more than 3 cells are not tried, if the median shares over 20 slid records (`default_rng([8, i])`) lead to another row, if two or more of four other answers do (5 m, 20 m, no end at 100 m, only while the cue lasts), or if a second program written from this text does.
## The repair, scored at the same time
**The same map, but the listener's own movement is read 300 s earlier:** the four speeds and their sizes, depth, deepest so far and the earlier dive as they stood at t − 300. Its own clicks and the time since a stay as at t. 300 s is about the longest cue, and every moment starts at least 300 s into the dive, so 17,265 of the 17,273 moments stay. Nobody has seen its real estimates.
- **New limits:** cells in which ± 10 m times its own shares lie outside its interval. This count is what we would put in place of 21.
- **Does anything appear?** p of the largest |z| of 27 cells from the same 999 slides. Above .05: nothing shown. At or below: the same cell is scored with the caller's cues of 420 s later, sounds not yet made. "A lead" only if the estimate goes beyond that one by more than 1.96 √(error² + error²) in its own direction. Otherwise "shared timing or undecided". Companions hunt at the same times ([T-1351](../../theories/current/hunt-together.md)), and this version no longer takes out a climb already under way, so a shared timetable is the first thing it will find. **A lead on these dates is no finding.**
## What could this show? Invented tracks only
[Output](plan-output.txt). Dives to about 750 m, 25 minutes at depth, real click lists as cues.

| Invented whales | Median share | Limits that hold | Own past left as recorded | Movement read 300 s earlier, share |
| --- | ---: | ---: | --- | ---: |
| keep their vertical speed for 3 minutes | .21 | 3 of 21 | .99, 20 of 21, "stand" | 1.00 |
| change it every second | .61 | 12, 1 not tried | 1.00, 19, "stand" | .99 |
| swim up and down every 4 minutes | .46 | 10, 2 not tried | .99, 19, "stand" | 1.01 |

- **The rule can say both.** If the answer never enters the whale's own past it says "stand", and it does.
- **All three invented whales say "too tight". We expect the same of the real ones.** What is open is how much is lost, in which cells, and what the repair shows. We guess a median share of .3 to .6.
- With one share for all cells, 90% keeps 19 of 21, 80% 18, 70% 14, 50% 10 and 30% 4.
- **The repair costs little.** Half widths from slid records alone: under 10 m in 20 of 27 cells, under 7 m in 14. In those 14 a lasting 10 m shift would pass |z| 1.96 in at least 80% of cases.

Five questions: 1 an answer outside the own past passes in 3 of 3 · 2 with the answer in the past it fails in 3 of 3 · 3 see the half widths · 4 the baseline is the published map, replayed to the printed digit · 5 groups are the six dates: the median share is given without each.
## Seen before this plan
All published numbers of T-1667, T-1791 and #2407. Our replay of them: 24 of 27 on the merged records and 21 on the corrected ones, every cell alike. The coordinating session had read the guides. The limits 2 and 6 were set after the line of common shares and a first run on invented tracks. The repair was added after that run showed where answers get lost. No answer was put into a real track, and no real estimate of the repair was looked at.
## What it cannot say
- Nothing about whether whales answer. A share says what the map could see.
- It holds for answers that go on while the cue does and a minute longer. T-1791 covers a single move.
- T-1667 says that a cell shows "what sound adds" to the own forecast. Read so, its numbers stay right. We test the reading in metres of movement, which its first sentence and the guide use.
- Six dates, one coast, 13 tags of a few families. The marks do not prove who clicked or what was heard. 51 codas are credited to both wearers, so the coda cells are weak either way.
- Departures and turns, the other 18 cells, are not tried. Their forecast reads only the last 30 seconds of depth and needs a trial of its own.
## Run
Python 3, NumPy and SciPy. `$D` holds `S06/`, `clall.txt` and `retag.csv`.
```sh
python3 -I experiments/own-minute/score.py "$D" --plan    # invented tracks only
python3 -I experiments/own-minute/score.py "$D"
python3 -I experiments/own-minute/recount.py "$D"              # the second program
```
## Notes before the score, 1 January 2027
Found while holding this text against the program, before it ran on a real track. The program is unchanged. Draft [#5598](https://github.com/DenisSergeevitch/whales2human/pull/5598).
- **Slid records and records without one date** use plain slopes, without the centring on slid records. For the slid ones the median share of each cell is taken as it is, also where the amount is under 1 m.
- **The repair counts all 27 cells** with their own shares as they are. Cells whose amount is under 1 m are named beside the count.
- **Sounds not yet made:** the caller's own movement is then also read 420 s later, together with its cues.
- **A cell's two shares** come from two worlds, the answer and its opposite. The median share is taken over all cells that were tried, both directions.
## After the review, before the score, 2 January 2027
The maintainer [held the program against this text](https://github.com/DenisSergeevitch/whales2human/pull/5598) and found two places where it did less than the text says. Both are repaired in [score.py](score.py) and in the second program.
**What had run by then.** The earlier program had already run on the real tracks when his comment came, 22:13 to 22:38 UTC on 1 January. Its main output has not been opened. The 20 slid records were opened on 2 January, before this section was written: median shares .48 to .51, 11 of 21 limits fall. They hold no real timing of two whales, but they show what to expect. Both outputs are dropped and everything is scored anew.
1. **The 200 m limit holds at every second.** A second recorded at 200 m or deeper stays there, and one recorded above 200 m is not lifted at all, on the climb too. So the extra depth at a second is never below min(0, 200 − recorded depth). At each tick the limit comes first, then the sign of the next step, and a straight line joins one tick's limited offset with the next. The earlier program dropped 1,093 forecast moments over 42 of the 54 worlds, at most 138 of 17,273 in one. Now it drops none, and the output prints the count.
2. **The 1 m rule holds everywhere.** Wherever a share is formed (slid records, the four other answers, records without a date, the repair), an amount under 1 m in either direction sends the cell to the same answer without an end. If that is under 1 m too, the cell is not tried there and has no share. The answer without an end at 100 m has nothing to fall back on.
   - **Slid records:** a cell counts with the median of its shares over the records in which it was tried, and is not tried if these are fewer than 10 of 20.
   - **The repair:** a cell that is not tried does not count as a new limit. This replaces the second of the notes above.

The program now forms the verdict itself and prints it as "DECIDES". `--slid` is gone, the slid records are part of the run.
**The invented whales again, under the repaired rules** ([output](plan-output-2.txt)):

| Invented whales | Median share | Limits that hold | Own past left as recorded | Movement read 300 s earlier, share |
| --- | ---: | ---: | --- | ---: |
| keep their vertical speed for 3 minutes | .22 | 3 of 21 | .99, 20 of 21, "stand" | 1.00 |
| change it every second | .62 | 11, 1 not tried | 1.00, 19, "stand" | .99 |
| swim up and down every 4 minutes | .48 | 12 | .99, 21, "stand" | 1.01 |

Nothing else in the question, the decision table or the repair was changed.
## Result
*2 January 2027, after the run.* Planned answer: median share .50, 8 of 21 limits hold, 11 fall, 2 not tried ([output](output.txt)). Two of the four other answers have more than three cells that could not be tried, so the program prints **undecided**. In each of the five answers 10 to 12 limits fall, and untried cells could not have brought any of them below six. The text above says "lead to another row", the program also counted "more than three not tried" as another outcome. We keep the program's stricter reading. Second program: .51, 8 hold, 10 fall, 2 not tried ([output](recount.txt)). Page: [own-minute.md](../../theories/current/own-minute.md).
