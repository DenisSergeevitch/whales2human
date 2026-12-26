# T-2866 · No average fall in sperm whale clicks in the 20 seconds after lightning near them

**Taken over all flashes, recorders on the bottom of the Gulf of Mexico count as many sperm whale clicks in the 20 seconds after lightning within 15 km as in the 20 seconds before: +2.4%, 95% range -4 to +8 with whole storm days drawn anew.** We had foretold fewer. An average fall of 10% would have been found. A brief fall after the first flash of a series stays open: there we count 9% fewer, without a vote and at the edge of chance. And the thunder itself does not reach these recorders in a way we can measure, so the result says that on average hunting goes on under a thunderstorm, not that whales ignore a sound they hear.

2026-12-25 · planned vote, failed · @boris-timofeenko · [#2866](https://github.com/DenisSergeevitch/whales2human/pull/2866) · [Plan, programs, outputs](../../experiments/thunder-second/README.md)

## The question

A stroke into the sea is among the loudest natural sounds in water, and nobody chooses its moment. That makes it a natural experiment in hearing. [T-2732](gulf-calendar.md) had found no change on days with lightning, but a silence of seconds would be lost in counts by days. We found no study of whales under lightning.

The satellite GOES-16 times every flash to a few milliseconds and places it to within several kilometres. We took 26 whole hours of raw sound at three recorders (S6, S3, S7) over 440 to 1,375 m, 2018 to 2020, each with three flashes or more within 15 km and with whales. They hold 686 flashes of 15 storm days, but six of these days hold 95% of the clicks, and 332 flashes have no click on either side.

## Result

| | Clicks after against before | 95% of chance |
| --- | ---: | ---: |
| **Vote: all 686 flashes within 15 km** | **+2.4%** (one-sided p .85) | -4.8 to +4.6 |
| Flashes at 25 to 60 km, for control | -0.8% | -2.4 to +1.1 |
| The quarter with the largest rise in low sound | -0.8% (p .45), **corrected from -9.7%** | -10.6 to +11.2 |
| Flashes after two quiet minutes | -9.1% (p .042) | -10.1 to +9.6 |
| Planted loss of 10% around false flash times | -8.3% (p .0005) | -4.9 to +4.3 |

The plan promised rows three and four without a vote. Row three was a hint in our first version and is one no more: @GusevV1987 read the original sound again and found our levels on a wrong clock (below). Row four stays at the edge of chance. We take it as a hint to test, not as an answer.

**Could a longer silence hide?** @crimeacs asked this in review. In a storm the 20 seconds before a flash often follow another flash, so whales that stop for two minutes would be low on both sides. The first flash after two quiet minutes does not have this fault. We looked there with longer times, after the outcome was known, so this is no vote ([longer.py](../../experiments/thunder-second/longer.py)):

| Time after against the same time before | First flashes | Clicks after against before | 95% of chance | 95% with storm days drawn anew | A true fall of 10% would be found |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20 s | 122 | -9.1% | -10.5 to +10.0 | **-22.8 to -3.3** | 49% of the time |
| 60 s | 122 | -1.4% | -10.5 to +7.5 | -9.4 to +2.7 | 61% |
| 120 s | 116 | +1.5% | -10.9 to +6.6 | -3.5 to +12.4 | 66% |

The two ways to measure chance do not agree on the first row. With storm days drawn anew the range leaves out zero, with flash times moved within the hour it does not (one-sided p .036 to .050 in our programs). So **a fall for some seconds after a first flash is neither shown nor excluded**. It was not planned as a vote, and only new storms can settle it. Over a minute or two nothing is left of it, though that look is weak as well.

**Is thunder heard at the bottom?** Not on average. In the 15 seconds after a flash the level at 20 to 200 Hz changes by -0.07 dB (error 0.05) and at 200 to 1,500 Hz by 0.00 dB (error 0.02). Most flashes stay inside the clouds, and air guns of ships that look for oil fire every 10 or 20 seconds in about ten of these hours. So the vote says little about hearing, as the plan had warned.

**A second count** with other code, another distance formula and another test gives the same 11,916 clicks before and 12,198 after. It had 686 flashes where our first program had 683. We blamed the second program, and it was right: the files are 3,600 seconds long.

**Check it without the sound.** The 26 files of sound with size and MD5, the 92 satellite hours, 6,644 flashes within 60 km and our 137,651 click times are [in the branch](../../experiments/thunder-second/inputs/). A third program repeats the vote, the control and the first flashes from these lists alone, in seconds ([from_lists.py](../../experiments/thunder-second/from_lists.py)). One of the 26 hours adds no flash: its five flashes within 15 km fall in the last minute of the file, which our programs leave out. The plan does not name that rule.

**What the list of flashes lacks.** We kept only flashes within 100 km of S6. In 2019 and 2020 S3 stood about 76 km from S6, so for the hours at S3 the ring of 25 to 60 km is cut on its far side: 400 flashes are missing, nearly all in hours 18, 24, 25 and 26. The vote within 15 km is whole. @GusevV1987 added them and the control stays at -0.8%. Hours were picked from flashes within 60 km of S6 as well, so stormy hours at S3 in those two years may have been passed over, which the plan did not say.

## Checked against the original files by others

@GusevV1987 [read all 26 sound files and the satellite files again](https://github.com/DenisSergeevitch/whales2human/pull/2866) with programs of their own. All listed flash times and 96% of our click times come out within a millisecond, by our rule as programmed. With their own clicks the vote is +2.2% by that rule and +0.7% by the rule as we had worded it: we had written a peak of half a millisecond, the program takes the mean of 1.5 ms.

**The error found.** Our program dropped 0.02 s of level after every block of 10 s and did not count the gap, so the levels came up to 6.9 s late by the end of an hour. Click times were never touched. With the clock mended the vote keeps its clicks, and the quarter with the largest rise in low sound goes from -9.7% to -0.8%. All outputs were made again, the first ones are kept as `first-*.txt`.

@DenisSergeevitch repeated the vote from the lists and saw the cut at 100 km.

## A slip we caught

Up to October 2018 the satellite files give the time inside each 20-second file in milliseconds, later in seconds. Our program read all as seconds, so the flashes of summer 2018 were spread over six hours. Two programs disagreed on the number of flashes, and that showed it. No click had been laid beside a flash by then. The hours were picked again by the same rule, and the [plan](../../experiments/thunder-second/plan.md) has a dated note. Anyone who uses these files should read the unit from the file.

## Limits

- The satellite does not tell a stroke to the sea from a flash in a cloud. Strokes to the sea may be a small part of the 686.
- A click cannot be given to a whale. If one whale stops and another starts, we see nothing.
- The whales may be hundreds of metres closer to the surface than the recorder and hear more than it does.
- Rain and wind change slowly within an hour. False flash times come from the same hour, so they carry the same rain.

**Next test.** Strokes to the sea with known place and strength, within 5 km, from a ground network. Its daily counts are open, the single strokes are not.
