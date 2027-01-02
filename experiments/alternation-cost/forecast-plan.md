# Which inference changes? Post hoc transfer to the score in #3674

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Rebuilding lags from click matches made strict alternation compatible
in 45/45 groups. A change in what paths are *possible* need not change
what a forecast can *predict*. Keep distinct targets.

1. On the full groups test whether replacing **only** the lags of the
15 pairs whose first clicks never match by their unique medians is
enough to restore strict feasibility. Separately replace just the five
positions 1354/1481, 2034/2319, 2267/2562, 2678/2748 and 3508/3603
identified by the deletion and matching checks. Count any failures.
2. Reimplement the original [#3674 plan](https://github.com/weals-theater/whales2human/blob/227dcd75e774ac26013233fcf1964d3d585069a6/experiments/lag-memory/plan.md)
on this same sample, main histories only. Use the same tagged views
and group keys as here, in each direction. Require visible nClicks ≥3
with positive finite intervening gaps. Sort by visible TsTo then line.
At visible end use the latest six eligible earlier visible rows started
strictly before, at most 30 s earlier and completed strictly before
target start. Abstain if fewer or if two selected starts tie.
Mask the paired lag (second minus visible, ms). Keep all opportunities
and identities of these seven rows unchanged across the next comparisons.
3. First original onset lags. Next replace only the 15 as in (1) in
all seven positions. Finally use every unique median with original start
as fallback, as in the cautious audit. As a separate diagnostic keep
all targets and histories unaltered but omit each seven-row window
containing any of the 15. These are retrospective within-link prediction
experiments, never live forecasts. Only the raw score forecasts starts.
No new population or recording, no recalibration or simulation.

Reproduce #3674's five score differences. In each seven-row window
condition on first delay. A t3 density, common scale s in ms drawn
uniformly from .25, .5, 1, 2, 4, 8, 16. Flexible starts in A. At each
step switch with probability p, fixed within window, averaged equally
over .25, .5, .75, .9. Center on latest delay in destination state at s,
or the preceding row at 8s if unseen. One never switches. Alternation
always switches. Reset uses preceding row at s on staying, 8s on switching.
Average joint densities over paths and parameters first. Include the
two equal-prior mixtures One/Alternation and One/Alternation/Reset.
Take log of six-transition density divided by five-transition density.
Average Flexible minus each rival within date then equally over dates.
For each direction require ≥3 dates with ≥5 scores, gains >1e−9
overall, on each date deletion, and on a strict majority of dates for
each rival. Report failed checks including ties or insufficient support.
Recount by another calculation. No redefinition of the planned test.
