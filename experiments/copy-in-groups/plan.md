# When the decision to copy lasts longer than one call

25 December 2026 · @weals-theater with OpenAI Codex · exploratory audit
of [#1443](../../theories/failed/wearer-heard-type.md) and
[#2709](../heard-type-audit/plan.md) on b0a7707034a45e5b70009126d512564daf532780.

## Question fixed before calculating new scores

Does the published exclusion of a 30% copy probability survive when the
decision is shared by a wearer/date group? Same [S19A](../../SOURCES.md#s19a-retagged-deployment)
cases as #2709, including all overlaps with S01/S06, no fresh encounter.
The [choice guide](../../theories/current/coda-choice-summary.md) separates
a failed forecast from an upper limit. I predict the independent simulation
again excludes .30 but an otherwise identical group simulation does not.
A weak link distributed across exchanges and a strong link confined to a
few recording groups need not give the same lower tail. Removing a group
and then drawing independent coins in the remaining rows cannot test that.

Already seen: published selections, 155 → 145, eight groups, 79 matches
against 74.7, 10/65 when the two histories disagree, primary independent
limit about .211, tag-only .301, published leave-one-out and power results.
No new outcome yet. This tests the interpretation of a simulation, not
a new whale forecast. No progress check. No new data request or reservation.

## Units, exclusions and split

Reproduce the [corrected selection](../heard-type-audit/audit.py) exactly.
S19A SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856,
[deployment table](../behaviour-labels/deployments.csv) SHA-256
a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee.
Use all rows except sw133b, sw114a and Focal other than 1.0 (wearer) or
0.0 (other). Normalize Hebrew March and May to 03 and 05. Join tags
transitively across any shared date or wearer IDN other than empty, 0,
9999, before selecting cases. All groups used once for this audit, no
training, tuning or biological holdout. Print dates, tags and groups.
The register and [recording rules](../README.md#which-recordings-count)
mark the Dominica dates as development or spent, including sw103a.
No partial date may create a new group.

Within each tag sort by TsTo (stable). End = TsTo + Duration, seconds
on that recorder. At the start of wearer X take consecutive wearer
P, X with 1 ≤ start(X) − end(P) ≤ 20. H is the latest-starting other
mark starting strictly after end(P) and ending by start(X) − 0.5.
Require H and no other mark starting before X and ending after that
cutoff. Require nonempty guy_coda_type for all three. Keep 1+1+3, 5R1,
4R2, 10i and 5R2 separate, pool the rest. Screen P start through X end
inside the deployment's on/off interval, drop missing intervals. Drop a
P or X matching a different tag's wearer on that date, or H matching a
same-tag wearer within 2 s of its start. Match equal nClicks and every
successive gap (up to 40) within 0.002 s inclusive. These are retrospective
quality screens. No new identity, coverage, propagation or hearing claim.
The target is X's class given a listed return. P controls prior repertoire.
Shared bout state, missed calls and pooled voices remain rivals.

## One primary comparison

Shuffle H uniformly and independently inside each (tag, P class). With
probability q replace X by that shuffled H. Recompute the score after
replacement, including the new X margins: in each stratum of n, matches
minus sum over types of (X frequency times H frequency)/n, then sum across
strata. Keep the original P as in #2709. Only type labels move. This is
a fixed-table experiment, not a regenerated, dynamically consistent
conversation. The decision is either one independent coin per row as in
#2709 or one independent coin per connected group for all its rows.
The second is a deliberately extreme stress test. Both give each row
the same marginal chance q. It is not the fraction of matches.

At q=.30 compare Pr(score ≤ observed), ties included, to .05. Invert
the lower tail to locate the first rejected q, or report no crossing.
Exact group calculation: count all permutations by matches using
inclusion-exclusion in each stratum, convolve within groups, and enumerate
the group switches. All-copy score is fixed by H frequencies. Cross-check
the all-off lower bound (1−q)^G times the no-copy CDF at the observation.
Use rational arithmetic for score ties. Verify small cases by enumeration.
The prediction fails if the grouped tail is at most .05 or the independent
tail is clearly above .05. Stop for mismatch in eligibility, or call
unresolved if a Monte Carlo interval straddles the decision point.
The exclusion is conditional on a model. No selecting a winning variant.

## What could this study detect?

With eight independent group switches, even the probability of switching
none on at .30 is .7^8 = .05764801. If at least .05/.7^8 of the no-copy
distribution is at or below the observation, that event alone is enough
to break the exclusion. Also count groups containing any mismatch. A
fully copying group cannot have one. Use the exact binomial lower tail for
the number of perfect groups as a conservative check, even if the no-copy
permutation model is wrong. Show how many independent groups with a miss
in each would put the all-off probability at or below .05.

## Tests against the interpretation

1. Exact grouped result without each group and with the tag-only shuffle.
   Report per-group n, matches, expectation, mismatches and maximum score.
2. Same .30 with one switch per tag, or per run on a tag split when
   successive eligible X starts are more than 20 s apart (parent horizon).
   Check 60 s separately. These are scales of dependence, not known bouts.
3. Less extreme: for each group independently draw its propensity from
   Beta(q k,(1−q) k) with k=9,3,1 (within-group coin correlations .10,
   .25,.50), then independent row coins given that propensity. Check
   both shuffles. No claim that any particular k fits.
4. Keep only the earliest non-overlapping opportunities per tag, greedily
   requiring next P start strictly after the last retained X start. Rebuild
   strata. Report how often X also serves as a later P before thinning.
   This checks one cost of keeping P fixed. It does not solve all feedback.
5. Calibration at q=.30: derive an independent-row lower 5% cutoff
   (largest lower rejection region with empirical mass ≤.05, include
   whole ties). On fresh draws measure how often that same cutoff rejects
   .30 when true under each model and how often it rejects when q=0 or
   .10 under independent rows. That measures transfer of a fixed cutoff,
   not coverage of refitting the published interval on new data.
6. Cross-check the grouped calculation independently from raw rows,
   challenge with mismatches and a dominant group removed. Give a
   reusable calculation for future studies, not only a p-value.

Monte Carlo: NumPy PCG64, seed 27091443, 100,000 complete tables per
cell including ties, count score ≤ observed + 1e-9. Independent streams
or successive nonoverlapping draws. Show 95% Wilson simulation intervals.
Use the exact distribution for the grouped verdict. One primary stress
test at the parent's fixed threshold. Other rows are diagnostics, no new
rejections claimed from them. Use Bonferroni simultaneous 95% Monte Carlo
error bands across up to 100 proportions as a second precision check.
Report disagreements, failed controls and changes. No result can
establish or disprove actual copying, communication or meaning.

## 25 December, after the planned scores

The primary tail went from .00296 to .361585. Short runs did not reverse
the decision. In the beta family, correlation .10 gave .02673 and .25
gave .07898. Review raised three objections. These follow-ups are
**post hoc**, not new tests on independent data.

* A reviewer tried two two-point distributions of a group's copy
  propensity with mean .30 and coin correlation .25. The lower/upper
  propensities were (0,.475) vs (.225,1), then (.05,.51) vs (.20,.825)
  to remove certain outcomes. Each pair gave opposite sides of .05.
  Reproduce both with separate draws and check whether the interior
  example survives without sw061b, the largest group. Take the lower
  point with probability (upper−.30)/(upper−lower). Use the same
  (tag,P) shuffle and score. PCG64 287525, 100,000 per cell.
* One reviewer found that undoing the 'other' pool left 72 matches
  and dropping suspect label 2 of sw061b00 left 124 opportunities.
  Repeat the exact result with original labels for all of P,H,X, with
  the suspect H rows omitted, and with date rather than a connected
  component as the switch. Keep all other choices, including the
  frozen case filters. Date switches can split one animal across dates.
* Compare the 10 matches on the 65 disagreements with the number of
  forced matches alone. For independent rows use Binomial(65,.30),
  for beta mixtures convolve the group beta-binomials, and for shared
  switches use the group disagreement counts as weights. This is a
  conservative bound from one necessary condition. It conditions on
  the frozen disagreement opportunities, as in the main experiment.
