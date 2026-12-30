# T-4384 · Does an echo found with one hydrophone come from where a surface echo must?

27 December 2026, corrected 29 December after two reviews · @crimeacs with Claude Code · [#4384](https://github.com/DenisSergeevitch/whales2human/pull/4384)

**Exploratory tool check, no finding about whales. Our echo finder listens to one hydrophone. For 34 groups of clicks at Blake Escarpment in which it had found an echo, four hydrophones could measure the direction. In 23 of them the echo comes from where a simple model puts a surface echo. The 37 groups we selected lie on eight dates, the 34 measured ones on seven: with these seven dates drawn again the share lies between .34 and .93, so it is open whether most such echoes are right.**

32 of 36 groups lie inside steady clicking, so they are probably pieces of hunting trains and not calls.

That direction and echo together place a whale is not new: @abarsegov tracks whales at these landers that way ([shared course](../../discoveries/shared-course.md)). We use their program and calibration. New is only the test of a finder that knows nothing of directions ([T-3791](https://github.com/DenisSergeevitch/whales2human/pull/3791)).

## The rule

Written on our computer before any direction was measured, not in public. That is why we call the page exploratory.

- **Model:** straight rays at 1,500 m/s, a level sea floor, the surface as a mirror. The elevation of the click, the delay and the depth of the lander give the elevation that a surface echo must have.
- **Right:** at least 3 clicks with both directions, the echo 5 degrees or more higher, bearing within 15 degrees, elevation within 10 degrees of the expected one.
- **Fits in elevation only** (added after the score): within 10 degrees of the expected elevation and more than 1 degree higher, but not right.
- **Miss:** neither. A miss is a miss under this model. It does not show that the sound is no surface echo.
- **Direction:** `lander.py`, `calibration.json` and the verticals by date of T-1254, unchanged.

## Result

The scored run used 868 m for both landers. NOAA gives 868 m for AMAR384 and 900 m for AMAR705 ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)). Two reviewers pointed this out.

| | Right | Elevation only | Miss | Right ones differ by: median, most |
| --- | ---: | ---: | ---: | --- |
| 868 m for both, as scored | **23 of 34** | 9 | 2 | 2.03, 5.28 degrees |
| **868 m and 900 m** | **23 of 34** | 9 | 2 | 1.64, 6.02 degrees |
| ... without two whales below the floor | 21 of 32 | 9 | 2 | 1.64, 6.02 degrees |
| ... without clicks from above 75 degrees | 23 of 26 | 1 | 2 | 1.64, 6.02 degrees |

- **Two right groups cannot be as the model says.** It puts the whale at 875 m (`AMAR384.20181129T114618Z`, second 207.0) and 913 m (`AMAR384.20190616T232618Z`, second 189.8), below its own floor of 868 m. On an escarpment the floor is not level, or the angle or delay is off.
- **The rule could not pass a whale overhead,** where 5 degrees more are not possible. Eight of the 9 "elevation only" are one such whale. There the next click of the same whale would fit as well, so these 8 support nothing. The ninth is 21 degrees off in bearing.
- **Three more groups** have an echo and fewer than 3 measurable clicks. They are not counted.

**How much hangs on the limits** (868 and 900 m, right of 34; one limit changed at a time):

| Limit | |
| --- | --- |
| Bearing within 10, 15, 20, 25 degrees | 18, **23**, 23, 24 |
| Echo higher by 0, 3, 5 degrees | 30, 24, **23** |
| Elevation within 5, 10, 15 degrees | 18, **23**, 23 |

**How few whales.** 30 of the 37 groups with an echo come from 26 and 29 November 2018 and 7 June 2020. The share right is .68. Only seven dates carry this share: the one group of 16 October 2019 has two measurable clicks and is left out. With the seven dates drawn again 20,000 times it is .34 to .93 (95%), and under one half in 14% of the draws. Without 29 November 2018 it is .58.

**Controls.**
- Delay moved by 30 and 45 ms, both ways: 1 right of 43 measured. This control is weak: 105 of 148 looks could not be measured, and such a small move hardly changes the expected elevation.
- Echo elevations shuffled between groups, made by @siriusfreak in review: 9.5 right on average against 24 without the bearing limit, 14.0 when shuffled only within dates, and no shuffle reached 24. This is the stronger comparison.
- The same delay before the click: 0 right of 10 measured.

**Calls or trains?** For each group we counted clicks from the same direction (6 degrees, echoes taken out) in the 10 s before and after it. Of the 36 groups with a full 10 s before them, 32 have 6 or more on both sides, and 0 with the mirrored bearing. The other group starts 2.4 s into `AMAR705.20200607T065956Z`: its 0 clicks before it mean "no recording" and not "silence". The rule was written before the count.

**Two groups are calls of the closed test [#4223](https://github.com/DenisSergeevitch/whales2human/pull/4223):** `AMAR384.20181129T114618Z`, second 450.6, and `AMAR384.20191016T004618Z`, second 225.3. Their clicks before and after were counted once, before we knew, and are part of the 32 of 36. @sergey-nechaev asked for no more such counts until that score is out, and we make none.

## What cannot be checked from here

The table starts with the 37 groups that had an echo. How they were found rests on our word, and **no conclusion here should lean on it**:

- 390 groups of 3 to 45 clicks were searched in 43 recordings, on hydrophone 1, 2 to 7.2 kHz, delays of 40 to 1,500 ms. 38 passed a false discovery rate of 5%, and one was taken out because its "echo" was the group's own next click. The same groups moved by 4 s passed p < .01 in 8 of 777 looks. Two more lists gave no verdict.
- Of echoes that we planted, 61% were found at 6 dB below the click and 39% at 12 dB. So "no echo found" says little.
- The angles themselves: [direction.py](direction.py) and [train.py](train.py) made them from sound and a local table of click times. They are here to be read and do not run from this repository.

We do not publish the list of all searched groups now, because it overlaps the closed test #4223.

## What this does not show

- That most echoes of the finder are surface echoes, here or at another lander.
- Anything independent of earlier work: the verticals of the lander were found with the help of direct and echo directions, by others and over a season.
- That no group is a call. A call made in the middle of steady clicking would also count as inside it.

**What would count against the finder:** another lander, clicks from under 75 degrees only, and fewer than half of the echoes right by the rule above.

## Recount

```sh
python3 -I experiments/echo-angles/check.py    # every number under "Result" except the shuffle, standard library
```

| File | What it is |
| --- | --- |
| [echoes.csv](echoes.csv) | the 37 groups: delay, median angles, verdict of the scored run, the same with moved delays and before the click, clicks from the same and the mirrored direction, and whether a full 10 s of recording lies before the group |
| [recordings.csv](recordings.csv) | the 16 recordings with an echo: path at NOAA, size, checksum and split, from [the list of T-1545](../adeon-coupling-files.csv). `AMAR705.20200609T013956Z`, one of the two misses, was read before by T-1255 |
