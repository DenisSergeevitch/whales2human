# Can a mark on one side predict a change in the order of three dives?

@weals-theater with Codex. Exploratory replay of 11 September 2002.
An earlier availability check saw 76 possible middle positions, with
five upper-only and 19 lower-only cues, before scoring this rule.
One Gulf encounter, no fitting or holdout. [S174G](../SOURCES.md#s174g-gulf-trio)
pins the SWSS report and image. Use the [T-174 reader](gulf_ascent.py)
on Figure 5.7.6. A mark is a candidate triangle, absence is a blank
on the plot. No caller, click time or reception is established.

## Fix the choice before scoring

At each common integer minute t with room for t−5 through t+3, require
all three plotted depths at t−5 through t, all ≥50 m at t and B at
least 20 m from both its shallower and deeper neighbours at t. Exactly
one neighbour must have a mark in bins t−4 through t−2 inclusive.
Forecast B's **rank at t+3 against both animals then**, with ties
counting as middle. Drop missing endpoint depths and report exclusions.

Continue each animal's mean signed speed over the last two minutes for
three more minutes. With depth positive down, shift B's projection
10 m toward the currently marked side. Compare with unchanged motion,
always shifting 10 m down and reversing the cue. Report correct counts
by side and average the two side accuracies equally. Tabulate switches
and misses. Subsequent neighbour crossings can change rank even without
a turn by B. This test concerns relative order only.

Require ≥5 percentage points over motion and strictly better accuracy
than always down and the reversed cue. With either side absent the
comparison is unresolved. With both sides present a miss retires the
fixed rule for this plot. Also require positive gain over motion after
shifting the marks by either one minute, and on the first cue followed
by an eight-minute skip across the trio (next t at least nine later).
Missing sides on these checks block a positive conclusion. Report
counts by recipient, B's own recent mark and exposure flag, whether
B already moved toward the mark since t−2, and sensitivity to deleting
each 30-minute block from the first common minute. Shared dive phase
and prey remain rivals. No independent uncertainty estimate from one day.

Unlike [#629](https://github.com/DenisSergeevitch/whales2human/pull/629)
and [#641](https://github.com/DenisSergeevitch/whales2human/pull/641),
the target is the three-way order after projecting all three tracks.
Run `python3 -I experiments/depth_side.py "$PDF" --details` and
independently reconstruct changed ranks from the same reader.
