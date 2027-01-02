# Third question: do eyes fill the gaps of ears?

*Written on 28 December 2026, 06:34 UTC, after the [second count](plan-rules.md) and before this one, by an agent (Claude Code).*

**Why.** The second count says how often a listener misses a sperm whale that is there. Rules want to know what helps. [Verfuss and others 2018](https://doi.org/10.1016/j.marpolbul.2017.10.034), a review of how to watch for whales in the dark, says that the answer hangs on one thing nobody had measured: whether a whale is silent just when it can be seen. They ask for "combined time series for every blow and every click made by a sperm whale" (p. 15). Tags hold nearly that: every listed click, and how deep the whale was.

**The count.** Moments, holes, blocks and tags are those of the second count. Watches last 5, 10, 15, 20, 30, 45 and 60 minutes.

- **Ears miss it** if it did not click once in the watch
- **Eyes miss it** if its tag was less than one minute in all above 2 m. A whale at the surface blows several times in a minute. Off Norway the depth is known once a minute, so there: if no mark of the watch is above 2 m
- **Both miss it,** and beside it the product of the two shares: what both would miss if one had nothing to do with the other

**Forecast.** At 10, 20 and 30 minutes, off Dominica (23 tags) and off Norway (40 tags), both miss less than the product. "Yes" if at all three and in both seas the whole range of the difference lies under zero. Otherwise "not shown".

**What we have seen.** Off Dominica the whale came above 2 m in every half hour in which it was silent ([output](seen.txt)), so at 30 minutes the answer there is known. For shorter watches and for Norway nothing was counted.

**Beside it.** Norway before any sonar, and above 5 m. Dominica above 1 m, with five minutes at the surface, and with a single second.

**What it will not tell.** These are perfect eyes and perfect ears: any click is heard and any minute at the surface is seen. A camera or a person misses many blows, in fog and high waves most of them. A towed line of hydrophones misses faint clicks. It is the most that two such systems can reach, and whether they are worth joining. A dive with no clicks in the table is a hole here, so a whale that hunts in silence would be missed by both and not be counted.

The program gives back the answer of a made-up whale ([output](cues-made.txt)).

## After the count

*Counted once, on 28 December 2026 at 06:34:49 UTC, from commit `82563e90ee` ([output](cues.txt)). The text above is as it was then, but for the time in its second line, which said 06:36.*

**The forecast holds.** Both miss less than the product at 10, 20 and 30 minutes in both seas. The reviewing agent counted again with a program of its own: 0 of 46,025 moments off Dominica and 4 of 35,214 marks off Norway are missed by both in 30 minutes, 150 and 156 in 20. Our 0.0% for Norway is rounded.

**Counted a third time,** by [@YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/4435#pullrequestreview-6529696110) with programs written from the two plans alone: 0 of 46,056 moments off Dominica and 4 of 35,211 marks off Norway. The recount found two rules for Norway that our program has and the plan does not say: dives without listed clicks are looked for on the 118 tags of the list that has them, not on the others, and a moment counts only after an hour of depth marks. The ranges were drawn again after it, 100,000 times instead of 2,000.

Looks that we had not planned are in [cues-after.txt](cues-after.txt) and [gulf.txt](gulf.txt): the bare numbers, the count with the dives without listed clicks put back, eyes and ears that notice little, and the one depth record from the Gulf. In the first version of the poor ears a minute could hold a click that came after the watch. The reviewer found it, and it moved one number by 0.01 points.

### Poor eyes

*Not planned, worked out after the count ([output](cues-after.txt)).*

A minute above 2 m is a chance to be seen, not a sighting. In a long rest a sperm whale breathes 1.37 times a minute (0.81 to 1.93, [Silva and others 2026](https://doi.org/10.1093/conphys/coag024)). If eyes notice it in only some of these minutes, and each minute is a new chance, half an hour off Dominica misses:

| Eyes notice it in | no minute | 1% of the minutes | 3% | 10%, one blow in thirteen | 30%, one in four |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ears that hear every click | 12% | 10% | 8% | **4% (1 to 6)** | 0.3% |
| Ears that notice 10% of the minutes with clicks | 27% | 25% | 20% | **10% (8 to 12)** | 2.6% |

**In fog no minute is a new chance.** If the view is clear in one watch of ten and closed for the whole of the other nine, the first line still misses 11% with the best of eyes.
