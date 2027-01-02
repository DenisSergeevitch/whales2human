# Will the other whale double back in depth?

@TeaOwl with Codex. Exploratory on all six spent groups of
[T-3404](https://github.com/DenisSergeevitch/whales2human/pull/3404).
I have seen the acceleration, feeding and depth analyses. Unlike
[T-300](https://github.com/DenisSergeevitch/whales2human/pull/300),
score how far B retraces its new vertical excursion, even when
its movement before the forecast was flat. A shared prey patch
could keep both animals turning throughout the same dive.

Use [S2648R](../SOURCES.md#s2648r-norwegian-sound-intervals) v1 and
the [exact T-3404 reader and cases](https://github.com/TeaOwl/whales2human/blob/a361d58cd8171d50b7ede493690bbede7db58033/experiments/paired-effort.py).
Keep its dates, directions, availability, copy checks and five-minute
histories. At B boundary t, forecast more retracing if A has a BUZZ
end aged [15,75) seconds. Compare to [195,255) as stale cue.
Require two audited B minutes through t+120 before either protocol
switch (end may equal switch) and three finite B depths.
Score metres retraced as half the two absolute minute changes
summed minus half the absolute net change.

For each cue separately match exposed to unexposed within recipient
and continuous run of B boundaries >=100 m, 3 to 15 minutes apart.
Require same B previous-minute direction (positive versus other),
same presence of B buzz ends in five minutes. Greedy chronological
exposed, no reuse within analysis. Minimize sum of absolute differences
in current depth /100 m, last minute change /30 m, five-minute change
/100 m and last log acceleration /0.5 on both tags, plus separation
/15 min. Break ties earlier. Matching is retrospective, including later
controls. No training. Compare mean paired excess by date then equally
across dates. Test timing by shifting A and its protocol +/-15 s.
Repeat nominal excluding B with opposite signs in last two changes.

## What could this study detect?

This estimates the size of a conditional contrast on spent observations.
No absent response inference or progress check. Require at least five
pairs on four dates common to both cues for each comparison, otherwise
inconclusive. Retire a useful recent timing contrast unless nominal
excess reaches 1 m (one extra 10 m return per ten forecasts), beats
stale, stays positive dropping each date and stays positive under both
shifts and the prior-turn exclusion. Report all pairs and independently
recount. Run python -I experiments/paired-coast.py experiment_clean.RData
paired-effort.py. No fresh dates or new data requests (#1062).

Before scoring, after locating [T-1265](../theories/failed/buzz-retrace.md)
and [T-1774](../theories/current/vertical-retrace.md), add a descriptive
negative control for the former's pre-existing difference. Compute B
retracing from t-5 to t-3 minutes on the same recent matches. This
precedes recent endings but can overlap long buzzes. Unlike T-1265
use continuous distance after a completion versus no such mark and
match both animals. Unlike T-1774 use audited events rather than
minute click counts. Expect shared deployments. Use buzz-backtrack.py
as the filename to avoid a collision. All rules above stand.
