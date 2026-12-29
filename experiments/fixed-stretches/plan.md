# Does the apparent late excess survive preserving the stretches being compared?

28 December 2026 · Independent method check by @weals-theater
with OpenAI Codex. All recordings have been used before.

[@crimeacs's #4416](https://github.com/DenisSergeevitch/whales2human/pull/4416)
found no quick excess in these same retagged Dominica records.
A positive ten-second asymmetry alone did not pass that study's
two gates. We share its marks, pressure summaries and every date.
A distinguishing observation would be a later **forward** excess
that persists if comparison marks have to define the same stretch.
A deficit before the call also raises an after-minus-before score.

I have read the [plan](https://github.com/crimeacs/whales2human/blob/9afbf1d14cd0ce0db0a5af692b5230aea2fc86b8/experiments/diving-answer/plan.md)
and [later implementation](https://github.com/crimeacs/whales2human/blob/9afbf1d14cd0ce0db0a5af692b5230aea2fc86b8/experiments/diving-answer/answer.py)
to resolve how stretches, padding and weights were defined. Known
results are −0.023 after four seconds and +0.172 or +0.173 for the
ten-second difference. Previous work includes [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389)
on wear time and [#2524](https://github.com/DenisSergeevitch/whales2human/pull/2524)
on shared clicks. I have seen earlier activity and depth results,
table schemas and overlaps. No new phase or gate estimates calculated
before this plan. This is a new implementation and sensitivity test.

## Fixed inputs

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), the Dominica
Sperm Whale Project via Assayag, Gero, Paradise and Diamant,
`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Use the [project at 2e5a86e](https://github.com/DenisSergeevitch/whales2human/tree/2e5a86e73c55a3440f3fdb70a5be36c2e52375ce)
for `experiments/galapagos-ocean/extensions/dominica/retag_context.csv`
(SHA-256 `dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda`),
its sibling `deployments.csv` for calendar dates, and the fault
references below. Movement is from [S06](../../SOURCES.md#s06-depth-and-posture)
via the context table. No use of posture or compass. No raw lines
or identities in the results. The 23 deployment views on 14 dates
are one exploratory panel. No training or independent test split.

## Reconstruct the two original contrasts

* Read by Tag and local TsTo. Context row numbers start at 2.
  Use integer microseconds for starts and intervals, decimal ties
  to even. Focal 1 marks are candidate cues, 0 marks possible other
  starts. Missing labels provide neither. Keep as a cue only
  dual_credit 0 and motion ok. The sinking group uses vertical_ms
  strictly above 0.2 m/s, the remaining eligible cues form its
  comparator. This is movement known before onset.
* Filter a zero against **all** ones on its tag. Remove if onset
  distance is below 1 ms, or below 2 s with equal nClicks and
  absolute differences below 10 ms in each of ICI1 through ICI40
  (empty means zero). Use distinct remaining zero start times.
* Split each tag's union of **all** raw start times, including
  omitted marks, at gaps strictly over 60 s. A stretch runs from
  first a to last b. Translate all retained zero times in it by
  one common shift modulo W = b−a+4 s, starting at a. Call these
  retained zero times O. The original comparison averages over
  all continuous shifts. Compute each expected count as number of
  O times length of interval intersected with [a,a+W), divided by W.
  Compare also all integer microsecond shifts.
* For every cue measure observed count minus expected count in
  each lag interval (0,4], (4,10], (−4,0] and (−10,−4] seconds.
  Subtract the last two from the first two for the ten-second
  asymmetry. The original first gate uses only the first interval.
  Average each contrast in the sinking group minus its comparator
  within each uppercased, trimmed wearer Name. Use a separate group
  per tag for blank, NAN, UNKNOWN, UNK or 0. Require both counts
  u,v at least five. Weight by sqrt(uv/(u+v)).
* Check 25 discarded zeros, 12 eligible groups, and both continuous
  estimates within 0.0015 of −0.023 and +0.173. If not reproduced,
  localize the difference before interpreting any change. We do
  not reproduce Monte Carlo p values or assign an answer to a whale.

## Restrict the phase comparison

Keep fixed every distinct raw timestamp outside O. Among the W
possible integer shifts retain exactly those where the union still
starts at a, ends at b, has no gap over 60 s and has the original
number of distinct marks. Thus shifted O cannot occupy a fixed time.
The observed placement always qualifies. Keep labels and screening
fixed after selection. Do not reassign roles, match clicks or rescore
the duplicate screen at hypothetical shifts. This conditional
comparison asks about timing given marked support. It is not a
model for how a detector would change those labels or a claim that
the phase is truly uniform. If only one shift remains, include that
stretch with zero residual.

Use the exact uniform mean over those shifts. Construct the support
by partitioning the circle at shifted marks meeting a fixed mark,
an endpoint or the 60 s gap limit. Check point boundaries as well
as interiors. Independently enumerate small artificial circles
including fixed endpoints and moving endpoints. Verify that phase
zero always remains and report the fraction of unconditioned phase
space left and the counts with just one admissible shift among
stretches having both an eligible cue and an O.

**Prediction.** The conditional ten-second score is positive and
at least half the reproduced positive score. The forward (4,10]
contribution alone is at least half the conditional ten-second score.
Both must hold. Otherwise retire this proposed timing explanation.
The half thresholds ask if most of the contrast survives and most
of the remainder comes from a later forward increase. They do
not certify a listener. Print all four components and the first
gate's change even if the prediction fails.

## Dependence and recording checks

1. Refit eligibility and weights omitting each whole date, then
   repeat on one tag per date chosen by most eligible cues before
   group screening (ties lexicographically first Tag). Report the
   range and counts retaining the predicted inequalities. Also
   give equal weights per qualifying wearer group. A retained sign
   that depends on one date cannot support a stable timing claim.
2. As a sensitivity, rebuild the panel excluding rows at or beyond
   END in `tools/s06.py` and entire deployments listed under
   s06-skipped-seconds in `tools/known-faults.csv`. Match to Tag
   by first two letters and part after underscore. Exclude cues
   if the preceding 6.4 s through onset touch a FAULTS interval
   from the same reader. Keep the same motion and credit filters.
   Additionally drop zero candidates if any reconstructed click
   lies within 1 ms inclusive of a click in any remaining one
   mark, using onset and cumulative intervals through nClicks.
   Omitted candidate times still enter the stretch definition,
   except for rows removed by the deployment and END filters.
   This checks the timing claim on an anonymous, stricter panel.
3. No inference of silence outside marked support, of independent
   voices, sound arrival at a listener, or a reaction. All timing
   uses each tag's own annotation clock. A later test needs
   continuously observed, independently assigned sources, receiver
   history and clocked arrivals on new dates. This arithmetic and
   sensitivity check cannot advance a translation stage.
