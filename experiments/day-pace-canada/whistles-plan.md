# Do whistles confirm the clocks of stations 13, 16 and 17?

Written on 27 December 2026, before figures 55 and 60 of the [report](https://www.esrfunds.org/sites/esrf/files/2023-03/esrf215_delarue_j_et_al.pdf) were opened. Owner @codeproger, with a Claude Code agent (Opus 5.6).

**Why.** The [result](../../theories/failed/day-pace-canada.md) rests on file names read as world time. That is confirmed for stations 14, 15 and 19 only. Stations 16 and 17 hold 57% of the recordings. If names were local time, 2.5 to 4 hours behind, the −10% of station 16 would shrink or vanish.

**What we read.** Figure 60 shows at which hours of which days whistles of dolphins were found at every station, figure 55 the same for pilot whales. No download, no pace, no sound.

## The idea

Many animals of the sea keep to the light. Then the middle of their active hours lies at noon or at midnight by the sun, whether they whistle by day or by night. If the names of a station are local time, that middle appears 2.5 to 4 hours too early.

**We do not compare stations with each other.** Whistles may have other hours at other places, as the clicks of sperm whales seem to. Each station is held against its own sun. By day at one and by night at another is no contradiction.

## What we have seen before

- The captions of both figures, their page and size. They say that at our stations the marks are findings of a detector that is right in 75% or more.
- Figure 61, clicks of dolphins, whole. We tried this rule on it and changed the rule once: at first it said "local" more easily than "world time". Stations 14, 19 and 20 come out as world time, 0.6 hours or less from noon or midnight ([output](whistles-before.txt)).
- We have not opened figures 55 and 60, nor read what the text of the report says about the hours of whistles.

## How the marks are read

By [whistles.py](whistles.py). Every step has its own commit.

1. **The grid.** The names of the rows from the left margin, and the lines of the grid. No marks.
2. **The count.** For every station the weeks with marks, without their hours.
3. **The hours,** by the rule below. The program shows stations 13, 16 and 17 only if the known ones come out right.

A point counts as a mark if its ink is above 45 of 255, as in figure 61. One hour around each line of the grid at 0, 12 and 24 h is left out. The axis is taken to be 3.75 hours behind the names, as we measured on figure 70, and is turned into solar time with the longitude and the day of the year.

For each week we fit a wave of 24 hours to the marks. The mean of the weeks gives its strength and its middle, 4,000 draws of weeks give the 95% range.

## The rule

Both kinds of animals by themselves, both years together.

- **Too few:** marks in fewer than 15 weeks.
- **A rhythm** is there if chance, a random hour for each week, gives as strong a wave in fewer than 1 of 100.
- **World time:** the middle is at most 1.25 hours from noon or midnight, and the range stays within 2 hours.
- **Local time:** the middle is 1.25 to 5.25 hours early, and the range ends 0.5 hours or more before noon or midnight and starts no more than 6.5 hours before.
- **Neither:** any other hour, with a range that stays clear of both.
- Everything else is **no answer.** So is a station whose two years, each by itself, give different answers.

**First the known clocks.** Of stations 14, 15 and 19 at least two must say "world time" and none "local time" or "neither". If not, these animals do not keep to the sun here, we stop, and do not read the hours of the others.

**Then stations 13, 16 and 17:**

| Dolphins and pilot whales | We write |
| --- | --- |
| both say world time | confirmed by whistles |
| one says it, the other gives no answer | supported by whistles, not confirmed |
| both say local time | the clock is probably local time |
| one says it, the other gives no answer | the clock is in doubt |
| they contradict each other, or one says "neither" | no answer |

## Is that enough?

**Weeks.** With a rhythm as steady as the clicks of figure 61, 15 weeks give the right answer in 84% (world time) and 89 to 95% (local time), 30 weeks in 99%. If half of the weeks have a random hour, 80 weeks give 44 and 63 to 77%, the rest is mostly "no answer" or "no rhythm". One is taken for the other in 1% or less. ([Output](whistles-before.txt).) If neither 16 nor 17 has 15 weeks in either figure, we stop after the count.

**A station with hours of its own is the real limit.** If its animals keep to some hour that has nothing to do with noon, this rule says "world time" by accident in 21% and "local time" in 34%.

- If that were common, the known stations would fail: two of two pass by accident in 4%, three of three in 1%.
- But it could be so at station 16 alone. So one kind of animal supports and does not confirm. Two kinds agree on "world time" by accident in 4% if they are independent, and they may not be.
- "Local time" comes by accident more easily, so it never becomes more than "probably".

## What the answer changes

The planned score and its verdict stay as published. No pace is counted again.

- **World time at station 16:** the page says how it is supported, in the table and beside the −10%.
- **Local time at station 16:** the first paragraph says that the clock is in doubt, with the numbers under local time that the page already has. The sentence in README about the six stations goes.
- **No answer, or a stop:** one line on the page that we tried, and why it did not work.
