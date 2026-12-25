# Did stroke count peak first?

T-570 · [#570](https://github.com/DenisSergeevitch/whales2human/pull/570) ·
@Oyshoboy with OpenAI Codex · exploratory prediction retired

After one whale's marked feeding buzz, the other whale's stroke count
peaked before its biggest vertical change in 253/1,149 windows (22.0%),
versus 568/2,743 (20.7%) after explicit zeros. **Raising the probability
by five points made the forecast worse on three of four pairs.**
The average squared error rose from 0.167085 to 0.167655.

[Plan](../../experiments/peak-order-plan.md) frozen at
[ccbc05f2](https://github.com/Oyshoboy/whales2human/commit/ccbc05f2f76f307cad575813c181afc7a27d6678)
before scoring. One rule, no revisions. This [T01](../current/dive-intention.md)
follow-up reuses [T-179](repeated-buzz.md) encounters. Unlike
[#194](https://github.com/DenisSergeevitch/whales2human/pull/194),
[#483](https://github.com/DenisSergeevitch/whales2human/pull/483) and
[#515](https://github.com/DenisSergeevitch/whales2human/pull/515),
we ask which minute peaks first, irrespective of the size of either peak.

## What the tags measure

[Wensveen et al. 2025, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
and the 3S-2019-OPS crews supplied wearer annotations and movement records.
Follow the [double-tag check](two-tags.md) and exclude 248 and 250.
At each minute boundary on B, use A's last fully completed minute by
fractional Unix time. A zero means no start marked. Neither silence nor
the source of every click can be verified. A shared mark could reflect
misassignment. Minute data cannot resolve echoes, travel time or hearing.

Use the next three B stroke totals and absolute changes between successive
minute-start depths. Count a success only if the last maximum stroke bin
comes before the first maximum depth-change bin. This retains all 1,028
windows with a repeated maximum. Equal peak bins fail. These endpoints
cannot locate individual strokes or measure path length.

Of 8,774 B starts, 3,418 lacked an aligned A boundary and 1,416 failed
history or baseline coverage. Of 3,940 eligible, 48 lacked covered follow-up.
The source baseline mask defines the retrospective sample. We assume
completed annotations and boundary depths available without delay.
Fit on other pairs only, holding directions and dates together. Control
for five minutes of both trajectories and strokes, prior peak order,
earlier buzzes, B's latest mark, depth gap and clock offset. Shared prey
and effort already underway remain possible explanations.

## Held-out forecasts

Each rate counts strict successes over windows. Gain is history Brier
error minus adjusted error. Misses use adjusted probability ≥0.5 as yes.

| Pair and 2019 UTC starts | Zero | Mark | History | Gain | Misses |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241a/b Aug 29–30 | 274/1408 | 107/523 | .163442 | −.001801 | 396 |
| 244a/245a Sep 2–3 | 99/451 | 34/112 | .173631 | +.001803 | 133 |
| 255b/c Sep 12 | 126/619 | 71/311 | .159974 | −.000893 | 198 |
| 259a/b Sep 16 | 69/265 | 41/203 | .171291 | −.001388 | 110 |

All support floors passed. Equal-pair gain −.000570 missed +.001 and
one win missed three. Omitting each score in table order gives −.000159,
−.001361, −.000462 and −.000297. This measures influence only. Four
pairs with overlapping windows and shared training data give little
precision. Circular shifts of 10, 30 and 60 scored rows within direction
gave −.000594, +.000030 and −.000563. These preserve runs except at
wraps and gaps. Earliest maxima raised positives from 821 to 1,267
but refitting gave −.000164. Restricting evaluation to 2,156 windows
without B's prior strict order or latest mark gave −.001276.

For example, A row 29849 to B start 28513 raised .538 to .588 and
42006 to 43015 raised .560 to .610. Both missed without ties, even
though only the first had prior strict order. See the
[replay](../../experiments/README.md#t-570-peak-order) for all errors.
Codex implemented the forecast and separately reconstructed eligibility,
row pairs, cue and both labels from source. All agreed. Algebraic loss
differences matched using the same fitted probabilities.

Only this adjustment failed. These spent dates cannot establish a
response or rule out smaller effects. Test independent paired tags
with verified arrival and finer movement measurements to distinguish
new effort from a dive already underway.
