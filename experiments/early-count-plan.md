# Does an earlier change in A's click count help predict B?

T02 · 21 December 2026 · @weals-theater with OpenAI Codex

Retrospective, exploratory. On the two reused 2017 3S pairs, #900
tested a one-count adjustment inside joint feeding buzzes. #832 and
[#953](https://github.com/DenisSergeevitch/whales2human/pull/953)
looked at overdue beats. #385 tested search endings. We know the
separation summaries in #401, the coverage in #878, and prior scores
including those failures. No new grid forecast scores seen. Test all
eligible bins, including no listings, without selecting a buzz, a regular
sequence, an overdue mark, or a subsequent click.

## Prediction

An increase in A's listed count across two seconds early enough for
direct travel will predict a higher B count in [t,t+2) beyond both
histories. A similar change too late to reach B by t+2 should help
less. Shared foraging, changes already in progress, duplicate detections
and tag clocks could mimic an effect. Both A→B directions. The streams
are presumed wearers solely for the travel calculation. No independent
caller, recipient, receipt, live clock or complete detector validation.
Zero means no listed entry.

Use the two [#953 pins](https://github.com/weals-theater/whales2human/blob/19efda84fb21ef373dd4c84cda21d5078d263540/experiments/overdue_travel.py)
(S429C clall.txt and S299R Supplement_data.csv) plus
[S148M](../SOURCES.md#s148m-norwegian-minute-records) Manuscript_mtab_etab.Rd
966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb.
Distinct S429C times rounded to nanoseconds plus recording origins
60953, 62236, 61431, 83338 s for 182a, b, 186a, b. Use only pre-approach
[63360,80280) and [85200,101520) UTC seconds from July 1 and 5 midnight
as in #878. No active run or no-sonar approach. Issue on even seconds
starting 180 s in, full target required. Half-open bins. Use only
history in those windows, strictly before t for features. Keep the
overnight deployment intact. With 10 s bins the #401 pre-run distances
on 182 are too small for a clean late comparison. Use 2 s throughout.

## Time controls

Use each tag's last finite S299R (RC or BUZZ) onset position including
initial depth at or before t−90 s, first in file on ties. Ages a,b
at t at most 300 s. These are reconstructed tracks, available here
only retrospectively. Use #953 spherical chord d in metres. Allow
1 km error each, motion up to 10 m/s each, 2 s relative clock slack
and a direct path at 1400–1600 m/s. Define U = 2000 + 10(a+b+6) m,
including spare motion to the end of the target and clock margin.

- Require d−U > 1600×6 so even the earliest late mark at t−2
  cannot reach B by t+2 under those assumptions. Set H to
  ceil(2 + (d+U)/1400) + 2 s and require H ≤80. The last early mark
  can arrive at least two seconds before t on this direct-path model.
  The positions precede the cues. No guarantee of any audible path.
- Use A counts in [e−2,e), with e=t−H (early), t (late), or t−H−60
  (stale). Cue = second second minus first second, zero included.
  For each end include the total and the preceding 8 s count as
  common controls. Exclude rows failing position or travel gates.
  Report exclusions and coverage. Never inspect future marks for entry.

## Score

Train on one deployment, test on the other, then reverse. Pool
directions only within deployment. Keep predictions nonnegative,
unrounded. Compare zero, repeat B's last two-second count, and a
common ridge regression predicting the raw B count with these inputs:

- Last six consecutive 2 s B counts (latest first), latest B second
  minus previous second, time since last B mark and five preceding
  B intervals (cap each at 10 s, missing = 10). B total in previous
  60 s. A's three pairs of controls above and total over 60 s.
- For each tag use the most recent completed S148M UTC minute's
  depth_mean and its difference from the previous minute. Require
  both complete minute rows (consecutive, last end no more than
  60 s before t), finite depths. Include d in km, H and direction
  (A is tag a). No future pressure or look-ahead interpolation.

Standardize on training means and population SD, constant inputs
centered with scale one. Unpenalized intercept, minimize training
mean squared error plus 0.01 times sum of squared slopes. Refit adding
just one cue at a time. Same rows for every method. Primary loss is
mean absolute error in listed marks per two seconds by held deployment.
Require at least 100 nonzero early changes and 100 nonempty targets
per deployment, otherwise inconclusive. Early must have a positive
slope and cut error by at least 1% versus **each** of zero, repeat,
common, late and stale in each deployment. A failure retires this
forecast. No pooling to rescue it.

Check early versus common by direction, dropping each UTC hour in turn
from evaluation, on active A totals with no early change versus with
change and on stable prior B counts (last two 2 s counts equal).
Check every 90th scheduled tick separately to thin shared history.
For clock sensitivity shift all A click times alone ±2 s, and repeat
with 2 km error per tag. Also repeat with ridge penalty 0.1. For each
sensitivity refit on the corresponding training set. Require improvement
over common in each supported check for a robust candidate. Report
empty checks. Give largest harmful and helpful cases. These are
diagnostics of one primary gate. With just two reused deployments,
give paired errors and deletion ranges, no click-level significance.
A second implementation must check the main calculation before
interpretation. Even a pass would need new synchronized, localized
recordings and an independent behavioral measure.
