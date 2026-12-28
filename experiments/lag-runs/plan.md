# Does the order inside a run matter for predicting the next delay?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory audit

On exactly the five spent Dominica dates of [T-3816](../../theories/current/lag-parity.md), a larger Flexible minus Mixture gain on the original histories than after reversing lag order inside local runs in **both recorder directions** would distinguish sensitivity to fine order from a gain reproducible with the same turn sequence and local lag sets.

I saw the published scores, 15 alternative anchors and exclusions, not the
new controls. [T-3674](../../theories/current/lag-memory.md) warns about
skipped steps. [T-3790](../../theories/current/alternation-cost.md) questions
the first mark. [T-3803](../../theories/current/missing-roles.md) shows why
recorded order need not be emitted order. [#4233](https://github.com/DenisSergeevitch/whales2human/pull/4233)
reassigns codas for tempo contrasts. Here we perturb only *past delays*
for a given target. See the [chance guide](../../theories/current/chance-summary.md)
and [start guide](../../theories/current/start-detection-guide.md).
No claim about absent responses, no progress check. This tests whether
a specific control can absorb a published score margin.

## Reconstruct the forecasts

Use the [two exact hashes and credits](../free-path/README.md#inputs)
as in [the parent plan](../lag-parity/plan.md). DSWP recordings,
Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment)
at aab40e2 as s.csv and @lemonleks' [T-3074](../../tools/coda-pairs.md)
at 986269c as pairs.csv. Keep external, link only. One group per tag
prefix, including all views and any S01 and S06 overlap. sw119 2014-04-29,
sw078 2015-03-19, sw090 2015-03-31, sw091 2015-04-01 and sw133 2016-05-12.
No partial dates, training, fitted settings, unseen encounters or reserved
material. [Faults](../../tools/known-faults.csv) include two date forms
(use prefixes), disputed roles, surface gaps, shared clicks, possible
echoes, repeated codas and clock jumps. Preserve the parent sample including
partial links and odd intervals. Each target is one catalogue link per
direction. Roles are local strings, never identities. No Focal, IPI,
notebook, inference of silence, double count of independent whales or
assumption of direct arrivals. No sw061b. Check omission of sw078 and sw091.

Follow [T-3816](../lag-parity/score.py) exactly. Use S19A links with header
line 1. Before filtering drop all links reusing either row within an
unordered tag pair. Block on both (Tag, REC, Bout) triples. In each
direction separately the visible side is line then other_line respectively.
Use rows with at least three clicks and positive finite first nClicks−1
ICI values. Sort by TsTo in seconds then visible line. At each visible end
(start plus those intervals) hide the counterpart start. Target y is
1000 × (other start − visible start), ms, no clock adjustment. Select
last six visible rows starting in [target start − 30 s, target start)
and ending strictly before that start. Abstain if short or selected
starts tie. Retain all seven starts and eligible-list positions including
skips. No subsequent information enters a forecast given the links and
block, themselves selected retrospectively with both tags. No identified
caller, listener, known travel time, action or movement history.

For each prefix of length 6 and 7 take adjacent differences r of y,
h of visible seconds and d of positions. Binary levels start at zero,
independently flip with probability p per position, hence flip probability
(1−(1−2p)^d)/2 per gap. Sum over every path with these probabilities,
v its level differences. For every path use centered Student t density
of r, 3 df, scale matrix

    s² (D Dᵀ + q² diag(h) + h hᵀ + 64 v vᵀ)

with D first differences. Independently average density over s in
{.25,.5,1,2,4,8,16} ms, q in {0,1,4}, and one p per window in
{.25,.75,.9} (Flexible) or {0,1,.5} (Mixture), uniform. Log full density
minus log prefix density scores each forecast in nats. Report both
scores and gain G = Flexible − Mixture.

## Change one thing

Split the **six** historical slots wherever successive eligible positions
are not consecutive or visible Whale strings differ (empty values isolated).
Within each resulting run independently give equal weight to forward and
reversed lag order. Enumerate all choices for runs of length ≥2, including
identity and duplicate results. Leave times, positions, visible turn
sequence, role-specific lag sets within runs and target untouched.
This preserves undirected lag neighbours inside each run but can change
boundary jumps, drift and which reading is latest. Average **scores** over
the orbit, never densities between histories. Each forecast has its own
conditional control, not a resampled continuous recording. Constant runs
and windows with no move remain in the denominator. The target's own role
never defines a run. As a negative control reverse all six past lags
together, ignoring roles and skips, with target still fixed.

Average by date then equally across scored dates, **separate** 194
forward and 197 reverse forecasts (halt on mismatch). Report number
with changed inputs and variable gain (range >1e−9), each date, worst
and best original minus control G with link lines, and positive, tied
and negative differences (1e−9 tolerance). Report mean after deleting
each date and after dropping each largest block by target count separately.
No standard errors across overlapping windows. Require ≥3 dates per
direction each with ≥5 variable gains, otherwise inconclusive about order.
Full recovery means mean control G ≥ original G minus 1e−9 in both
directions. Call it robust only if also true after each date deletion.
Predict instead an excess above 1e−9 in both directions overall, on a
strict majority of scored dates and after every date deletion. Otherwise
this prediction fails. Mixed outcomes do not establish equivalence.

Repeat separately on the same targets with [alternative lags](../lag-parity/plan.md)
for both past and target. Build click times on both tags as above.
Enumerate maximum-cardinality ordered one-to-one matches of ≥3 clicks
whose delays span ≤5 ms. Only if none pairs both first clicks and every
maximum has the same median delay, replace y by that median (middle two
averaged for even counts). Keep y for malformed, ambiguous or unmatched
links. No rescue by this diagnostic. Independently reconstruct primary
slots and flipped forecasts using the [second density implementation](../lag-parity/check.py),
compare all gains within 1e−8 and check target changes cannot affect
history. Run with Python 3, NumPy and SciPy, D holding both external files.

```sh
python3 -IB experiments/lag-runs/run.py "$D"
python3 -IB experiments/lag-runs/check.py "$D"
```
