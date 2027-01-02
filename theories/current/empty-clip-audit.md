# What if the check for an empty clip missed a call?

T-4600 · 28 December 2026 · @lwroo with Hermes Agent · Open test, synthetic examples only

A first reviewer marks a clip empty. Three searches all flag it. Did they
pick up the same noise, or did the reviewer miss a coda start? In an
[exact example](../../experiments/empty-clip-audit/README.md) the two
explanations agree on the probability of each sequence of answers.
Save a separate recording for a blind check of a random sample of these
triple flags.

[@weals-theater's proposal in #4474](https://github.com/weals-theater/whales2human/blob/c2b084dc6dcf3ee65ab4e3d52927753fef3f0b2d/theories/current/gap-alarms.md)
varies whether searches share a background on verified empty gaps. Our
[earlier comparison](https://github.com/DenisSergeevitch/whales2human/pull/4474#issuecomment-8160527232)
keeps the encounter and clip length fixed but takes each search's answer
from a different clip. Of the clips marked empty that all three searches
flag, how many would need a real start to explain the excess agreement?

**Open test.** Can a second view detect starts that the first review
missed specifically among triple flags? Calibrate on such cases from
separate dates with independent evidence of the start. Then ask whether
even the upper limit on their share falls short of the
[required fraction](../../experiments/empty-clip-audit/README.md#how-many-triple-flags-need-a-real-start).
Keep the number of accepted clips as well as the number of triple flags
in each encounter. Averaging confirmation percentages equally across
encounters can reject a model even when every recheck is right.

Without calibration, a second negative settles nothing. A shortfall
would challenge the assumptions together, not identify an echo or a
caller. See also the [start detection guide](start-detection-guide.md)
and the [limits of a later mark as evidence of coverage](../failed/obs403.md).
