# Reproduce the moving-source speed limits

[T-3437](https://github.com/DenisSergeevitch/whales2human/pull/3437)
· [Findings](../../theories/current/clock-free-ray.md)
· [Plan](plan.md) · [Proof](envelope.md) · [Independent check](audit.md)

[Post hoc check of shifts shared by a whole series](rigid.md) following [@antonakulov’s comment](https://github.com/DenisSergeevitch/whales2human/pull/3437#issuecomment-8102150637). All four speed bounds were reproduced on the same retained marks. The original prediction and the 0.5 ms result stand.

## Inputs and credit

Place the two unchanged files in an external directory D. The
[reader](marks.py) continues the mask from
[#3389](https://github.com/weals-theater/whales2human/blob/6f4e4846ae775da82ee669d298b3885e25ed6671/experiments/ray-curvature/plan.md)
and verifies both SHA-256 digests. Confirm them before the separate
audit as well. All views of sw090a/b on 31 March 2015 are spent,
including overlapping S01 copies. There is no independent date.

* **s19a.csv** — Dominica Sperm Whale Project field recordings,
  Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026),
  [S19A](../../SOURCES.md#s19a-retagged-deployment).
  Save the [retagged CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  under this shorter name. Separate data terms unclear. Link only.
* **pairs.csv** — @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
  [pair catalogue at 986269c](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv)
  derived from the same observations. Use the full LF file. Link only.

## Commands

Use Python 3.12.16 and NumPy 2.3.5, assertions on. Run from the
repository root with D set to the folder above. No downloads.

```bash
set -eo pipefail
E=experiments/clock-free-ray
for name in synthetic speed align series audit
do
  python3 -IB "$E/$name.py" "$D" | diff -u "$E/$name.txt" -
done
```

Expect no differences. The reference run takes several minutes.
The masks determine which marks enter. We then forget the links,
sort each tag on its own and use A as time reference. In all
outputs q converts B readings to A units. The relative rate of a
clock displaying B per physical A tick is 1/q. The plan uses the
same positive range in either direction. We add no offset to
increments. The clock and the motions can differ between excerpts.

## Reading the calculations

* [Sharp limits](speed.txt) use [rectangular updates](speed.py).
  After one omission at index d, retained ranks r,s with r < s
  have three possible elapsed times according to d ≤ r, r < d ≤ s
  or d > s. One constraint on two ranks therefore covers at most
  nine rectangles in the square of omission choices. Rank all
  possible exact ratios, take integer range maxima, then retrieve
  their fractions. Compare every cell and the uncut lists. The
  printed rank pairs refer to positions **after** deletion, starting
  at zero. A mark is (file line, zero-based click). Speeds are
  rounded only for display. The independent [audit](audit.txt)
  lists all ties. Both limit calculations allow abrupt changes in
  velocity and arbitrary ranges.
* [Alignment](align.py) tries omissions k = 0 through 12 on both
  sides. With h+1 pairs, state (i,j) ends at original ranks h+i,
  h+j. Both counters lie in [0,k] and can only increase. Intersect
  the new adjacent constraint with each incoming interval of rates.
  Merge overlapping or touching intervals in a state. An empty
  layer proves exclusion. Starting at every surviving final state,
  trace back the paths, splitting the rate domain as needed and
  checking **all** nonadjacent increments. Count each call of the
  backward routine as one explicit branch, including a rejected
  suffix, resetting the cap for each k. The [steps](align.txt)
  list each failure then the branch count to the first witness.
  Every failed budget here already fails the adjacent test.
  Every accepted path has explicit strictly ordered contacts.
* [Series](series.py) repeats the primary test on the frozen
  mask after each linked row deletion. The [costs](series.txt)
  are capped at one. Removing a row never restores rejected marks.
  The [second implementation](audit.py) branches on rank offsets
  in a different order, uses a separate time reader and constructs
  contacts on the opposite envelope, even at the sharp speeds.
* [Synthetic controls](synthetic.py) compare exhaustive subsequences
  and the alignment search, with arbitrary origins, interchanged
  instruments and inverse rates. [Results](synthetic.txt) include
  200 genuine three-body constructions with and without asymmetric
  gaps, plus unrelated lists and two interleaved offsets. No
  disagreement remained. In an initial hand test I expected a
  stationary pair of 700- and 300-tick trains at q=1 to permit only
  a singleton. Nine marks allow two contacts 2,100 ticks apart.
  I corrected that expectation. Also, two identical boxes with
  positive width admit a strict solution along the diagonal, but
  the lower envelope can touch both at the same corner. The code
  flags such unresolved ties instead of counting them as exclusions.
  All 400 random cases and all field lists have disjoint boxes.
  The hand tests include this limitation and exact slope boundaries.

The synthetic controls validate the calculation on stated inputs.
They do not estimate detection probability for a second caller.
