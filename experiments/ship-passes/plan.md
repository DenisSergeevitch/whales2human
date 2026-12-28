# After a ship has passed, do sperm whales click less?

Plan of 24 December 2026, @NikitaZhidkov with Claude Code. Committed before the score.

## Question

Sperm whales click to find food and to stay in touch. Does a loud ship change how much they click, even after it has gone? If so, we would have a yardstick: how a known loud sound changes the sperm whale sound on one recorder. This project looks for whales that react to each other's sounds, and has no such yardstick. [T-2672](https://github.com/DenisSergeevitch/whales2human/pull/2672) tried killer whale calls for this, and the days of the visits were too uncertain. A ship's passage is dated to a few minutes by the ship itself.

**Test.** From 45 to 105 minutes after a ship has passed within 6 km of a sea floor recorder, are there fewer sperm whale clicks than on nearby days, at the same hour, that began the same way and had no ship?

## Closest results

- [Azzara, von Zharen and Newcomb 2013](https://doi.org/10.1121/1.4828819): one recorder in the Gulf of Mexico, 36 days of 2001, 27 passages. 32% fewer clicks as the ship came near, and 23% fewer in the 35 minutes after it than in the 35 minutes before. The ships were known by ear only. **23% is the size we look for.** One of our recorders (W) stood about 1.5 km from theirs.
- A thesis on drifting recorders off California [reports](https://scholarworks.calstate.edu/downloads/3r0752545) that the chance to hear sperm whales fell by 15% after loud sound events.
- Here, [T-2495](../../theories/current/ship-noise-classifier.md) and [T-477](../../theories/current/ship-noise.md) are about codas in ship noise, and [T-1848](../../theories/current/ais-quiet-windows-and-openwhale.md) about noise from ship tracks. [T-2164](../../theories/failed/gulf-males.md) and [T-397](../../theories/failed/gulf-presence.md) used one of our two click tables for questions about classes of whales. None asked about ships. We found no published test with tracked ships and sperm whale clicks over the hours after.

What separates the explanations: a loss that comes after the ship and has no mirror image before it.

## Data

| What | Source | Terms |
| --- | --- | --- |
| Clicks per 5 minutes at Mississippi Canyon (MC), 2015 and 2016 | Hildebrand 2019, [S397G](../../SOURCES.md#s397g-gulf-click-classes) | CC0 |
| Clicks per minute at three recorders (N, S, W) in June to October 2015 and at S again from September 2016 | Li and Sidorovskaia 2020, [GRIIDC R4.x261.000:0022](https://doi.org/10.7266/N7TM78RW), new here | CC0 |
| Ship tracks of the Gulf of Mexico, 2015 and seven months of 2016 | NOAA and BOEM, [MarineCadastre](https://hub.marinecadastre.gov/pages/vesseltraffic), `AISVesselTracks2015.zip` and part of `AISVesselTracks2016.zip` | US public domain |

Checksums: [inputs.sha256](inputs.sha256). The clicks were found by programs. The tracks come from the ships' own radio reports (AIS). [passes.py](passes.py) turns them into closest approaches, kept here without ship numbers: [2015](passes_2015.csv), [2016](passes_2016.csv). Of 2016 we have January, February and August to December.

**Can the times be trusted?** The authors of the MC table cut out the minutes in which a program heard a ship. In 2015, 79% of the ships that passed within 2 km have such a cut within 20 minutes (6% two days off), and its middle lies 0 minutes from our time (middle half −2 to +2). At 4 to 6 km it is 17%. In 2016 few ships were cut out.

## Why not Alaska, and why not the cut-out times

- **Kenai slope, Alaska,** was our first choice, for its 45,000 hours of the table of T-2672. In seven months of ship positions only 10 ships of 60 m or more came within 30 km. That makes about 80 in all, with whales clicking before perhaps 40 of them. Too few.
- **The cut-out times** at Mississippi Canyon, Green Canyon and Dry Tortugas give 13,000 stretches in 2010 to 2017. But only about half of those of 20 to 30 minutes at MC match a tracked ship, one in eight at Green Canyon and almost none at Dry Tortugas. And in the hour *before* them clicks are rarer (36% of hours, 21% where no ship is known) than at other times (53%). The program that finds ships seems to hear them better when no whale clicks. So these times depend on the whales. We use tracked ships only.

## What was already seen

- Coverage, the share of time with clicks, ship counts.
- The numbers just given about the hour before the cut-out stretches.
- **By mistake, one count from after such stretches.** A first program mixed up before and after. Of the lone cut-out stretches of 2010 to 2017 it showed clicks in the hour after 900 of 1,911 at MC, 482 of 2,134 at Green Canyon and 66 of 874 at Dry Tortugas. The hour before, rounded to hundreds, gave 800, 500 and 100. So whales do not all vanish after them. This is a hint for the MC part, 170 of our 769 passages. The question and the comparison existed before. The planned set (tracked ships, other recorders, 45 to 105 minutes) was fixed later, on made-up passages, and nothing from after a tracked passage has been looked at.

## Counts before the score

[results/count.txt](results/count.txt)

| Recording | Days | Ships within 6 km | Another within 2 h | Not recorded before | No clicks in the hour before | **Clicks in the hour before** |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| MC 2015 | 327 | 459 | 109 | 51 | 167 | **132** |
| MC 2016 | 206 | 142 | 23 | 15 | 66 | **38** |
| N 2015 | 118 | 499 | 138 | 240 | 5 | **116** |
| S 2015 | 117 | 598 | 174 | 266 | 23 | **135** |
| W 2015 | 116 | 1,857 | 1,117 | 518 | 12 | **210** |
| S 2016 | 112 | 306 | 76 | 79 | 13 | **138** |

N, S and W count ships of the whole year, so most of "not recorded" lies outside their four months. In all **769 passages**. Passages without enough comparison days will be lost from these.

## Rules

- **Passage.** Closest approach within 6 km at 5 knots or more. This is about the distance at which the ships of Azzara and others were audible for half an hour. The time on a track comes from the way covered at even speed. A hole in the radio reception of up to 3 hours is bridged by a straight line if that gives 3 to 40 knots. No other such passage within 2 hours. Fishing vessels (types 30, 1001, 1002) are left out. Slower ships are not passages.
- **Bins.** 5 minutes. At MC a bin counts if at least 299 of its 300 seconds were kept. In the other table outages are not marked: more than 12 hours without any click count as not recorded. Counts are cut at the 95% point of the bins with clicks in each recording.
- **Before.** The state is made of the hour from 105 to 45 minutes before the closest approach (thirds of all hours with clicks) and the hour before that (none, below or above the median). Only passages with clicks in the hour from 105 to 45 minutes before count.
- **After.** Mean clicks per bin from 45 to 105 minutes after. At 45 minutes a ship of 10 knots is 14 km away. At least three quarters of the bins must be recorded, before and after.
- **Comparison.** Times in the same recording, 2 to 30 days away, within an hour of the same time of day, no passage within 2 hours, the same state before. If they fall on fewer than 5 days, the state of the last hour alone is used. If still fewer, the passage is left out and counted.
- **Score.** Missing share = 1 − (sum of clicks after passages) / (sum expected). 0 means no change, 1 means silence.
- **Mirror.** The same with time turned round: passages with clicks after, looking back at the hour before. If ships only come when whales are few, or noise hides clicks on both sides, the mirror shows it too.
- **Range.** Whole calendar weeks drawn again 4,000 times, all recorders of a week together.

| Answer | Condition |
| --- | --- |
| Yes, fewer clicks after a ship | the 95% range is above 0, the share is at least .08, it is larger than the mirror (5% point of the difference above 0), and it stays at .04 or more without any one of the six recordings |
| No, not by a fifth | the 95% range ends below .20 |
| Undecided | otherwise |

Reported only, without a verdict: the share of bins with any click (silence), steps of 15 minutes from 15 to 120 minutes (how long), each recording, passages with no clicks before (do fewer whales begin?), fishing vessels, ships of 100 m or longer, and passages within 3 km.

## Can the test see it? Can it be fooled?

[results/trials.txt](results/trials.txt). 200 made-up sets a row. The real passages are moved by whole days to times without ships in the same recording. The clicks stay as recorded, with their own rhythm, gaps and shared busy weeks.

| Planted | yes | no | undecided |
| --- | ---: | ---: | ---: |
| Nothing | .01 | .97 | .02 |
| Noise hides 30% of clicks for 105 minutes, before and after alike | .05 | .01 | .94 |
| Ships come where whales are few | .05 | .13 | .82 |
| 12% of clicks gone after | .43 | .39 | .18 |
| **23% of clicks gone after** | **.96** | .01 | .04 |
| 32% of clicks gone after | 1.00 | .00 | .00 |
| All silent after 23% of passages | .80 | .01 | .19 |

The made-up sets hold about 920 passages, more than the real one can (769), because moved passages meet clicks more often. So the real power is somewhat lower. A loss of 12% may well be missed.

## What it cannot show

- **Which whale heard what.** Nobody listened to the sound, and no caller is known. The three recorders of the second table can hear whales up to about 25 km away. Many of these are far from the ship. That makes any reaction look smaller than it is, as it did in 2001.
- **Whether whales fell silent, turned away or swam off.** All of these leave fewer clicks.
- **Noise that hides clicks only after the ship.** A ship may be louder behind than ahead. The mirror cannot catch this. At N, S and W a click must stand out from the noise of its 10 minutes, so this could happen. At MC a click needs a fixed loudness, so it should matter less there.
- **Reactions that end within 45 minutes.** The steps from 15 minutes on are reported, but there noise can hide clicks.
- Ships that sent no radio report, or in holes of the reception, are in the comparison times. This makes a loss look smaller.

## Commands

Python with numpy, and pyogrio for the first two. One processor.

```sh
python3 -I passes.py 2015 GulfOfMexico.gdb passes_2015.csv     # from AISVesselTracks2015.zip
python3 -I passes.py 2016 GulfOfMexico.gdb passes_2016.csv     # January, February, August to December of AISVesselTracks2016.zip
python3 -I ships.py HARP_ZIP LADC_ZIP passes_2015.csv passes_2016.csv count
python3 -I ships.py HARP_ZIP LADC_ZIP passes_2015.csv passes_2016.csv trials 100 101
python3 -I ships.py HARP_ZIP LADC_ZIP passes_2015.csv passes_2016.csv score
```
