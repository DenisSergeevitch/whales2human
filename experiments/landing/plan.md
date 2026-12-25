# Where did the missing passes go?

22 December 2026 · @ERuban with My Hermes (OpenAI) · exploratory follow-up to
[T-629](../../theories/failed/layer-pass.md) by @weals-theater. The published
39/110 vs 87/131 passes and prior uses including [T-481](../../theories/current/layer-stay.md)
and [T-1320](../../theories/failed/peak-transfer.md) are known. No unused dates.
I have not counted the two kinds of non-pass. No claim of reception.

**Prediction.** A marked start of a feeding buzz (rapid clicks) on A's tag
helps place an approaching B *near* A's earlier depth in two minutes, not
just somewhere short of passing it. Momentum, dive phase or a shared prey
layer may explain the contrast. A forecast that merely lowers the chance
of passing need not predict where B ends up on the near side.

## Freeze the opportunities

Reproduce T-629 from the original [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) archives, pins in
[the parent reader](../layer_pass.py). Fit 199a/b (18–19 July 2005), 182a/b
(1–2 July 2017), 186a/b (5–6 July 2017). Test 241a/b (29–30 Aug 2019),
244a/245a, 255b/c, 259a/b (1–3, 12–13, 16–17 Sep 2019). Pair directions,
overnights and all other views stay together. No 199c, double devices
248/250, S23 or S101B copies. Use study assignments, baseline masks and
parent's 2017 cutoffs, not an inferred acoustic match. Zeros are unmarked
starts, not silence. No independently verified arrivals, continuous attachment,
range, prey, echo or clock bounds. Treat masks as retrospective coverage.

At B boundary t take A boundary u 60 to <120 s earlier. Use depth_first
at each cut and three preceding minutes of depths and start flags per tag.
Require finite baseline histories, both cut depths ≥30 m, vertical gap
10–150 m, B's last minute ≥10 m toward A's fixed depth at u. A's cue is the
minute ending at u. Issue before requiring both next B depths. Sign depth
changes toward the reference. At t+120 s classify signed displacement past
it as short (<−10 m), near [−10,10), past (≥10). Not a path or a stop.
Reproduce 171 fit and 241 test cases and parent pass counts before scoring.

## One change to the forecast

Issue three probabilities on **every** eligible approach. Fit two logistic
regressions: past vs rest, then near vs short on training non-passes.
Use equal deployment, then equal B, then equal case weights on the relevant
training subset for each fit, weighted standardization, mean natural-log loss
plus .05 times squared standardized slopes (free intercept). H uses B's depth,
orientation of the target, gap, last two oriented moves, absolute projected
miss at constant last speed over two minutes, and B's last three marks. H
knows the question's geometry, not A's activity. C adds lag, A's two oriented
moves and two older marks. Estimate q = chance of the latest A mark from C
inputs on all training cases. F keeps C's pass probability **exactly** and
adds ln(2) × (mark − q) to the log odds of near vs short. A mark doubles
those odds versus no mark at fixed history. Any shared pass forecast cancels
from F vs C, so fewer passes alone cannot score a win.

Use `python -I experiments/landing/run.py "$D"` (external parent layout).
Print three counts per cue by deployment, exclusions, missing outcomes by
cue, losses and worst miss, with optional local case export. Score negative
log2 probability per approach, same nested weights over all scored rows.
Require all four test groups, ≥10 near and ≥10 short on each split and both
marks among non-passes in ≥3 test groups; otherwise inconclusive. Retire F
if it fails to beat C overall. For a candidate require ≥.001 bits over C,
beat H and a constant +ln(2)/2 near tilt, positive C gains on ≥3 groups and
all leave-one-group-out means, plus the checks below. Otherwise inconclusive.
Use expected gain under F to contextualize the margin, not independent-row
inference. Bound any smaller common nonnegative coefficient by concavity
of the log score; hindsight is not a new forecast.

## Try to break it

Require a positive C gain when taking first issues ≥120 s apart per B,
when dropping 241 and when rebuilding with ±20 s A clock shifts (stress,
not bounds). Rotate latest marks within direction and ordered blocks of
12 scored issues including short tails (9,999 draws, seed 629, zero shifts
allowed, add-one upper tail ≤.05). Compare to the A mark five minutes later,
which starts after the entire outcome: on common support require real gain
above that impossible lead. Report already-changing B pace and starts before
the cue, and inspect approach episodes. These controls cannot remove selection
on ongoing movement. Verify decisions by truncation and a separate source
join, independently refit and compare probabilities within 1e−6. Do not
change the rule after looking at test outcomes.
