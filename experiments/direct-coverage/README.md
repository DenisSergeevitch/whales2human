# Reproduce the direct-counterpart bounds

[T-3387](https://github.com/DenisSergeevitch/whales2human/pull/3387)
· [Result](../../theories/current/direct-coverage.md)
· [Frozen rules](https://github.com/weals-theater/whales2human/blob/d9c04ab30fa8591f1dfdfd114d304ca2ab6d3377/experiments/direct-coverage/plan.md)

## Inputs

Place these four unchanged files together in an external directory D.
Use the hash checks in [marks.py](marks.py) and [coverage.py](coverage.py). No data download or
notebook execution occurs in the programs.

* **s19a.csv** — Dominica Sperm Whale Project field recordings,
  Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026),
  [S19A](../../SOURCES.md#s19a-retagged-deployment).
  Save the [retagged CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  under this shorter name. Separate data terms unclear. Link only.
* **pairs.csv** — @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
  [pair catalogue at 986269c](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv)
  derived from the same observations. Use the full LF file. Link only.
* **sw15_090aprh10.mat**, **sw15_090bprh10.mat** — Ellen Jacobs,
  Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm,
  Stacy DeRuiter and Peter Teglberg Madsen (2024),
  [S06](../../SOURCES.md#s06-depth-and-posture),
  [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Use only fs and p for the upper depth envelopes. Hashes as in
  [pair-range.sha256](../pair-range.sha256). One reused day, no
  holdout. No input data are distributed here.

## Replay

Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. Set D to the input directory.
Run at repository root with assertions enabled.

```bash
set -eo pipefail
E=experiments/direct-coverage
python3 -I "$E/coverage.py" "$D" | diff -u "$E/results.txt" -
python3 -I "$E/check.py" "$D" | diff -u "$E/check.txt" -
```

Expect empty diffs. From 1,840 and 1,763 catalogue marks on the two
tags, the first excerpt supplies 160 elapsed-time candidates. Four
are masked. In the second 242 candidates lose four nonunique matches
and twelve masked pairs. The same 156 and 226 pairs enter every test.

[coverage.py](coverage.py) applies the [planned inequalities](plan.md).
The common integer scale covers the printed times and exact binary64
pressure samples. It discards contained free intervals, orders by cost
and checks the two worst corners before enumerating disallowed choices.
If the cheapest choices conflict, any feasible assignment must change
at least one. Branch on both ways of removing a choice and bound by the
cost already incurred. Sum minima over disconnected components.
Record alternative free intervals, the tag requiring each paid
interval and all primary conflicts. Row numbers include the header.
A.B/C.D means row A, ordinal B on the first recorder and row C,
ordinal D on the second. The first ordinal is zero.

[check.py](check.py) verifies the row mask with [recount.py](recount.py),
rebuilds every chosen interval directly from the catalogue, and tests
all comparisons with rational arithmetic. For a lower certificate it
takes disjoint comparisons with no possible pair of free choices,
re-reading both entire pools. In all 16 settings that count equals
the feasible assignment cost. [The certificate](check.txt) gives
exchange, speed, extra milliseconds, exclusion flag, both bounds and
the disjoint endpoints. It also checks equality and reversal by hand
and compares search against full enumeration on 120 small graphs
(seed 3387). Nine were infeasible. The complete check is slower
than the search.
