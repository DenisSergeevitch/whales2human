# Replaying the same-caller verification problem

[Result and proof](../../theories/current/caller-checks.md) ·
[Fixed list](plan.md) · [Adaptive follow-up](sequential.md)

For the shortest independent check of the 122-question lower bound
see [one cheapest history](cheap_path.md). The optional upper check
uses the trees generated below.

## Files

Set D to a private directory with two unchanged inputs.

* **s19a.csv** — Dominica Sperm Whale Project field recordings,
  Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026),
  [S19A](../../SOURCES.md#s19a-retagged-deployment).
  Save the [retagged CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  under this shorter name. Separate data terms unclear. Link only.
* **pairs.csv** — @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
  [pair catalogue at 986269c](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv)
  derived from the same observations. Use the full LF file. Link only.

Set R to a private directory with the two reviewed readers from
[#3445 at aea5e64](https://github.com/weals-theater/whales2human/tree/aea5e648b4130e7d246800ee5e372086f499aa97/experiments/turn-consensus).
Download the raw files and inspect them before execution. Both
run by path after a digest check and check both input hashes.

~~~text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  s19a.csv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  pairs.csv
0e0b6dda46ed2a233abf7114647536919acc3f311978d2394aa1a3da15751e39  windows.py
ba437d222ee2f6cb4e7a15ae01d0c85217cec94b51955f099138a12bb8a509cf  audit.py
~~~

| Code | Date | Selected pair | Unique links | Scored windows |
| --- | --- | --- | ---: | ---: |
| sw119 | 29 April 2014 | a/b | 94 | 29 |
| sw078 | 19 March 2015 | a/c | 19 | 1 |
| sw090 | 31 March 2015 | a/b | 254 | 55 |
| sw091 | 1 April 2015 | a/b | 70 | 30 |
| sw133 | 12 May 2016 | a/b | 10 | 1 |

All views, including overlapping S01 annotations, are spent. No
training or held-out dates. As in #3445, 461 proposed links give 447
after uniqueness and date selection. Of 362 triples in 43 blocks,
13 fail order or time uniqueness, 178 fail horizons, 0 lack a usable
gap, 15 and 37 have a late second click at U and V respectively,
and 3 lack a common nonzero sign. The remaining 116 windows occupy
24 blocks. Include the cost of all other links. No inference of silence.

## Verify

Bash from the repository root. Use absolute paths for D and R.
Python 3.12, standard library, assertions on. No network calls. The
tree searches may take several minutes. A hash failure, state limit
or unresolved certificate must stop the comparison. The printed
bounds in sequential.txt precede the tighter calculation in carry.txt.

~~~bash
set -eo pipefail
E=experiments/caller-checks
OUT=$(mktemp -d)
for a in examples small_trees tree_check; do
    python3 -IB "$E/$a.py" | diff -u "$E/$a.txt" -
done
python3 -IB "$E/audit.py" "$D" "$R/audit.py" | diff -u "$E/audit.txt" -
for a in design sequential carry; do
    python3 -IB "$E/$a.py" "$D" "$R/windows.py" | diff -u "$E/$a.txt" -
done
python3 -IB "$E/questions.py" "$D" "$R/windows.py" "$OUT/trees.json" | diff -u "$E/questions.txt" -
python3 -IB "$E/design.py" "$D" "$R/windows.py" lists > "$OUT/lists.txt"
~~~

The local [audit.py](audit.py) uses the other pinned reader and
a separate implementation for all fixed-list costs through three
extra edits. The fourth uses a direct proof. The two inputs, readers,
and generated lists and trees are not included. Keep the last two
private because they reference positions on a reused roster.

## Reading the designs

Each block is indexed by date code and the first left file line
after ordering links. For the precise order use the list of links
from the pinned windows.py blocks function. Pair indices start at
zero **inside this block**, even for a run starting later. They are
not file lines. Compare the underlying series at the two linked
positions. A judgment says whether the caller is the same.

* lists.txt contains date, first left line, extra budget E, design,
  number of judgments, then index pairs separated by spaces.
  The design names direct and all use only the two direct questions
  or allow all three pairs respectively. A suffix 3 requires distance
  three. Repeats count as separate judgments. Collect all lines for
  a single E and design. A repeated pair needs a fresh judgment.
  To score, retain affordable patterns from
  [families.py](families.py) matching the answers, allowing at most
  one discrepancy in the whole roster for distance three. All
  retained patterns agree on d. An empty feasible set invalidates
  the assumptions.
* trees.json is an ordered list. Start at c=2 extra edits for the
  roster. In each component take roots[c]. For a node with ask,
  take same or different according to the answer on that pair.
  At a leaf, d lists the score differences for windows ending at
  the positions in ends, in that order. Subtract debit from c
  and continue to the next component. A debit is a lower bound on
  edits already required. Do not reset c at a new block or date.
  This construction assumes correct answers. Abstain on uncertain
  judgments. Wrong answers can go undetected.

[roster.py](roster.py) prices maps. [design.py](design.py) checks
the minimum covers. [sequential.py](sequential.py) solves local
games and combines adversarial budgets. After the omission result,
[carry.py](carry.py) also tries finishing with block 3507.
[questions.py](questions.py) separately constructs trees from
the same component tables and continuation bounds, then checks all
local answer patterns. In [sequential.txt](sequential.txt) a local
gap means the cheapest-path adversary alone does not attain the
unrestricted local depth. Each summary row lists E, the omission,
one lower bound per L from zero through E, the separate upper bound
and the number of search overflows. [carry.txt](carry.txt) lists
upper bounds for successive starting allowances through E, using
the decomposition at that E. Compare the last number on each line.
