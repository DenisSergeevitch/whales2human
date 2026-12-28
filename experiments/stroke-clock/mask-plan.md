# Can the samples nearest clicks account for all of it?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

After seeing the original and [local controls](local-plan.md). In
particular, putting pulses **only at wearer starts** in an otherwise
empty tag gives D = +.07354 at other starts. The pulse is deliberately
unrealistic. Are any samples close to any listed clicks necessary to
recover a positive D? This is a new exploratory test on the same
schedules, not confirmation. We have seen support under windows
of ±0, 1 and 2 samples and information cutoffs .01, .05 and .10.
At ±1 and .01 at least 82% of pair weight remains on each date
for both labels (rounded to whole percentages). No masked sensor
score has been computed.

## Remove potential artifacts fairly

A mask around all known marks distorts the sensor most often at the
real times. Giving a reflected version **more samples** could bias
the comparison. Here each comparison uses exactly the same offsets
in all four windows. That preserves the equal-expectation property
under a stationary sensor independent of the annotations.

* Use the [first panel](plan.md) with the stricter wear rule of the
  second plan, which changed zero cases. All supported dates have
  fs 10 Hz. For each chosen tag use **every** S19A mark on its
  clock, including isolated or excluded rows of either role and
  different REC and Bout. Reconstruct from TsTo through nClicks
  or the first missing or nonpositive interval or ICI40 as before.
  Mark the nearest rounded sample (ties up) and one sample on either
  side. Also report zero and two samples each side for sensitivity.
* For each unordered start pair i,j and its reflected counterpart,
  remove an offset k from **all four** windows if that offset from
  any of the four centres is marked. Otherwise use its original
  Hann weight w, still normalized to one before removal. With
  k = −100…100 use columns X = (1, √2 cos θ, √2 sin θ) at
  θ = 2π · .2 k/10. Compute the smallest eigenvalue of XᵀwX on
  remaining offsets. It is 1 on a full window. Below .01 give
  the pair zero contribution to both scores, retaining it in
  the denominator. This bounds the condition number by 100
  on included pairs.
* Separately regress each of the four A vectors on these columns
  using these weights. Combine fitted coefficients 2 and 3 as
  (cos − i sin)/√2 and normalize as in the [first plan](plan.md),
  with the same 1e−12 rule. This gives its exact original coefficient
  before normalization when using all offsets. Compute D on this
  common support, using the original pair-then-bout-then-date means
  with zeros for unsupported pairs. Also show unmasked D with the
  **same** zero contributions. Report paired counts and coverage
  for each role. Repeat on M.
* Compare A in the primary ±1 mask for wearer credits to zero
  and half the corresponding unmasked D. Call this readout robust
  to short artifacts only if D stays positive on each date
  omission, reaches half the unmasked value and has a one-sided
  sign fraction ≤.05. Only descriptive evidence after inspection,
  even then. Report the other labels too. There is no gate for the
  sensitivities. The procedure may attenuate real movement by
  removing informative parts of its cycle.
* Check against ordinary least squares after weighting the rows
  by √w. Recover the original score without any mask. Require the
  first plan's constant and symmetric plants to give absolute D
  below 1e−9 on the primary mask at their own marked starts and
  the linear sweep D above .50. Check that adding arbitrary large
  three-sample pulses there has no effect.

An artifact at a missed, shifted or delayed mark can escape this
test. A masked result cannot tell body motion from the movement
of an attachment or isolate an individual whale.
