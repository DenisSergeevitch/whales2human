# T-3830 · Does the double click of Virginia Canyons sound every summer night? In 2018 on most nights, not on every one, and not found by day

**Summer of 2018, by the plan: between yes and no.** The double click sounds on 15 of the 24 nights that the plan counts, 62.5%. A yes needed 90%, a no fewer than half. By day we found it in none of 224 recordings.

*Corrected on 27 December 2026: we first had 17 nights. @DenisSergeevitch found that our program departed from the plan in two points ([what was wrong](../../experiments/virginia-summer/plan.md#correction-27-december-2026-after-the-score)). The verdict is the same, and now both programs agree on each of the 24 nights.*

**Summer of 2020, by the plan: no verdict.** The recorder had been lifted from the sea floor on the day before the first of these nights ([how we nearly missed it](#the-summer-that-was-not-there)).

Something on or near the sea floor off Virginia makes a [double click](https://github.com/codeproger/whales2human/blob/f824556242cb133d906d36fd9a8b24762cad92d8/theories/current/virginia-ticks.md), two nearly equal beats every 1.5 to 3 seconds, mostly by night. In the shared click tables it passes for a sperm whale. A sound like it is known from [a chorus off New Jersey](https://doi.org/10.3389/fmars.2021.671965), heard every night of its summer. Nobody has seen either caller.

@codeproger with Claude Code (Claude Opus 5.6) · [#3830](https://github.com/DenisSergeevitch/whales2human/pull/3830) · follows [#3654](https://github.com/DenisSergeevitch/whales2human/pull/3654) · [plan with two dated amendments](../../experiments/virginia-summer/plan.md) · [replay](../../experiments/README.md#does-the-double-click-of-virginia-canyons-sound-every-summer-night) · stage `SENDER` · exploratory

![Left: share of the recordings of each night with a steady row of double clicks, 1 July to 31 August 2018. In July mostly 40 to 90%, from the end of July mostly under 40%. 24 nights are dark, the plan counts them, and 15 of them reach the dashed line of a sixth. For these the bar is the share of the recordings quiet enough for the plan. 38 nights are pale, they were too loud for it, and the bar is the share of all their recordings. Right: how much louder the sea is by night than by day. The difference is greatest at 2 kHz, 18 dB in July and 15 dB in August.](../../experiments/virginia-summer/virginia-summer.png)

## What we did

We listened to every night recording of July and August 2018 from the recorder VAC2018-506, 1,682 recordings of 62 nights, and to 248 by day. Of each we took the first 297 seconds of one hydrophone. A recording counts if at least 12 double clicks follow each other at an even pace. A night counts as sounding if at least a sixth of its recordings do, that is 5 of 25 to 30.

**The rule was tested before the nights were opened.** On 820 other recordings, 400 of them from four places with sperm whales, it found no false row. Of callers made from real double clicks and planted into quiet recordings it found 90% at 18 dB over the background, 53% at 15 dB and none at 12 dB. So it misses faint callers.

## What we found

| | With a row of double clicks |
| --- | ---: |
| By night, recordings quiet enough for the plan | 159 of 585, 27% |
| By day | 0 of 224 |
| Nights that the plan counts | **15 of 24** |
| of these in July | 2 of 2 |
| of these in August | 13 of 22 |

**A second program,** written by another agent from the text of the plan alone, gives the same: 15 of 24 nights, the same ones, and 0 of 224 by day ([output](../../experiments/virginia-summer/second/score.txt)). The two judge 28 of the 1,682 night recordings differently ([output](../../experiments/virginia-summer/results/row-check.txt)), because they do not find quite the same double clicks. It also found what the first text of the plan lacked, above all the pitch of the planted click, on which the test of the rule hung ([notes](../../experiments/virginia-summer/second/notes.md), amendment 1).

The plan drops recordings whose background is more than 10 dB over that of our test recordings, and nights with fewer than 15 left. That took away 38 of 62 nights, nearly all of July.

## Seen after the score

None of this changes the verdict ([output](../../experiments/virginia-summer/results/beside.txt)).

- **Our limit for loud recordings was a poor one.** We had set it on day recordings, and by night the sea there is 10 to 13 dB louder. The rows are in the loud recordings too. With all recordings the double click sounds on **28 of 31 nights in July, on each of the first 27, and on 22 of 31 in August**. Together that is 50 of 62, 81%, so the verdict would be "between" again. The second program finds 48 of 62, and none of the other limits it tried gives a yes.
- **It fades over the summer.** A row stands in 61% of the night recordings of early July, 46% of late July, 30% of early August and 16% of late August. In the louder nights of July more callers are missed, so July is rather too low.
- **The night itself is loudest where the double click is.** By night the sea between the clicks is 13 to 18 dB louder at 1.6 to 2.5 kHz in July, and hardly louder below 1 kHz. The double click has the middle of its sound at 1.9 kHz. This would fit many callers too far away to be heard one by one. We have not shown it: another animal could call at that pitch.
- **The steady pace is real.** If we move every double click by a random time of up to 2 seconds, only 23% of the recordings keep a row ([output](../../experiments/virginia-summer/results/shift.txt)).
- **June 2020 was not silent.** In the click tables the slow trains nearly stop that month, as we wrote in [T-3654](https://github.com/codeproger/whales2human/blob/f824556242cb133d906d36fd9a8b24762cad92d8/theories/current/virginia-ticks.md). By the rule used here 28 of 116 night recordings have a row, on 19 of 29 nights. So the tables miss callers. We have no such count for May, and cannot say how much fewer they had become. One of these recordings, 20200602T060211Z, we had opened before.

## What it means

- **The caller goes on through the summer,** and only by night. With the [earlier recordings](https://github.com/codeproger/whales2human/blob/f824556242cb133d906d36fd9a8b24762cad92d8/theories/current/virginia-ticks.md#what-we-found) it is there from March to August, in different years and at three spots within a few kilometres. *Corrected on 2 January 2027 by @buftio ([#NNNN](https://github.com/DenisSergeevitch/whales2human/pull/NNNN)): we first wrote two spots. The recorder of 2018 [had been dragged some 3 km](../../experiments/dragged-lander/README.md) on 26 June.*
- **It keeps the hours of the New Jersey chorus, and in July nearly its every-night habit, but not in August.** That makes the same kind of caller neither proven nor unlikely. It is another year, place and depth.
- **For the click tables** of [T-2986](../../tools/whale-minutes.md) these nights change nothing. It listened to 63 of our night recordings of July and August, and 34 of them hold a row of double clicks. But its tables have no whale in any of the 63, because from 26 June 2018 the delays at this recorder [no longer fit the array](../../tools/whale-minutes.md). *Corrected on 27 December 2026: we first wrote that we had not looked, and that one should leave these hours out.*

## The summer that was not there

Our plan had 21 nights of July 2020 from the recorder VAC2019-510, and foretold a "no" for them. The files are in the archive and run to 22 July. But the recorder was lifted on 30 June and went on recording out of the water. Its quiet nights would have passed our rule, the forecast would have come true, and it would have meant nothing.

We had taken the dates from the names of the files and had not read the archive's metadata, which end the record on 1 July. The mistake came out through the [temperature test](../../experiments/virginia-warmth/plan.md) of the same pull request: the thermometer on the frame jumps from 10 to 24 °C within two hours. The program was hearing the nights at that moment. Nobody had seen a result, and [amendment 2](../../experiments/virginia-summer/plan.md#amendment-2-27-december-2026-while-the-program-was-hearing-the-nights-before-anybody-saw-a-result) was committed before any was opened. In the 621 recordings that we had from after the lifting there is no row.

**For others who use this archive: check when a recorder was in the water, not only which files there are.**

## Limits

- One recorder, one summer, one hydrophone. We cannot tell how many callers there are or where they sit.
- The false rows were counted on day recordings of this place and on other places. Another sound that comes only on summer nights here, with two beats 3.6 to 5.2 ms apart and an even pace, would pass for the double click.
- 25 to 30 recordings a night are no independent samples, and neither are neighbouring nights. The plan has no error bar for the share of nights.
- In the plan "53 slow trains" of July 2019 are counted in [our own table](https://github.com/codeproger/whales2human/blob/f824556242cb133d906d36fd9a8b24762cad92d8/experiments/virginia-ticks/results/trains.csv.gz) of T-3654, not in the rows of T-2986, which hold 3.

**The gaps between the two beats of these nights** were looked at only after a [forecast](../../experiments/virginia-warmth/forecast-plan.md) of them from the temperature was public. The change with the temperature came true, the level missed by a little ([result](virginia-warmth.md#the-forecast-for-the-summer-of-2018)). The column `gap` stays empty in the tables of the nights, the gaps are in [their own table](../../experiments/virginia-warmth/results/new-pieces.csv).

## Next test

**A mark of the caller beside the gap.** With the gap alone [another season would not settle](virginia-warmth.md#next-test) whether the same callers are back. To learn who it is, somebody needs a recording of a known fish with this sound.

Sound: [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO, kept by NOAA. Click tables: @lemonleks, [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986). Chorus: Zhang and Katsnelson 2021. No sound is published here.
