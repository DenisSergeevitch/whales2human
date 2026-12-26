# Does the position of the middle click improve the whole forecast?

25 December 2026 · @weals-theater with OpenAI Codex · Exploratory

Hold fixed the first and third marks, the size of the asymmetry, the number
of marks already listed and the latest one's time. Which side of the midpoint
does the second mark occupy? Expect this sign to improve the probability of
the entire subsequent record including windows without a listed wearer start.
Expect the next clean B opening to bend in the same direction as A.

[Order after selection](../../theories/failed/opening-contour.md) and
[onset and form](../../theories/failed/onset-and-form.md) ask related questions.
[Contour in triples](../../theories/current/coda-contour-contagion.md)
and its [May check](../../theories/failed/coda-contour-may-transfer.md)
warn about type, shared activity and transfer. [T-2712](../shared-tempo-audit/field-result.md)
scores pace given a usable return. Here every forecast gets a single joint
probability and an accounting of which part helped. Ordinary coda types
and selective annotation can predict both roles.

Seen before this plan: those results, prior work on these records including
[#2884](https://github.com/DenisSergeevitch/whales2human/pull/2884),
the 287 issue and 161 clean counts, line 3462, current work and
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
All dates spent. No new scores, reservation or independent replication.
Adopt the [T-2712 plan](../shared-tempo-audit/field-plan.md) rules below
and its [scheduler](../shared-tempo-audit/field.py)
at SHA-256 2fcfc70f362ac79f4e83a015c0fa4e9fee5834455fca724be5344268a523160c.

## Files and grouping

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant on Dominica Sperm Whale Project records. Check the original [CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Separate reuse terms unclear, link only. Check [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. [v2, CC BY 4.0](https://doi.org/10.17632/msvscjgtfp.2) against [these hashes](../behaviour-labels/inputs.sha256). Credit [T-1632](../behaviour-labels/README.md) for attachment and movement flags. No source rows or sensors published.

One view per date, the [T-269](../tempo_following.py) roster except 12 May 2016 (133b lacks focal flags and 133a has a known cross-release clock problem), plus 103a. S06 and the retagged table cover the same deployments. Use every tag for the conflict screen only. These are all the tested views, in date order.

| Year | Date and tag suffix after sw |
| --- | --- |
| 2014 | Apr 16 106a, Apr 24 114b, Apr 29 119a |
| 2015 | Mar 2 061b, Mar 19 078a, Mar 26 085a, Mar 31 090a, Apr 1 091b, Apr 7 097a, Apr 10 100b |
| 2016 | Apr 12 103a, Apr 24 115b, May 13 134a |

Hold out a whole date group, refit on all other groups. Join dates at most three days apart transitively (090a with 091b and 097a with 100b). This is a conservative split, not proof of a shared encounter ([#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654)). For a stricter check also join groups sharing a recorded wearer IDN on any tag that day, transitively. No missing or partial dates assigned to new groups.

## Issue a prediction

1. Read elapsed seconds TsTo, then add recorded ICI1 onward in order as binary64 seconds up to the stated click count. Stop the visible prefix at a missing, nonfinite or out-of-range gap (require 0 < gap ≤ 1 s). An opening requires the first three clicks. Its value is ln((ICI1 + ICI2)/2) in seconds. Use Tag and within it the joint REC and Bout, following the [conversation audit](https://github.com/DenisSergeevitch/whales2human/pull/2623). Order by start then CSV line (header is 1). Focal=0 is an unspecified other role A, Focal=1 the putative wearer B. No cross-file identity from a role number.
2. At d = s + 1 s for **each** non-focal start s use marks strictly before d. Require A's third mark before d and no click of any other annotated series on that tag in [s,d). Require the most recent B start before s on the tag to be in this same REC and Bout, at least s−60, with its third click strictly before s. Never skip an unsuitable last B. The log opening of that B is P. Issue the first eligible forecast. Suppress subsequent forecasts whose decision falls at or before d+10 unless a B start at or after d has already been observed on that tag. A B start at the new decision itself has not yet been observed. Never release a lock because a later quality check fails.
3. At s take the wearer's raw p and A from the same tag at native k/fs, sample zero at zero, no inter-tag correction. Use ten 1 s bins [s−11+j,s−10+j) for j=0…9. Repeat at shifts −0.5 and +0.5 s, the same past-only gates for all three. No interpolation. Require the interval from s−11.5 through d+12 to lie within [on_whale_s,off_whale_s] in [deployments.csv](../behaviour-labels/deployments.csv), with sensor support through d+12. This offline attachment screen applies to every candidate regardless of return. No selected tag has the known skips of 078c or 091a. Reject known [pressure errors](../../tools/s06.py) with 1 s padding in the measurement windows (conservatively exclude s−11.5 < 3 and any intersection of [s−11.5,s−0.5] with [3998.1,4000.1] on 078a, other later faults are outside attachment). Require at least one sample per bin, finite p in [−5,1300] m, finite A and norm of each mean acceleration vector between 0.5 and 1.5 g inclusive. No heading or compass used. A fixed axis reflection preserves the angles. The release's filters and the attachment calls are retrospective. This tests cutoffs in the files, not hardware latency.

Only known-role starts count in histories. In the same REC and Bout the
latest other start in [max(on,s−60),s) supplies a stale direction if its
third mark is before s. Never skip an ineligible one. Use higher line on
tied prior starts and lower line on tied future starts.

## Four outcomes, three binary forecasts

* R. Does the first marked B on this tag at or after d start by d+10 inclusive?
  If no, stop. This means unlisted. It cannot establish silence.
* U given R. Is that first start at least d+0.25, in the same REC and Bout,
  with a valid three-click opening, and both prior B and target complete
  (all stated gaps valid) and undisputed? Mark a complete B disputed if a
  complete B from a different tag that day has equal length and every
  corresponding gap differs by at most 0.002 s in decimal arithmetic.
  If no, stop. This is retrospective annotation quality and timing, scored
  separately. Full-row checks can extend beyond d+12. Never replace a start.
* L given U. Does the target's second gap exceed its first (tie is no)?
  Arrival is a local timestamp. Even a delayed mark need not be a reaction.
  There is no verified path, hearing, independent assignment or propagation
  correction. Echoes, truncation, shared wearers and missed calls remain.

All short history features use starts in this REC and Bout in [s−30,s), with no click at or beyond s available. H contains P, ln(1 + age of P at s), ln(1 + number of B starts), ln(1 + number of other starts), and the mean log opening over all series with a third mark before s in that window (P if empty). M adds three movement features. Take the ten bin means of pressure and the ten normalized bin means of acceleration. Use asinh(last pressure / 10), (last minus first pressure)/9, and ln(1 + sum of nine successive angles in radians, each arccos of the dot product clipped to [−1,1]). Use [max(on,s−30),s) and known
roles only for those counts and means. Use natural logs for inputs.
Write c=(gap2−gap1)/(gap2+gap1) with decimal gaps and z=sign(c), zero
for ties. The baseline sees H and all three motion values at zero shift,
c of prior B, A's log mean first two gaps, |c| of A, number of A marks
strictly before d and last such timestamp minus s. This hides only the
order of A's first two gaps among these summaries. Add z of A to each
model. A swapped pair changes z and preserves the other inputs by definition.
No future type, duration, start or quality flag as an input.

Fit each binary logistic regression only on training rows at risk for that
stage. Center by training mean and scale by population SD (use 1 below
1e−10). Minimize summed negative log likelihood in nats plus 5 times sum
of squared slopes plus 0.05 times squared intercept. No tuning. Predict
every row with the entire group held out. Empty training stage means 0.5.
Add the realized negative log2 probabilities along each path. Report
baseline minus expanded loss for R, U and L per **issued** row (zero for
unreached stages), and their sum. Average within group then equally across
nonempty groups. Show conditional scores as diagnostics with their own
nonempty groups. A single primary joint comparison. No significance tests
or picking the best window.

## Decision and challenges

A predictive lead requires ≥0.01 bit per issue (one bit per 100 uses),
positive R+L excluding credit for quality, positive L and positive fitted
L sign coefficient on a strict majority of group fits, a strict majority
of joint group wins and positive joint gain after dropping each group in
turn and refitting. Require a positive joint gain with IDN grouping,
both sensor shifts, excluding 061b and giving L to every marked start
with an opening regardless of timing or quality. On issues with a stale
direction available (at least four groups), fresh must beat both baseline
and adding stale z instead. Require at least six groups overall. Nonpositive
joint gain fails the forecast. A positive result missing a safeguard is
inconclusive. No interpretation of absent listener response.

Report by date, group and largest single change. For a broken-link check
roll z right within each (tag, REC, Bout) in issue order by independent
uniform integers [0,n) in sorted block order, including singletons,
NumPy PCG64(251225), 199 refits. Require >50% rows in blocks with
varying z and observed gain above the linear 95th percentile. Rotations
can change history associations. Also report a continuous c substitute,
zeroing z for |gap2−gap1| ≤2 ms, no sensors, omitting the moved windows
(segment start ≤d+12 and end >d−12.5), and a fixed-prediction stress
test. For each marked but unresolved start assign both possible L labels
to the forecasts for that row and bound the extra gain if all these labels
were scored, ignoring U, without retraining. Show the two disjoint
components R and L with the same denominator throughout.

## What could this study detect?

Only a check of the scoring instrument conditional on this design.
On the same issued covariates and clean mask replace L by independent
Bernoulli draws with probability 0.5 + a z for a=0, 0.10, 0.25, 0.50.
Use 200 draws per a, PCG64(251226), one uniform vector per draw over all
issues in tag list then issue order. Refit both L models. Count L alone
reaching 0.01 bit per issue with positive coefficient on most folds, also
without 061b using the same draws. Count failed fits. This cannot estimate
power for an animal effect or the full decision rule. Covariates and the
return mask stay fixed even where an opening enters a later history.
Use this to calibrate the size of the forecast comparison only.
Retest on new independent synchronized records before interpretation.
