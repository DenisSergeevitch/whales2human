# A brief dip in the other whale's stroke count

@ildarshidullin-png with OpenAI Codex · 2026-12-20 · exploratory
follow-up to [the recipient question](../theories/current/dive-intention.md).

A short interruption followed by recovery can disappear in an average.
Does a feeding buzz on A improve a forecast of this particular shape
on B? Shared prey, the dive phase and a fall already underway are rivals.
This is a prediction about detected strokes. Neither listening nor
the onset of a response is observed.

## Recordings and clock

Use only [Wensveen et al. 2025](https://doi.org/10.1016/j.marpolbul.2025.117742)
[S160W](https://github.com/PaulWens/sperm-whale-RL-v-Distance/tree/0a36e4c7cccc514bf19796b3ae5f087bda9d4904)
`Supplementary_data.Rdata`, SHA-256
`aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
Read mtab and fitBool_baseline with rdata. No supplied code.
Use [#160](https://github.com/DenisSergeevitch/whales2human/pull/160)'s groups.
I have seen the field names, tag times, masks' format, unpaired
training summaries and earlier results on the recordings including
[#170](https://github.com/DenisSergeevitch/whales2human/pull/170) on restarts
and [#194](https://github.com/DenisSergeevitch/whales2human/pull/194)
on joint exceedances. Those outcomes do not require a rebound.
No scores or counts for this target yet. No launch dates.

- Develop the recipient model on 248b, 250a, 253b/c only. Check by
  holding out each experiment (4, 5, 6). No joins across deployments.
  253b/c are one animal. Skip 243a and 254a (date overlap), 248a and
  250b (mask), 255d (pressure failure).
- Freeze before scoring experiments 1 (241a/b), 3 (244a and 245a),
  8 (255b/c), 9 (259a/b). Each pair of distinct wearers comes from
  field assignments. Keep both directions and overnight dates together.
  Leave one complete experiment out at a time, fitting only on the
  other three paired experiments. No tuning on paired results.
- Treat datetime as minute start, verify 60 s spacing. At B's boundary
  t require first depth ≥100 m and ≥2 detected strokes last minute.
  Use five complete B minutes before t. A's latest minute ending at
  least 60 s before t (age <120 s) supplies the binary buzz-start flag.
  Use its five predecessors. Require baseline throughout each history
  and cue, and on A through the last complete bin by t. Measured
  strokes, depth, binary buzz and DW_2h, UPAS_2h, TS on all history and
  cue rows. No A inputs after cue end. Require B's next two baseline
  stroke counts only for scoring. A zero marks no recorded start in a
  measured minute. Never use inferred states. Use tag clocks without
  alignment on behavior.

## Frozen forecasts

B's count in [t,t+60) must be at least **two below both neighbors**,
with the next minute recovering to at least the previous minute's
count minus one. Thus 6, 3, 5 qualifies and 6, 2, 4 fails.
Score probabilities with squared error (Brier). Report hits as actual
events out of opportunities. Average within B then equally over
directions and experiments. Report exclusions, row identifiers,
observations, probabilities, both losses and individual misses.

1. Recipient history H uses depth at t, signed one- and three-minute
   depth changes, absolute one-minute change, last and penultimate
   stroke counts, five-minute mean and population SD, last and mean
   buzz flag over history, and latest three exposure indicators.
2. Context C adds the same history on A at the cue's start, A's cue
   stroke count, absolute boundary depth difference (B at t vs A
   at cue start) and cue end age. No A cue flag. Also compare with
   H trained solely on development tags and with constant training
   prevalence.
3. Predict the chance q of the A cue with the C features. All fits
   use unweighted training rows and logistic regression minimizing
   summed log loss plus 5 times squared slopes after training population
   standardization (zero scale becomes one). Free intercept.
   Add log(1.5) × (flag − q) to C's log odds. An unexpected start
   should raise the dip probability. Keep the update fixed.

## Challenges and decision

- Count days, directions, overlapping targets and distinct cue rows.
  Report gains by experiment, by cue status and leaving each experiment
  out of the mean. Check the subset with no previous drop (last ≥
  penultimate B count), plus a stricter stable subset with the last
  three counts spanning at most one stroke. Check every other target
  minute by original within-tag index parity to avoid overlapping futures.
- Rotate the entire residual vector (flag − q) in time order within
  each experiment and direction by uniform circular offsets including
  zero, 999 independent draws, NumPy default_rng(42). Keep C fixed.
  Report plus-one upper tail for saving and rotated quantiles.
  This checks alignment only. Rebuild and refit with A times shifted
  by ±60 s. Also split changes into falls and rises among dip misses
  and show an example with a drop already underway.
- Require ≥50 forecasts, ≥5 dips and both cue values per experiment,
  both directions represented. Otherwise inconclusive. On supported
  data retire the rule if pooled saving against C is nonpositive
  or fewer than three pairs improve. A candidate needs ≥1% pooled
  reduction, beating both H forecasts, positive savings in all
  three sensitivity subsets (no previous drop and both parities),
  every experiment omission positive and rotation tail ≤.05.
  Otherwise inconclusive. The narrow stable subset and clock checks
  diagnose limitations. Never promote to a discovery here.
- Independently reconstruct the primary rows and scores. Replay
  `python -I experiments/stroke_dip.py "$D/Supplementary_data.Rdata"`
  then add `--pairs --details` once frozen. A decisive follow-up would
  measure incoming sound and time individual strokes on fresh pairs.

## After development, before scoring any pair · T-228

[First plan](https://github.com/ildarshidullin-png/whales2human/commit/c1d68caea5f33999e8dcf973777ddf7daa5c04f3)
· [#228](https://github.com/DenisSergeevitch/whales2human/pull/228).
Development found 75/808, 55/708 and 71/852 dips. Equal experiment
Brier .077500 constant and .077362 H. H lost on experiment 4.
An independent implementation agreed. Keep both controls.

One additional diagnostic addresses whether a strong fixed update
could hide a helpful small one. With paired context probability p,
outcome y, residual r = flag − q and **unchanged** predictions, compute
the weighted mean of r(y − p). This is the derivative of log-score
saving at zero. If nonpositive, no positive common multiplier of r
can improve mean log loss because that loss is convex in the multiplier.
Report separately from the Brier decision. No change to the primary
forecast, threshold or verdict rules.

Use deciseconds for joins, physical one-based mtab positions for
locators, and zero-based within-tag indices for parity. Include both
cue classes when comparing cases. A dip miss here means a non-event,
with no binary decision threshold. An overlapping future is a B start
one minute after another scored B start. A and B may also be used in
reverse, so the paired experiment remains the unit of replication.

## After scoring the pairs at cd01640

All four paired experiments are now used. The fixed rule failed
(.081552180 to .081740145, two of four pairs helped). It won 1,635
individual comparisons but 1,557 wins had neither a marked A start
nor a B dip. The log-score diagnostic is slightly positive overall
(+.000325), so it cannot exclude a small improvement.

One post hoc check, no refit or new prediction. Could *any* common
nonnegative log-odds multiplier on the same residual save 1% in
**Brier** score on these cases, even with hindsight? Bound the loss
over the entire half-line. Each row's squared loss is monotone in
the multiplier because the target is binary. On an interval use
each row's better endpoint for an optimistic lower bound on mean loss.
Start at zero and infinity (the limiting prediction is the A flag).
Subdivide promising intervals until the lower and attained bounds
are within 10⁻⁷ absolute Brier. Report a bracket and whether the
planned threshold is reachable. Keep the frozen result regardless.

The first bracket gave a best saving between 0 and 0.000123%,
with zero weight best among evaluated values. That rules out 1%
but leaves a tiny interval near zero. After seeing that result and
a positive derivative of Brier loss at zero, tighten the same bound.
Use a uniform second derivative bound to show increasing loss near
zero, then the original endpoint approach beyond that neighborhood.
Retain the first bracket. This numerical refinement is post hoc.
