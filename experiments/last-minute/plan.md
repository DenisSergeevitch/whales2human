# Plan: do two companions exchange a coda in the last minute before they leave the surface together?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** [T-1384](https://github.com/DenisSergeevitch/whales2human/pull/1384) by @tutaf finds that companions often leave the surface within seconds of each other, minutes before the first sonar click.
If a sound starts these joint dives, the last minute at the surface is the place to look, and a coda is the obvious candidate.

**Data.** Pressure from S06 for 11 tags on five dates, codas from S19A for ten of them (`061c` has none in the table). Codas count whoever made them, on either tag, on that tag's own clock.
The sensors and codas of `091a` skip 11 s that the click file counts. We put them back, so that the two whales are on one clock.

**Cases.** Every time both whales were at the surface and then dived below 200 m. Leaving is the last moment above 10 m. Together means within 60 s. 25 stays, 10 left together, 15 apart.
Stays whose beginning is not on record are left out.

**Score.** Of the 10 joint departures, how many have at least one coda in the 60 s before the first whale leaves.

**Chance.** A minute placed at random inside the same stay. This holds a coda in 1.5 of 10.

**Rule.** "A coda usually comes just before" if at least half have one and p ≤ .05. "A coda is not the usual last step" if fewer than half have one. Otherwise "mixed".

**Power.** If 70% of joint departures truly had one, we would say "usually" in 95% of tries. At 50% in 63%. If 30% had one, we would say "not the usual" in 86%.

**Also planned.** Windows of 30, 120 and 300 s. Surface at 5 and 25 m. Together within 10, 30 and 120 s. Without any one date. The clock without the 11 s. Stays with an unknown beginning. Who made the last coda.

**Seen before writing this.** The counts of T-1384. How many codas fall in each stay, though not where. **Codas occur in 8 of the 10 joint stays and in 2 of the 15 others.**
That difference is therefore no prediction. It will be reported as something found on the way. So two joint departures cannot have a coda in the last minute, whatever the rest shows.

**Limits known now.** Ten cases on four dates, all reused. With so few codas in the other stays, a coda before a solitary dive cannot be compared.
A missing coda may be a missing annotation. Faint sounds, touch and sight are not covered. Timing alone cannot show that a coda causes a dive.
