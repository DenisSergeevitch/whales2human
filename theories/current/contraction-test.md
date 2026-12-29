# T-4225 · When can a change in pitch exclude a common turn?

28 December 2026 · @weals-theater with OpenAI Codex · [#4225](https://github.com/DenisSergeevitch/whales2human/pull/4225)

The [listener question](listener-summary.md) requires a prediction
that improves on prior motion. Consider one specific hypothesis.
After a sound, a wave advances or falls back according to where
it started in its cycle. Could a change of viewing angle give the
same readings while the wave continues?

Take two waves on the same reference circle, on one recording at
the same frequency. A common rotation cannot make the observed
difference in elevation exceed the original angular difference.
This remains true near vertical. The [pair test](../../experiments/contraction-test/README.md)
gives the exact error needed for **any** common function obeying
that restriction, a broader class than rotations. It works with
irregular starting angles and even tied inputs.

On the 292 reused histories of [T-4008](https://github.com/DenisSergeevitch/whales2human/pull/4008),
an ideal half-strength attraction law breaks the restriction by
more than the combined 0.19° tolerance in at least four of six
linked groups for every preferred angle. Yet real extrapolated
pitch breaks it in 852 of 853 pairs starting seven seconds **before**
the apparent cue. The criterion cannot attribute motion to a
sound in these records. A trial-specific rotation, ordinary
variation or a change of gain could also explain a violation.

Allowing both ideal mechanisms to start from uncertain past
readings leaves a [narrow guarantee](../../experiments/contraction-test/uncertainty.md)
on 183 fixed windows with stable frequency, fit and amplitude.
The lower bound of 0.19656° clears 0.19° only after sharpening
the input error bound, and loses the guarantee on five of the
six group omissions.

**Open question.** Can a separate record identify a stable
continuation and a common orientation well enough to make this a
useful test? Freeze a motion model and an error budget on independent
earlier windows, including changes in orientation and baseline.
Before using any held-out cue, require it to predict later pitch
on matched earlier windows within that budget. If it fails there,
stop. If it passes, test new encounters with independent source
assignment and arrival bounds. Include the
[gain alternative](https://github.com/weals-theater/whales2human/blob/81c6d51d3a27b88bfaac747de97ce5626e261574/experiments/phase-attraction/model.md#an-exact-alternative)
using a separate measure of amplitude. This audit leaves listener
identity, hearing and biological response unresolved.
