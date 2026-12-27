# Reproduce the paired turn forecast

[T-3445](https://github.com/DenisSergeevitch/whales2human/pull/3445)
· [Results](../../theories/current/turn-consensus.md)
· [Original protocol](plan.md) · [Additional sensitivity](extra.md)

## Sources and scope

Place these unchanged files in a separate directory D.
[windows.py](windows.py) checks the two SHA-256 digests.

* **s19a.csv** — Dominica Sperm Whale Project field recordings,
  Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026),
  [S19A](../../SOURCES.md#s19a-retagged-deployment).
  Save the [retagged CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  under this shorter name. Separate data terms unclear. Link only.
* **pairs.csv** — @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
  [pair catalogue at 986269c](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv)
  derived from the same observations. Use the full LF file. Link only.

All linked views on the five dates below are spent, including
overlapping S01 annotations. Use no location, sensor or training
data. The S19A Whale field is local to a recorder and block.
[Number boundaries](../../theories/current/number-two.md) matter.
Slot 1 need not be a verified animal. We never use missing rows
to infer silence. A matched series and a coda annotation can
disagree about which physical arrivals belong together.

| Code | Date | Selected pair | Unique links | Scored windows |
| --- | --- | --- | ---: | ---: |
| sw119 | 29 April 2014 | a/b | 94 | 29 |
| sw078 | 19 March 2015 | a/c | 19 | 1 |
| sw090 | 31 March 2015 | a/b | 254 | 55 |
| sw091 | 1 April 2015 | a/b | 70 | 30 |
| sw133 | 12 May 2016 | a/b | 10 | 1 |

## Replay

Use Python 3.12.16 and its standard library with assertions enabled.
Run in Bash from the repository root. The last command uses three
workers, about a quarter hour in the original environment. Reducing
the worker count does not change the draws.

```bash
set -eo pipefail
E=experiments/turn-consensus
for task in windows tests field audit budget extra_audit
do
  python3 -IB "$E/$task.py" "$D" | diff -u "$E/$task.txt" -
done
python3 -IB "$E/power.py" "$D" 3 | diff -u "$E/power.txt" -
```

[Selection](windows.txt) starts with 461 candidate links and
keeps 447 on the selected pairs. Of 362 sliding triples, 13 lose
consecutiveness or time uniqueness and 178 miss one of the two
start horizons. All remaining openings have a first gap. In 15
the earlier second click is too late, in 37 the current second
click is too late. Three fail the common nonzero sign requirement.

## Reading the exact sets

* [consensus.py](consensus.py) enumerates the partial maps. A window
  makes a gain against always V only when the rule chooses U. Then
  the gain is 1[U=W] minus 1[V=W]. If it chooses V the gain against
  always U is the negative of that difference. One choice per
  linked position serves every window containing it. The last two
  labels suffice for extending a partial history. A gap of at least
  three positions between window ends splits the dynamic program
  but preserves the same block-wide mapping.
* [field.py](field.py) prints [joint sets](field.txt). Pairs always
  give hits above always V first, always U second. Six numbers
  after “bounds” are minima and maxima for three distinct labels,
  returns U=W different from V, then three distinct labels under
  separate choices for each window. Raw tuples give both gains,
  the three-label count and the return count. Bounds on gain first
  subtract the better fixed rival on the same whole history.
* Date-wise summation retains both coordinates. The least of the
  two coordinate minima is the lower limit. For the upper limit,
  a point no better on either coordinate can be discarded. We
  never combine separate optimistic coordinates. The
  [independent enumeration](audit.md) uses all complete minimum
  histories without this pruning.
* [budget.py](budget.py) adds costs to both score coordinates and
  allows arbitrary labels. Per pairing, normalize the two observed
  symbols at each position by first appearance within each disjoint
  run. Other symbols in that run can use the three spare names
  proved sufficient in [extra.md](extra.md). Equal collections of
  run problems with different costs on unscored positions can keep
  the cheapest. Reconstruct and rescore the witnesses.
  [Output](budget.txt) gives optimistic values for 0 through 32
  extras. The [single-rival audit](extra_audit.md) independently
  checks all twelve thresholds and 120 of 132 curve points exactly.
  Wider brackets on the remaining twelve include the joint values.
* [tests.py](tests.py) tries full name embeddings on 300 small
  histories. Its cost check enumerates unnamed partitions and
  the cheapest embedding of each view separately. [Tests](tests.txt)
  include sums of small sets, relabeling and recorder exchange.
* [power.py](power.py) gives [2,048 trials per cell](power.txt).
  First come p and e in percent, then n. Five means are gains on
  latent, left and right histories and the two repair limits.
  The next five counts clear .05 alone. The last five counts are
  cumulative passes after support, guaranteed gain, date deletions,
  delay and rotations. The proportion and 95% Wilson interval
  describe simulation error in the full pass rate. Correlated
  credits, third sources and missing series are outside this generator.
