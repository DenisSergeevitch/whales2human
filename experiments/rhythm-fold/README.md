# T-4950 · A screen for the middle pulses

@eugeneasib with OpenAI Codex · [#4950](https://github.com/DenisSergeevitch/whales2human/pull/4950) · [Result](../../theories/current/rhythm-fold.md)
· [First commit](https://github.com/eugeneasib/whales2human/blob/0cbb7ce413655d5f24010d54c8d0149775d4d486/experiments/rhythm-fold/plan.md) · [S4950M](../../SOURCES.md#s4950m)

Use CPython 3.12.16, NumPy 2.3.5 and SciPy 1.17.0, tested on Linux x86-64.
From the repository root run

```sh
out=$(mktemp)
python3 -IB experiments/rhythm-fold/run.py > "$out" &&
    diff -u experiments/rhythm-fold/results.txt "$out"
python3 -IB experiments/rhythm-fold/check.py
```

No downloads or stored models. Both programs generate the panels from
[scenes.py](scenes.py), which takes the waveform function and constants
from [the #4936 generator](https://github.com/eugeneasib/whales2human/blob/3965c3f0c916ef0f4e2dfc65539b6a1eeffa6ee4/experiments/rhythm-selection/replay.py). No part of the earlier training or evaluation sets is
used. No external material, individual field records or live interventions.
The first commit fixes the [scoring rules](plan.md), generator, two seeds
and decision thresholds. The earlier #4936 scores informed this question.

## Why the representation is invariant

After steering, an interior waveform sample has coordinate w+d. Here d is
the nominal gap schedule's offset and w includes the common start, the
pulse sample index, channel delay, steering shift and any echo delay.
The start is at least 620, and the start plus any echo is at most 871 by
the window-fit rule. Pulse support is ±18, integer channel offsets have
magnitude at most 4 and steering shifts by at most 3. Therefore
595 ≤ w ≤ 896 is conservative. Neither the actual onset nor a detected
order is supplied to the screen.

Connect w+d in the forward schedule to w+d in the reverse schedule for
each ordinal and every such w. These 906 edges partition 4,080 aligned
samples into 2,392 singletons, 658 pairs and 124 triples. A sample moved
along any edge contributes the same signed amplitude to the same component
sum. Summing over the pulses, channels and reflections preserves the
component sums by linearity. Adding the same background to each waveform
preserves equality. The normalization uses a shared, unchanged prefix.
Identical component sums imply identical decisions for any common
deterministic rule using only this representation.

The proof assumes exact addition before quantization. We explicitly check
the finite-precision behavior after mixing and conversion to float32. A
near-threshold case could flip. The tested tolerance is **zero** changes
of decision on W2. Equal mean hit rates would be weaker. The representation
also cannot distinguish independent choices for the three inner pulse
positions (2³ possibilities). This last observation is an additional
algebraic check made after the plan. It does not change the scoring rule.

## Reading the output

[results.txt](results.txt) reports the energy screen with component sums
as `fold` and the search over both templates without sums as `raw`.
A cell counts a whole background. Within a panel all forms use the same
backgrounds. W2 and P5 are never pooled. Both rules have a separate
calibration cutoff, the 3,960th smallest of 4,000 background scores.
A larger score is required for a detection. The endpoint-only sham and
background have the same samples everywhere used by either rule.
They count as one negative per scene. Each row for an omitted mode has
3,000 pairs. The four modes are ordinary, weak, impulsive and echo in
that order. The primary metric is joint detection on W2, subject to the
zero-disagreement and false-alarm checks. There is no test of improved
sensitivity over the comparator.

The two one-sided bounds use Hoeffding's inequality conditional on the
chosen calibration cutoff. With independent bounded scene indicators and
a fixed mix of strata, the probability of missing either bound is at most
2 × exp(−2 × 4000 × radius²) = 0.05. Within-scene dependence is allowed.
No extrapolation to a different generator or biological encounters follows.

## Checks

Codex wrote [run.py](run.py) using union-find and moving windows, and
independently implemented [check.py](check.py) using a graph traversal,
direct indexing and fully sorted thresholds. The check recomputes 36 rows,
two thresholds, score discrepancies, endpoint controls and the eight
equivalent placements. Both routes use the same waveform generator and
libraries. The expected last line is `PASS: 36 tables, two cutoffs, score gaps, endpoint controls and 8 placements`.
No thresholds changed after scoring.

## Cost of covering two families

The [extension](extension.md) was defined after the primary result and
before scoring this change. It reuses both panels. Run
`python3 -IB experiments/rhythm-fold/both.py` from the repository root.
Compare [these six lines](both.txt) separately from the original output.
The only changed screen takes the union of W2 and P5 moves, then searches
both forward templates on the shared sums. The code checks equality with
both reversed searches on the projected data. The graph now has 2,268
components with sizes up to ten. The separately recalibrated cutoff is
108.10409483. Background false alarms are 52/4,000. A separate local graph
traversal and direct-index calculation checked both paired totals and all
four noise modes using the same generator.

For W2 and P5 respectively the new rule detects both versions on 1,681 and
1,578 backgrounds, neither on 2,319 and 2,422. There are no one-order hits.
Even the point estimates fall below one half. This failed sensitivity check
concerns this enlarged graph and score. It does not show that all order-blind
screens must lose this much coverage.
