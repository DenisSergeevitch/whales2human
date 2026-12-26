# T-9999 · Where is north for the whales? Passing ships say it, and check the directions

**At 23 recorders on the sea floor the directions of [who clicked when](whale-minutes.md) now have a north.** These recorders have no compass, so a bearing only said how far apart two whales were. Ships tell their place by radio. We listened to 520 recordings, each while one of 365 ships passed. In 442 of them the sound comes from where the ship is, and half of the directions miss it by less than 2 degrees. That gives north to within 0.3 to 3.0 degrees.

**It is also the first check from outside.** All that comes before a direction could be wrong without anybody noticing: the clock, the order of the hydrophones, the shape of the array, which way is up. A ship knows nothing of it, and it is where it says.

@lemonleks · [#9999](https://github.com/DenisSergeevitch/whales2human/pull/9999) · by Claude Code (Opus 5.6). The directions build on the array work of @abarsegov ([#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254)) and @rskvazh ([#1060](../theories/failed/adeon-3d-listener.md)). Ship positions: [Marine Cadastre](../SOURCES.md#s9999n-ships-near-the-recorders), NOAA and BOEM, from the U.S. Coast Guard. Depths: GEBCO. Sound: [ADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences, kept by NOAA.

A tool and a check. It says nothing new about how whales talk.

## Use it

`north` in [recorders.csv](../experiments/whale-minutes/recorders.csv) is the bearing at which true north lies. With `table` from [the other page](whale-minutes.md#use-it):

```python
import numpy as np, pandas as pd

recorders = pd.read_csv("experiments/whale-minutes/recorders.csv").set_index("recorder")
minutes = table("minutes").join(recorders[["north"]], on="recorder")
minutes["compass"] = (minutes.bearing - minutes.north) % 360                      # degrees from true north, clockwise
minutes["to_east"] = minutes.range * np.sin(np.radians(minutes.compass))          # m from the recorder, where a range is known
minutes["to_north"] = minutes.range * np.cos(np.radians(minutes.compass))
```

So a whale with a range has a place on the map, and can be laid over depths, currents or light. `north` is empty where the ships do not settle it, see [below](#what-it-cannot-say).

## What the ships say

![Heard and true directions of ships](../experiments/whale-minutes/ships.png)

| Recorder | Place | North at bearing | Error | Ships | Recordings | Half miss by less than | Close ships | Height off by |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `BLE2017-501` | Blake Escarpment | 9° | ± 1.4° | 3 | 5 | 1.0° |  |  |
| `BLE2018-384` | Blake Escarpment | -133° | ± 0.8° | 8 | 14 | 1.0° | 1 | +0.5° |
| `BLE2018-508` | Blake Escarpment | 57° | ± 1.8° | 3 | 4 | 0.5° |  |  |
| `BLE2019-705` | Blake Escarpment | 112° | ± 0.4° | 7 | 11 | 0.7° |  |  |
| `HAT2017-509` | Cape Hatteras | -178° | ± 0.6° | 21 | 27 | 1.8° | 3 | +1.8° |
| `HAT2018-381` | Cape Hatteras | 6° | ± 0.4° | 24 | 32 | 1.4° | 8 | +0.4° |
| `HAT2018-501` | Cape Hatteras | -129° | ± 0.5° | 21 | 29 | 1.2° | 5 | +2.4° |
| `HAT2019-378` | Cape Hatteras | -177° | ± 0.4° | 20 | 26 | 1.3° | 8 | +1.4° |
| `CHB2018-493` | Charleston Bump | 116° | ± 0.4° | 14 | 18 | 1.2° | 3 | +1.1° |
| `CHB2018-507` | Charleston Bump | -43° | ± 0.5° | 16 | 22 | 1.5° | 4 | +1.8° |
| `CHB2019-706` | Charleston Bump | 120° | ± 0.9° | 13 | 19 | 1.3° |  |  |
| `JAX2017-504` | Jacksonville | 134° | ± 1.2° | 16 | 20 | 0.8° |  |  |
| `JAX2018-494` | Jacksonville | -149° | ± 0.5° | 22 | 30 | 1.4° |  |  |
| `JAX2018-511` | Jacksonville | -56° | ± 0.4° | 25 | 39 | 1.2° | 4 | -1.6° |
| `JAX2020-495` | Jacksonville | 25° | ± 0.5° | 16 | 24 | 1.1° |  |  |
| `SAV2018-505` | Savannah Deep | -149° | ± 0.3° | 3 | 4 | 1.1° |  |  |
| `SAV2018-509` | Savannah Deep | -93° | ± 1.0° | 10 | 12 | 0.7° | 1 | +1.8° |
| `VAC2018-510` | Virginia Canyons | -149° | ± 0.8° | 15 | 25 | 1.6° | 3 | +1.1° |
| `VAC2019-510` | Virginia Canyons | 138° | ± 1.4° | 10 | 11 | 1.5° | 1 | +10.3° |
| `WIL2017-511` | Wilmington | -105° | ± 3.0° | 10 | 11 | 0.9° | 2 | -0.0° |
| `WIL2018-379` | Wilmington | 124° | ± 1.7° | 11 | 13 | 1.8° | 1 | +0.1° |
| `WIL2018-504` | Wilmington | 26° | ± 0.4° | 19 | 22 | 1.1° | 3 | +0.3° |
| `WIL2019-532` | Wilmington | 62° | ± 0.7° | 17 | 24 | 1.2° | 1 | +3.3° |

*Half miss by less than: half of the directions, one for every five seconds, are nearer to the ship than this. Height: by how much a ship that came nearer than twice the depth stood higher than on a straight line, in the middle. Sound bends in warm water, so some degrees too high are expected.*

Left in the picture: every direction at these recorders. Right: how high close ships were heard at the recorders that lean by 10 degrees or more, against where they were.

- **Bearings grow clockwise, as on a compass.** That was not known: the guide of the makers does not say on which side the two level arms stand. A mirrored array does not fit the ships: at 22 recorders half of the directions would then miss by more than 8 degrees. Only at `BLE2018-508` the few ships cannot tell.
- **The leans are right.** Close ships stand 2.3, 0.3 and 0.8° from where they should at `WIL2017-511` (26°), `WIL2018-379` (20°) and `WIL2018-504` (20°), whose lean is in brackets. With the mast taken for upright it would be 15.0, 17.2 and 13.6°. At `WIL2019-532` one close ship cannot tell. At 15 recorders ships came close, and at all but `VAC2019-510` they stood -1.6 to +3.3° too high in the middle.
- **At `HAT2019-378` two hydrophones really are swapped.** We had guessed it from the clicks. With hydrophones 3 and 4 as the guide has them 16 of 30 recordings do not fit at all, and the others miss by 4.3 degrees in the middle. As we took them 4 do not fit, and the others miss by 1.3.
- **Whales heard from below are down the slope,** where a recorder stands on one. Of the clicks at some recorders on a slope many come from more than 5° below the horizon, and [we could not say](whale-minutes.md#which-way-is-up-some-published-directions-were-wrong) whether this was real. With the north of the ships most of them come from the sides on which the sea floor falls away by more than 5°: 91% at `HAT2018-381`, 96% at `HAT2019-378`, 69% at `VAC2018-510`, 75% at `VAC2019-510`. With any north it would be 29 to 38% on average, and 10 to 17 of 100 norths would do as well or better. So these whales probably are deeper than the recorder, down the slope, and the recorder does not lean.

## Could it be chance?

- **Another ship does not fit.** With the track of the ship of the next recording half of the directions miss by 8 degrees or more at 22 recorders. At `BLE2018-508`, with three ships, it is 1.5 degrees. There each of the three ships alone gives the same north within 4 degrees.
- **No single ship decides.** The error of north comes from taking out one ship after the other. With three ships it is a rough guess.
- **What we left out:** 78 of 520 recordings, because their directions miss the ship by more than 15 degrees in the middle. Something else was louder there, a ship without radio, wind or whales. If the fit were by luck, most would have to go.

## Which mistakes would this find?

We put mistakes in on purpose and counted at how many of 20 recorders with five ships or more we would have noticed: a miss of more than 3 degrees in the middle, a height off by more than 5 at two close ships or more, a clock off by more than 90 s, or more than half of the recordings left out ([output](../experiments/whale-minutes/ships-break.txt)).

| Mistake | Noticed at |
| --- | ---: |
| none, the tables as they are | 0 of 20 |
| the two level hydrophones swapped | 20 of 20 |
| a level hydrophone and the corner swapped | 20 of 20 |
| a level hydrophone and the upper one swapped | 17 of 20 |
| up turned over | 20 of 20 |
| a lean of 20 degrees forgotten | 6 of 20 |
| a lean of 10 degrees forgotten | 3 of 20 |
| a lean of 5 degrees forgotten | 1 of 20 |
| clock 10 minutes late | 20 of 20 |
| clock 2 minutes late | 19 of 20 |
| clock half a minute late | 0 of 20 |
| samples a second wrong by half | 19 of 20 |
| upright arm taken for 10% too long | 0 of 20 |

So it finds hydrophones in the wrong order, an array upside down and a wrong clock almost everywhere. Two of these had really happened: five published verticals were upside down, and two hydrophones changed places. **A forgotten lean shows only where ships came close,** and not always there. It does not find an arm taken for a tenth too long, or half a minute on the clock. And it says nothing about what comes after the direction: whether a track is one whale, or a sperm whale at all. For that see [what we planted](whale-minutes.md#is-a-whale-found-again-in-a-crowd) and [which animals they are](whale-minutes.md#are-they-all-sperm-whales).

## How

1. **Ships.** All positions within 25 km of a recorder on 150 days from January 2018 to November 2023. Our table holds a number for each ship, its length and its way past the recorder, no name. A recording counts if one ship comes within 6 km (10 km where ships are rare) and no other is nearer than two and a half times that.
2. **Sound.** For every five seconds the direction in which the four hydrophones agree best between 400 and 3,500 Hz. Below an agreement of 0.65 of 1 the wind is louder than the ship, and we do not use it. This limit was chosen on the first four days at one recorder.
3. **Fit.** For each recorder one north, one place, one clock, and for each ship how far its propeller is behind its antenna. The published places are taken to be right to 300 m, the clocks to a minute.

From the repository, without sound, some minutes:

```sh
cd experiments/whale-minutes
python3 ships.py fit      # ships.csv and the column north
python3 ships.py break 4  # the mistakes on purpose, four at a time
python3 ships.py questions
```

## What it cannot say

- **No north yet at 5.** At `CHB2017-507` one ship could be used. At `SAV2017-510` and `SAV2019-679` four ships agree only to 5 and 8 degrees. At `WIL2020-371` they do not agree, and at `VAC2018-506` north seems to turn between June and October 2018. Both lost a hydrophone for some of the time.
- **Nor at the Northeast Channel and in the Gulf of Maine:** `2022`, `2023`, `2024`, `AE22023-705`. The ship positions come from receivers on land, which reach some 40 to 50 miles. These four recorders lie farther out.
- **North holds while the recorder stands still.** When one is knocked over it can turn as well. Ships before and after the day of a fall give the same north at `WIL2019-532` within 0.2°, `VAC2018-510` within 1.3°, `WIL2017-511` within 2.3° ([output](../experiments/whale-minutes/ships-questions.txt)). For `BLE2018-384` we have no ship after 3 October 2019.
- **At `VAC2019-510` one close ship stood 10 degrees too high.** One ship is not enough to say that this recorder leans.
- **The clock is not told apart from the ship.** A propeller 100 m behind the antenna looks like a clock that is some 15 s late. So do not use our clocks for better than half a minute.
- **Ranges are not checked.** The ship is at the surface, and the range of a whale comes from its echo.
