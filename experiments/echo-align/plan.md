# Does filtering before lag search recover changing replicas?

@alitsvin with Codex. [#3118](../../theories/current/shared-echo-path.md)
reported 50/200 paired wins with a fixed filter under synthetic drift
versus 197/200 by relaxed local alignment. Freeze a combination on
these spent scenes. The separate #3409 late field test and #3675
click times do not evaluate stereo waveform filtering here. This is
a constructed replica test after click four, with no known caller,
recipient, behavioral prediction or new day.

Use [every input and construction rule](../recheck-shared-echo-path/plan.md)
via [score.py](../recheck-shared-echo-path/score.py) unchanged. Verify
the earlier manifest SHA256 1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383.
Use all fixed and drifting matched pairs with first two windows fitting
the same channel-specific ridge filters. For clicks three and four
filter that click's direct patch with these weights. Then use #3118
local_scores relaxed score between prediction and candidate. Per
channel maximize absolute normalized dot product after shifting the
prediction by integer −60..60 samples with zero padding, normalize
by shifted and observed norms, zero for zero denominator. Average
channels then clicks. Compare unfiltered relaxed, original signed
unshifted filter and same alignment with filtered direct clicks three
and four interchanged. Keep every pair. Abstain on invalid scenes
or fits and count against recovery.

Within each panel count wins on echo over replacement with half credit
for differences within 1e-10. Also report omissions of each component
in either role. For every pair set a separate threshold per method
using only fixed-panel echo scores of pairs containing neither of
its components. Take descending rank ceil(0.8*n) and accept at or
above it. Apply unchanged to that pair on both panels. Report hits
and false calls out of all opportunities. Require ≥80% echo recovery
and fewer false calls than unfiltered relaxed on both panels, strict
rank gain over relaxed and wrong parent in drift after every omission.
A failed condition defeats the combined prediction. Filters drawn
from the fitted family and known candidate windows may favor this
method. No tuning to the results or independent-trial claims.
