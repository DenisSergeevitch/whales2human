# Plan: does a whale that has caught nothing for some minutes leave its hunting depth?

Owner @solucas1. Written before any count that joins the cue to the ascent. Planned, but **not on fresh recordings**: earlier tracks have scored other outcomes on both collections (listed below).

## Question

A sperm whale hunting at depth makes a buzz, a burst of very fast clicks, at each try for prey. When it has made none for some minutes, does it start up to the surface soon, more often than its dive clock, depth and vertical movement say?

A buzz is sonar. It is not a call to others. The study therefore cannot move the progress bar. It asks what a caller's sound foretells about the caller, and it tells listener tests of "the companion stopped" what must be taken out first.

| Story | What it predicts |
| --- | --- |
| The clock (air runs out) | no link at the same minute of the dive |
| Giving up (nothing left to catch) | leaving is likelier after minutes without a buzz |
| One last catch | leaving is likelier right after a buzz |

**Closest results.** [T-1492](../../theories/failed/feed-and-stay.md) found no sure link between the number of buzzes by minute 20 and the minutes left. #2893 (open) finds that the clock tells the last click ten minutes ahead outside Norway and that nothing beats a constant two minutes ahead. [T-1176](../../theories/failed/last-buzz.md) and [T-2660](../../theories/current/last-tactic.md) ask which buzz is the last. None scores the time without a buzz against the start of the ascent. **Shared encounters:** the Norwegian tags of S148M (T-191, T-216, T-571, T-2258 and others) and the Dominica release S590Z (T-590, T-600, T-601, T-1176, T-1939, T-2660). **What tells the stories apart:** the sign of the link among dives of the same unit at the same dive minute.

## Data

- **Norway, main test.** `Manuscript_mtab_etab.Rd` of Isojunno et al. 2020 ([S148M](../../SOURCES.md#s148m-norwegian-minute-records)), one row per minute. Only rows with `Session == "Baseline"`.
- **Dominica, second sea.** `buzz_events.csv`, `trajectory_index.csv` and the 228 released paths of Zaffina et al. 2026 (S590Z). Every path is one dive, 25 depths a second.

## Rules

1. **Dive.** Depth `d(k)` is read at the start of each minute: `depth_first` in Norway, the path's sample at `k × 60 s` in Dominica (the last sample closes a broken minute). A dive runs from the last `d < 20 m` to the next `d < 20 m`; that first shallow minute is `k = 0`. A Dominica path that starts below 20 m starts at its first sample.
2. **Which dives.** Norway: at least ten minutes with `depth_mean ≥ 100 m`, no step of 90 s or more between rows, and `nBUZZ`, `depth_first`, `depth_mean`, `pitch_mean` present in every row. Dominica: `truncated` false and `max_depth_m ≥ 300`.
3. **Unit.** The date of the tag's first baseline row in Norway (tags of one date are one unit), the whale in Dominica, where dates are not released.
4. **Ascent.** `A` is the first minute of the last unbroken climb: start with the minute in which the depth falls under 20 m and go back while a minute rises by 20 m or more.
5. **Cue.** `G(t)` is the number of whole minutes since the last minute with a buzz, known at the end of minute `t` (0 if minute `t` has one). The cue is **`G ≥ 3`**. It was fixed because in Dominica 90% of gaps between buzzes last less than 223 s.
6. **Forecast.** Made at the end of minute `t` for an ascent that starts at minute `t + 2`. Minute `t + 1` is a guard.
7. **At risk.** A buzz has been made in this dive, `d(t) ≥ 100 m`, and the ascent has not begun by minute `t + 1`. In Norway also `RC_prop(t) > 0`: the whale still clicks.
8. **Score.** A Cox model (Breslow ties) of the ascent on the dive clock. Risk sets hold only dives **of the same unit at the same minute**. Beside the cue it knows, at minute `t`: buzz minutes so far divided by minutes since the first buzz, plus one; depth; depth as a share of the deepest so far; change of depth over one and over three minutes. The interval comes from the spread between units (Lin-Wei, factor K/(K-1), t with K-1 degrees). Two-sided at .05.

## Verdict

- **Giving up:** in Norway the hazard ratio of the cue is above 1 with p ≤ .05, stays above 1 without any one unit, and stays above 1 with the cue read one minute earlier.
- **One last catch:** the mirror image, below 1.
- **No doubling and no halving:** neither of these, and the 95% interval lies inside 0.5 to 2.
- **Undecided:** anything else.
- Dominica is scored by the same rules and reported beside it. "In two seas" needs p ≤ .05 and the same sign there.

**Checks that can take a yes away**, reported whatever they show:
1. Already on the way up: only moments with less than 10 m of rise in the last three minutes. A change of sign withdraws the yes.
2. Good hunting days: the cue read at the same minute of the unit's previous dive instead. If it gives half of the log hazard ratio or more, the yes is called a trait of the day.
3. The cue read two minutes earlier, the dose `min(G, 5)`, Norway with `pitch_mean` and hour of day (sine, cosine), Norway without the `RC_prop` rule, and risk sets of the whole sea.
4. Every unit by itself, and the share of the information in the heaviest.

**Forecast.** A logistic forecast of "the ascent starts at `t + 2`", fitted on the other units (ridge 1 on standardised features: minute, minute squared and the five features of rule 8), with and without the cue. Mean log loss per unit, every unit alike, 2,000 draws of units. It says how much the cue is worth in practice and does not change the verdict.

## Planted gate, run before the score

600 made-up seas for each case, with the real number of dives per unit. A made-up dive takes its first buzz minute and its gaps from a random real dive of the same unit, its depths from another, and its ascent minute from the sea's own spread of ascent minutes. The ascent can be made likelier when `G ≥ 3`. Rival worlds: units that leave early or late by themselves (sd 0.5), dives and units that are both poor and short (sd 0.3 and 0.6), one buzz minute in five missed. Passes needed: a doubled hazard found by the main score (p ≤ .05) in 80% of Norwegian worlds and 70% of Dominica worlds, with and without the unit factor, at most 5% false in each direction in every rival world. **A sea that misses its limit is not scored.** If Norway misses it, the study stops.

The clicking rule for Norway is not in the made-up seas, so its cost in power is not known.

## What had been seen

Number and length of dives, spread of ascent minutes, number and spacing of buzzes, each by itself. Of the model choices, the architect's first score (matched dives and sign flips) was replaced after a pilot of 60 made-up worlds, because it was weaker (55 to 60% for a doubling in Dominica) and called poor short dives a yes in 12 to 20%. Risk sets of the whole sea were turned down for the second reason.
The architect's version of rule 1 cut dives where `depth_mean` rose above 100 m. It was changed to surface to surface, so that each dive has one last climb.

## Gate, 25 December 2026, before the score

[Output](gate.txt). Norway finds a doubled hazard in 85% of worlds (85% with the unit factor) and the whole verdict in 80%. Dominica finds it in 76 and 72%, the whole verdict in 65 and 63%. No rival world is called a yes or a no in more than 5% in either direction, with one cell to explain: in Dominica with missed buzzes 31 of 600 worlds (5.2%) fell below 1. We ran that cell again with 3,000 new worlds and got 3.6%. Both seas are scored. What the gate cannot see: an effect of one half more is found in 46% (Norway) and 34% (Dominica), and if one buzz minute in five is missing a doubling is found in 68 and 43% and looks smaller (1.67 and 1.41).
