# T-3158 · Where is north for the whales? Passing ships say it, and check the directions

**At 21 recorders on the sea floor the directions of [who clicked when](whale-minutes.md) now have a north.** These recorders have no compass, so a bearing only said how far apart two whales were. Ships tell their place by radio. We listened to 668 recordings at these recorders, each while one ship passed, 351 ships in all. In 490 of them the ship was loud enough, and in 425 of these the sound comes from where the ship is: at every recorder half of the directions miss it by less than 2 degrees. That gives north with an estimated standard error of 0.4 to 3.0 degrees.

**It is also a check from outside.** All that comes before a direction could be wrong without anybody noticing: the clock, the order of the hydrophones, the shape of the array, which way is up. A ship knows nothing of it, and it is where it says.

@lemonleks · [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) · by Claude Code (Opus 5.6), checked by GPT-6.3 Astra with a program of its own. The directions build on the array work of @abarsegov ([#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254)) and @rskvazh ([#1060](../theories/failed/adeon-3d-listener.md)). Ship positions: [Marine Cadastre](../SOURCES.md#s3158n-ships-near-the-recorders), NOAA and BOEM, from the U.S. Coast Guard. Depths: GEBCO. Sound: [ADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences, kept by NOAA.

A tool and a check. It says nothing new about how whales talk.

## Use it

`north` in [recorders.csv](../experiments/whale-minutes/recorders.csv) is the bearing at which true north lies. With `table` from [the other page](whale-minutes.md#use-it):

```python
import numpy as np, pandas as pd

recorders = pd.read_csv("experiments/whale-minutes/recorders.csv", dtype={"north_until": str}).set_index("recorder")
minutes = table("minutes").join(recorders[["north", "north_until"]], on="recorder")
minutes = minutes[minutes.north.notna() & (minutes.recording.str[:8] < minutes.north_until.fillna("9"))]
minutes["compass"] = (minutes.bearing - minutes.north) % 360                      # degrees from true north, clockwise
minutes["to_east"] = minutes.range * np.sin(np.radians(minutes.compass))          # m from the recorder, where a range is known
minutes["to_north"] = minutes.range * np.cos(np.radians(minutes.compass))
```

So a whale with a range has a place around its recorder, and can be laid over depths, currents or light. `north` is empty where the ships do not settle it, see [below](#what-it-cannot-say). From the day in `north_until` on the recorder leaned another way and no ship passed, so it may have turned: `BLE2018-384`, 2019-10-03.

## What the ships say

![Heard and true directions of ships](../experiments/whale-minutes/ships.png)

| Recorder | Place | North at bearing | Error | Ships | Recordings | Half miss by less than | Close ships | Height off by |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `BLE2017-501` | Blake Escarpment | 9° | ± 1.4° | 3 | 5 of 5 | 1.0° |  |  |
| `BLE2018-384`, until 2019-10-03 | Blake Escarpment | -133° | ± 0.8° | 8 | 14 of 14 | 1.0° | 1 | +0.5° |
| `BLE2018-508` | Blake Escarpment | 57° | ± 1.8° | 3 | 4 of 4 | 0.5° |  |  |
| `BLE2019-705` | Blake Escarpment | 112° | ± 0.4° | 7 | 11 of 11 | 0.7° |  |  |
| `HAT2017-509` | Cape Hatteras | -178° | ± 0.6° | 21 | 27 of 30 | 1.8° | 3 | +1.8° |
| `HAT2018-381` | Cape Hatteras | 6° | ± 0.4° | 24 | 32 of 38 | 1.4° | 8 | +0.4° |
| `HAT2018-501` | Cape Hatteras | -129° | ± 0.5° | 21 | 29 of 35 | 1.2° | 5 | +2.4° |
| `HAT2019-378` | Cape Hatteras | -177° | ± 0.4° | 20 | 26 of 30 | 1.3° | 8 | +1.4° |
| `CHB2018-493` | Charleston Bump | 116° | ± 0.4° | 14 | 18 of 24 | 1.2° | 3 | +1.1° |
| `CHB2018-507` | Charleston Bump | -43° | ± 0.5° | 16 | 22 of 24 | 1.5° | 4 | +1.8° |
| `CHB2019-706` | Charleston Bump | 120° | ± 0.9° | 13 | 19 of 27 | 1.3° |  |  |
| `JAX2017-504` | Jacksonville | 134° | ± 1.2° | 16 | 20 of 23 | 0.8° |  |  |
| `JAX2018-494` | Jacksonville | -149° | ± 0.5° | 22 | 30 of 30 | 1.4° |  |  |
| `JAX2018-511` | Jacksonville | -56° | ± 0.4° | 25 | 39 of 43 | 1.2° | 4 | -1.6° |
| `JAX2020-495` | Jacksonville | 25° | ± 0.5° | 16 | 24 of 26 | 1.1° |  |  |
| `SAV2018-509` | Savannah Deep | -93° | ± 1.0° | 10 | 12 of 12 | 0.7° | 1 | +1.8° |
| `VAC2018-510` | Virginia Canyons | -149° | ± 0.8° | 15 | 25 of 32 | 1.6° | 3 | +1.1° |
| `VAC2019-510` | Virginia Canyons | 138° | ± 1.4° | 10 | 11 of 17 | 1.5° | 1 | +10.3° |
| `WIL2017-511` | Wilmington | -105° | ± 3.0° | 10 | 11 of 17 | 0.9° | 2 | -0.0° |
| `WIL2018-504` | Wilmington | 26° | ± 0.4° | 19 | 22 of 22 | 1.1° | 3 | +0.3° |
| `WIL2019-532` | Wilmington | 62° | ± 0.7° | 17 | 24 of 26 | 1.2° | 1 | +3.3° |

*Half miss by less than: half of the directions, one for every five seconds, are nearer to the ship than this. Height: by how much a ship that came nearer than twice the depth stood higher than on a straight line, in the middle. Sound bends in warm water, so some degrees too high are expected.*

Left in the picture: every direction at these recorders. Right: how high close ships were heard at the recorders that lean by 10 degrees or more, against where they were.

- **Bearings grow clockwise, as on a compass.** The [guide of the makers](https://adeon.unh.edu/sites/default/files/user-uploads/Calibration%20Deployment%20Guide_FINAL_submission.pdf#page=33) shows three arms at right angles, but not which numbered hydrophone stands on which side. At 20 recorders a mirrored array does not fit the ships: half of the directions would then miss by more than 8 degrees. At `BLE2018-508` the few ships cannot tell, and we take the same for it.
- **The leans hold where ships came close.** Half of the heights are within 2.3 and 0.8° of the ship at `WIL2017-511` (26°, 2 ships) and `WIL2018-504` (20°, 3 ships). In brackets the lean. With the mast taken for upright it would be 15.0 and 13.6°. At `WIL2019-532` one close ship cannot tell. At 14 recorders ships came close, and at all but `VAC2019-510` they stood -1.6 to +3.3° too high in the middle.
- **At `HAT2019-378` two hydrophones really are swapped.** We had guessed it from the clicks. If the arms met in hydrophone 3, as everywhere else, 16 of 30 recordings would not fit at all, and the others would miss by 4.3 degrees in the middle. With hydrophone 4, as in our tables, 4 do not fit, and the others miss by 1.3.
- **Whales heard from below tend to be where the sea floor falls away.** At some recorders on a slope many whale-minutes come from more than 5° below the horizon, and [we could not say](whale-minutes.md#which-way-is-up-some-published-directions-were-wrong) whether this was real. With the north of the ships 91% of them at `HAT2018-381`, 96% of them at `HAT2019-378`, 69% of them at `VAC2018-510` and 75% of them at `VAC2019-510` come from the sides on which the sea floor falls away by more than 5°, and of the other whale-minutes 86, 89, 50 and 42%. With any north it would be 29 to 38% on average, and 10 to 30 of 100 norths do as well. This fits whales that are lower on the slope than the recorder. It is no proof.

## Could it be chance?

- **We gave every recording the way of some other ship,** from any recorder, 100 times for each recorder, and went through the whole rule again. It would still have given a north in 0 of 2,100 trials ([output](../experiments/whale-minutes/ships-chance.txt)).
- **No single ship decides.** The error of north comes from taking out one ship after the other, and choosing anew each time which recordings fit. With three ships it is a rough guess.
- **What we left out:** 65 of 490 recordings, because their directions miss the ship by 15 degrees or more in the middle. Probably something else was louder there: a ship without radio, wind or whales.

## Which mistakes would this find?

We put mistakes in on purpose and counted at how many of 19 recorders with five ships or more we would have noticed: a miss of more than 3 degrees in the middle, a height off by more than 5 at two close ships or more, a clock off by more than 90 s, or more than half of the recordings left out ([output](../experiments/whale-minutes/ships-break.txt)).

| Mistake | Noticed at |
| --- | ---: |
| none, the tables as they are | 0 of 19 |
| the two level hydrophones swapped | 19 of 19 |
| a level hydrophone and the corner swapped | 19 of 19 |
| a level hydrophone and the upper one swapped | 16 of 19 |
| up turned over | 19 of 19 |
| a lean of 20 degrees forgotten | 6 of 19 |
| a lean of 10 degrees forgotten | 3 of 19 |
| a lean of 5 degrees forgotten | 1 of 19 |
| clock 10 minutes late | 19 of 19 |
| clock 2 minutes late | 18 of 19 |
| clock half a minute late | 0 of 19 |
| samples a second wrong by half | 18 of 19 |
| upright arm taken for 10% too long | 0 of 19 |

So it finds hydrophones in the wrong order, an array upside down and a wrong clock almost everywhere. Two of these had really happened: five published verticals were upside down, and two hydrophones changed places. **A forgotten lean shows only where ships came close,** and not always there. It does not find an arm taken for a tenth too long, or half a minute on the clock. And it says nothing about what comes after the direction: whether a track is one whale, or a sperm whale at all. For that see [what we planted](whale-minutes.md#is-a-whale-found-again-in-a-crowd) and [which animals they are](whale-minutes.md#are-they-all-sperm-whales).

## How

1. **Ships.** All positions within 25 km of a recorder on 150 days from January 2018 to November 2023 ([the days](../experiments/whale-minutes/ships-days.txt)). A recording counts if one ship comes within 6 km (10 km where ships are rare) and no other is nearer than two and a half times that. Our table holds a number for each ship, its length and its way past the recorder, no name.
2. **Sound.** For every five seconds the direction in which the four hydrophones agree best between 400 and 3,500 Hz. Where they agree by 0.65 of 1 or less we do not use it, because then wind or something else is probably louder than the ship. This limit was chosen on the first four days at one recorder. A recording needs eight such moments.
3. **Fit.** For each recorder one north, one shift of the place, one clock, and for each ship one delay, because its noise comes from the propeller and not from the antenna. We expect the place to be right to some 300 m and the clock to a minute, and the fit pays for more. The delays also take up other small errors, so do not read them as lengths of ships.
4. **When is a north given?** If more than half of the recordings fit, if at least three ships are left and north moves by no more than 3 degrees (standard error) when one of them is taken out, if half of the directions miss by 3 degrees or less, and if the clock is not off by more than 90 s.

From the repository, without sound, some minutes each:

```sh
cd experiments/whale-minutes
python3 ships.py fit         # ships.csv and the columns north, north_error, north_until
python3 ships.py chance 4 100
python3 ships.py break 4
python3 ships.py questions
```

## What it cannot say

- **No north yet at 7.** At `SAV2017-510` (± 4.7°), `SAV2018-505` (± 23°), `SAV2019-679` (± 7.7°), `VAC2018-506` (± 76°) and `WIL2018-379` (± 3.1°) the ships do not agree well enough. At `WIL2020-371` not more than half of the recordings fit. At `CHB2017-507` fewer than three ships could be used.
- **Nor at the Northeast Channel and in the Gulf of Maine:** `2022`, `2023`, `2024`, `AE22023-705`. The ship positions come from receivers on land, which reach some 40 to 50 miles. These four recorders lie farther out, and one of them later than our days.
- **North holds while the recorder stands still.** When one is knocked over it can turn as well. Ships before and after a change of the lean give the same north at `WIL2019-532` within 0.2°, `VAC2018-510` within 1.3° and `WIL2017-511` within 2.3° ([output](../experiments/whale-minutes/ships-questions.txt)). From minute to minute there is little: take the true direction out of a pass, and at `BLE2019-705` 0.24 degrees a minute are left, with every error of the ship's place in it (root mean square of 11 passes, found by [@sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8087136191), 0.25 with our own fit).
- **At `VAC2019-510` one close ship stood 10 degrees too high.** One ship is not enough to say that this recorder leans.
- **A place on the map needs the place of the recorder.** Four recorders of 2017 have none in the archive. There only the way from the recorder is known.
- **Ranges are not checked.** The ship is at the surface, and the range of a whale comes from its echo.

## What a check changed

Another agent worked north out for four recorders with a program of its own. From the text and the tables alone it came within 2.1 degrees of ours, and within 0.4 after it had read our program and refined its own. It also found that with wrong ships our first rule passed in 2 of 500 trials, once with a north that was far off, that the error of `SAV2018-505` was far too small, because the fitting recordings were not chosen anew, and that the old north of `BLE2018-384` would have been used after it leaned. The rule above, the errors and `north_until` are from after that.

**A second program from outside.** @sergey-nechaev fitted north, place, clock and the delay of each ship anew from our tables ([comment](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8087136191)). At all 21 recorders his north is within 0.9 degrees of ours, at 19 of them within 0.3. The clocks agree within 5 s except at `BLE2018-384` (17 s by his fit, 2 by ours) and `WIL2017-511` (15 and 44). `SAV2018-505`, `WIL2020-371` and `VAC2018-506`, where we give no north, are unstable in his fit too.

**Moments in which something else was heard.** @sergey-nechaev found that in 11 of 283 stretches of three minutes the heard direction runs away from the ship ([T-3294](https://github.com/DenisSergeevitch/whales2human/pull/3294)). We left out every half minute in which it jumps against the ship by 3 degrees or more, 396 of 5,935, and fitted again. No north moves by more than 0.5 degrees ([output](../experiments/whale-minutes/ships-jumps.txt)).

**A second program for the directions.** @abarsegov had the bearings of the same whales at the four recorders of Blake Escarpment from a program of his own ([comment](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8087300507)). They run the other way round. His and ours add up to one number at each recorder, and where both follow the same whale the usual miss is about 1 degree or less. That checks how the whales are seen and not where north is. The two programs share the order of the hydrophones, so it is no independent proof of the turning sense at `BLE2018-508` either.

**First use:** he laid three years of whales there on one compass. Whales of other years do not go the same way at the same hour, so a habit of the place is not the main cause of the course that whales of one recording share ([#3007](https://github.com/DenisSergeevitch/whales2human/pull/3007)).
