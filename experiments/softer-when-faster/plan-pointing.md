# Plan: how much of it would pointing alone make?

*Written on 28 December 2026, after the [count](plan.md) and before this one, by an agent (Claude Code).*

**The question.** At the recorders a whale is 1.5 dB softer for half the time between its clicks. A whale that always clicks alike, but points elsewhere when it is fast, would be heard softer too. How much would that make, with the way in which real whales point?

**The data.** 23 tags off Dominica have both the time of every click ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques and the tag teams) and ten times a second where the whale points ([S06](../../SOURCES.md#s06-depth-and-posture), Jacobs and others 2024, read with [tools/s06.py](../../tools/s06.md) and its repair of the posture). The clocks of the two agree within a second, by the depths in both. Left out: `sw16_115b` (posture wrong), `sw16_134a` (depths do not agree), `sw16_115a` and `sw16_133b` (no clicks). Beside it seven males off Norway with a heading of their own ([S299R](../../SOURCES.md#s299r-regular-search-trains), Isojunno and others 2021), where one row is a whole train of clicks.

**The count.** Every click is as loud as every other one. Its level toward a far recorder at the horizon comes from the angle between that side and the axis of the body, with the beam of a round piston 0.77 m wide between 2 and 7.6 kHz. That width gives the directivity of 26.7 dB at 13 kHz that [Zimmer and others 2005](https://doi.org/10.1121/1.1828501) report. To all sides 24 dB less goes out. Recorders stand on 36 sides, each 20 times at 1 to 10 km drawn by area. The tracks are pieces of seven minutes, one after the other. They are cut into half minutes, chosen and counted by the rules of [plan.md](plan.md#after-the-count) (five steady intervals, 50 to 110% of the clicks, five half minutes or more, a straight line in time taken off both). Of all tracks and recorders the loudest 28% count, because that is the share that reaches 20 dB at the 18 recorders. The number is dB for twice the time between clicks, all together. Its 95% range comes from drawing tags anew.

| Answer | If |
| --- | --- |
| Pointing alone makes less than half of our 1.54 dB | the whole range is under 0.77 dB |
| Pointing alone can make half of it or more | the whole range is over 0.77 dB |
| Cannot tell | anything else |

**Beside it:** sources 0.6 and 1.0 m wide, 15 and 30 dB less to all sides, a beam 10 degrees above and below the axis of the body, and the males off Norway.

**What was seen before:** the number of tracks (804 and 507), and made-up whales ([pointing.py](pointing.py) `made`). That pitch hardly goes with pace off Norway is known ([T-2979](../../theories/failed/s299r-rc-pitch-vs-click-pace.md)). With pace and pointing of these tags together we have looked at nothing.

**What it cannot tell.** These are females and young off Dominica and a few males off Norway, not the whales at our recorders. The beam itself may change its shape. And where the tag says that the body points, the beam need not go.

## After the count

*Counted once, on 28 December 2026 at 04:45:37 UTC, from commit `ba6fbba2da` ([output](pointing.txt)). The text above is as it was then.*

**Cannot tell: +0.3 dB (-0.3 to +0.9),** 804 tracks of 23 tags. The other widths and floors of the beam give 0.2 to 0.4. It hangs on where the beam goes: 10 degrees above the axis of the body it is +1.2 (0.6 to 1.7), 10 degrees below -0.8 (-1.4 to -0.2). The males off Norway: +1.0 (-0.1 to +2.6).

**Three things in this plan were wrong or missing.** An adviser (GPT-6.3 Astra) found the second and the third.

1. *The width of the beam* was our own reckoning. We could open only the summary of [Zimmer and others 2005](https://www.marinebioacoustics.com/files/2005/Zimmer_et_al_2005c.pdf#page=9) then. In the paper the piston has a radius of 0.55 m, so it is 1.1 m wide, at 13 kHz. And the main axis is "aligned forward near an azimuth of 0° and an elevation of 0° with respect to the whale's body". So 1.1 m and no tilt
2. *The height of the recorder.* The plan has it level with the whale. Ours hear the whales of the count from 4 degrees above the horizon in the middle, so they lie below them. With angles drawn from our tracks pointing alone makes **+0.7 dB (0.2 to 1.3)** with the width of the plan and **+0.6 (0.3 to 0.9)** with that of the paper. Off Norway it is +0.9 (-0.1 to +2.3) and +0.5 (-0.2 to +1.4). All counted after we had seen the first answer. So it may be half of our number, or more
3. *23 tags are not 23 whales.* The focal calls of [S19A](../../SOURCES.md#s19a-retagged-deployment) name the wearers of 19 of them, 13 whales. The other four are not known, so it is at most 17

## Second question, written on 28 December 2026 before its count: and the echo?

**The idea.** The click that we hear goes down from the whale, by 8 degrees in the middle. Its echo off the surface has left the whale upward, by 26. If a whale only points elsewhere when it is fast, the two should not go the same way: recorders 4 and 8 degrees *above* the whale would hear hardly any fall, or the opposite (0.0 and -0.4 dB in the output of the first question). A click that is softer falls on both ways alike.

**The count.** As in the first question, with the beam of the paper. Each track and side gets the angles of click and echo and the loudness of one of our 664 tracks with echoes within 10 degrees of the horizon, drawn at random. The echo is weaker by its angle, by its longer way and by 3 dB at the surface. A click counts if it and its echo both stand 11.8 dB or more over the background, a half minute if it has eight of these, a track if it has five half minutes. The number is again dB for twice the time between clicks. Ranges: weeks drawn anew for what we heard, whales for what pointing makes.

| Answer | If |
| --- | --- |
| Pointing alone cannot make what we heard | for the echo, heard less pointing is above zero with its whole 95% range |
| Cannot tell | anything else |

**Beside it:** the same for the click and for the click less its echo, the width of the first plan, and 15 and 30 dB less to all sides.

**This one is not blind.** We know what we heard ([echoes.txt](echoes.txt): the click +1.15, its echo +0.80, the one less the other +0.27), and what pointing makes for recorders 4 and 8 degrees above. For the angles of the echoes, 26 degrees in the middle, we have looked at nothing.

### After the second count

*Counted once, on 28 December 2026 at 05:18:03 UTC, from commit `007525dff1` ([output](pointing-echo.txt)).*

**Pointing alone cannot make what we heard,** by the rule above. *Added at 12:30 UTC: that is said of this one model, the turns of 23 tags off Dominica. In it a whale that turns aside weakens click and echo together, so pointing of another kind is not ruled out.* dB for twice the time between clicks, 664 tracks of ours and 804 of the tags:

| | Heard | Pointing alone | Heard less pointing |
| --- | ---: | ---: | ---: |
| The click | +1.15 (0.61 to 1.79) | +0.75 (0.39 to 1.07) | +0.40 (-0.24 to +1.15) |
| **Its echo off the surface** | +0.80 (0.37 to 1.29) | **-1.65 (-1.99 to -1.28)** | **+2.45 (+1.88 to +3.04)** |
| The click less its echo | +0.27 (-0.21 to +0.86) | +2.32 (1.84 to 2.80) | -2.05 (-2.73 to -1.30) |

With the three other beams the echo gives +1.3 to +3.6, each range above zero. The third line is the middle of the differences, not the difference of the middles.

Two things the text above did not say: the 8 and 26 degrees are the middles of all 9,152 half minutes with echoes, for the 664 tracks they are 7 and 25. And each side of a tag's track gets its angles and loudness three times by lot, not 20 times as in the first question.

**But a softer click on top of this pointing does not fit either.** It would lower both by the same, and the click would still lose 2.3 dB more than its echo. It does not. This combination of posture, beam and sound paths does not fit, and the comparison cannot tell which of them is wrong. With 15 dB less to all sides in place of 24, a click that is some 1 dB softer fits both (+0.9 and +1.3).
