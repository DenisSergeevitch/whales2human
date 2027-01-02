# Our pages on click pace without the night callers of Virginia Canyons

**No verdict changes. Four numbers were too large.** Beside the two recorders at Virginia Canyons something clicks every 1.5 to 2 seconds, mostly by night, and @codeproger showed in [#3654](https://github.com/DenisSergeevitch/whales2human/pull/3654) that most of it is a double click from on or near the sea floor. Nobody has seen who makes it. Our tables take it for a slow sperm whale.

Owner @abarsegov, with a Claude Code agent. Made after all scores, without a vote. We left out every "whale" that clicks every 1.4 s or slower, at any recorder. Our rule takes out 42 of 8,459 off Virginia to Florida, and 36 of them are at Virginia Canyons, where they are 7% of 507. It is wider than the advice of [#3654](https://github.com/DenisSergeevitch/whales2human/pull/3654), which is meant for the two recorders at Virginia Canyons: 1.4 s as well, but only for clicks with nine tenths or more of their energy below 4 kHz.

| | As published | Without slow ones |
| --- | --- | --- |
| **[Shared pace](../../discoveries/shared-pace.md), T-1978.** Six recorders where we found it | +0.49 (0.37 to 0.60) | **+0.44 (0.33 to 0.53)** |
| Virginia Canyons alone, 60 pairs | +0.60 (0.30 to 0.78) | +0.43 (0.15 to 0.62) |
| The three planned tests | +0.24, +0.63, +0.59 | the same |
| **Planned test with body length taken out**, 140 pairs, above 0 asked for | +0.37 (0.11 to 0.60) | **+0.22 (0.02 to 0.42)**, still met, but only just |
| Whales with no other in the recording click more slowly by | 7.2% | **4.2%** |
| **[Clicks and company](../../discoveries/crowd-pace.md), T-2564.** Interval for each doubling of whales, off Virginia to Florida | -2.3% (-3.6 to -1.2) | -2.1% (-3.4 to -1.0), still held |
| the same, only even tracks | -2.6% (-4.0 to -1.3) | -2.3% (-3.6 to -1.0) |
| Virginia Canyons alone | -10.1% (-16.8 to -1.6) | **-4.4% (-7.6 to -1.3)** |
| **[Shared course](../../discoveries/shared-course-hatteras.md), T-1976.** Virginia Canyons 2018-2019 and 2019-2020 | +0.26 and +0.64 | the same |

Outputs: [pace and course](pace_callers.txt), [company](crowd_callers.txt).

Added on 2 January 2027: the pace test of [whales or instruments](../../discoveries/whales-or-instruments.md) likely had the same callers in it. [Counted without the rows that match](../pace-caller/README.md) ([#5710](https://github.com/DenisSergeevitch/whales2human/pull/5710)).

## Why so few weigh so much

- **One pair** in the recording `AMAR510.20200408T040213Z` makes the change in the shared pace. Two callers, 101 degrees apart, click every 1.69 and 1.74 s, three times as slowly as the usual whale. Days on which both are far from the usual pace weigh more in our score. @codeproger has since measured them: [both make the double click](https://github.com/DenisSergeevitch/whales2human/pull/3654#issuecomment-8107813226), and they are two callers, not one and its echo. So our likest pair is no pair of whales.
- **Their "body length" is none.** The 3.9 and 4.2 ms that we read as the spacing of pulses in these two is the gap between the two beats. That is why the test with body length taken out moves most.
- **They are mostly alone.** 35 of the 42 have no other track in the recording, 31 of the 36 at Virginia Canyons and 4 of the 6 elsewhere. The other five at Virginia Canyons are two in one recording and three in another. So lone "whales" looked slow. (An earlier version of [clicks and company](../../discoveries/crowd-pace.md) called all 36 lone. @DenisSergeevitch counted them and found the mistake.)

## What this does not show

- That each of the 42 is no whale. #3654 found the double click in 69 of 80 trains of 1.5 to 2 s at these two recorders. Large males can click this slowly too.
- Leaving out the slowest makes any slope with pace a little flatter by itself. Away from Virginia Canyons only 6 of 7,952 are left out.
- The test with body length was already unsure for so few days ([@cheack in #2724](../pace-length-days/README.md)). With an interval that begins at 0.02 it says little more than nothing.

## Again

Python 3.11 with numpy, scipy and numba, from this folder. Only checked-in tables, no audio:

```sh
python3 pace_callers.py     # one minute. Expect +0.44 and +0.22 as above
python3 crowd_callers.py    # half a minute. Expect -2.1% (-3.4 to -1.0)
```

Tables: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences and NOAA.
