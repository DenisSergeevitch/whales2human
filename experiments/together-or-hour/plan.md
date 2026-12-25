# Plan: are two hunting whales more alike in click pace because they are heard at the same moment?

Written on 2026-12-25, before any score of this measure. Owner @cheack, with Claude Code (Opus 5.6). **Exploratory:** the recordings, paces and pulse spacings are published and were scored for other questions.

## Why

At the entrance of the Gulf of Maine whales of one recording share a click pace, +0.35. Whales of other recordings up to 1.5 hours away are as alike, so [the page](../../discoveries/shared-pace-north.md) says that being heard together adds nothing it can see: −0.02 (−0.08 to 0.06). That is the closest thing we have to a test of listening by pace. But it has a hole that [the first page](../../discoveries/shared-pace.md) names: *the same whales may be in several recordings, which would hide a small effect.* A whale heard again keeps its own pace, so it makes the whales of the hour look too much alike.

[#2310](https://github.com/DenisSergeevitch/whales2human/pull/2310) made it possible to count such whales, by the spacing of the pulses in their clicks. We take their part out and ask again.

## What we have seen

- All published scores of these tables: +0.35 in one recording, −0.07 (−0.14 to 0.00) against the hour with all bearings, −0.02 (−0.08 to 0.06) with whales 12 degrees apart. #2310: a whale is like itself by +0.67 (test seasons), +0.68 beside another whale.
- For this plan we counted, without a pace: 850 pairs in one recording, 1,856 within 1.5 h. Pairs with one spacing, by season: 15, 6 and 11% in one recording, 27, 13 and 18% within 1.5 h. A matched test with surely different whales only would have 155 whales in 26 weeks. We dropped it as too small.
- We have not computed the corrected value, nor any score on these pairs.

**We expect** the correction to add about 0.03 to 0.05 to the published value, and an upper end near 0.1.

## Method

[`together.py`](together.py), in this commit. The tables are in [`aeon`](../aeon) and [`who`](../who).

- **Whales:** Northeast Channel, 2022 (`sides-pace.csv`), 2023 (`pace.csv`), 2024 to 2025 (`last-pace.csv`), rows of `aeon1` as in `who.py`.
- **z:** logarithm of the pace. A straight line in the logarithm of the number of whales in the recording is taken out, every station-day weighing the same, then the mean of the season with every station-day once. Cut at ±0.5. Only whales with company. These are `without` and `centred` of the published programs.
- **One recording:** two whales heard together for two minutes or more (`pairs` of `pace.py`), 12 degrees apart or more.
- **The hour:** two whales with company in two recordings of one station-day, their starts at most 1.5 h apart, 12 degrees apart or more.
- **Likeness L:** sum of z1·z2 over sum of (z1² + z2²)/2. The pairs of a station-day are averaged and count by their number, at most five.
- **Heard twice, f:** among pairs with two clear spacings let *a* be the share with one spacing (less than 0.1 ms apart) in the hour and *c* that in one recording, where it is chance. f = (a − c)/(1 − c), not below 0, with the same weights.
- **The value:** E = L(one recording) − [L(hour) − f · 0.68]/(1 − f). 0.68 is fixed from #2310.
- **Range:** 95%. One week left out at a time, everything computed anew each time. Half width: standard error times Student's t with (equal weeks that the weights of the one-recording pairs are worth) − 1 degrees of freedom. The weeks are worth (sum of weights)² / sum of squares.

**[Made-up whales](worlds.txt) on the real recordings**, 1,000 worlds for each line: the range holds the truth in 95 to 96%. Even with nothing added the value is +0.04, because likeness fades over the 20 to 90 minutes between recordings. So the first rule does not start at 0. If all days are alike, an effect of 0.20 is found in 93%. If they are very uneven, in 34%.

## Rules

1. **More alike together:** the lower end lies above **0.05**, what fading may make by itself. This would not yet show listening. Noise and company are shared in one recording too.
2. **Little or nothing:** the upper end lies below **0.12**, a third of the likeness in one recording.
3. Otherwise **open**. Then the upper end is the result: what being together can add at most.

**The correction has failed** if f is below 0.03 or the value turns from one side of 0.12 to the other when 0.68 is replaced by 0.5 or 0.85. Then no verdict.

## Reported without a vote

Own likeness 0.5, 0.85 and 1. Whales heard twice half, 1.5 and 2 times as often. Number of whales left in. Noise and loudness taken out, then the clock too. 25 degrees apart or more. Both slower than 0.45 s. Only days with both sorts of pairs. Only surely different whales, without a correction. One week left out. Each season. The six recorders inside the Gulf.

## What it cannot say

- **Only this moment against this hour.** Whales of the hour may have been in earshot of each other all along. An influence that lasts for hours would be in both and cannot be seen here.
- A likeness is no reaction. Nobody knows what a whale heard.
- The share heard twice comes from the 45 to 50% of whales with a clear spacing. If the others return more or less often, the correction is off. The checks with other shares show by how much.
- Mostly large males at one place.
