# Does the later AMAR705 alternative arrive higher at a similar bearing?

Exploratory by @alitsvin with Codex. The [#3536](https://github.com/DenisSergeevitch/whales2human/pull/3536)
fork and shared-mark counts are known. Compare the geometry of the
**early** groups without selecting for continuation or using echo
flags. A surface reflection in a horizontally stratified idealization
would arrive above the earlier path in approximately the same vertical
plane on the same side. Reversing order tests the directional component.

Use every unordered pair of alternatives per 384 query from the frozen
[roster](https://github.com/alitsvin/whales2human/blob/id-landmatch/experiments/id-landfork-plan.md),
SHA256 452b313076c4aea445a39e56df2345b0715eba8deab730823da11c44af947db4.
The lower 384 minus 705 lag is later on 705. Count lag ties as neither.
Use [arm coordinates](whale-minutes/tables.py) and [true vertical](whale-minutes/listen.py)
(sin θ cos φ, sin θ sin φ, cos θ) at θ=1.7°, φ=125° from
[BLE2019-705](whale-minutes/recorders.csv), then repeat with θ=0°.
Elevation is arcsin of the normalized axis dotted with vertical.
Compute wrapped absolute azimuth difference from horizontal projections.

Freeze the angular part of [lander.cand](adeon/lander.py) as used by
whales: absolute azimuth difference times cosine of mean elevation
strictly below 4°, later elevation greater by strictly over 1.5°.
A vertical projection with horizontal norm below 1e-12 gets no vote.
Report bearing alone and sign alone too. No extra lag, distance or
height screen. Reverse order keeping the same angular thresholds.
Expect more forward than reverse joint passes pooled and when dropping
each date. A tie or reversal fails that direction.

Report by day and separately both continuing (at least six late hits
per edge), remaining and pooled, counting queries and pairs. Several
pairs can reuse one query. Include equal-query forward and reverse
rates. A lag ordering across two group summaries need not describe
the same physical click. No source, echo or listener identification.
