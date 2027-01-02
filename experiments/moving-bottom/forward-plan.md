# Would the disjoint-half estimator actually accept a moving reflection?

27 December 2026 · Exploratory follow-up to T-3794. Performed by: @weals-theater with OpenAI Codex.

Known [first result](result.txt) before this calculation. The median-only
certificate excluded 34/172. Adding representative delays in range
excluded 142/172. Nominal 10 m/s witnesses exist on Pacific lines
50, 52, 54, 55, 285, 313, 542. They reproduce the two chosen endpoint
spacings and selected track summaries. They do not guarantee the
coherent estimate from **all** clicks in each half. I inspected
the parent algorithm and the printed witness summaries, no synthetic
scores. The parent reported 61 clear tracks with all four halves.
No change to [the first decision](plan.md).

## Two independent challenges

* Apply the first plan's range argument separately to the two
  **same-half** comparisons D1/E1 and D2/E2. Use all 172 matched
  tracks and the same H, h, c, smoothed-delay floor, spacing
  allowance and speed limits as before. If either spacing is missing
  or below quality 2, that half contributes zero required travel.
  For each complete half add the nonnegative radial bound. The
  halves occupy disjoint time intervals in the assumed direct track.
  Require the sum <= L + 0.000001 m. Combine with the previous
  median and range exclusions by union. Report complete-half
  support, rejection totals by ocean and surviving nominal witnesses.
  Test each nominal witness against **every other clear reading**:
  the unchosen channel on its half must be within the minimum and
  maximum bottom lags over the half, allowing 0.25 ms. To bound
  those lags use the entire radius and depth box on each half, even
  combining extrema attained at different times. Bound depth by
  the G function at the smallest radius with the smallest delay,
  and likewise largest. Check the bottom difference at all four
  box corners for each path. Failing this screen rejects this
  constructed path, not every possible trajectory.
* For the seven nominal witnesses use the sign with smaller speed
  bound, negative first on ties. Sample the planned motion at the
  n equally spaced emission times. Compare four noiseless models
  at exactly these emissions, using the same paths unless stated.
  These are controlled inputs to the pulse estimator with **known**
  direct and surface arrival assignments. No use of real audio,
  track discovery, competing detector marks or amplitude calibration.
  Rebuild the direct duration, median surface delay and range after
  a width-five median filter with reflected edges using geometric
  times. Check to 0.000001 s for duration and 0.000001 ms for the
  two delays. An error must be investigated, never silently dropped.

## Synthetic pressure and readout

Each emission is one zero-phase Ricker pulse
(1−2u²) exp(−u²) for u=π·6000·t on the inclusive integer sample
range ±100 at 200 kHz. Place its centre at the nearest sample
of each path arrival measured from the first emission (ties to
even). Scale by 1000/path length in metres for spreading. Direct
polarity positive, surface negative. Add all overlapping pulses,
including any from other emissions, within each cut.

1. Moving bottom. Add a later copy on the corresponding bottom
   path, same polarity and factor 0.5 times 1000/bottom path length.
   No internal pulse spacing.
2. Stationary bottom. Same with the initial source position held
   for all emissions. A control for the proposed motion mechanism.
3. Moving single pulse. Omit both bottom copies.
4. Moving internal pair. No bottom. Repeat the transmitted pulse
   at half amplitude 6 ms later along both paths. Same location
   and range factor, representing a known spacing inside a click.

Use [the parent primary readout](https://github.com/rskvazh/whales2human/blob/90d024d76f7b3b361cedeeb68627d0bda4b1a15f/experiments/dual-viewpoint-ipi/pipeline.py)
reimplemented here. Split at floor(n/2). From each signal take
samples −400 to +4399 around the true direct or surface centre.
At least ten cuts per half. Remove cut mean, fade in over 160
samples using (1−cos(πj/160))/2 starting at j=0, fade out over
300 with (1+cos(πj/300))/2. Use a 16,384-point real FFT, strict
1,200–10,000 Hz band. Centre log(power+1e−18) over these bins
per cut. Multiply by a symmetric Hann across frequency and sum
against exp(+2πift) on the parent numpy.arange(1.0,20.5+1e−9,.02)
ms grid. Divide each complex curve by its RMS + 1e−18. Radially
cap at magnitude 2. Sum across cuts and square magnitude divided
by number of cuts. Divide by a 201-bin median floored at 1.
Gaussian smooth at sigma 4 bins, default SciPy reflection.
Take the first maximum in 2.2–10 ms. Quality is peak divided by
the larger of 3 and the largest peak further than .35 ms from
the maximum, .45 from twice and .55 from three times its lag.
Round quality to three decimals and lag to .001 ms. Apply the
original cross-half choice, quality and .15 ms agreement test in
the first plan. Report both the parent-selected orientation and
the one preferred by synthetic quality. Count whether an accepted
synthetic pair reproduces the real orientation and both printed
lags within .25 ms. Report any opposing clear observations.

A single accepted moving-bottom example with stationary and
single-pulse controls failing and internal control passing would
show that the **estimator alone** can accept a reflection on a
track of this kind. The full estimator cannot be claimed to
mimic that specific recording unless all available clear channels
also fit. Any witness chosen from these seven is descriptive.
Report files, weeks and dependence, no biological rate. An empty
result would leave the theoretical path ambiguity unverified by
this signal model. Keep these checks in this same audit.
