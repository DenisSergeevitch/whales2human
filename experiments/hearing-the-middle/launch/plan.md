# Find a three-pulse opening before trying to forecast another pulse

29 December 2026 UTC, exploratory on spent dates. Follow-up to the
three-click forecast (HTM). The [initial stream](../stream-plan.md)
gave 318 retrospective triple matches for 43,900 issues with future
coverage out of 1,618 eligible rows. The [earlier two-click level
comparison](../../s04-s62r-causal-first-click/results.md)
used 223.496 unmatched issues per hour as its May 20 calibration
benchmark and did poorly on Remote. Its denominator, deadlines and
Remote subset differ. Use this budget as a reference, never import
its scores. All data have prior exposure, including these failures.
No XLS input at any step. No caller inference or listener outcome.

## Split and comparison

Use the identical 27 S04 May and 33 S62R Remote audio files on
channel one. Verify pins with HTM, which reads its text manifests.
Every audio feature computed before matching. The fixed S01 dictionary
and clocks are HTM's. Its 1,724 rows do not overlap either evaluation
panel by year. Fit on **one entire other collection only**. All May
recordings move together (two nearby dates), all Remote records move
together (incomplete days, possible duplicates). Never use a fit,
score calibration, file ID, sample rate feature, location, length
or annotation from a scored collection to choose its alarms. Existing
private-events.tsv supplies labels for the opposite panel only, using
primary for May and prefix (no full-row duplicate filter) for Remote.
Require only file, x,y,z and k. Leverage no continuation or row length.
Recovery targets are the reference acoustic peaks selected with two
human anchors and a strongest interior search. No claim that every
triple belongs to one source. Also give a fully unsupervised gate.

## Frozen front end

Use HTM stream.frames first-difference energies on nonoverlapping
1 ms blocks (skip q=0). Frame q stands for q+0.5 ms. Earliest strongest
frame within ±4 ms. Require q≥121 and energy ≥16 times prior median
N over q−120..q−21, floor 1. Do **not** suppress a stronger later
pulse. For every current peak z consider every earlier peak x with
span 50..1000 ms, earliest strongest frame y in [x+20,z−20]. Require
both gaps 25..500 ms, y energy ≥4N(x), z energy ≥4N(x). No independent
y threshold. Other peaks and overlaps are allowed. Issue at end of
frame z+4. Endpoints, gaps, times in sample or exact integer ms units
as in HTM. Keep only the highest score per z, earliest x on ties. In
chronological order skip z within <25 ms of the last issued z. No
revision or using elapsed file fraction. No required silence.

Features, all floating point with denominators floored at 1 for raw
energy. Timing a,b, span, log(a/b), Euclidean distance to 1st, 10th,
40th S01 opening in log-gap space. For each pulse include energy in dB relative
to its own N and to N(x), difference from window maximum in the
preceding 5–20 ms (current minus strongest in dB), and current energy
share in nine frames ±4. Spectral shape on four centered ms of raw
PCM (no later than q+2.5 ms), mean removed, Hann taper, 4 ms FFT.
Sum power in kHz bands [2,4,6,9,12,16,20,24] between adjacent edges,
floor at one, convert to dB then subtract that pulse's mean dB. Include
each band and pairwise spectral RMS distances, absolute pulse level
differences in dB, min and range of dB relative to N(x). For x and z
include distance to previous candidate peak, previous peak at least
one quarter as strong, and previous peak within factor four, looking
back 500 ms and returning 501 if none. Include raw peak counts and
counts within factor four of x's energy in [x−500,x), (x,z), and
strength of the most powerful other local peak between x and z
excluding ±10 ms from y, relative to x in dB. Retain all overlapping
trains. Float32 feature matrix.

Learn HistGradientBoostingClassifier, seed 122, 140 iterations,
learning rate .08, 15 leaves, min leaf 25, L2 regularization 2,
early stopping off. A training candidate is positive if every center
is within ±3 ms of an opposite-collection reference triple in the
same file. Give positives weight 10, all negatives weight 1.
Threshold .90 for main gate and .50/.99 sensitivities. These values
are scores, not calibrated posterior probabilities. Also score the
original consecutive-triple front end by the same classifier (recompute
features for its own y and eligible rows, use identical trained model).
An amplitude baseline uses weakest dB above N(x). A no-label S01 gate
uses weakest dB above N(x) minus range in dB, minus mean of three
spectral RMS distances, minus 40 times distance to 10th closest
S01 log-gap donor. Use 12 dB as its fixed threshold. Keep the
original unthresholded consecutive baseline exactly. For a strict
ex ante cap, consume one token per .50-score launch, starting at zero
each file, maximum balance 16, accrue 223.496/hour of elapsed
recording, no future information. This caps *all* issues per hour,
so report the loss caused by a more restrictive rule.

## Evaluation, controls, limits

No mask on issue eligibility. Score every alarm against the original
primary reference triples including both May days and all Remote keys.
One-to-one within ±3 ms in all centers, chronology, earliest unused
worksheet line on ties. Include unmatched early and tail alarms in
the policy budget. Report row recall, precision, unmatched per hour,
no-rail subset, per-date, per-year, per-key breakdown and leave-one-key
Remote sensitivity. Count triple and endpoint overlap separately.
Estimate the ceiling by candidate coverage before ranking and after
selecting at most one x per z. Additional timing check via the earlier
private-audit-marks.tsv only after all forecasts. Use the middle-mark tick
offsets and exact first/third anchors to count closeness to all three
actual marks. Marked fourth existence and a positive frozen center
match in that audit imply a lower bound of 38 ms after the reference
third peak, hence after our issue. Do not equate no annotation with
no pressure, or claim a guaranteed pre-fourth decision otherwise.

Also report **retrospective** rank envelopes at 60, 223.496 and
450 unmatched alarms/hour within each panel. Use a single definitive
stream per scoring rule with no refractory for these curves, highest
score per z, descending confidence then file and z. Count the largest
whole-score prefix respecting the cap. No use of these test thresholds
in chronological results. A useful fixed rule must recover at least
25% per collection while ≤223.496 unmatched/h and beat the restricted
chain under matched retrospective caps. A failure remains visible.
The reference is incomplete and residual coverage partly selected.

For primary, sensitivities, token, no-label and restricted-chain
issues, score pressure at the frozen O (ordered), M (span), R (last)
centers from HTM with unchanged native-audio ±12 ms and ±30 ms
flank control, max(10N,weakest/16) threshold, including unrelated
pressure and no matched row requirement. Require ±510 ms coverage
for the main forward and backward comparison, separately count
tail and past failures. Report pooled Remote, equal-weight May
days, each period, each Remote key, and matched vs other alarms.
Compare O−M and O−R and zero as in HTM (.05 in both collections,
positive May dates, leave-one-key-out and after backward subtraction).
No retuning on a held panel. Verify prefix invariance and independently
check forecasts at selected sample offsets. No native times published.

Implementation note 29 December after measuring the feature-pool size
(68,863 peaks, 695,438 candidate endpoints before the weak check),
before any annotations or scoring. Use unmodified frame energy for the
duration features. FFT bins are left-inclusive, right-exclusive. For
the other-peak feature use the same local peak list q as the endpoints,
ignore candidates within 10 ms inclusive of y. Score relative to x,
no peak means raw energy 1. Count all such q in the stated intervals
for density (including y when retained, without its 10 ms exclusion).
Use a 3 ms maximum-coordinate distance to landmarks for training
and recovery. Keep single-threaded sklearn 1.10.0 defaults other than
the fixed parameters. For equal-budget curves use original chain best
score per z, and also amplitude/no-label versions, before chronological
suppression. All method scores stay on their own scale. Retrospective
envelope ordering uses descending score, then file, then z with no
partial score ties. Use raw launch times before matching for the
untuned token cap. Require the .90 primary to beat the weighted
chain at the 223.496/h rank envelope. Report actual absolute counts
for each cutoff. Causal decisions are measured in available PCM,
without asserting real-time CPU latency.
