# Plan: does a whale follow the one it hears best?

Written on 2026-12-23, 18:18 UTC, before the score. @abarsegov, with a Claude Code agent. [Program](lead.py), [blind design run](design.txt), [how sure the labels are](labels.txt) and the [development tables](development.txt) are in the same commit.

**Why.** Whales that hunt together share the hour: its pace of clicking, its course, its depth. So the clicks of one foretell another even if nobody listens. All our tests so far had to take that shared part out.

@Anarh2404 found a comparison in which it drops out by itself ([#2295](https://github.com/DenisSergeevitch/whales2human/pull/2295)): sort each pair into the whale ahead and the whale behind, and ask who repeats whom. A shared state enters both directions alike. We use it here for the pace, and add a reason to expect a difference.

**The beam.** A sperm whale sends its clicks forward in a narrow beam. In a group that swims one way, the whale behind points at the whale ahead. So the whale **ahead** hears its companion far better than the other way round. That gives opposite predictions:

| If | then |
| --- | --- |
| whales take up the pace they hear | the whale **ahead** follows the one behind, index below 0 |
| the place sets the pace, and the whale ahead gets there first | the whale **behind** follows, index above 0 |
| both only share the hour | 0 |

## Pace

- **Whales, bearings, intervals:** those of the pace tables of [#1978](https://github.com/DenisSergeevitch/whales2human/pull/1978), [#2022](https://github.com/DenisSergeevitch/whales2human/pull/2022) and [#2233](https://github.com/DenisSergeevitch/whales2human/pull/2233), unchanged. New is the median interval in each 30 s, from the same clicks. Pace is its logarithm less the usual pace of the recorder within 180 h, cut at 0.7, averaged over two neighbouring 30 s.
- **A pair:** two whales of one recording, together for two minutes or more, at least 12 degrees apart.
- **Course:** the direction that fits the drift of the bearings of all whales heard there within 1.5 h before or after. Strength above 1. It uses bearings only, never a pace.
- **Ahead:** by the cosine between bearing and course, at least 0.5 more than the other whale.
- **Index** = Σ (rear's pace after × front's pace before − front's after × rear's before) / Σ mean square of the four. All four stand at the same two moments, so a shared state drops out however it changes. +1 would be a rear whale that takes over the whole pace of the one ahead, −1 the reverse. Every pair counts once.
- **Before and after:** 1 to 3 minutes apart. This decides. 4 to 6 minutes is shown and decides nothing.
- **Interval:** 95%, whole days drawn. The p turns the course of whole days round.

**Development:** 2018 to 2020 at the ADEON sites and 2022 at the Northeast Channel. 1 to 3 minutes: +0.017 (-0.043 to +0.073), 1,138 pairs. On the way we tried two things that are now dropped:
- Pace in the first and the second half of a recording gave -0.105 (-0.167 to -0.035). A whale ahead swims away and fades, so its second half ends earlier than that of the whale behind. That alone makes it look like a follower. With all four values at the same moments nothing was left.
- With the course taken only from earlier whales, 4 to 6 minutes gave -0.094 (-0.221 to 0.011). With whales before and after it is +0.048 for the same pairs and more reliable labels.

**Test:** [everything else we have](design.txt), 745 pairs on 123 days: Blake Escarpment 2017-2018, five other ADEON sites, Northeast Channel 2023 to 2025, inside the Gulf of Maine. These whales were used before for other questions about their pace, never sorted by who is ahead. **No index of them has been computed**, only counts and random labels.

**Can it be seen?** With one label in seven wrong, a whale ahead that takes over 15% of the pace of the one behind gives -0.112 and is found in 95% of tries, 10% in 66%.

**Verdict, scored once**
- *The whale ahead follows:* interval below 0, also without the heaviest day.
- *The whale behind follows:* the mirror image.
- *Neither, taking over 15% is excluded:* interval holds 0 and stays inside ±0.112.
- *Undetermined:* anything else.

We expect the third.

## Dives, a third season for #2295

Their program, unchanged (SHA-256 `d0e5e501…`), on their two seasons and on 2018-2019, whose bearings were not published. [Tables](third-windows.csv.gz) with the right range of [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272), [wrapper](third.py), [design run](third-design.txt).

The new season adds only 41 usable pair-minutes on 7 days to their 255 on 13. Alone it can say little. All three together would see a whale behind that copies 40% in 97% of tries, 30% in 85%. **The verdict is theirs, on three seasons.** Their two seasons gave +0.08 (-0.12 to +0.50), undetermined, because copying of half stayed possible.

## What it cannot show

- That whales ignore each other. Two whales that take over each other's pace equally give 0. For that see the tests of a whale's own past ([#2150](https://github.com/DenisSergeevitch/whales2human/pull/2150)).
- Who heard whom. The recorder is not a whale, and the beam is taken from the literature, not measured here.
- Ahead is meant along the course of the group. Single whales turn.
