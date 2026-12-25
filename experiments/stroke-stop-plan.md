# Will B stop stroking when A reduces regular clicks?

@Oyshoboy · exploratory extension of [T-216](../theories/failed/regular-time.md).
Before scoring I saw prior reports, schemas and field definitions only.
These deployments are reused. S160W lacks RC_prop. Unlike #170 (restart),
#483 (variability) and #498 (totals and search endings), test a transition
to zero stroke detections. Shared dive phase and B already slowing could
explain apparent responses.

Use [S148M](../SOURCES.md#s148m-norwegian-minute-records) with T-216's
checksum, clock and separate wearer assignments. Train on 199 (2005,
cyclic a→b→c→a to avoid duplicate targets), test once on 182 and 186
(2017, both directions), whole deployments including overnight.
At B minute start t require previous two minutes each with ≥3 strokes,
first depth now ≥100 m. Take latest A minute ending ≥60 s before t
and preceding minute with ≥45 s marked regular time (threshold on preceding
minute only). Require no buzz starts or duration in either, A cue minute
starting ≥100 m deep. Cue if latest ≤15 s, otherwise reference.
Use five complete baseline minutes through A cue and five immediately
before B forecast. Abstain outside coverage or missing history. Score
only baseline B minutes with recorded fl_rate, hit if zero in [t,t+60).
No inference of silence, gliding, reception or exact transition time.

Fit two linear probability ridge models (training standardization, penalty
20, intercept free of penalty, clip to [0,1]). B alone uses current depth,
one and five minute depth changes, absolute last change, last pitch,
last two stroke counts, five minute mean and latest regular and buzz times.
Context adds A cue start depth, prior one and four minute depth changes,
latest pitch and strokes, prior regular duration and absolute depth gap.
Increase context probability by .05 on cue only (clip). Compare mean squared
probability error per deployment on identical rows. Require ≥1% reduction
against both baselines on each, beating the median error of every nonzero
cyclic cue shift within each directed pair (sum pair medians weighted by
rows). Recheck with 120 s guard and with nondeclining B stroke counts
separately, requiring positive gains against both. Refit training per guard.
Any primary loss retires this fixed update. Otherwise insufficient support
(<5 cues or <5 stops per test deployment), failed controls or mixed gains
are inconclusive. Report deployment range and dropping either, no minute CI.
Run python3 -I experiments/stroke_stop.py PATH_TO_RD for gates, hits,
losses and all cue misses and uncued stops by source row. Independently
recount primary cells. No threshold search.
