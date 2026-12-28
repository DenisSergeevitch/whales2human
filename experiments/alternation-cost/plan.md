# How many hidden rows would strict alternation need?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory audit on spent dates. I know the forecasts in
[T-3332](../../theories/current/hidden-arrival.md) and
[#3674](https://github.com/DenisSergeevitch/whales2human/pull/3674)
on the same linked calls. Regular alternation with skipped positions
can win a predictive contest there. Here a whole conversation must
share one consistent allocation of its rows. If two delay paths fit
but **every** such explanation needs consecutive returns to the same
path, strict alternation needs a missing event between those returns.
A large prediction gain need not imply even one such gap.

## Observations and exclusions

Use unchanged [T-3345 inputs and digests](../free-path/README.md#inputs):
Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) at
aab40e2 and @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
catalogue at 986269c. Assumed links, conditional on retrospective
selection on both clocks. Keep every S19A link except those with
either line repeated within that unordered tag pair. Lines begin at 2.
No screen for completion, forecast history, gaps, IPI, focal labels or
named individuals. Use decimal TsTo seconds as written, no offset.
Group by ordered (Tag, REC, Bout) on both sides. Within each group
order by mean of the two start times, breaking ties by first then
second source line. Set y = 1000(second minus first start), ms.
A block is the entire group. Include even singletons, report also
blocks of at least seven (the minimum for a six-row history).

Use tag dates sw119 = 29 Apr 2014, sw078 = 19 Mar 2015, sw090 =
31 Mar 2015, sw091 = 1 Apr 2015, sw133 = 12 May 2016. Pool tags on
each day. All paired views including S01 are spent. No training,
test set, probability or biological replication. No animal forecast,
recipient, horizon, silence or progress claim. Consulted the
[start guide](../../theories/current/start-detection-guide.md),
[known faults](../../tools/known-faults.md), ledger, active PRs,
[shared rhythm](../../theories/current/shared-rhythm.md) and
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
The 091a and 078c clock discontinuities preclude reading paths across
them as motion. Repeat excluding those two entire dates. Repeated
clicks, mislinks, echo copies, geometry and censoring can all imitate
changes. This is about entries in the table, never two known voices.

## Claim at risk and diagnostics

Use midpoint times as a fixed index, allowing absolute delay error E =
1 ms per link and path drift V = 6 ms/s including clock drift, following
the scale of [T-3345](../../theories/current/free-path.md) but here
vary only delay, not the time index. These are sensitivity assumptions.
A path is any real V-Lipschitz function. Assign each row to either
of two such functions (one may go unused). Minimize the number K of
equal consecutive assignments. Under strict latent alternation, insert
one unobserved opposite assignment at each such boundary, with no
constraint on its delay other than following its path. No minimum
spacing. Permit arbitrary order among insertions at ties, keeping the
observed order. This gives a *lower* bound for biological models with
additional constraints and is exact in the stated observation model.

For each block report whether one path fits, whether two fit, and minimum
K if two fit. A third outcome, neither fits, is model failure, never
evidence for irregular switching. Count a positive witness only when
two fit and K > 0. Primary prediction: at least one positive witness
on each of at least two different dates. Fewer refute this finite-panel
criterion. No pooling incompatible blocks into a global rate. Give
date breakdowns, omit each date, show the largest witness and the
smallest K after removing at most one possibly spurious link in turn
within each positive block (rejoin its neighbours). Report also
ordering by either tag alone with line ties as above, unchanged times
for drift. Reverse order as a code invariant, not new evidence.

Repeat for E = 0, 0.5, 2, 4 ms at V = 6 and V = 3, 12 at E = 1.
For each block compute exact least E for one path, two free paths
and two alternating paths at V = 6. Differentiate a gap merely
destroying phase from positively excluding one path. Check all bounds
via an independent algorithm and exhaustive small cases. Construct
a strict alternating completion and a no-loss irregular explanation
when K is positive. These are feasibility certificates, not fitted
probabilities or an estimate of actual missed signals.

Replay with Python 3.12 from the repository root:
`python3 -I experiments/alternation-cost/score.py DIR`, DIR containing
s.csv and pairs.csv. Compare all eligible blocks against
`python3 -I experiments/alternation-cost/check.py DIR`.
