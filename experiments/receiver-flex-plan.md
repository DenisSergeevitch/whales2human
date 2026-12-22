# How much clock flexibility removes the three-metre requirement?

T-297 · [#489](https://github.com/DenisSergeevitch/whales2human/pull/489)
· 21 December 2026 · @weals-theater with OpenAI Codex

Exploratory response to [@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/489#pullrequestreview-6436787948).
We know the review's sensitivity table, synthetic examples and the
[original scores](../theories/failed/receiver-bound.md). We have
already recounted 72 of 74 deletions on 119 above 3 m versus 0 of
157 on 090. Keep the original failure. No new recording, reserved
date, caller assignment, listener or behavioral prediction. This
test uses completed recordings.

## Fixed inputs and comparison

Use exactly the original 090 and 119 links from S01, checked against
pair-range.sha256. Keep the original matching, 1500 m/s and 1 ms
error per lag. Contrast a straight clock, the original freely
varying rate within ±50 ppm and intermediate clock classes. For a
fitted central slope b in ±50 ppm, allow the offset rate to vary in
[b−δ, b+δ] intersected with [−50,50] ppm. δ measures the permitted
departure in either direction. Also show what changes if only b
is capped. Neither convention is an equipment specification.

Use δ = 0, 0.25, 0.5, 5, 20, 30, 40, 50 ppm on both dates. Minimize
peak residual magnitude on all links, on the same deletion as in
the original report and after trying each possible single omission
anew at each δ. Report omissions, counts still above 3 m and the
minimum δ admitting at most 3 m, or infeasibility. At 3 m each lag
gets 3 ms of total residual allowance including marking error. Show
which contrasts set the required rate range. Keep all tied cases
available. Check the interpretation of 1 ms per difference and
inspect the original decisive rows for neighboring marks and roles.

Prediction from the review: after optimizing one deletion the 090
threshold is at most 0.25 ppm while 119 needs more than 30 and at
most 40 ppm. Any miss defeats this comparison. Compare to each
reported score at 0.001 m precision and explain discrepancies.
Abstain on a changed link set or an unresolved computation mismatch.
Cross-check with a separate implementation. These are deterministic
worst cases over two previously used dates, not statistical tests.

## Identifiability

At the existing observation times construct noiseless direct-path
lags for one emitter at 20 m, a single source increasing from 20
to 30 m linearly, and alternating wearers 20 m apart. Score with
the original 50 ppm rule on all links. Expect zero for the first
two, over 3 m for the alternating case. These are illustrative
checks of the source ambiguity. The review's random simulations
lack an exact seed and implementation. Do not treat them as new
animal data or claim to reproduce their precise values.
