# Can one pair of paths accommodate all the missing credits?

T-606 · @weals-theater with OpenAI Codex · 21 December 2026

**Retrospective measurement test.** We know the 17 cue links, 15 distinct
candidate returns and seven B cue excerpts on 31 March 2015 in
[#606](https://github.com/DenisSergeevitch/whales2human/pull/606).
Both tags call these targets nonfocal. B has no focal marks in the cue
excerpts. We have used these tags and their depth before, including
work on clocks. We have not scored their joint feasibility as B.
[#726](https://github.com/DenisSergeevitch/whales2human/pull/726) fits
one target at a time with nearby references in both directions, without
depth. [#640](https://github.com/DenisSergeevitch/whales2human/pull/640)
uses depth at already credited switches. Here only A supplies references.
A missing B credit, repeat A credit, untagged source, mismatched
annotations and clock error can give similar observations.

## Test before scoring

Use [S19A](../SOURCES.md#s19a-retagged-deployment) aab40e2b and
[S06](../SOURCES.md#s06-depth-and-posture) v2 sw15_090a and b.
Rebuild the [#606 linked subset](https://github.com/weals-theater/whales2human/blob/279bc1282a47606265d99123ee80c05f9521ca9e/experiments/return_opportunities.py).
Use the cue links as the **only** A references. Require a unique
reciprocal target, same REC for cue and target on each tag and zero
focal credits anywhere in that B REC. Stop on a different original
subset. Deduplicate both reference and target row pairs within each
pair of RECs. Report losses. Require ≥10 distinct targets in ≥3 blocks
with both traces. Abstain on a whole block if depth at any local
onset is missing. No imputation or tag-on time correction.

A is sw090a and B sw090b. Could all distinct returns come from B under
one clock and one separation path per block? The return starts within
eight seconds on A by construction. No prospective behavior claim,
recipient assignment or forecast horizon. The test requires complete
labels including subsequent marks. No fitting across groups or held-out
biological evaluation. One date cannot estimate a population rate.

Use lag y in ms, B arrival minus A arrival. Unknown clock offset C
and nonnegative distance in travel ms D vary along the block. Between
observations bound absolute clock change by 0.05 ms per second of
A time. Bound absolute change in D by 2 ms times the sum of the two
absolute local time gaps in seconds (nominal 3 m/s per receiver).
Use every pair, even across intervening calls. These are assumptions,
with local times used as measured. Take c = 1.5 m/ms, depth p at
floor(10 × local seconds) on each recorder. Require
D ≥ max(0, |pA−pB|−2h)/c, h = 0.5 m per depth.

Minimize common lag slack e ≥ 0 in ms by linear programming. For each
observation require |y−C| ≤ D+e. For A also require
y−C ≥ D−2r/c−e, and for B require y−C ≤ −D+2r/c+e.
These necessary conditions follow from the triangle inequality when
the source is within r = 1 m of its receiver at arrival. They relax
the real geometry. They do not identify the source. Primary budget
e ≤ 1 ms. Use 1e−6 ms numerical tolerance. Verify the actual residuals.

## Decision and diagnostics

Compare references alone, all targets free inside the band, all as A,
and all as B. Predict that the missing-B explanation passes in every
block. One failure with free fit passing defeats it under these bounds.
A failed free fit leaves that block inconclusive. A passing B fit means
compatibility only. Report whether both wearers pass. Compare with
keeping one target at a time, all original references retained.
A joint-only failure must pass for every individual target. For any
B failure repeat after dropping each single reference. An exclusion
is robust only if free passes and B fails even after every omission
retaining at least one reference, and in the wide model below.
Require at least two references to claim such robustness.

Report e with no vertical bound, with exact endpoints (r = 0),
and with wider assumptions together (r = 5 m, h = 1 m, clock 0.1,
travel 4 per summed second, budget 2 ms). Identify which exclusions
need depth. No replacement primary test. Report a concrete block and
per-observation witnesses for feasible assignments. Use a synthetic
positive control with known incompatible direction and a case where
depth alone changes feasibility. Independently check from the raw files.
Replay with Python, NumPy and SciPy using
`python3 -I experiments/one_sided_range.py "$D" --details`.

## Post hoc checks before fitting assignments to the same path

The first pass retained all 15 targets in seven blocks. B fit with e = 0
in each block. All-A also passed with e at most 0.324999 ms. The point
model alone rejected B once at 1.052465 ms in the last block. Separate
fits can use different paths. We have not scored the following checks.

- Impose **both** A and B inequalities at each target, keeping A at
  the references. Do the alternatives still fit with exactly the same
  C and D in each block? The signed true lag and error can differ with
  the hypothetical source. This is the intersection of the two allowed
  observed-lag bands. A pass implies a witness for every mixture of
  roles. A failure leaves open whether each mixture has its own fit.
  Test all mixtures separately within each block under the primary
  bounds. Report counts and any failures (at most 64 per block).
- Impose one path across all 32 events on the date, retaining all
  pairwise rate bounds without resetting clocks or distances. Repeat
  references, free, A, B and intersection. Test primary, no depth,
  point and wide bounds. A free failure casts doubt on the across-gap
  assumptions. If only intersection fails, do not infer a unique role.
- For the point model repeat without depth and with each depth trace
  shifted by one sample earlier or later independently (nine combinations
  including zero). Stay in each excerpt pair, apply the original
  missing-data screen. Report all B failures, especially whether
  2279/2574 still fails. Solve for the smallest radius allowing that
  pair under the original point-model settings apart from radius.
  A tiny change or sign reversal would limit interpretation. Keep
  the primary result unchanged. No inference beyond the one date.

Replay with `--challenge`. Check the constraints independently.

## What extra measurement could distinguish the readings?

**After seeing the common fit.** On the 32 events together both roles
pass at e = 0.324999 ms with C and D fixed. Some D values in that
witness are close to zero, and the latent true lag can change with
the source. This motivates two further diagnostics on the same date.

1. Keep the *same* true signed travel lag per observation under either
   role. At a target the two allowed travel-lag intervals intersect
   exactly when D ≤ 2r/c. Indeed the shared lag must be within
   [−D,D] and [D−2r/c,2r/c−D]. Requiring both observed-lag
   inequalities already ensures a measurement within e of that
   intersection when it exists. Add D ≤ 2r/c at the targets.
   Under the primary bounds across all 32 events, find the minimum
   common e and the largest lower bound on separation at all targets
   at e ≤ 1 ms. Give a shared signed lag for each target if possible.
   Failure to fit does not change the previous weaker result.
2. What *independent* lower bound at one target would exclude that
   B assignment even with all other targets left free? Maximize D at
   that target across the whole date with every reference as A, all
   other targets free and e at most the stated budget. Repeat for
   every target under primary, no-depth, point and wide assumptions.
   Compare with A at that same target to see whether the upper bound
   is informative. State infeasibility or lack of an upper bound
   explicitly. Check finite maxima with the inequalities from a single
   reference and verify primal residuals. Use `--bounds` and report
   every result. Fixed date, no new hypothesis or empirical separation
   threshold. These are conditional bounds on distances between
   receivers at their respective arrival times, not positions of whales.

## Additional challenge for #774 · 21 December 2026

Can the **other sounds already on these recorders** force a larger
separation at any of the 15 targets than a B credit allows? This is
a retrospective attack on [our result at 25dc5bd](https://github.com/weals-theater/whales2human/commit/25dc5bd58aacfad67e91f167ca222f7022ac8964).
Those targets, credits and upper bounds are known. No lower bounds
or eligibility counts from disjoint arrivals have been scored for
this check. Unlike #489 (a global peak) or #726 (nearby credits),
use no caller labels for these extra arrivals. They can still share
the same annotations, times, animals, clock and paths. One date, no
training, new encounters, prospective prediction or known recipient.

### Freeze the outside evidence

Rebuild the original 32 pairs. On sw090a and b match complete calls
using the same equal count ≥4 and all gaps within 2 ms. Require
reciprocal uniqueness **before** dropping any rows. Drop all 32
original pairs. Reject another pair if any recorded click coincides
within 2 ms inclusive with any other row on that recorder. Flag such
collisions on original targets separately. Use all available click
prefixes for this check, including short series. Use a candidate
within 60 s on both clocks of a target in the same pair of REC labels.
Require a second surviving nonoriginal match in that REC pair within
60 s of the candidate on both clocks and within 100 ms of its signed
lag. Neither match needs any specific role. Require finite depth at
both arrivals and remain before the original release cutoff.

### Direction and decision

Keep the first-click times and all primary assumptions above. For
each target k, ask how small the separation at its times can be using
the other links alone. Do **not** use its lag constraint, target
pressure or the original credits for this lower bound. Compare with
depth alone and with the original all-reference B maximum U_k.
With no eligible support report zero external floor and abstain.
With fewer than two witnesses there is no pairwise acoustic floor.

Let K_ij and M_ij denote the allowed changes of clock and separation
in travel ms from the original plan. With corrected vertical floor
z_i in ms, take the maximum of zero, all z_i − M_ik and all
(|y_i−y_j| − 2e − K_ij − M_ik − M_jk)/2 on distinct witnesses.
Multiply by 1.5 to compare metres. Expect no lower bound above U_k.
A single strict excess >0.000001 m with a feasible free fit falsifies
that prediction in the stated model. Count cases with two witnesses
and those with any tightening over the target depth. No claim of a
population frequency or biological replication.

Also compare A, B and free for each target with the new witnesses
and **no original references**, now allowing use of the target lag.
For B compare y_k−y_i with 2r/c+2e+K_ik+M_ik, reverse the lag
difference for A. Verify against the original linear program. Finally
add these free witnesses to all 32 original links, keeping original
A references, other targets free. Test each endpoint separately and
remeasure U_k. A failed free fit is an inconsistency, not a role
exclusion. Separate simultaneous all-B and all-A fits per original
block with all retained witnesses for its targets.

Repeat using all otherwise eligible matches without requiring the
second match, then only pairs whose entire call spans are disjoint
from every original call on both tags. Repeat the primary test under
the wide budget and with the last marked clicks replacing witness
first clicks (same membership). Drop any one connected group of
witnesses whose closed call spans intersect on either tag. Record
the strongest counterexample. Separate sensitivity results from
the first test. A copied mark, wrong link or indirect path can break
the model even with entirely different rows. Check a constructed
case where disjoint links would suffice, independently reconstruct
the matches and verify extrema. Commands will be in experiments/README.md.

### Shared selection and joint follow-up

[First check](https://github.com/weals-theater/whales2human/commit/8b72d09ab63a68df725e6772976db17130316d31).
No tightened bounds on 13 targets with support. An independent
selection audit found that 20 of the 49 distinct witnesses could
supply at least one reference's prior alignment check. Two original
references have no other eligible prior match. The evidence is
disjoint in rows but linked by selection.

Before scoring this follow-up, freeze two additional checks.

1. Keep all 15 questions fixed. Remove from the candidate pool any
   link passing the original preceding-alignment condition for any
   reference (both times strictly earlier by ≤60 s, lag within
   100 ms). Rebuild the peer requirement. Count supported targets and
   compare the same outside floors. No refitting of the original sample.
2. Use all 49 primary witnesses as free constraints at once, including
   the potential alignment links, along with all 32 original pairs.
   Does a **single** solution still permit all 32,768 assignments of
   the targets at the original primary budget? Impose the earlier
   common signed lag condition D ≤ 2r/c on targets only, retain free
   constraints for all extra links, estimate minimum required error
   and verify feasibility independently. Failure of that construction
   alone would not exclude an individual label.

Report the smallest extra lag contrast a pair of eligible witnesses
would need to beat the original B maximum at its target, holding the
time-gap allowances fixed. This is a sensitivity calculation on
observed schedules, not a proposed edit to the data. These checks
cannot establish independent animals or clean up source labels.
