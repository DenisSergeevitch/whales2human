# Can a control moment borrow a nearby wearer's start?

[First plan](onset-direction-plan.md) · [#740](https://github.com/DenisSergeevitch/whales2human/pull/740)
· @weals-theater with OpenAI Codex. **Post hoc**, same S19A and S01.
The earlier flag won by .038632 nats on 956 starts, 11/12 large
dates. But the raw counts favor the mirror 190 to 182. At the same
elapsed time the expectations are 163.14 mirror vs 98.97 past.
In a control interval a later other onset could also be the cue
preceding that interval's own upcoming wearer start. A prior wearer
start is excluded by the elapsed clock. The two sides have different
opportunities. We have seen no isolation scores.

Keep the original score. Test whether that advantage survives the
following diagnostic. Do not move the windows or choose new dates.

1. On every original main risk member, for each side separately,
   ask whether **any** onset counted in its flag is also within
   [0.2,1) s in absolute time of another wearer start on the same
   tag (all wearer marks, excluding only starts exactly at the
   evaluation time t). Report observed and risk-mean counts of
   flags with this overlap, and specifically of mirror flags
   containing an onset 0.2 to <1 s before a later wearer start.
   An overlap says nothing about which start caused the other.
2. Keep events at least two seconds after the origin end. For
   every member require the origin REC to bracket t±2 by its
   earliest start and last known click. Require no flagged start
   in [t,t+2] and no unknown-end other block starting there.
   Use all wearer marks and require none within two seconds of
   t (strict distance <2 s), except for the case's own target.
   Also require every noncase to remain under observation through
   t+2 (follow-up length ≥ elapsed + 2). Risk members stay on
   the same tag, each in its own REC bracket. Drop singletons.
   Report counts after each screen. No evidence of actual coverage
   is assumed. Apply the same models and leave-date-out comparison.
   Repeat using only the same REC as the event and removing
   shared-click cues together as a stricter diagnostic.
3. As a check for selection, use exactly the kept events but restore
   **all** original risk members and refit with these selected events.
   Compare both earlier-minus-mirror gains and both flag expectations.
   Also report the expected flag counts when thinning the restored
   noncase members uniformly to the kept sizes, case always retained.
   This expectation is analytic, with no fitting on simulated data.

Require ≥100 nonsingleton events and ≥6 dates with ≥10 events for
the isolated comparison. A negative or zero difference or a difference
below .01, or no positive improvement over base, would undermine
the directional interpretation. Report whether it wins on a strict
majority of large dates and refit without the dominant one. A thinner
panel cannot establish robustness. This analysis uses future gaps to
select controls, excludes short cycles and conditions on isolation.
It cannot supply a new prospective score or distinguish recording bias
from a response. No changes to the frozen verdict. Use the original
command plus `--isolate`. Rebuild from the input tables separately.

## After the reversal, before separating training and evaluation

The earlier flag leads by .043146 with controls restored on 812
events. It trails by .012271 on the same 812 after isolation.
On 673 with shared clicks removed and within-excerpt controls,
the advantage falls from .024653 to .011690. Control selection
changed both training and evaluation. Which one matters?

Cross the original two training designs with the two test designs
on the 812, keeping events, features, outer dates and penalty fixed.
Do the same on the 673. Fit separately for earlier and later cues.
The score is the held-out earlier-minus-later log probability.
If the test denominators alone explain the sign, switching from
restored to isolated evaluation should reverse it under **both**
sets of training coefficients. Conversely, if fitting alone matters,
switching training should reverse it under both evaluation designs.
Otherwise report mixed dependence. No new decision about association
or causality. Check that diagonal scores match. Show an individual
sign reversal under fixed earlier and later models if one exists.
