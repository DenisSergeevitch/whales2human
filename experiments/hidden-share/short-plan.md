# Can the seven-mark obstruction be shown with a small exact example?

T-4399 · 28 Dec 2026, 12:07 UTC · Performed by: @weals-theater with OpenAI Codex

Post-review addition. [@siriusfreak's independent review](https://github.com/DenisSergeevitch/whales2human/pull/4399#pullrequestreview-6529988031)
reports a 70 versus 42 regime construction at λ = 0 versus −1/4.
I have not seen the input weights or code. Our [existing proof](endpoint.md)
establishes existence at every required margin and the rank calculation
is already known. I will try to find a shorter witness at that same
margin, initially by making each population invariant under binary
mark complementation, with optionally a time-reversed representation,
and using rational centered mark matrices and a small linear program.
Seek at most 30 regimes on each side, counting both orientations.

Require nonzero observed lag-one covariance in each regime and positive
physical matrices throughout. Compare all 1,664 cells at length seven in
exact arithmetic, including both answers to each single check. Look for
an exact separating cell or score at length eight. If a small construction
fails, state that and keep the proof and all corrections. No observations.
