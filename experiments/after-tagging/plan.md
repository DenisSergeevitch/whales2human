# Plan: do companions still leave the surface together after the first hours of tagging?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** [T-1384](https://github.com/DenisSergeevitch/whales2human/pull/1384) by @tutaf, and after it our T-1405, T-1428 and T-1526, rest on companions that leave the surface within a minute of each other. In [T-1540](https://github.com/DenisSergeevitch/whales2human/pull/1540) four whales in the Gulf of California were up together more than by chance, but mostly in the first hours after they were tagged. The Dominica records are short. If their joint departures also sit in the first hours, they may be a reaction to the boat and the tags.

**Data.** Pressure from S06 (Jacobs et al., CC BY 4.0), 13 tags on six dates, with the pair clocks of T-1229 and T-1452. The start of a record is taken as the moment of tagging. Hours count from the later tagging of a pair.

**Departure.** The start, at 10 m, of a dive below 200 m. A dive already under way in the first minute of a record does not count. Two companions depart jointly if they do so within 60 seconds.

**Score.** The number of joint departures from hour 3 on. Three hours split the 58 departures of the earlier tags of the pairs into 21 and 37.

**Chance.** Each whale's whole record slides by its own random amount within 40 minutes either way, 9,999 times.

**Rule.**
- p ≤ .05 from hour 3 on: "joint departures outlast the first three hours".
- Otherwise, p ≤ .05 in the first three hours: "seen only in the first three hours".
- Otherwise "open".

**Power** (`--plan`). If a companion due within 15 minutes joins in 30% of cases, the test finds it after hour 3 in 72% of tries, at 45% in 93%, at 15% in 33%. False calls 7% in 150 tries.

**Also planned.** Boundaries at 2, 4, 5 and 6 hours. Together within 10, 30 and 120 seconds. Surface at 5 and 25 m. Slides of 20 and 60 minutes. Without any one date. The share of joint departures early and late, shuffled within pairs. Minutes both are up, early and late, as in T-1540.

**Seen before writing this.** All joint departures have been counted before: 10 in 25 shared stays, by date 1, 3, 0, 4 and 2, and none on 12 May 2016. Our earlier outputs also list single gaps. I had not set them against the hours since tagging. For this plan I looked at the hours of all shared stays without marking which ended together.

**Limits known now.** Reused dates, few departures. Boats may have followed the whales for hours after tagging, so a link that lasts does not rule out the boat. It only rules out the first shock of tagging.
