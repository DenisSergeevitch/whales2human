# T01 | Does the feeding buzz identify which depth to follow?

2026-12-20 · @9yocat-rgb with OpenAI Codex · [T01](../theories/current/dive-intention.md)

**Exploratory transfer.** Keep [#100's rule](buzz-depth-plan.md) after
its [2005 loss](../theories/failed/buzz-depth.md). If a buzz identifies
a feeding layer worth approaching, selecting the whale that buzzed
should beat averaging the two alternatives. Shared prey, dive phase
and the recipient's own ongoing movement could explain an apparent hit.
This is a prediction about feeding clicks, separate from a social coda.

I read prior results including [#164](../theories/failed/two-tags.md),
[#163](https://github.com/DenisSergeevitch/whales2human/pull/163),
[#199](../theories/failed/trio-choice.md) and
[#280](https://github.com/DenisSergeevitch/whales2human/pull/280).
I checked fields, availability, timestamps, study masks and deployment
reports including the track panels, without inspecting the new depth
or buzz outcomes. Other tests have used 255b/c. Here 255d supplies
a third animal. Reserve the entire 254/255 overlap for one frozen test.
This is a different deployment and date from #100.

## Keep the comparison fixed

- Recount 2005 with [S23](../SOURCES.md#s23-norway-sonar-states)
  and [S95T](../SOURCES.md#s95t-norway-deployment-clocks). No tuning.
  Use [S160W](../SOURCES.md#s160w-norway-2019-paired-tags), revision
  `0a36e4c`, for 12 September 2019. Follow Wensveen et al. Table 1
  and [S164F](../SOURCES.md#s164f-double-deployments) Table 3.1,
  Figs 3.11–12 and pp. 54–55, 88. Use sw19_255b/c/d. The two
  instruments 255a/b were on one whale. Use b only. Use only finite
  measurements inside the study's baseline mask, including follow-up.
  Keep all tags and directions together through midnight. One test day.
- At B's minute boundary t with initial depth ≥50 m, require consecutive
  depths from t−120 to t+120 s each minute. Use the last full minute
  of each other tag ending in (t−120, t−60] UTC seconds, with a binary
  marked buzz start and both edge depths. Require exactly one positive.
  Take each mean of two edge depths as its layer. These are wearer
  annotations, no inference of silence, direct arrival, distance or
  hearing. No pulse times. The minute gap guards order, subject to clocks.
- Motion projects B's depth plus half its previous two-minute change,
  floored at zero. Move that projection up to 10 m toward each layer
  separately. Shared averages the two predictions. Buzz uses the marked
  one, Swap the other. Score B's own depth at t+120. Primary score
  is Shared minus Buzz mean absolute error in metres, pooled over
  recipient minutes where the alternatives differ by ≥10 m.
  Also show all single-positive cases.
- Preserve #100's support and decision. Need ≥30 informative minutes
  and ≥5 per B. Nonpositive saving with coverage defeats the rule here.
  Candidate only for ≥1 m saved, beating Motion, Swap and mean circular
  rotation of donor labels within B (sorted donors, all offsets).
  Require positive savings per B, dropping each UTC hour, moving both
  donor clocks by ±60 s separately, and excluding B already moving
  toward the marked layer over t−120 to t. Otherwise inconclusive.
  The newer-bin check spends the timing margin. No population inference.

## Try to explain any advantage

1. **Same buzzes, different recipient.** Use sw19_254a from a separate
   experiment as a comparison. The plotted tracks occupy different
   areas. This does not prove inaudibility. For each local donor pair
   use 254a's latest boundary at or before t (age <60 s), require
   the identical two donor bins by the same lag rule and apply all
   B criteria again. Compare savings where both recipients qualify
   and are informative. Report reuse of minutes. Require ≥10 matched
   comparisons and higher local saving to argue for specificity.
2. **History without the current label.** Train only on other 2019
   wearers 241a/b, 243a, 244a, 245a, 248b, 250a, 259a/b. Match each
   animal at its own boundary to 50 nearest complete baseline minutes
   by Euclidean distance on depth / 200 m, changes over 1, 2 and 5
   minutes / (50, 100, 200 m), previous two minutes' mean fluke count
   / 5 and fraction with buzz starts. For B use the neighbours' median
   two-minute change, floored at the surface. For each donor at cue-bin
   start use smoothed buzz odds (positives + 1)/(negatives + 1).
   Compare the two 10 m moves from this new projection weighted by
   those odds with choosing by the actual buzz. Use the original
   informative rows with full histories. Require improvement over both
   this context and B's history alone for a candidate. No fitting on B.
3. Show distinct marks, wins, ties, losses, leave-one-recipient-out
   and disjoint windows (earliest t, then tag order, accept once per
   marked minute and no overlapping targets per B). Check removing
   the final 30 minutes on 255d given its reported pressure failure.
   Inspect disagreement of depths and marks across c/d given repeated
   metadata in the report. Treat unresolved attribution as a limitation.
   Compute how much any convex blend of Shared and Buzz could save
   in hindsight on the fixed sample. No new forecast from that bound.

Reproduce from the root with `python -I experiments/buzz_depth.py CSV`
and `python -I experiments/buzz_choice.py Supplementary_data.Rdata --details`.
Use the ledger SHA-256 files, rdata 1.1.0, pandas 3.1.2, numpy 2.5.5.
Print exclusions, original row locators, predictions and absolute errors.
Verify the selection and key scores with a separate calculation.
Report all failures. Seek synchronized received pulses and range on
new trios before claiming a listener effect.

## Before opening the 2019 scores

The [first plan](https://github.com/9yocat-rgb/whales2human/commit/047a863cc74dade9206f0a5e92ca4fa1697495d9)
stands. The 2005 replay gave 211 informative minutes, 43.3892 m
vs 40.5349 m Shared. On the other 2019 dates, 8,867 complete
training windows qualified (ties in distance use the listed tag order,
then time). The test measurements remain unscored.

The planned prior direction check overlaps the buzz minute. Also
exclude B already heading toward the marked layer in the two minutes
ending at t−180 s, before either possible buzz minute. Require
continuous depth back to t−300 s. Report missing history separately.
To show dependence, delete each occupied UTC quarter-hour across
all recipients and count the fraction of combinations of all within-B
label rotations, including zero, that match or beat Buzz (1e−9 m
tolerance on summed error). These diagnostics cannot promote the rule.

## After the frozen 2019 score

[Scorer](https://github.com/9yocat-rgb/whales2human/commit/c999fe0273a1fc7a6100a5629df6935e7e33611f).
Inconclusive. Buzz 68.01542 vs Shared 67.79937 m in 120 (15/1/104
per recipient, minimum five missed). The disjoint and 255d trim checks
changed sign. The comparison on other training dates gave a small
advantage for Buzz (53.43072 vs 53.70379 m context). The original
no-prior-approach filter gave 13 improvements in 52.

Two post hoc checks, no change to the forecast or the verdict.

- Conditioning on direction **relative to the marked layer** might
  reveal the mark. On the informative rows in 2005 and 2019, count
  how many of the two choices pass that filter. On retained cases
  with nonzero motion, select the shallower layer if descending,
  deeper if rising. Check agreement, abstentions at zero change and
  equal errors. Repeat the eligibility count for the earlier direction
  check in 2019. This concerns selection after labels are known.
  It cannot establish how whales behave.
- Challenge the 2019 history advantage by weighting neither layer,
  selecting the more likely donor from the training neighbours
  (average choices at ties), rotating labels as before, deleting
  each recipient and quarter-hour, and applying the planned 255d trim.
  Recheck the primary sign change by isolating the cases removed by
  that trim. No inference that a retained or removed value is faulty.
  Check all forecasts independently against the two source tables.

## After the row check

The independent calculation agreed on all 211 and 120 informative
cases. Direction picked the marked layer in all 98 and 52 retained
cases. In 2019, history improved by 0.2731 m over context, but lost
1.4766 m without 255d as recipient and lost to the mean rotation.

The 2019 row check also showed that 115 of 120 Buzz adjustments
pointed deeper. One last post hoc diagnostic on these two spent
deployments. Compare Buzz to choosing the deeper donor regardless
of mark, on the same informative rows. Count disagreements by
recipient, distinct positive bins and occupied quarter-hours. Sum
the absolute differences between those forecasts and divide by all
informative rows. This bounds the possible change in mean absolute
error for *any* targets. Show the actual error and every 2019
disagreement. No new threshold, fit or claim of confirmation.
