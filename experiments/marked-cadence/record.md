# Decision record · T-642 marked cadence

## Before the first score, 2026-12-22 UTC

[Plan](plan.md) in `3c6742e590c7dd030da58cb8163a78d21957a86e` on
`bf5f856a73fc53278f3cc39c422be853563dd873`. Public open PRs checked
through #1364. GitHub authentication unavailable, no draft or reservation.
Pinned inputs matched. The unchanged parent program on development gave
430/780 marked, MSE .193875429 → .190232585. No new outcomes viewed.

Implementation choices fixed before scoring the triplets:

- Reconstruct mark times with decimal arithmetic. S19A has 20 zero
  gaps inside the reported spans, including a 54-click row with just
  40 gap columns. Stop each reconstructed stream at the first nonpositive
  or unavailable gap. Do not repair marks from later entries. A missing
  prefix fails. Check competing clicks on the full primary tag, across
  roles and excerpts. A 20 ms screen uses the same fixed forecasts.
- Number calls by CSV line with header 1. Count all nonwearer starts,
  then the subset with two previous starts of that local role in the
  same REC. Process by w and line. Mark the first eligible disjoint
  triple greedily among issued forecasts. No later exclusion frees an
  earlier reservation. Treat known end buffers as administrative
  censoring, counted after issue if only follow-up is affected.
- Audit original S01 role by tag and start (133a offset in the plan).
  In a separate retrospective screen flag any wearer row with a complete
  equal-length, positive-gap wearer match within 2 ms per gap on another
  same-day tag at any time. Drop **windows** with flagged wearer
  counts in the trailing history for sensitivity, without refitting.
  Check same-day cross-tag support for A using the published #244 offsets,
  ±0.5 s, the same gap criterion, unique links in both directions and
  ±10 s decoys. This does not select forecasts. Compare the median of ≥2
  valid first-three IPIs at w against ≥10 earlier wearer medians complete
  before w (#642, SP3), near within 0.10 ms. Check that test on wearer
  calls too. These checks do not certify an animal's identity.
- Use the w−16 to w+1 history requirement on the main clock. In clock
  sensitivity shift sensor reads only and use complete cases. For the
  earlier outcome use motion features ending at w−5. Refit that model
  and the w−1 version. Plant reductions of .10 and .25 in y on beat
  in both training and evaluation and refit the baselines. This checks
  score sensitivity to injected changes, not power on new encounters.
- Resample dates and draw rotations separately with NumPy default_rng.
  Use chronological index within sorted (tag, REC, role) keys, drawing
  only for mixed groups. Remove each scored date from both panels in
  turn for development, each later date from evaluation and each
  development date from training for later. Also remove a whole block
  wherever it occurs. Report signed improvements without rounding
  before applying the plan. No rescue by an alternative threshold.

## Before running development

A local alias for S19A in the older retrieval manifest differs from
the source basename. Corrected the URL lookup before using the fetch
command in a new directory. All 15 fresh downloads matched their pins.
The two implementations and five synthetic tests were written before
scoring. The checker uses the same plan and was written by the same
agent, so agreement checks calculations, not independent review.

## Development at `95bec865a`, before looking at later scores

599 opportunities, 352 on beat, 7 mixed dates. MSE .206702292 →
.204145592, +1.237%, 200 better, 152 worse and 247 unchanged.
The fixed shift comparison gave 2/999 as good, but motion alone
scored .193122122. Three date deletions reverse the gain. Disjoint
anchors gave −.001089007 and the 20 ms screen −.003245747. Only
21 triples have a unique other-wearer link on each call (G −.011683343).
The independent calculation matched all 599 forecasts. Retire the
specified update by the motion guard even before later scoring.

### One diagnostic change, frozen before its own score

The acoustic context variables make the development comparator weaker.
Does the **same** 0.10 step help the stronger model? Remove only the
nine context columns from both forecasts. Keep every opportunity,
weight, window, comparison against the cyclic shift mean and step
size, including zero on off-beat calls. Report its signed gain, the
same hindsight bound and the change before the call in both panels.
This is a secondary diagnostic prompted by development. It cannot
replace the primary comparison or count as confirmation. No other
changes to the forecasting rule. Later scores are still unseen.

## Freeze for the later panel, 2026-12-22 UTC

Diagnostic at `970caf72adab07a039ae58afc0397ebc789ec121`: motion
.193122122 → .191685605, +0.744%. Earlier gain −.007708362.
Primary case CSV unchanged byte for byte. Commit this entry before
running the later panel. No threshold or forecast will be selected
from those outcomes.

## Later evaluation at `605b2e5af62e40c32517a4d13e3470dac585c8da`

115 opportunities, 72 on beat, 6 mixed dates. MSE .207759472 →
.210205387, **−1.177%**. Motion .200390564, motion plus step
.202113644. Earlier outcome +.006385653 vs actual −.002445915.
868 of 999 cyclic shifts did at least as well. **Retire**. The second
implementation matched all 714 opportunities and scores. Removing all
marks and sensor samples after decision did not change any of them.
The unchanged parent on its different later panel gave 67/126 marked,
.150237919 → .150059241. No further fitting or threshold changes.

### Post hoc questions after seeing both panels

Two fixed-fit sensitivities improve on later dates despite losing on
development. Under the 20 ms screen a single remaining 133a forecast,
line 3716, decides the sign. Greedy disjoint triples improve at all
six leave-one-later-date-out comparisons. Check **all** maximum-size
row-disjoint selections on the same frozen forecasts, retaining each
date's sample size. Compute the minimum, maximum and mean over those
selections. The extremes see outcomes and cannot be deployed. Check
the arithmetic independently. This is a selection audit, not a new
forecast or a way to rescue the result.

## Selection audit and source follow-up

With the original date weights, restricting to 20 ms loses on five
later dates. The single remaining 133a case contributes +.143484078
on that date. Excluding that date leaves −.005515541. Among all
2,015,539,200 maximum disjoint choices on the later panel, the mean
gain is −.003173471, with 824,065,824 positive. Independent graph
enumeration agrees on each later date. This is post hoc on fixed
predictions, not a randomization test.

After scoring I also inspected the movement before w and whether the
window lies between two undisputed wearer marks. The latter uses future
coverage and is strictly descriptive. The support script reproduces
these checks and checks overlap with the parent's actual triplets.

## Reproduction and overlap review

A fresh Python 3.12 environment fetched the 15 pinned files again.
Both primary case CSVs were byte-identical to their original runs.
The second implementation checked all cases. Truncation preserved all
714 decisions. Replaying the parent's two commands matched its counts,
with 336 and 56 exact shared triplets. The five offline tests and the
repository's 15 input checks passed. The fetcher rejected a deliberately
altered S01 file without overwriting it.

Rechecked open work through #1379 after scoring. [#1371](https://github.com/DenisSergeevitch/whales2human/pull/1371)
uses changes in the first click gap and pitch variation.
[#1375](https://github.com/DenisSergeevitch/whales2human/pull/1375)
compares both tags before an exchange. Our cue is the match between
two start intervals and the prediction concerns one tag's subsequent
three-dimensional rotation. None of these comparisons makes reused
encounters independent.
