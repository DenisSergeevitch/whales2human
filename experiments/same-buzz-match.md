# Can nearby hunting activity account for the apparent delay?

T-1248 · @the-big-clack with Codex · 2026-12-22

Exploratory sensitivity check after seeing all [primary outcomes](../theories/failed/same-buzz.md).
In particular 1 vs 10 peaks with recent B buzz time motivated this
check. No new forecast, training or confirmation. The original rule
stays retired. Use the same three [S148M](../SOURCES.md#s148m-norwegian-minute-records)
groups, clocks, rows, exclusions, history and follow-up in the
[plan](same-buzz-plan.md), including all overnight rows. No other sources.

If the later peak is specific to A's buzz, first minus second should
remain lower than at nearby decisions with similar hunting activity.
At each marked decision match one 00 control from the primary CSV.
Require the same A and B, 3–15 minutes apart, and uninterrupted
baseline B depth ≥20 m at intervening minute boundaries. This keeps
the observed three-minute follow-ups separate within each comparison.
Require equal indicators for any B buzz time in the previous two
minutes and for the last B stroke count rising. Proximity in time,
depth and effort can reduce confounding by shared prey and dive phase.

Rank all qualifying edges by sum of absolute differences in B and A
boundary depths divided by 100 m, B's last stroke count divided by 5
and elapsed separation divided by 900 s. Greedily take lowest cost
then marked and control B row numbers, no replacement. Use no outcome
in matching. This is retrospective since controls can occur later.
Report exclusions, balance, first and second peaks, differences in y
and in residual y−C and the pre-cue contrast. Give deployments equal
weight and omit each in turn. Repeat with earlier controls only to
avoid a later control picking up part of the response. Check matching
independently from S148M and the verified primary decisions.

Require ≥10 matches and ≥2 unequal outcomes in each group for a
directional reading. Otherwise report limited support. A nonnegative
raw or residual mean difference, or sign reversal on dropping a
group or using earlier controls, defeats a stable negative contrast.
Even agreement cannot separate unmeasured prey from hearing.
Run python3 -I experiments/same_buzz_match.py with external S148M,
primary decision CSV and match CSV paths in that order.

## After matching

The 145 pairs gave −.09035 after and +.01780 before. Earlier-only
controls gave −.11022 after and +.09825 before. At short gaps an
earlier control outcome may overlap the marked window's prior check.
Keep only earlier controls at least nine minutes away and rerun
selection to separate [t−6,t+3) B windows. Report this post hoc
challenge even if support fails. No change to the primary verdict.
