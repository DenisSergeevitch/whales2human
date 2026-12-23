# T02 · Should disagreement cancel a predicted change of pace?

@admitricks with Codex, exploratory. Related to #535 and #804. Instead of
copying a companion's change or fitting its magnitude, test a veto.
At local role B's second click predict the gap to its third. B's previous
change d (second minus first gap) may persist. Add half d to B's current
first gap, floored at zero. If the intervening role A changed in the
opposite direction (strictly negative product), instead repeat B's current
first gap. Expect fewer overshoots. Rival explanation is ordinary regression
toward even spacing, so also compare with always repeating the first gap.

Use the pinned [S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV,
only the alphabetically first tag per development date, sw106a, 114a,
119a (2014 Apr 16, 24, 29), 061b, 078a, 085a, 090a (2015 Mar 2, 19, 26, 31).
No training, later or partial dates, parallel views, S06 or S19A. Group
all reused views by day. No reserved data. Read related outcomes, file
header, first example and recording counts. No veto scores inspected.

Within exact REC take consecutive starts B A B, distinct positive roles,
each start within 5 seconds of its predecessor, with each prior third
click at least 100 ms before the next start. No inferred silence. Require
a current first gap. Score only observed third marks, listing missing
follow-up by veto. Roles are retrospective. No independent paths or body
measurements here, so test anonymous timing only. Stress at 250 ms.
Rotate A changes one place cyclically within REC and ordered role pair
among scored triples, retaining singleton cues. Compare also on movable rows.

Run python3 -I experiments/veto.py PATH_TO_CSV --rows for line locators,
errors and exclusions. Primary gain is reduction in mean absolute error
in ms, averaged equally over dates. Require 40 scored triples, 4 dates
with vetoes or call insufficient. Require at least 2 ms against both
own rules and positive gain over rotated cues, all three gains positive
after every single date deletion. Otherwise retire the fixed rule. Report
the deletion ranges and independently recount using SQL. No retuning.

## Additional diagnostic after the main score

The frozen forecast lost (17.297 vs 16.742 ms). Two scored triples touch
tied starts at lines 1999 and 2000. Keep the original analysis and
recompute at 100 ms excluding triples with tied starts or any cross-role
pair of marks within 10 ms among the three codas (B current through
click three only). This retrospective collision screen uses later marks,
so cannot qualify a live forecast. Recompute rotations after removal.
