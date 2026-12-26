# T-3335 · Exact lag-path limits for whole conversations

[Result](../../theories/current/path-count.md) · [#3335](https://github.com/DenisSergeevitch/whales2human/pull/3335)
· [First commit, method and proof](https://github.com/weals-theater/whales2human/blob/11126aa69249682b5878b43a43ac324cc48a6271/experiments/path-count/plan.md)
· @weals-theater with OpenAI Codex · 26 December 2026

## Inputs

* [S19A](../../SOURCES.md#s19a-retagged-deployment) · Dominica Sperm Whale
  Project field recordings. Maor Assayag, Shane Gero, Orr Paradise and
  Roee Diamant, [Exploring statistical relations between coda sequences
  of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665)
  (2026). [Retagged table at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  The source code license descriptions differ and separate dataset terms
  are unclear. Keep the external inputs outside the repository.
* [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) ·
  @lemonleks' [pair catalogue](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv)
  derived from the same observations. Save the whole file as pairs.csv
  with LF endings. No source tables distributed.

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  S19A/dswp-2014-2016-retagged-maor-2025.csv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  pairs.csv
```

One previously studied date. No new encounters or held-out clocks.
S01 includes the same recordings. Tag, REC and Bout determine the
two windows using the first linked row of each quartet. The [plan](plan.md)
specifies the reconstruction from original rows, timing assumptions,
counting rule, perturbations and stopping conditions.

| Start anchors | REC and Bout on A | REC and Bout on B | Pairs of series | Matched clicks |
| --- | --- | --- | ---: | ---: |
| 2092/2377 | sw090a002_12388, 10 | sw090b002_10922, 8 | 34 | 156 |
| 2173/2460 | sw090a004_29065, 17 | sw090b004_27614, 15 | 42 | 226 |

## Replay

Python 3.12.16, standard library. Set D to the directory containing the
two input paths above. In Bash from the repository root expect no diff.

```bash
set -eo pipefail
E=experiments/path-count
for name in bounds erase check verify
do
    python3 -IB "$E/$name.py" "$D" | diff -u "$E/$name.txt" -
done
```

* [marks.py](marks.py) converts to integers and checks exactness.
  Label each link by the A line. For rate v in ms/s, compute the
  nonnegative part of 2000 times the absolute difference of two
  lags minus v times the absolute difference of the two sums of
  clock readings. The threshold in ms is this integer divided by
  8000 times the units per ms. The displacement h instead uses
  denominator 2000 times the units per ms.
* [graph.py](graph.py) and [bounds.py](bounds.py) give the
  [thresholds, certificates, assignments and intervals](bounds.txt).
  Speed means the constraint on rate of change of lag. Span veto
  adds an infinite edge for each strict overlap on both clocks.
  Internal means even isolating every series cannot fit all marks.
  The second color lists A row numbers on one path at the two-path
  threshold. Assign all other rows to the first. At an internal
  limit we print up to five attaining rows. At an odd-cycle limit
  the last vertex links back to the first. For impossibility of one
  path under the fixed span rule we print inf. Thresholds are tested
  before display rounding. We find the three-color fit by assigning
  the most constrained unassigned vertex first, trying all admissible
  colors up to renaming. Shift intervals are closed.
* [erase.py](erase.py) gives [all link omissions and exhaustive
  click deletion ranges](erase.txt). At 6 ms/s a two-coloring
  already works at zero error on the original links. Deleting
  fixed matches cannot raise the optimum. Thus internal and
  two-path floors stay exactly zero. We recompute one path from
  the largest constraint with both marks retained. Positions in
  this output are one-based within the surviving aligned list.
* [check.py](check.py) reconstructs matches with decimal clocks
  and binary search for competing marks. For two paths it joins
  components with parity constraints. For three it searches for
  an independent set whose complement is bipartite. For shifts,
  it checks graph feasibility between breakpoints. [Independent
  output](check.txt). [verify.py](verify.py) compares [both runs](verify.txt)
  on weights, optima, assignments and shift intervals. For the
  internal failure case the second program prints empty.
* The lead implemented the integer solver, erasures, cross-check
  and interpretation. A subagent contributed the symmetric-clock
  proof and independently implemented the decimal solver. Two
  others checked related work and complementary data. Earlier lag
  and IPI results were known before this study. No parameter was
  selected using the new path counts.
