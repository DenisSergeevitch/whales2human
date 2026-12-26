# Replaying the turn ceiling

[Result](../../theories/current/turn-ceiling.md) ·
[First plan](plan.md) · [Binary follow-up](binary.md) ·
[Independent route](audit.md)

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

Python 3.12.16 with assertions enabled. Bash at repository root.
The first two checks need only the standard library. The reader
in R and the local audit.py are different programs.

~~~bash
set -eo pipefail
E=experiments/turn-ceiling
python3 -IB "$E/audit.py" "$D" "$R/audit.py" "$E/policies.json" | diff -u "$E/audit.txt" -
python3 -IB "$E/minimum.py" "$D" "$R/audit.py" | diff -u "$E/minimum.txt" -
~~~

Use NumPy 2.3.5 and SciPy 1.17.0 for the remaining commands. SciPy
is needed only for the small LP tests and optional regeneration.

~~~bash
python3 -IB "$E/paths.py" "$D" "$R/windows.py" | diff -u "$E/paths.txt" -
python3 -IB "$E/tests.py" | diff -u "$E/tests.txt" -
python3 -IB "$E/verify.py" "$D" "$R/windows.py" "$E/policies.json" | diff -u "$E/values.txt" -
python3 -IB "$E/binary_checks.py" | diff -u "$E/binary_checks.txt" -
python3 -IB "$E/binary.py" "$D" "$R/windows.py" "$E/policies.json" | diff -u "$E/binary.txt" -
~~~

## What the programs check

[paths.py](paths.py) enumerates hit-difference vectors within runs,
retaining the lowest cost at each pair of last names. Extra names
are interchangeable beyond those two positions, so three spare
names suffice. Distinct runs share a block-wide pairing.
[game.py](game.py) proposes probabilities and mixtures by adding
worst-case constraints. In [policies.json](policies.json) each policy
begins with a common denominator followed by the numerators for U.
Each mixture row gives mass before normalization, rival (1 for U)
and a string of U-only (+), tied (0) or V-only (−) outcomes.
[verify.py](verify.py) checks every policy and mixture in exact
arithmetic. The two bounds coincide in 37/37 cases. An independent
[scalar computation](audit.py) checks all 283 mixture terms without
the vector enumeration or the optimizer. Rounding is specific to a
chosen witness. Other optima can round differently.

[binary.py](binary.py) keeps nondominated pairs of worst scores,
one against each rival, jointly across budgets and admissible maps.
Only after all runs are combined can the adversary choose a map.
The bit strings in [binary.txt](binary.txt) are decisions, never
the observed labels. All winners were rescored and block order
was reversed. [minimum.py](minimum.py) separately enumerates all
distinct hit differences under minimum-cost name pairings. It
fixes columns where one action dominates and tries both actions
on every remaining column. This recovers both ends of #3445's
opening-rule ranges and both binary optima. The initial implementation
tried nonminimal pairings before finding the minimum and was stopped
for runtime. The replay finds that cost first.

[tests.py](tests.py) compares against 120 small partition searches
and constructed ties. [binary_checks.py](binary_checks.py) compares
all binary choices on 112 grouped problems at all five budgets.

## Optional search

Use a fresh private output directory T. Rounding and the choice of
optimal witnesses can depend on the LP implementation. Always
verify the bounds independently.

~~~bash
python3 -IB "$E/game.py" "$D" "$R/windows.py" "$T/initial.json"
python3 -IB "$E/refine.py" "$D" "$R/windows.py" "$T/initial.json" "$T/rebuilt.json"
python3 -IB "$E/verify.py" "$D" "$R/windows.py" "$T/rebuilt.json"
~~~
