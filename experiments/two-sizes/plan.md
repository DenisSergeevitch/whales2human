# Plan: are two whales of different size, heard one after the other, alike in click pace at the ADEON recorders too?

Written 27 December 2026, 08:28 UTC, before any pace was compared under this rule. Owner @abarsegov, with a Claude Code agent.

## Why

[Two ends](../two-ends/README.md) left a gap. Whales heard minutes apart click at a like pace, but by the hardest rule for "surely two" the likeness touched zero, +0.14 (-0.01 to 0.28). A whale that came back resembles itself. **Here whales are told apart by their size and not by their place.** The spacing of the pulses inside a click grows with the body. A distance that jumps cannot fool this, and it works for any wait.

The rule is that of [T-2310](../../discoveries/own-pace.md) in the Gulf of Maine (+0.30, 0.15 to 0.43) and of [T-2666](../../discoveries/pace-hours-apart.md) in the Gulf of Mexico (+0.15, 0.08 to 0.21). It has not been used at the ADEON recorders.

## What was seen before

Every pace and every spacing used here is published, so this is **a second look at spent recordings, exploratory**. Known: whales of one recording are alike in pace, +0.44, and +0.31 with size taken out ([output](../adeon/length-development.txt)). Longer whales click more slowly. Known from two ends: all numbers there. Not known: any pace of an earlier whale beside that of a later one of another size.

## Whales, rule, score

- 1,397 whales with a clear spacing from [`length.py`](../adeon/length.py), nearly all of Blake Escarpment 2018 to 2020, all from recordings with two whales or more. Their paces are those of [`pace.py`](../adeon/pace.py).
- **Different:** spacings more than 0.3 ms apart. Silence between the end of the one and the start of the other: 1 to 45 minutes, one recorder.
- Pace: logarithm, freed recorder by recorder of the bearing and of the size (second degree), in its own spread. Size has to go out, because the rule picks whales of unlike size and size sets part of the pace.
- **Likeness** as in two ends: every later whale counts once. **Unit:** the date. Two recorders stood side by side in October and November 2019, one date is one date for both.
- **Passes:** the 95% interval, dates drawn anew, lies above 0, also without the heaviest date, and whole dates turned round at random come as high in at most 2.5%. Otherwise **not shown**.

## Counts and power, no result

- [1,630 pairs on 54 dates](count.txt). 22% of all pairs within 45 minutes look like one whale come back, by how often two spacings agree. If one in ten of those were read more than 0.3 ms off, 77 of the 1,630 pairs would be one whale.
- [Made-up paces on the real whales](power.txt): a shared part of 0.35 passes in 100%, 0.20 in 90%, 0.10 in 35%, none in 1%.
- So "not shown" would speak against a shared part of 0.2 or more.

## Without a vote

Waits of 1 to 12, 12 to 25, 25 to 45 and 45 to 90 minutes. Whales of one size. Size not taken out. Whales 3 to 15 days apart. By angle and by recorder.

## Afterwards

Depth and course need a distance, and only 300 of these whales have one. Counting shows too few pairs. For them the spacing has to be read from the sound for the whales of two ends. That gets a plan of its own.

## Outcome of the first step

**Not shown.** +0.09 (-0.04 to 0.20), without the heaviest date +0.04 (-0.06 to 0.14), 1,630 pairs on 54 dates ([output](score.txt)).

# Second step: depth and course

Written 27 December 2026, 08:43 UTC, before any depth or course was compared under this rule. The outcome for the pace was known.

- **New sizes.** [`spacing.py`](spacing.py) read the spacing of 3,195 whales of [two ends](../two-ends/README.md) from the sound, by the unchanged rules of `length.py`. 1,295 are clear ([table](ranged.csv)). The recorders of 2017 to 2018 and AMAR508 were sampled too low.
- **The rule was tried on single whales first** ([output](single.txt)). The first and the second half of one track lie more than 0.3 ms apart in 11%, two tracks that are most likely one whale in 8% (3 of 36). Two whales at random in 74%. So a returning whale is taken for another one in about one of ten cases.
- **Room for that.** By how often sizes agree, 21% (depth) and 24% (course) of all pairs are one whale come back ([counts](ranged-count.txt)). With 11% misread these are 5% and 7% of the pairs of different size. Even if such a whale were its own exact copy, it would add no more than 0.07. **So the whole interval has to lie above 0.07, not above 0.** *(Corrected after the score, 27 December 2026: "no more than 0.07" is wrong, because pairs weigh and vary unequally, see the [review](https://github.com/DenisSergeevitch/whales2human/pull/3834#pullrequestreview-6520376609) by @DenisSergeevitch. The threshold is unchanged.)*
- **Depth:** freed recorder by recorder of bearing, size and distance (second degree), in its own spread. **Course:** speed across the line of sight with its zero kept, as in two ends.
- Same pairs rule and score: more than 0.3 ms apart, 1 to 45 minutes, later whale counts once.
- **Passes:** interval by dates above 0.07, also without the heaviest date. Dates turned round come as high in at most 2.5%. The same for whole runs of dates, with and without the heaviest run. Otherwise **not shown**. Each measure is judged alone.
- **Pairs:** 1,994 on 50 dates for the depth, 960 on 41 for the course.
- **Power** ([output](ranged-power.txt)): a shared part of 0.35 at one moment passes in 92% (depth) and 62% (course), 0.20 in 33% and 14%, nothing shared in 0%. So "not shown" says little for the course.
- **No vote:** waits, angles, recorders, whales of one size, whales 3 to 15 days apart.
