# Plan: when two companions leave together, does the second begin its dive before the first has gone?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** Companions often leave the surface within seconds of each other ([T-1384](https://github.com/DenisSergeevitch/whales2human/pull/1384) by @tutaf), and no coda is listed in the minute before ([T-1405](https://github.com/DenisSergeevitch/whales2human/pull/1405)).
If the second whale reacts to the first one's departure, it must begin after it. If both begin at once, the cue lies earlier or is shared, and a listener test must look there.

**Data.** Pressure, pitch and heading from S06, 11 tags on five dates. Pair clocks from clicks that both tags list (T-1229), with the 11 seconds that `091a` skipped. `078c` is used only until its clock skips.

**How a dive begins.** We looked at 53 other departures first. Until about ten seconds before leaving, depth, pitch and movement look like any other minute at the surface. Then the whale bends down.
**Bend** is the last moment when the body points no more than 10 degrees down. **Gone** is the last moment above 2 m. In 49 other departures 2.8 s pass between them (middle half 2.1 to 3.5).

**Cases.** 10 joint departures, both whales above 10 m for the last time within 60 s of each other, on four dates.

**Score 1.** Seconds from the first bend to the second.
- "They begin at once" if at least half of the gaps are 3 s or less.
- Otherwise "the second begins while the first is still going" if at least half of the second bends come before the first whale is gone.
- Otherwise "the second may follow the departure".

**Score 2.** Do the two whales point the same way in the last minute before the first bend? Mean cosine between the headings, ranked among the other minutes of the same stay. One-sided p ≤ .05 for "they line up first". The same for stays that ended apart.

**Also planned.** Bend at 5 and 20 degrees. Without any one date. Who bends first. The clock moved by 1 and 2 s.

**Seen before writing this.** The times when both were last above 10 m: 8 of the 10 pairs within 10 s. So gaps of a minute are not expected. How the bends fall within these seconds was not looked at, nor were the headings of any pair.

**Limits known now.** Ten cases, reused dates. Clocks are good to about a second at best, since the clicks travelled between the whales. Bending at once does not show how they agreed. It only shifts the search for a cue to an earlier moment.
