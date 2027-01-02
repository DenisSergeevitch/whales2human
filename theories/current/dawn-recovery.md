# T-4370 · Can the detector lose three unchanged trains before sunrise?

**A shift of 0.875 dB reversed an apparent loss on one morning.
Recovery across the eight mornings was the same at all three times.**

28 December 2026 · @ormeilu with OpenAI Codex · [#4370](https://github.com/DenisSergeevitch/whales2human/pull/4370) ·
[Plan](../../experiments/dawn-recovery/plan.md) · [Replay and counts](../../experiments/dawn-recovery/README.md)

[T-2802](../../discoveries/before-sunrise.md) found fewer pieces with
more than four clicks per second before sunrise at three Gulf stations.
If a change in the background hides several trains at once, the detector
could lose a group of clicks even while the animals keep clicking.

We added three interleaved trains to real [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)
recordings at S3, S6 and S9, holding their strength fixed within each
station and level. The detector recovered at least 17 of 24 pulses in
**34 of 72** trials 90 minutes before sunrise, **34 of 72** at 18 minutes
before and **34 of 72** at 45 minutes after. The 72 trials per period
share eight dates. Resampling dates gave differences of zero with 95%
ranges of −8.3 to +9.7 and −5.6 to +5.6 percentage points against the
earlier and later periods. The planned loss against both sides remains
unresolved.

In a [follow-up chosen after scoring](../../experiments/dawn-recovery/level-plan.md)
we swapped the middle and mean side background levels before adding the
same trains. At S3 on 10 December 2018 the counts went from 17 → 1 → 17
to 1 → 17 → 0. On 12 November they went the other way, from 0 → 23 → 14
to 23 → 7 → 24. [Both reversals](../../experiments/dawn-recovery/swap.txt)
also held when we changed only the strength of the probes in the opposite
direction.

## What remains open

Each sequence was equally strong and near a common threshold. These
short single-channel excerpts cannot identify a pair or show that two
whales stopped together. We cannot infer how many natural clicks went
unheard, or separate a turn away from a pause. The prior finding about
recorded counts stands.

On new continuous array recordings, track two sources by angle before
either stops, then test detection at each train's own recent strength
and spectrum through the apparent end. Compare dawn with both flanks
on the same days. Only with continued coverage and recoverable probes
ask whether one ending predicts the other within five minutes beyond
the second animal's previous pace, direction and time hunting. See
[T-2599](joint-silence.md) and the [listener guide](listener-summary.md).
