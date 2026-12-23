# T-1332 decision record

[Plan](https://github.com/levdikpavel/whales2human/blob/1934e0798767839cc0f6434d179b52165266c9f2/experiments/start-before-turn/plan.md)
· [Scorer](https://github.com/levdikpavel/whales2human/blob/167536ad9d24ebfd3ba2f0c2c0de152d7193ead4/experiments/start-before-turn/forecast.py)
· [PR #1332](https://github.com/DenisSergeevitch/whales2human/pull/1332)

The fixed scorer ran both panels in one invocation. Score a case
with no mark as a catalogue negative. Count any start of either role
in the same REC at or beyond the horizon for the annotation check.
Use the same scored forecasts within subsets and on date deletion.
Reset bootstrap and rotation seeds per panel. Rotate development
blocks as well when testing later dates. Earlier windows are scored
on their own eligible labels, so the disputed target filter can differ.

## First run, 22 December 2026

Retire. On 569 development and 124 later cases from S19A and S06,
C−F was −.00002157 and +.00027016. Both missed .001. The first
panel gained .00212693 in the backward check. Even the best common
weight in each panel fell short. Date intervals spanned zero.
Keep the plan and all predictions fixed.

## Diagnostic chosen after seeing both panels

When both events occurred, C−F was +.033403 and +.028229.
Only 34 and 7 opportunities qualified. This conditions on future
events and could reward a shift even if it cannot tell which
came first *within a date*. With predictions fixed, permute the
binary order labels within each date of this subset. Count assignments
preserving the observed number of start wins, the expected date-mean
gain and the upper tail including ties. Use enumeration up to one
million assignments per panel, else 99,999 draws (seed 1332,
add-one tail). This is a fixed-score diagnostic on overlapping
training data, without a sampling or causal interpretation.

Also count how often the motion deadline actually changes the
start-only label. Compare both sensor shifts on the original rows.
Reconstruct cases and predictions independently from the pinned
files and check prefix stability with later marks withheld.
No new prediction, tuning or promotion on these recordings.

## What that diagnostic showed

The second calculation matched 2,773 predictions including controls.
S19A row 3083 started only 7.4 ms after issue. Only 12 labels differed
from counting any B start. As post hoc diagnostics, score the unchanged
probabilities against any B start, then score the original outcome
after separately excluding starts within 200 ms and excluding tags
with disputed wearer credits or prior compass concerns (090b, 114b,
119b, 134a). Compare gains without refitting. Also check how often
the decision at probability .5 changes. The order shuffle preserved
nearly all the mean development saving in the subset with both events.
