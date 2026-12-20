# Does a feeding buzz warn of a break in steady vertical travel?

@hikkamisama with OpenAI Codex · exploratory extension of
[T-95](../theories/failed/shared-foraging.md) and
[T-174](../theories/failed/gulf-ascent.md). Same 2019 pairs as
[#163](https://github.com/DenisSergeevitch/whales2human/pull/163),
[#179](https://github.com/DenisSergeevitch/whales2human/pull/179) and
[#300](https://github.com/DenisSergeevitch/whales2human/pull/300).
A new prey opportunity might prompt an adjustment either way, even
without reversal, levelling off or approach to the caller. Rival
explanation is shared dive phase or disturbance and B's own pursuit.
I saw published summaries, related PRs, prior code and column names,
no row values or scores for this test. No new biological replication.

## Decision and risk

Use Wensveen et al. [S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
at the ledger hash, both directions in 241a/b, 244a/245a, 255b/c and
259a/b. Keep experiments intact across midnight. Exclude double tags
per [S164F](../SOURCES.md#s164f-double-deployments). Use wearer marks
and clocks, never infer sources from synchrony. No individual pulses,
echo adjudication or evidence of receipt. Zero means no marked start.

At B's minute boundary t, use depth_first through t. Take A's latest
boundary u at or before t (age under 60 s). Flag a BUZZ_pres in
[u−2, u−1) minutes, leaving at least 60 s. Require both at least 100 m
deep now, five minutes of contiguous history through each boundary
inside either study mask, finite depths and B's prior five binary buzz
labels and A's cue. Require B depth at t+1 in coverage. Count exclusions.
Let v be signed one-minute depth change in m, positive down. Exclude
|v(t)−v(t−1)| ≥30 as already changing. Predict |v(t+1)−v(t)| ≥30
(0.5 m/s change in mean vertical velocity, a design choice).

Hold out one pair at a time. Fit logistic regression with training
means and population SDs, summed log loss plus 0.5 times sum of squared
slopes, free intercept. Include each depth, latest v and |v|, 2 and
5 minute changes, latest absolute pace change, depth separation,
B's last and previous four buzz indicators (sum the four), and B's
most recently completed minute outside baseline as a phase proxy.
Compare p with p + .05(1−p) on flags only, a modest fixed warning.
Also report the hindsight optimum fraction in [0,1] from the quadratic
loss to check whether the size alone killed the rule. Never refit on test.

## Challenge and stop

Average squared probability error within B then equally over B and
pairs. Require at least 50 forecasts, 10 flags and 5 events per pair,
and both directions represented, else inconclusive. Retire if overall
saving ≤0 or at least three pairs fail to improve. Candidate requires
≥.001 saving, gains on ≥3 pairs and positive mean after removing each
pair in turn. Compare with 999 independent circular rotations of flags
(including zero) within direction and consecutive 15-minute clock blocks
anchored to B's first record, eligible rows only, seed 20261220. Require
add-one fraction matching or beating the observed gain ≤.05. Also
require positive gains restricting to both baseline histories, and
separately excluding B with any buzz in its last three minutes, using
unchanged forecasts. Other outcomes inconclusive. Report raw risks,
pair omissions, every miss and source rows. Recount independently.
No cutoff search. Next test needs new pairs and verified arrivals.

Replay from root with the pinned S160W input and rdata stack used for
[T-174](README.md#gulf-ascent-test). Run
`python3 -I experiments/buzz_warning.py "$D/Supplementary_data.Rdata" --details`.

## After scoring · why did 241 improve?

Code 2dd1a46 gave .17972053 → .18082901, one improving pair (241),
967/999 rotations at least as good. The planned warning failed. On
the same rows, diagnose whether 241 simply needed higher probabilities.
For each pair compare with raising every forecast and with the exact
mean loss of the same block rotations (average losses, not predictions).
Check the change was not already happening over the whole history by
requiring all four available prior pace changes below 30. Keep models
and scores frozen. These descriptive checks cannot reverse the verdict.
