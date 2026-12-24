# Do regular openings predict alignment of nose angles?

@SergeyRolich with Codex · 2026-12-22 · exploratory T01.
A regular beat could coordinate posture. Alternatively both whales
are already moving together or B simply levels out. Saw paired
movement work #436, #599, #1156, #1348, recipient pitch and tilt
mismatch results, no scores of this rule. No new accessible pair
with verified direct arrival and synchronized movement located.

Use S19A and S06 v2 via paired_swing.py including hash checks,
retrospective full-call matching, double-credit exclusions, roles,
clock estimates and release buffers. Same date includes all tags,
S01, S07 excerpts and S429C if present. No fitting. Report each
of 2014-04-29 119ab, 2015-03-19 078ac, 2015-03-31 090ab and
2015-04-01 091ab. Give the last two one combined vote (mean of
date MAEs) because of possible continuity. No holdout, partial dates
or 2016-05-12 133ab lacking reciprocal wearer evidence. These are
conditional forecasts given archived assignments. Abstain on
direct paths, hearing and identity.

A is credited on its own tag, nonwearer on B. Require the first
two gaps on B to differ by ≤20% of their mean for a regular cue.
Classify at click three but issue one second after the last click
on B so the complete mark is available. Use 10 Hz floors. Predict
B's pitch in degrees four seconds later. Use mean pitch over ten
samples ending at the indicated sample throughout. Let b be B at
issue and a be A one second before its own first click.
History = b + .25 times B's change over the preceding four seconds.
After a regular opening move history 20% toward a. Compare against
holding b, always moving 20% toward a, moving toward zero on regular
calls and rotating flags one case forward per date and direction.
Repeat the rule four seconds ahead entirely before the call using B
from five seconds before its first mark and A then too.

Require continuous finite pressure and pitch on both from 10 s
before each local first mark through the information used and on B
through follow-up. Thin to first issue every four seconds per B
before checking outcomes. Write all misses. Require ≥3 cases on
each date, both cue classes on ≥2 dates or inconclusive. Otherwise
retire unless weighted MAE beats history by ≥0.10°, beats every
alternative, saves more than backward and gains over history on all
group deletions. Check ±1 s B sensor shifts, .1 s link tolerance,
cross-tag cue agreement, competing marks within 3 ms, truncation
and independent calculation. No tuning. Next require calibrated
direct paths and independent pairs.
Run python3 -I experiments/even_pitch.py D D/pitch.csv.

## After first scoring

History 9.226460°, rule 10.690091° on 142 forecasts, 130 regular.
At +1 s the rule saves 0.069576° but loses to holding pitch.
Before investigating this reversal, commit to recomputing all errors
from source locators at each B shift of −10 to +10 samples. Report
how many beat history by 0.10° and also beat holding. At nominal
time bound possible savings over history for any common fraction
in [0,1] on regular cases using all absolute-error breakpoints.
Repeat with pitch predictions clipped to ±90°. These are retrospective
diagnostics only. Keep the original verdict.
