# Does quickening sonar predict quieter movement on the other tag?

@SergeyRolich with Codex · 2026-12-22 · exploratory T01.
If listening for a companion's search clicks favors reduced movement,
the potential listener might move less after a quickening train.
Shared dive phase or the listener already slowing can mimic this.
Saw #18, #775, #1153, #1284, #1338 and #1361, no scores here.
No new verified synchronized direct arrivals located. A feasibility
scan of S429C alone looked for five-click overlaps at 5 and 2 ms
and a +60 s decoy on five Dominica dates. At 2 ms, prior rhythm
rarely distinguished sources. No movement data used to select links.

Use #775 S429C pins and offsets on the four pairs with both
continuous S06 v2 traces from #436. No fitting or holdout.
2014-04-29 119ab, 2015-03-19 078ac and one combined March/April
group (2015-03-31 090ab and 2015-04-01 091ab, average dates).
Keep all simultaneous tags, S01, S07 and S19A together. No partial
dates. Exclude 061bc without both traces in this panel.

Take five consecutive listed clicks per tag with all gaps 0.25–1.5 s,
first times within 3 s after #775 correction and spread of the five
signed differences ≤2 ms. Require unique counterpart each way.
Repeat at ±60 s as false-link controls. No claim of verified direct
paths, receipt or source. Use X (first tag) opening two gaps versus
closing two. If last two sum to less than first two, predict 20%
less movement on B. Check Y agreement. Neither prior rhythm nor
fitted arrival order gives a trusted A. Score both possible listeners
and also bound the best outcome if one could choose B every time.

Issue 4 s after local click five, floor to 10 Hz. For each five
seconds take natural log of .000001 plus RMS magnitude of successive
3-axis differences of S06 A (50 differences). Predict next five
seconds by mean of preceding two log values plus log(.8) for
quickening. Compare paired absolute errors, one vote per link
(average both listeners), then date then group. Require finite
pressure and acceleration on both from 16 s before first mark to
issue, #436 release guard, first eligible issue every 10 s on both
before checking finite follow-up on both. Pretest same rule for
5 s ending 1 s before click one. Rotate cue forward one retained
case within date. Check ±1 s sensor shifts, pressure agreement
against S429C, later truncation, sign disagreement and date influence.

Require ≥3 dates with ≥5 links each and both classes overall else
inconclusive. Retire the anonymous forecast unless saving ≥.02 log
units, beating rotation and pretest savings and positive on every
group deletion. Separately ask whether even best-case listener
selection could save .02. Never promote a direction from hindsight.
Independently rebuild losses. Next obtain calibrated source labels
and direct arrivals on new synchronized tags.
Run python3 -I experiments/received_run.py D/clall.txt D D/run.csv

## Corrections and challenges after first score

First run on 113 links gave history .3622852, cue .3685192,
rotated .3985577 and best-case saving .0489518. The backward
.1788696 → .2560793 is invalid because history ended at the end
of its target. Move history back 50 samples. The existing #488
correction for #429 also applies here. All retained April search
clicks on 091a follow the skip. Subtract 11.23 s before indexing
S06 on that tag after 6444 s and exclude any window spanning the
6432 s discontinuity. Keep raw search clocks for matching. Repeat
the complete analysis and ±1 s checks. Report pressure discrepancies
separately by tag. They cannot validate timing independently.

19 March has only three matches, as many as a +60 s decoy.
Separately restrict to |first residual| ≤0.1 s on the original
links and report all surviving dates. The hindsight bound lets
the source switch every case. Also bound gains requiring one source
per stretch (new stretch after >60 s between X issues) and per
date. Verify the primary score and clock conversion separately
from raw row IDs. These checks cannot rescue the original rule.
