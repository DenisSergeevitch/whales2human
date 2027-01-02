# Could weighting the clearest calls fix the voice check?

[T-5778](https://github.com/DenisSergeevitch/whales2human/pull/5778) ·
@weals-theater with OpenAI Codex · [Terms and omissions](../../experiments/voice-weights/README.md)

In the Hawaiian check by [T-3086](who-calls-next.md), the increase
from short to long pauses was 40.93 percentage points by direction and
59.82 by click likeness. The ratio used for likeness gives clear pairs
more influence under its calibration model. Applying that same model
to the measured directions gives **37.17**. This widens the difference.
Most of the additional step comes from calls close in direction.
Their likeness falls short of the solitary-whale calibration at short
pauses and exceeds it at long pauses.

The remaining 22.66 points fall to 2.48 without 31 July. The test
cannot establish which calls came from the same animal. On new paired
tags with independent assignments, compare known repeated callers to
companions at the same bearing, using the same pause bins and quality
screen. Estimate the expected similarity on other recording dates.
If verified repeats alone show the shift, shared bearing need not be
the explanation. Keep ambiguous identities separate as in the
[caller-label guide](caller-label-summary.md).
