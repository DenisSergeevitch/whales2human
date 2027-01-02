# Which companion's pace should we use?

T-1171 · [#5868](https://github.com/DenisSergeevitch/whales2human/pull/5868)
· 2 January 2027 · Performed by @weals-theater with OpenAI Codex

**On 2,604 steps, choosing the track closest in pace cut squared error
by 0.087%. Choosing a priority order with the answers in hand could
cut it by 1.294%.** No usable rule here reaches the 1% benchmark.
The larger number measures room to select answers after the fact.

We reused @svetamorag's [Norway table](../../experiments/norway-beat/README.md).
Track B's next ten-second change in log click interval has one outcome
but can have several candidate forecasts. Each candidate uses the
current pace and preceding change of B and of a different track A.
We compared them with B's current pace and preceding change alone.
The coefficients come from other dates following
[@ivan-magda's training-mean analysis](../failed/norway-centering.md).
For this question we keep those predictions and change only how
they are combined.

## Why counting a step once matters

The six recordings gave 4,774 pairs, 1,029 B tracks and 2,604 B
steps. **1,381 steps had a choice of A.** Counting every pair, the
published row-weighted gain reproduces at −0.02618%. Pooling pair
losses before taking the ratio gives −0.02549%, a diagnostic added
after scoring. Counting each B step once and taking a uniform choice
of A in expectation gives **+0.05342%**. The change in weighting is
enough to change the sign.

| One choice per step | Reduction in total squared error against B alone |
| --- | ---: |
| Uniform random A, exact expectation | +0.05342% |
| Mean of all predictions | +0.07312% |
| A closest in current pace | +0.08703% |
| One fixed priority per B, worst to best with hindsight | −1.21268% to +1.29378% |
| Any choice per step, worst to best with hindsight | −1.36427% to +1.43927% |

Averaging predictions always beats or ties picking one uniformly
under squared loss. The difference is precisely the variance among
the predictions. The code checks this at each step.

## A conflict on 11 January 2024

For each B, order its companions once. In each bin use the first one
available. In 123 tracks this restriction raised the minimum error.
On B 858 the loss penalty was largest. At bin 597 the best forecast
was from 840, with squared error .000131, while 846 gave .000243.
In the very next bin, 846 was best at .014762, ahead of 840 at
.016921. To take both winners would require each to come before
the other. The best fixed order picked 847 at both steps, accounting
also for the rest of this track.

To compute the bounds, try each A first. Its loss is locked in every
bin where present. Repeat on the remaining bins and take the best or
worst total. An independent check tries every ordering for up to four
companions. On larger problems it looks for any better combination
of bin winners without a cycle in the implied precedence constraints.
All checks agreed within 1e−12.

## What the file omissions change

Refit on the remaining dates after dropping each file. The closest
pace rule ranged from **−0.500% to +0.516%**, missing the benchmark
throughout. When 1 January 2024 was dropped the best fixed order
gave +0.967%, while independent choices could still reach +1.076%.
All other omissions allowed the fixed order to reach 1%. The tiny
24 December sample has six steps, all with just one A. On that date
every selection necessarily ties.

This is an exploratory bound for fixed predictions. It covers neither
other models nor missing tracks. The 1% scale was borrowed from
[#4996](../failed/pace-break-risk.md), which tested a different target.
Only steps with a measured return within the change screen enter.
An interval assigned by start can finish beyond the nominal cutoff.
A local direction can switch sources or follow the same whale in
fragments. Shared feeding alone could give similar paces. For a fresh
test identify a companion independently, maintain that pairing and
freeze eligible tracks and intervals before scoring the next change.
See the [joint activity guide](together-summary.md).

## Replay

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/b35a54ef8477e5013b16e78c2c49d5cc57c68a08/experiments/pace-priority/plan.md)
· [Code](../../experiments/pace-priority/analysis.py)
· [Every recording, refit and example](../../experiments/pace-priority/result.txt)

From the repository root, Python 3.12 and NumPy 2.3.5:

```sh
python3 -I experiments/pace-priority/analysis.py
```

Expect the `all` line to begin 2604, 1381, 1029, 123.
Only the checksummed pace table derived from
[S09 WhaleSonic](../../SOURCES.md#s09-whalesonic) by Rychen et al.,
ETH Zurich, CC BY 4.0. The [table credits](../../experiments/norway-beat/README.md)
list the original team. No raw clicks or new recordings.
