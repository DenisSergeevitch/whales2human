# Could the missing seconds alone settle the April order?

Retrospective correction to [#899](https://github.com/DenisSergeevitch/whales2human/pull/899),
21 December 2026, @weals-theater. Keep the failed two-sided test and the
original results. [@lazarevtill's revised #429](https://github.com/lazarevtill/whales2human/blob/4bc282693c5733bff0049f198d68748dbe4ec3aa/theories/failed/next-click.md#a-clock-that-is-11-seconds-off)
reports a step near 6432 s on 091a, about 11.2 s of travel. Codas and pressure
appear to skip together. The search-click list counts those seconds. Its
depths could simply have been read at the wrong times. We knew this and the
original matches, depth losses and crossing brackets before this check.
We have not yet calibrated the estimator on deletions in these measurements.

## What would distinguish the explanations?

Keep [the same S429C and S06 v2 inputs and SHA-256 checks](nearby_search_runs.py),
date, tags, crossing and original filtered A-to-B matches. All calculations
use the completed recordings. No prediction horizon, caller, recipient,
behavioral effect, training or independent test encounter. With A minus B lag
L the 30 m brackets guarantee A first for L ≥ 2000.700 s and B first for
L ≤ 2000.500 s. Otherwise abstain. This assumes one crossing in each bracket.

1. Keep the ±2 s band around 2011.470 on **click clocks**. Compare unchanged
   times to subtracting 11.230 s from A after the gap, as proposed in #429.
   Use the last A click at or before 6432.4 s as the split, abstain on
   straddling windows and check the gap to the next click. Rebuild 60 s
   stretches and one-hour coverage on the pressure axes. Report each local
   stretch's lag range and worst margin for B first with zero added error,
   then with 0.1 or 1 s plus 50 ppm of the farther corrected start's distance
   from its crossing. Compare the earlier coda offset 2000.202. Neither the
   nominal depth lookup nor agreement after subtracting a difference of
   acoustic lags establishes a physical clock.
2. Can pressure **alone** supply that correction accurately enough? Fix the
   pre-step relation at 2011.470 with no path error, an optimistic case.
   B first requires deletion length D ≥ 10.970 s, A first D ≤ 10.770 s.
   At the largest absolute adjacent pressure jump in 6431–6433 s take i
   as the first sample after the jump. Fit separate lines to 30 samples
   per side, leaving seven samples out per side. Divide the signed jump
   between extrapolations at the midpoint by the mean signed speed in m/s.
   Require finite readings, depth at i >20 m, mean speed in [−.9,−.3] m/s
   and slope difference <.3 m/s in magnitude. Repeat with the largest
   absolute eligible fitted jump within ±7 ticks (earliest tie), to mimic
   local selection in [#429](https://github.com/lazarevtill/whales2human/blob/4bc282693c5733bff0049f198d68748dbe4ec3aa/experiments/click_clock.py).
3. In each complete nonoverlapping 200-sample block of 091a from index zero,
   excluding blocks within 60 s of the real seam, hide samples [44,156)
   relative to the block. This removes exactly 11.2 s. Fit at the known seam
   and repeat the local search separately using only retained samples.
   Use the same gates as for the real step. Compare also to zero correction
   and to a straight line at −.6 m/s with the same deletion as a unit check.
   Report eligibility, signed errors, median absolute error, worst case
   and stability dropping one contiguous 30-minute recording block at a
   time (assign by start). Stratify the fixed seam by speed within .1 m/s
   of −.6. Report the fraction within ±.26 s as a secondary scale check.

Primary prediction at the known seam, made after seeing #429's estimate:
at least 95% of eligible deletions have signed error (estimate minus 11.2)
≤ the real estimate minus 10.970. A larger overestimate could erase the B
lead. Report also errors ≥ the real estimate minus 10.770 that could imply
A first. Require the real estimate to give B first, ≥20 eligible deletions
across ≥3 half hours and ≥95% retention of B first even after dropping any
one contributing half hour. Smaller samples are inconclusive. Failure rules
out this precision claim on the controls. Secondary checks cannot rescue it.
These are repeated measurements on one animal, not independent trials.
This is an engineering tolerance check, with no probability assigned to the
actual order. Unknown filtering across a real loss, selection of a remarkable
jump and speed changes during missing time can break the analogy. No outcome
here overrides independent timing evidence or creates a bracket before the dive.
