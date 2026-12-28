# Can an instrument disturbance also give a role-specific residual?

T-3809 · 27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory second response to the [review](https://github.com/DenisSergeevitch/whales2human/pull/3809#pullrequestreview-6520999546).
The [preceding comparison](anchor-plan.md) gave gaps of +.05616 and
+.08790 between role residuals at 2.5 s with order and nearest anchors
preserved. The earlier impulse control was confined to a single bout.
The reviewer also tried interpolation near calls. Does the stricter
**paired** result distinguish a local disturbance from a relationship
to ongoing motion? Test the following constructions before interpreting
the gap. No change to the main plan.

Use step 3 at 2.5 s exactly, including the cyclic identity, both-role
date intersections, merged groups and equal weights. Keep the same
case lists for all tests. Take each tag's entire raw S19A list including
excluded calls. For click times take the start and accumulate up to
min(40,nClicks−1) positive printed intervals, stopping at the first
missing or nonpositive gap. Keep only times inside the sensor file.
For the constructions round each time to the nearest sample by the
original half-up rule. Use the ordinary score with a zero vector for
norm below 10^−12.

1. Set every sensor value to zero except unit impulses on one axis at
   all starts credited to the wearer. Also run this with all listed
   clicks credited to the wearer. A collision gives one impulse.
   Test whether either construction can give a wearer residual and
   role gap both at least as high as the actual acceleration values.
   A toy trace with no continuous movement, noise or timing jitter.
2. For real acceleration and magnetic vectors, linearly interpolate
   each component between the nearest unmasked samples across the
   union of intervals from 0.2 s before each listed start through
   0.4 s after its final listed click, inclusive, using unrounded
   event times on both roles. Use the closest good endpoint for
   one-sided gaps. Refuse missing brackets inside evaluated windows.
   Report the share of masked sensor samples in the union of all
   windows actually used (including all rotated and reflected
   schedules), pooled over the paired tags. Require positive wearer
   residual and gap on both sensors after each linked group omission
   to call the contrast stable to this interpolation.
3. The censoring pattern can mark time even without impulses. Repeat
   that same mask on a perfectly steady two-axis cycle
   (cos(2πt/5), sin(2πt/5), 0), t seconds from file start. Give both
   unaltered and interpolated scores. The ideal circular wave has an
   order-independent score under a perfect frequency projection.
   A finite discrete taper may leak the other frequency, so report
   any departure.

Check the observed and selected altered schedules directly against
the original score and confirm the unaltered values in the preceding
comparison. Gaps surviving this diagnostic could still come from other
tag responses. A pure impulse example could show insufficiency, not
the cause of a real signal.
