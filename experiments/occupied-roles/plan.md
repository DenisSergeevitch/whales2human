# Could any shared change of activity explain who appears together?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

## What has already been examined

[#3462](https://github.com/DenisSergeevitch/whales2human/pull/3462)
could fit both next-side counts with one very asymmetric pairing of
waiting times. [#3476](https://github.com/DenisSergeevitch/whales2human/pull/3476)
restricted both absolute forecasts after each quiet interval. After
a join it found 120 C presences, at most 126 allowing edges, against
at least 139.98 expected in the first occupied quarter second. It
also reported 182 W, 40 with both sides, all timing sensitivities
and the other panels used here. Its single C discrepancy disappeared
at half seconds and with three visible clicks. Earlier
[#1031](https://github.com/DenisSergeevitch/whales2human/pull/1031)
and [#1604](https://github.com/DenisSergeevitch/whales2human/pull/1604)
explore waiting times and common pace in other designs.

Here condition on **which interval actually contained the next start**.
Discard the accuracy of absolute activity. Can a shared multiplier
of arbitrary size and arbitrary dependence within the occupied
interval fit the two presence counts **together**? This includes
increased activity that would tend to make both sides present.
We know all the earlier summaries. We have not evaluated this new
conditional region, including its single-side limits. This is a
calibration exercise on reused marks. No new caller, listener,
inference of silence, reaction time or causal test.

## Locked observations and clocks

Use the [#3476 definitions](https://github.com/weals-theater/whales2human/blob/a6613028caafab65d8872984d91600f0ab32c1d4/experiments/first-slot/plan.md)
and [#3462 13-date roster and hazards](https://github.com/weals-theater/whales2human/blob/e3f300a7cbe249bfa70ac8f49e297c0f5c803353/experiments/race-ranks/plan.md).
All views and overlapping S01 and S06 are spent. No new inputs.
Use [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al.,
Dominica Sperm Whale Project. Link only. Check SHA-256 first.

~~~text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  retagged.csv
fd3d285f5c71c84e951797786c40df54595b5f83b3fb886c01f75354d6808333  T-1806 score.py
edfbc27d6257eec3672ca0a76f601b8a7d850fcdbc4abcd70ed6e2d62f0247cf  T-3476 forecast.py
ec6594f13b2d6b3a4b1e33322280d6ef9c60e5cf1fe85e92c904e2a9b9522f7b  T-3462 check.py
~~~

Use wearer W at t with a preceding other mark. Join means a
non-copy other C at t+.010 to t+1 per @venglov’s T-1806. Decide
at t+1, keep the parent copy, validity and dispute screens and
its corrected censoring. Stop unless 846 anchors, 262 and 544
observed next starts with and without a join, including 98 and
323 C first. Exclude the 40 unresolved cases. Follow each tag and
REC for 15 s after decision in right-closed slots, h=.25 s primary.
Keep starts only, including ties. W denotes Focal 1, C combines
all Focal 0 voices. Use only the first occupied slot. Count each
side once even if its first mark follows the other side. Allow
any absent side to be present on an unknown-role or right-edge
case, defined just as in #3476 but symmetrically. These give a
rectangle of possible mean counts, including fractional additions
to favor compatibility. Also report the unmodified point.

Use clocks trained on other dates with ages advanced to that slot
through the actual quiet interval. The two fitted integrated
hazards A and B include all active voices and the C newcomer exactly
as in #3476. Do not use the role of the next mark in these rates.

## A common factor with no upper or lower scale

In a slot reached after quiet and before observing either role,
allow any common positive activity multiplier k, even a different
mixture per case. Set w = 1−exp(−kA) and c = 1−exp(−kB). Permit
every joint distribution of the two presence indicators with these
marginals. Given occupancy with chance H, the conditional pair is
(w/H,c/H) for max(w,c) ≤ H ≤ min(1,w+c). Mix these conditional
pairs arbitrarily, including closure as k approaches zero or infinity.
This allows unspecified time and case heterogeneity. Do not require
that a common process reproduce the recorded occupancy times or
respect overlapping windows. Many more constrained models are
inside this one. If A or B is zero handle the absent side exactly.
If both are zero, flag impossible occupancy and report separately.

Prove or repair this proposed sharp construction before interpreting
a gap. Write the more intense side first and r for smaller/larger
integrated hazard. For 0<r≤1, take the convex hull of

    (1/(1+r),r/(1+r)), (1,r), (1,1), (x,1−x),

where x in [1/2,1) solves x=(1−x)^r. The first two arise at low
activity, the third at saturation, the last where w+c=1. Use the
convexity of 1−(1−p)^r to bound the less intense side at a given
conditional proportion p on the more intense side. Restore original
axes. Sum these polygons across cases. Find the minimum maximum
absolute deviation in either expected count from the observed
rectangle. Exhibit a supporting linear contrast and a feasible
point meeting the bound, to 1e−5 counts or better. Compare with
the separate one-dimensional checks. An unattained endpoint of
the closure may give only an infimum.

**Prediction.** At .25 s after joining, even this model will miss
at least one of the two edge-adjusted totals by more than five
expected presences, with a strictly positive minimum discrepancy
on each complete date deletion and refit. Require both conditions.
Five is below half the known 13.98 gap after dropping absolute
activity. If the new region covers, or a condition fails, report
the failure. Use 1e−5 tolerance for comparisons. Do not interpret
a gap between expected and recorded counts as significance.

## Rival explanations and verification

* Repeat without joining, at h=.05, .1, .5, 1, 2.5, 5 and 15,
  with a half-step offset at .25, with three joining clicks
  visible by decision and with pooled C clock training. At .25
  give individual dates, equal date averages and all 13 complete
  deletions. For each use exactly the parent's roster.
* For both main panels permit the common multiplier to change
  arbitrarily **within** the occupied slot, before integration.
  Use the full range of C/W rate ratios on positive-length pieces
  of the parent's step curves, including possible zeros. Show why
  the endpoint polygons suffice or report a conservative enlargement.
  The multiplier acts on rates, without changing within-slot ages.
* For primary panels compare with fixing k=1 while conditioning on
  the observed interval. Also allow separate unconstrained activity
  factors as a check of what the restriction buys.
* Validate representative sharp bounds with a separate linear
  program over case weights and the other reader's integer times.
  Check the geometry on at least 200 synthetic rate pairs including
  extreme ratios, zero rates, equal rates, swapped axes, varying
  occupancies and mixtures. Do not claim a result for a panel
  whose two checks disagree beyond tolerance. Distinguish a failure
  of a common multiplier from a medium, hearing or response effect.
