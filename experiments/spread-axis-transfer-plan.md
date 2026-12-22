# Which gaps vary together on other recording dates?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory after selection

## Already seen

Question 46 was selected from a local screen of 50. For a known
catalogue form, learn the direction of greatest variation in its
normalized gaps on early dates. Predict that this direction will
account for a greater share of variation on later dates than the
most variable single gap. On [S01](../SOURCES.md#s01-dominica-dialogues)
the figures were 52.83% vs 46.64% across 16 forms. On
[S02 v2](../SOURCES.md#s02-pacific-codas) they were 56.28% vs
50.69% across 61. Centering within days gave 42.72% vs 37.61%
and 50.95% vs 48.11%. Removing 2010 in S01 reversed the main
comparison, 38.48% vs 44.59% across four remaining forms.
Keep that failure. Reproduce these screens with the original
2010 and 2000 cutoffs, respectively, without changing eligibility
to improve them. These results motivated the new test.

[#1139](https://github.com/DenisSergeevitch/whales2human/pull/1139)
studied the stability of one distinctive gap.
[#1183](https://github.com/DenisSergeevitch/whales2human/pull/1183)
compared dispersion by age. Here test whether a direction learned
from multiple gaps generalizes on the same form. No claim about
a source, listener, identity, intent or actual error rate.

## Transfer decided before its scores

Transfer the method separately to HEL and BAL in
[S782M](../SOURCES.md#s782m-mediterranean-dialects), Hersh et al.
and the Hellenic and Balearic teams. These rows and labels are
familiar from earlier experiments. No results for this direction
test in either region have been computed. This is transfer of a
method across catalogues. Learn directions locally. The training
and evaluation dates within each region may share social units.
The type definitions themselves can depend on gap geometry.

Verify the ledger hashes. Require a supplied form, complete calendar
date agreeing with year, positive gaps and 4–10 clicks. Use both
quality flags and all units. On a date in both regions withhold that
date entirely. In file order exclude later rows strictly within
2 ms on every gap of an earlier retained call of that date and count.
Use the first half of distinct retained dates in each region,
rounded down, for training. Test on the remainder. Print dates and
exclusions. Freeze each boundary for all sensitivity checks.

For each count and code require ten training calls and five test calls,
each period spanning at least two dates. Divide the gap vector g by
its total T. Let p = g/T. Use the leading eigenvector of the sample
covariance of p over training calls. Treat opposite signs as the
same axis. Abstain if the first two eigenvalues differ by at most
1e−12 or held-out covariance has trace at most 1e−12. Report the
fraction v'Qv / trace(Q) for unit direction v and test covariance Q.
Average fractions equally over qualifying forms within each region.

## Controls that could win

* Single gap. Pick the largest training variance, earliest index on
  ties. Since variation sums to zero, subtract the constant vector
  1/m from the chosen coordinate vector for m gaps and normalize.
* Timing error. Independent equal-variance errors on all click
  timestamps perturb shared gaps with opposite signs. Use the matrix
  D taking consecutive differences of m+1 click times. Average
  JJ' over training calls with J = (I − p 1') D / T. Use the leading
  unit direction. Also report the alternative with the first and
  last clicks fixed, and the adjacent pair contrast with greatest
  training variance. Apply the same leading-eigenvalue tolerance.
* Drift. Repeat after subtracting each day’s mean, averaging sample
  covariances equally over training days and over test days with
  at least two calls each. Report support. Repeat the main contrast
  separately with near copies kept and with only clean rows. Omit
  each test year in turn and report the remaining forms, including
  any losses of support. Give cases in which a simpler rule wins.

## Decision

Require at least three scored forms and five scored test dates per
region. Use the common support of the main direction, single gap and
all-mark error control. Before comparing scores, check that for each
control at least two forms have nonparallel directions
(1 − squared inner product > 1e−10). A test cloud along either
direction can then favor that direction. The target is positive
gain over each control, with no fixed minimum effect. If a supported
region ties or loses against either primary control, retire this
two-region prediction. If support fails without a supported failure,
leave it unresolved. If both regions pass, report exploratory support
and keep independent confirmation open. The remaining checks are
diagnostics. Report the range of paired mean differences when each
test date is omitted with training frozen and support recounted.
Preserve unidentified and excluded cases as coverage limits. Use
a separate numerical reconstruction to check directions and scores.
