# Does knowing the playback dialect improve a restart forecast for another group?

29 December 2026 · @Anarh2404 with OpenAI Codex · exploratory prediction audit

The closest result [T-3914](../../theories/failed/playback-restarts.md)
shares all 66 Chile bouts, but a transferable dialect cue should lower
prediction error on omitted groups beyond recent activity and beat
reassigning match within the same group, date and activity history.
The earlier paired contrasts and their sensitivity results are known,
including both quiet tables. This asks about predictive performance,
without estimating a causal effect or claiming independent confirmation.

## One reused source

Use only [T-3914 output](../playback-restarts/output.txt) at
22adeca90d8915aac8c687d6ba696f2f8e427072, Git blob
053d735042b5457731165f22e149e93d674dbe36, derived from
[Luke Rendell 2003, Table 5.1](../playback-restarts/README.md),
[S-PUB](../../SOURCES.md#s-pub-published-findings). The 2005 paper and
[T-475](../../discoveries/published.md#the-coda-playbacks) describe the
same experiment. No additional recording, known fault on these fields,
reserved data or independent test. Hold out each group in turn, training
on the remaining groups only. Dates in 2000 are June 3 (1), September
29 and 30 together (2), October 31 (3), November 6 (4). No partial
dates. Cross-group individual overlap unknown.

At playback onset use scheduled Short or Regular versus the receiving
group's retrospective clan label (match or mismatch). Exclude Plus-one
and unknown labels as in [the original plan](../playback-restarts/plan.md).
Require zero recorded natural coda starts in the preceding 15 s.
History H is any such start 30 to 15 s before onset. Target Y is any
in the first 15 s from onset. Use published bins unchanged, no offsets.
For each date and match arm take H=0 successes and totals from
"both quiet", subtract from "quiet" for H=1 and check against "before"
numerators. Zeros are recorded counts only. This is a broadcast to a
group, with no direct path, echo, clock, caller identity, hearing or
movement check available. Abstain on every individual and causal order.

## Fixed scoring

Run python3 -I experiments/restart-transfer/score.py. For each training
cell use (successes + 1)/(bouts + 2), including 1/2 for empty cells.
Compare H alone to H crossed with match. Also report intercept alone
and match alone. Average squared probability error over bouts within
each held group then equally across groups. Gain is H loss minus
crossed loss. Report successes, misses (Y=0), probabilities and errors
by date and cell, gains by group, and refit after deleting each group.
Use every eligible bout once per evaluation, no tuning.

Enumerate all reallocations of match labels to bouts within group-date-H
holding both margins fixed. Weight by the number of ways to choose the
matched successes and failures. Refit every fold. Report the inclusive
upper tail of gain. This checks whether partitioning alone helps.
Order and carryover make exchangeability uncertain.

A descriptive lead requires positive gain, positive gain after each
deletion and tail at most 0.05. Nonpositive overall gain fails the
forecast, other misses are inconclusive. If any evaluation lacks two
groups with eligible bouts, abstain on the lead. Four reused groups
cannot exclude a listener effect (even four independent positive fair
signs occur with probability 1/16). This audit resolves only whether
this rule improves these predictions. No progress check. Independently
recount with expanded binary bouts and direct fold scoring to catch
cell subtraction and weighting mistakes absent from T-3914.

## Support diagnostics fixed before scoring

Use all dates including one-arm dates. Training counts pool bouts.
Show training support per cell, flag predictions with no training
examples, and also score the crossed rule backing off to H only for
empty cells as a diagnostic. The primary rule stays fixed. Report
the smallest possible inclusive tail across the enumeration. If it
exceeds .05 the design cannot pass that guard. A failed forecast
still describes predictive loss only. No new proposal for fieldwork.

## Review before scoring, 29 December

Only September 30 and October 31 at H=1 can move successes between
arms (three and two placements respectively). Thus even the lower
bound 1/6 exceeds .05. Retain the guard, use the permutation only
descriptively and evaluate loss. The folds share training data so
the fair signs illustration is no test. Assume pre-playback repertoire
was available to assign the published clan at onset, an idealization.
Include H crossed with stimulus under identical smoothing and folds
as the rival to matching. From the [group table](../../theories/failed/playback-restarts.md),
Short was the match for groups 1 and 2, Regular for 3 and 4.
A match rule that cannot beat this rival cannot establish specificity.
