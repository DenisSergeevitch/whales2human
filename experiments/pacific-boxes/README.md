# Four box arrays off Canada: tools, a first look and the test of 2024

Ocean Networks Canada has [box arrays](https://wiki.oceannetworks.ca/display/PLATFORM/Hydrophone+Arrays) of four hydrophones, about a metre apart, on the sea floor of the north-east Pacific: at the Barkley node (641 m), on Clayoquot Slope (1,314 m), in Cascadia Basin (2,657 m) and at Endeavour (2,195 m). The build is that of the ADEON landers of our [first pages](../adeon/lander.py), and a heading is noted for each. No page of this project has used them.

Owner @abarsegov, with a Claude Code agent. **The first question is answered:** [whales heard at once tend to swim one way here too](../../discoveries/shared-course-pacific.md), +0.21 on 46 runs of dates of 2024 ([output](evaluation.txt), [+0.22 with files that a fault had thrown out](mended.txt), [checks afterwards](after.txt), [echoes and steepness](sides.txt)). The first and last date that the second program printed there are wrong, it sorted by place. The dates run from 18 January to 10 November 2024. Codex found that, and the program is mended. The Barkley node, April to November 2021, was kept for the settings. No sound of the test had been opened when the [second half of the plan](plan.md#second-half-frozen-before-any-sound-of-the-test-is-opened) was frozen. A second test, on other years at Barkley, is being read.

## First look, 27 December 2026

- **What is kept:** all four hydrophones of a place at 64,000 samples a second or more, day and night, in files of five minutes. At Barkley 59,583 sets of four that start at the same millisecond in these eight months, 85% of the time.
- **Clocks and shape:** one source reaches the four hydrophones at times that agree to a hundredth of a sample. 99.7% of 2,008 loud clicks fit one shape of the array, within 1 to 4% of the drawing.
- **The frame stands still.** Its own field and tilt sensor at Barkley: heading within 2.5 degrees over four years, tilt within about 0.1. In Cascadia Basin the heading moves by 8 degrees over three years, slowly.
- **At the other three places nothing shows that the frame turns within minutes, but the check is coarse** ([`turning.py`](turning.py), [output](turning.txt)). From 2024 on the hydrophones there write their own compass into the log. Two of them on one frame share no turn from ten minutes to the next. By a magnetic storm, which all of them felt, a turn of 0.3 degrees on Clayoquot Slope, 0.4 in Cascadia Basin and 0.6 at Endeavour would have been seen. A whale at Barkley drifts by about 0.9 in that time. So a turning frame could not make a common way alone, but a part of it. Whales on opposite sides of the recorder tell the two apart.
- **Whales:** `seek.py` listened to five minutes every three hours. Rows of clicks like those of a sperm whale in 201 of 1,758 files on 93 dates, in every month ([table](seek-BACNH-2021.csv)). An earlier version of this page said 208, a wrong count. Ships and dolphins look alike to a simple finder, so rows of clicks are compared with rows that chance makes, and clicks louder above 8 kHz are left out.
- **Whales heard at once at Barkley in 2021** ([output](development.txt)): 145 whales in pairs on 18 runs of dates drift alike by +0.16, half as much as in the Atlantic. No verdict, this half is for the settings. It comes from whales on the same side of the recorder. The few on opposite sides do not show a common way over the ground. The frame does not turn with them ([output](compass-development.txt)).
- **Neither the frame nor the water moves the picture within minutes** ([`jitter.py`](jitter.py), [output](jitter-development.txt)). Take the steady drift out, and the bearings of two whales heard at once share nothing of their small steps, +0.001 (-0.052 to +0.030). A common trembling of 0.1 degrees would show.
- **Files of 2022 and 2023 that start apart can be used.** In these years most sets of four do not begin together, but each hydrophone keeps its own beginning for days. The clicks tell the three missing numbers ([`apart.py`](apart.py), [output](apart.txt)): bearings come back to 0.1 to 0.2 degrees in the middle. That opens 15,177 sets near whales beside the 7,414 that start together.
- **Beside Clayoquot Slope,** 3.7 km away, an instrument measures the current from the sea floor upwards.

```sh
export ONC_TOKEN=...                                               # free personal key
python3 archive.py about
python3 seek.py BACNH 2021-04-01 2021-12-01 3 seek-BACNH-2021.csv
python3 hear.py index BACNH 2021-04-01 2021-12-01 work/bac21       # clicks and directions, kept outside the checkout
python3 hear.py detect work/bac21 seek-BACNH-2021.csv 8
python3 refill.py work/bac21 work/bac21r 8                            # reads the files that detect had thrown out by mistake, see plan.md
python3 together.py track work/bac21 && python3 together.py count work/bac21
python3 together.py write dev.csv.gz work/bac21 && python3 together.py score dev.csv.gz
python3 power.py work/bac21 && python3 spread.py work/bac21 && python3 seams.py work/bac21
# files that start apart: python3 apart.py index BACNH 2022-01-01 2023-01-01 work/2022a, then clocks and detect, see apart.py
# the test year: python3 hear.py index PLACE 2024-01-01 2025-01-01 work/t24/PLACE for the four places, then
python3 weeks.py read work/t24 8
bash evaluate.sh work/t24 work/result work/current BACNH CQSH CBCH KEMFH      # once, after the reading. current: files of water.py get
# looked at after the score, from the table in the repository
python3 after.py tracks-2024.csv.gz && python3 split.py tracks-2024.csv.gz && python3 split_atlantic.py
python3 carried.py tracks-2024.csv.gz work/current 93              # CQSH, frame 93 degrees
python3 water_runs.py tracks-2024.csv.gz work/current 93
python3 alone.py tracks-2024.csv.gz work/current 93
python3 turn_runs.py tracks-2024.csv.gz > turn-runs.txt
python3 without_water.py tracks-2024.csv.gz work/current 93
python3 sides.py work/t24/BACNH work/t24/CQSH work/t24/CBCH work/t24/KEMFH
```

Recordings: Ocean Networks Canada Society, Barkley Canyon hydrophones deployed 2021-02-10, [doi:10.34943/fcce9ecb-e0e2-47f9-ae0b-426302b06d67](https://doi.org/10.34943/fcce9ecb-e0e2-47f9-ae0b-426302b06d67) for one of the four.

## The two steps before the table of tracks, for all to repeat

@DenisSergeevitch [asked for this](https://github.com/DenisSergeevitch/whales2human/pull/4259#pullrequestreview-6526021424), because `tracks-2024.csv.gz` begins after them. [`gate/`](gate) holds what is needed, worked out from the sound: the slowness of the 83,213 loud clicks that the shapes are fitted to, every click on the 1,045 tracks of all stretches with two whales or more, and the names of the files behind them. The commands need no key, half a minute, [output](gate.txt):

```sh
python3 shared_clicks.py check           # python3 shared_clicks.py make work/t24 wrote the tables, with the clicks of all of 2024
```

- **Does the array fit?** 99.2, 99.2, 99.3 and 99.9% of the loud clicks lie on one ellipsoid, 95% were asked for. The gate can fail: with the three numbers of the clicks mixed among each other 25 to 56% fit. With one hydrophone 0.1 ms late 58 to 98% fit, by which one it is and where, in Endeavour up to 100%. So it finds a wrong clock at some hydrophones only. Whether clocks could make the finding is asked by itself (`python3 slip.py`, ten minutes, no key, [output](slip.txt)): they could not.
- **Is one track of a pair the echo of the other?** None of the 430 pairs, nor of the 87 in the heaviest run of dates. In the middle 17% of the clicks match at one delay, 16% if one track is moved by 20 to 60 seconds, highest 28%. 40% are needed ([every pair](gate/pairs.csv)).
- **What was left out:** five tracks. Four repeat their neighbour at the same moment, one whale read twice. The fifth, of 23 August at Clayoquot Slope, looks like chance.
- **Would an echo be caught?** With half of a track's clicks repeated at one slowly changing delay, in 429 of 430 cases. With 30% in two of three. A weaker echo could pass, but then the pairs would match more often than the moved ones.

## Made-up whales

Before any recording was opened we asked when the program for the landers works with this build.

`made.py` makes three whales at a time and looks for them again ([two examples](made.txt)). `many.py` does it for twelve seas at each of the four depths, 36 whales per depth, with clocks up to 0.3 ms wrong ([output](many.txt)):

| Noise | 641 m | 1,314 m | 2,195 m | 2,657 m | Largest error of the course |
| --- | --- | --- | --- | --- | --- |
| a tenth | 36 of 36 | 36 | 36 | 36 | 1 degree |
| a third | 36 of 36 | 36 | 36 | 36 | 1 degree |
| full | 36 of 36 | 30 | 1 | 0 | 15 degrees |

- **All hangs on the echo from the surface.** At full noise the echo stands about 13 dB above the noise at the two deepest places and is mostly lost. No distance, no way. At 1,314 m there were also five trains that belong to no whale. How loud real echoes are at these places was not known then.
- **The clicks themselves show wrong clocks.** From every side a click must cross the array with the speed of sound. The middle error left over is below half a microsecond where echoes are heard, the largest 6. In full noise it reaches 38 at the deepest place. Clocks therefore have to be found from many hours together.
- **In deep water the echo comes after the next clicks,** up to 3.5 s later. `box.py` therefore takes only delays that agree with the two elevations.

```sh
python3 made.py 1 641 300      # Python 3.11 with numpy, scipy, numba
python3 many.py 300 0.3
python3 runs_needed.py         # reads the tables in ../adeon
```

## The question, and how much it needs

[The plan](plan.md) asks whether whales heard together swim the same way here too. Its first half was written before anything about these recordings was known. It needs bearings only and no echo. [`runs_needed.py`](runs_needed.py) draws from our Atlantic seasons ([output](runs-needed.txt)): with 16 runs of dates a common way as strong as there is found in about 84%, with 8 runs in 64%.

A [second question](plan.md#second-question-first-half-are-surely-different-whales-alike-minutes-later-here-too), written before anything was known too: are whales that are surely two alike in course, depth and pace minutes later? That one needs distances, so it hangs on the echoes.

**What the made-up whales do not show:** flat water, one kind of click, no other animals and no echoes of the sea floor.
