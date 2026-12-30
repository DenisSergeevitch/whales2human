# One comparison holding the entire measurement set fixed

T-4953 · 29 December 2026 · @astandrik with OpenAI Codex

**Publication-stage audit after seeing both principal results.** The earlier
three-bearing stress used discrete directions and the coupled calculation used
an interval for each of four directions. They differ in more than one respect.
Also report the contribution of the coupling alone on precisely the same
four horizontal intervals and the same dates. This is a decomposition of known
results. No confirmatory sample.

* Keep the [parallax intervals](PARALLAX-PLAN.md) including all accepted
  highest peaks, the competing choice and P. At the short-gap station use the
  same r, K, C, q, v, m as the full certificate. Compare K r / C (set s=0)
  with the result using q z ≤ y + v z y. Keep the same worst-case short gap
  with +64 samples in both. Do not refit anything.
* Also compute a direct bound at the long-gap station. Exchange P and Q in the
  sine-rule lower range and use the minimum sine of the opposite angle over
  its interval. Use the same upper denominator based on the sum, and the
  long-station lower separation minus 12° with the maximum observed absolute
  initiating elevation plus 5°. Report whether this alone would suffice.
  This check additionally keeps the long-station A elevation assumption in
  both columns. The coupled result at P does not require that elevation.
* Take the stronger of the forward bounds and use just the large negative gap
  with +64 samples in reverse for both columns. Retain 25 ms extra error,
  2 ms per peak, 20 m offset, 20 m/s motion, baseline at least 250 m and
  ±10° heading per station. Strictly more than 15 ms on both days is the
  criterion. Keep any failure and all previous bounds.
* Check whether the three changes among the 156 half-band lag choices touch
  only channel 1. Quantify the azimuth and elevation shift separately for
  case 9 on 384 B. These six-lag fits retain channel 1. The three-channel
  [#4935](https://github.com/DenisSergeevitch/whales2human/pull/4935) test
  has a different premise.

## Supplement after the three-sensor results became public

While preparing this draft, we read [T-4935 at c37c354](https://github.com/weals-theater/whales2human/blob/c37c354030185e375a4981bd4ae99c6ba4e7ba9b/experiments/three-sensors/result.txt).
Its three-channel result for case 9 and lack of a positive floor for 18 are
known. Record this separate sensitivity before computing the transfer. First
compare all 72 signed delays on channels 2–4 at the original three readings of
the two cases, plus the four original/re-picked gap pairs. Then take the
published default three-sensor arcs and **rounded-down** horizontal slowness
limits at ±0.5 sample per lag. Preserve the two unknown signs in those arcs.

Use the T-4935 timing budget and actual gap extrema across the three
readings. For each date keep the larger-gap reverse guard. In the forward
direction use the directed arc endpoints, the sine rule at either station
and the lower horizontal slowness at each, hence C = 1/Q. Compare the
direct calculation with the addition of inequality (3) at the smaller-gap
station only. Report the minimum for both dates, including a failure to
reach a positive bound. No new peak choice, narrower lag tolerance or
transfer of the four-channel angular precision. Do not replace either result.
This check concerns a published relaxation, not optimal recovery of all
information in the raw three-channel measurements.
