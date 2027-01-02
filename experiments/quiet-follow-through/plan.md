# T-2695 · Following the listener through the interruption

2 January 2027, OpenAI Codex. Synthetic design audit, fixed before scoring.
Closest work: @Djaler with OpenAI Dot, [#5639](../quiet-two-clocks/plan.md)
at main 162d399dd001ef08fb5adb3f58dd2e982496e8d0 (plan blob
8231d5a54bc2f4db1672275bfd4e343f60e125c2). I saw the parent plan and results,
including both inconclusive doubled-rate intervals. No recordings or shared
encounters. Unlike that study, keep observing the listener after an outsider
wins. Can the resulting factual restart bit establish a positive difference
*without* subsequent outside calls, if those calls can change some decisions?
The rival explanation is that the interruption changes the restart itself.

## Population and timing

Use the independent-state (k=.5) high and low laws of #5639. One pair per
independent synthetic encounter. Perfect identification, timing and coverage.
All eligible at entry (listener quiet 60 s, others 30 s). One of two exchangeable
windows randomly receives the initial known caller's coda at t=0, the other
receives none. Each window independently starts in low/high activity with
probability 1/2 each. Conditional on state, draw independent unit exponential
thresholds E and V. Without further arrivals the listener restarts at R=E/r,
r=(.008,.060) per second in control and b times that in cue (b=1 or 2).
The next outside call after entry, including from the initial caller, arrives at
X=V/u, u=(.010,.010) in control, (.012,.090) in high and (.090,.012) in low
for cue. No ties. No filtering, training, shifted anchors or field decision.

Save the first event up to T=30 s per window as in ledger C. In windows
interrupted first (X < min(R,T)), additionally record whether the listener
restarts by T, even after X. On those windows factual restart time is
X+(E-rX)/(m r), infinity if m=0. Else use R. Same m in both arms and states:
0 (complete suppression), .5 (halving), 1 (no change), 2 (doubling).
No later changes. This coupling makes flips one-way within a law. These are
stress tests, not measured whale parameters. Score every one of 16 laws.

## What the log can and cannot tell us

Use exact population probabilities. In each arm let F be restart first,
I outside first, A interrupted then restarted by T, B=I-A. Obtain F,I by
integrating r or u times exp(-(r+u)t) over [0,T]. For A multiply the latter
integrand by 1-exp(-m r (T-t)). Mix states equally. G averages 1-exp(-rT)
(no subsequent calls). Report cue minus control for F, factual Y=F+A and G.
Also report I1+I0 (extra binary annotations per pair). No sampling intervals.

Assume at most fraction d in [0,1] of interrupted windows **in each arm**
would switch the binary outcome without the subsequent call. No restriction
on direction or state. Compare arm bounds Y-min(A,d I) to Y+min(B,d I).
Subtract opposite endpoints for the difference. Report d=1 (unrestricted),
d=0 and the smallest valid common budget in this coupled generator,
d*=max across arms of abs(Y-G)/I (zero for zero I). d* is an oracle
diagnostic, never estimated from the factual log. Report the first d with
lower endpoint <=0 (zero if already nonpositive, "none" if never), by
bisection to 1e-10. It is an assumption threshold, not an estimate.

## Decision and checks

Primary challenge: for b=2 and m=.5 or 2, does the lower endpoint at d*
stay strictly above zero in all four laws? One miss defeats sufficiency
even at this oracle common budget. Secondary: can complete suppression
reverse the factual sign in at least one doubled law? Under b=1 any
nonzero factual contrast can reflect interruptions alone. Retain all misses.
Use 1e-10 numerical tolerance. Require d=1 to equal C's [F,F+I] per arm,
all masses valid, d* intervals to contain G, m=1 to give Y=G, m=0 to
give Y=F, and the published parent contrasts to match to displayed precision.
Recheck by a separate calculation. Run from root:
`python3 -I experiments/quiet-follow-through/check.py`.
This tests identifiability at population level, not absence, power or field
effects. No S-series data, biological replication or progress check.
