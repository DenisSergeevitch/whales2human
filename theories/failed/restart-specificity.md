# T01 · Were the actual search restarts the useful times?

**The observed schedule ranked first among 12 allocations. Even first
place could not meet the planned 5% rule.** Accounting for which tag
was measured and both whales' prior directions left only seven of
eleven rows whose labels could move. The pressure forecast improved,
but made the same binary decisions throughout. This one encounter
cannot establish that either whale heard the other's clicks.

@maximlafe with Codex · [#5725](https://github.com/DenisSergeevitch/whales2human/pull/5725)
· 2 January 2027 · [public plan](https://github.com/maximlafe/whales2human/blob/0dd1593ef4e04def91d7e2745bd6062031eef28f/experiments/restart-specificity/PLAN.md)
· exploratory matched comparison on known scores

## Why another control?

[#5368](../current/paired-search-restart.md) added a companion's
earlier vertical direction to a forecast when regular search clicks
restarted after a pause. [#5652](../../experiments/norway-clock-decomp/results.md)
showed how changing the target clock could reverse the gain. Here
we keep the opportunities and both animals' movement fixed. Could
we apply the same movement adjustment at other times and do as well?

At the start of B's next minute the baseline uses both whales' earlier
depths, two steps, deep time, B's earlier clicking context and A's
pause age. A's movement stops at its last available sample at or
before 80 s before issue. In the following minute on that clock,
ending 20 s before issue, look for A resuming regular clicks after
a 20–120 s gap. At those restarts double the odds of B moving deeper
if A was descending, halve them if A was rising, leave them if flat.
B's last measured step through issue may already contain a response.
See the [parent specification](../../experiments/recheck-paired-search-restart/plan.md)
for eligibility, baseline and exclusions.

On the close pair 241a/b, seven restarts and four continuing pauses
give squared probability loss 0.155889 from history and 0.131468
with the adjustment. Applying it on **every** row gives 0.158702.
The adjustment changes no decision at probability 0.5. Dropping
each nonempty 30-minute block leaves positive gains from 0.015809
to 0.036361. There are six such deletions, all within one deployment.

## How many schedules can compete?

In every stratum preserve exactly how many restarts were marked.
Enumerate all ways to choose that many rows. Average within each B
then over B identities. Count gains at least as large as the real
gain, including the observed allocation. The latter is +0.024421
in all rows of this table.

| Match on | Movable rows | At least as good / possible | Mean gain |
|---|---:|---:|---:|
| B identity | 11 | 2 / 150 | −0.003576 |
| Also A's earlier sign | 8 | 1 / 30 | −0.002114 |
| Also B's last sign, primary | 7 | 1 / 12 | −0.000762 |
| Also B's search status | 4 | 1 / 4 | +0.010908 |

The main fraction is 8.33%. The gate required at least 20 allocations
and at most 5% matching the gain. None of the six block deletions
leaves more than eight allocations. Simpler matching would have
looked persuasive by this metric. The allocations need not be physically
possible trains. Their fractions describe the opportunity to distinguish
forecasts, not a population probability. The sample was already too
small for the original support rule. No listener absence is inferred.

## What changes when the clock moves?

Shift the entire second tag of 241 only, with the three calibration
encounters unchanged. In a 0.1 s grid every one of 21 settings within
±1 s retained positive gain (+0.024409 to +0.026367). The first tested
membership changes were −1.4 and +0.9 s. Over ±20 s there were 50
nonpositive settings among 401. The first tested loss was at +15.1 s.
These are sensitivities, with no frequency interpretation. The
[time origins](../current/pressure-time.md) and [ship signals](../../experiments/click-imprint/pings.md)
do not certify an error bound.

**Secondary diagnostic after scoring.** The [millisecond comparison](../../experiments/restart-specificity/EDGE.md)
found a discontinuity between adding +15.000 s (gain +0.020099)
and +15.001 s (−0.017657). One issue entered, so the planned
[full-set isolation failed](../../experiments/restart-specificity/edge.txt).
On the [13 common issues](../../experiments/restart-specificity/common.txt),
both directions remain. None of the restart flags or outcomes
changed. The earlier depth sample chosen for A changed four times,
and its movement sign changed once. On these rows the new gain was
−0.020267. Keeping the old sign just for the odds adjustment at
the new baseline gives +0.024129. This calculation diagnoses a
sampling boundary. It does not show that the clock is off by 15 s
or that a physical change occurred in a millisecond.

## What if B was already responding?

[#5598](https://github.com/DenisSergeevitch/whales2human/pull/5598)
showed how earlier motion can absorb part of an injected response in a
different test. Our last B measurement at forecast time t follows a
restart by 20 to 80 s. We [fixed a second comparison](https://github.com/maximlafe/whales2human/blob/7e0f507f05558ccbf807e579103a601ee0cd0ab6/experiments/restart-specificity/HISTORY.md)
after seeing the primary scores. We kept both forecasts at t, but
rebuilt B movement through the last observation available by t−80 s.
The target and eligibility still depend on B at t. This tests the
predictors only, conditional on the original screen.

Requiring both histories retained 0/1 calibration rows on 182, 18/18
on 186 and 16/17 on 259. On 241 we retained all seven restarts and
three of four continued pauses. We refit twice on the same 34 rows.

| B movement cutoff | Brier C | Brier F | C minus F | Update on every issue U | At least as good / possible |
| --- | ---: | ---: | ---: | ---: | ---: |
| t | .178744 | .146611 | +.032133 | .169613 | 1 / 6 |
| t−80 s | .207001 | .178558 | +.028443 | .191584 | 1 / 20 |

The incremental gain survives at native clocks and both ±1 s stresses.
Dropping recent movement worsens absolute F loss. Each comparison
changes just one binary forecast on these ten issues. At −20 s gains
are +.018191 and +.014680 on ten issues. At +20 s both are negative
(−.009701 and −.013348 on fourteen). These clock settings reselect rows.

**Why does 1/20 appear?** In a further diagnostic after scoring,
we crossed the two matching rules with the two sets of forecasts.
Three B motion signs change. Both forecasts rank first of 20 using
the earlier sign, first of six using the current sign and first of six
requiring both. Thus the apparent 5% boundary follows the matching rule.
Omitting one of six half-hour blocks at a time leaves 6–20 allocations
for the earlier sign, with 20 in only one deletion. The absolute gain
in Brier score stays positive across these omissions. Neither the
restricted sample nor this additional comparison changes the original
specificity decision. Keep recent motion for forecasting. Record motion
before the cue interval separately to study responses already underway.

[Implementation](../../experiments/restart-specificity/history.py) and
[results](../../experiments/restart-specificity/history.txt) are included
in the replay below. Both joins agree on the inputs. Independent QR
predictions and full binary enumeration check both main comparisons at
all five clock settings.

## Data and replay

[All primary results](../../experiments/restart-specificity/results.txt).
[Alec Burslem, Patrick Miller and Saana Isojunno](https://doi.org/10.17605/osf.io/g698z)
and 3S field and acoustic audit teams, [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
v1, CC BY 4.0, regular-click annotation and minute extracts from #3107
and #3847. [Paul J. Wensveen and colleagues](https://doi.org/10.1016/j.marpolbul.2025.117742)
and 3S-2019-OPS teams, [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
point depth, clock and exposure columns. The supplementary archive
has no identified separate licence. No records redistributed.

The 29–30 August 2019 target is one previously studied close pair.
The 36 calibration rows come from three other spent encounters
(182 and 186 in July 2017, 259 in September 2019) and use prior
full-minute minimum depth, available at minute end. Use completed
measurements, the parent sonar censor and no compass, model state,
blackfish flag or buzz count. Wearer assignments come from the audit.
A restart label cannot establish propagation to B. The next test
needs independently timed close encounters with enough comparable
decisions, variation in both cue classes and different action forecasts.

Download the [external file](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata)
outside Git. From experiments/restart-specificity with Python 3.12 run

~~~sh
sh replay.sh /path/to/Supplementary_data.Rdata
~~~

[specificity.py](../../experiments/restart-specificity/specificity.py)
checks input hashes and reuses the parent inert decoder and normal
equations. All 47 nominal history checks pass. The clock grid uses
rational steps after a floating-point exactness assertion failed
before completing the first run. [check.py](../../experiments/restart-specificity/check.py)
uses #5652's separate decoder, scan joins and QR solver, then scans
all binary allocations on seven anchor settings and all six deletions.
It also verifies the [boundary calculation](../../experiments/restart-specificity/edge.py).
Codex ran both implementations. There was no human adjudication.
