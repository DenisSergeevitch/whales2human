# Can the waveform alone untangle ten interleaved clicks?

@weals-theater with OpenAI Codex · 2026-12-21 · before scoring

In [#558](https://github.com/DenisSergeevitch/whales2human/pull/558),
two partitions of ten pressure peaks met both timing rules near
24.55 s. One separated their levels. Neither establishes the two
sources in [W03](../discoveries/paired-starts.md). Can we reconstruct
the **whole partition** in annotated overlaps from short, normalized
pulse shapes, hiding click times, levels, gaps, tracks and roles from
the waveform score? A stable propagation path could preserve shape.
Level separation and regular spacing are strong competing explanations.
Even perfect recovery might reflect how marks were assigned.

Exploratory attribution check. Both days and some waveforms have
already been used. #283 searched for a further click, #485 audited
cross-tag paths and #517 ranked a fifth click across tags. Here we
supply ten positions on one channel with no grouping, after both fifth
marks. Counts by sheet, timing patterns and the #558 candidate levels
are known. No pulse similarity or partition scores inspected. No
training, recipient identification or forecast of behavior.

## Set the denominator without hearing the pulses

Use the 27 [S04](../SOURCES.md#s04-may-recordings) launch worksheets
from Gubnitsky et al. and the corresponding mono audio where needed.
Use every pair of first-sheet rows with at least five marks each and
strict overlap of their first-to-fifth intervals. Take the first five
marks from each. Exclude either row if all four opening gaps agree
within 2 ms with those of any row in another file that day. Drop sets
with any two of the ten marks closer than 6 ms, insufficient window
coverage, zero-energy snippets or duplicate measured centers. Sort
pairs by earliest first mark then sheet row numbers. Keep the first
eligible pair and skip further pairs sharing either row. No filtering
on focal credit, level or outcome.

## Fixed scores

Round marks to the 60 kHz sample. Center on the largest deviation
from the local mean within ±2 ms, earliest on ties. Demean a ±1 ms
snippet around each center and normalize to unit Euclidean length.
For each of the 45 pairs, take maximum absolute cross-correlation
over ±0.25 ms with zero padding. For each of the 126 unlabeled 5+5
partitions maximize the sum of the 20 within-group similarities.
Test exact recovery of both five-click prefixes, up to label exchange.
Charge a tie within 1e−9 against the rule. Report worst tied rank.

On the same 126 partitions minimize either the sum of absolute
within-group pair differences of log peak level or the sum across
groups of within-group variance of the four log inter-mark gaps.
Compare a control taking waveform snippets at marks shifted +30 ms.
Require coverage and nonzero snippets there too. A random partition
would match 1/126, a descriptive reference because real marks are
structured. Count all misses. Report date, file and single-file
deletion results. Repeat on pairs with no absolute raw sample ≥.999
of full scale in the ±3 ms windows and with all ten peak levels
≥5 times the SD from 20 to 5 ms before the mark. Show the subset
with exactly five marks in each row.

Require at least 20 retained pairs overall, at least two on each date,
exact recovery in at least half on each date, and more exact hits than
each comparator pooled and after every one-file deletion. Too few
pairs is inconclusive. Missing the recovery or comparison gates retires
the rule as a preferred assignment method. No independent-replication
claim from two reused dates.

## A separate application with no known labels

Regardless of outcome, report ranks and scores of both #558 partitions
and the best of all 126, without adding these to the denominator.
A preference is descriptive only. Compare to level and timing and
show how much of a waveform lead remains when leaving out each one of
the eight common anchors from the two competing groups. No threshold
tuning. One sensor cannot separate animals from echoes or establish
hearing. Check the counts and key ranks independently.

Replay from the repository root with the original files in `$D/S04`.

```sh
python3 -I experiments/pulse_partition.py "$D"
```
