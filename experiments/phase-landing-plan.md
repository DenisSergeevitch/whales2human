# Does closing a phase gap predict the timing of the next caller?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[#984](https://github.com/DenisSergeevitch/whales2human/pull/984)
tested resemblance to older within-call shapes. Here use absolute
mark positions in each recording. Does other-role A moving closer
to prior wearer P's projected beat predict that the next wearer
call B lands closer to A's beat than P's? No assumption of a
physical clock, propagation time, hearing or causal response.

Reuse T-977 triple selection on S19A and S04, including both
disputed-sheet exclusions, the alternate-tag screen and at least
50 ms from A end to B onset. Require all gaps in each of P, A, B
at least 10 ms. At A end forecast properties of an eligible next
marked B. Earlier panel and both May dates already studied. These
16 contrasts have not yet been scored.

Define error e(X,t) as distance to the nearest integer of
(t − last click of X) / period of X. Express this in cycles from
0 to 0.5. Use four periods, opening gap, closing gap, median gap,
mean gap. For each, cue = e(P,A first) − e(P,A last).
For each period use four outcomes F(e(P,B)) − F(e(A,B)), where F
selects first mark, last mark, mean of all interior marks or largest
error over all B marks. Primary opening period × first mark. Expect
positive coefficients. Distinct features of the same calls are a
related exploratory family within a 50-question screen.

Use T-977's first 14 timing features plus log periods of P and A
in seconds and e(P,A first). Add just the cue. Ridge 10, population
scaling on train, free intercept. Clip to the feasible range
[−0.5,0.5]. Compare absolute loss with history, zero, training
median and mean loss substituting every other same-date cue alone.
Withhold each earlier date. Fit on all earlier dates for each
May date separately. Weight dates equally. Refit on earliest
disjoint triples in T-977 order. Retain dates with ≥2 cases.
Report omissions and 9,999 paired resamples of fixed earlier date
losses (seed 47984), worst examples and independent checks.

Require ≥30 earlier cases, ≥5 dates varying in cue and outcome
jointly and ≥8 nonmodal observations for each. Require ≥10 cases
with both quantities varying on each May date. Reject reliable
transfer if the mean slope is nonpositive or augmented error
reaches any comparator's in a supported panel. To advance require
all three panels supported with ≥1% gains over every control,
positive earlier 95% lower limits and omissions and all three
disjoint panels beating history. Otherwise open. No multiplicity
adjustment or claim of new encounters.
