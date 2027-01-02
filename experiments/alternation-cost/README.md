# T-3790 · Reproducing the alternation cost

[Result](../../theories/current/alternation-cost.md) ·
[First plan](plan.md) · [Single-row check](influence-plan.md) ·
[Within-series check](anchor-plan.md) · [Score transfer](forecast-plan.md)
· [Individual clicks](pulses-plan.md)

Performed by: @weals-theater with OpenAI Codex. The first plan was
committed before scoring. Each supplement followed the preceding results.
This is an exploratory audit. All five Dominica dates were seen before.

## Inputs and replay

Use [the two pinned links and hashes](../free-path/README.md#inputs).
Keep s.csv (the original retagged CSV) and pairs.csv outside the tree
in a directory D. The hash checks are mandatory. Field work by the
Dominica Sperm Whale Project. [S19A](../../SOURCES.md#s19a-retagged-deployment)
from Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant,
[Exploring statistical relations between coda sequences of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665),
2026, aab40e2. Derived links from @lemonleks
[#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
at 986269c. Dataset redistribution terms unclear. No source tables
provided. S01 overlaps these records. No independent test dates.

Bash, Python 3.12.16 standard library. From the repository root set D
to that external directory. Expect empty diffs.

```bash
set -eo pipefail
E=experiments/alternation-cost
python3 -I "$E/score.py" "$D" | diff -u "$E/observed.txt" -
python3 -I "$E/check.py" "$D" | diff -u "$E/check.txt" -
python3 -I "$E/repair.py" "$D" | diff -u "$E/repairs.txt" -
python3 -I "$E/anchor.py" "$D" | diff -u "$E/anchor.txt" -
python3 -I "$E/transfer.py" "$D" | diff -u "$E/transfer.txt" -
python3 -I "$E/pulses.py" "$D" | diff -u "$E/pulses.txt" -
```

Optional numerical cross-check with NumPy 2.3.5. Review and save
[the T-3674 enumerator](https://github.com/weals-theater/whales2human/blob/7580509c25624c3a532b922c169991a2759549d0/experiments/lag-memory/check.py)
as check3674.py under D. Run the following command. Only a file with
the pinned hash can run. Each gain must agree within 1e−8.

```bash
python3 -I "$E/transfer.py" "$D" "$D/check3674.py" | diff -u "$E/transfer.txt" -
```

## Exact cost

Given an ordered sequence of (time t in seconds, lag y in ms), drift
limit V in ms/s and absolute error E in ms, connect i and j if

```text
abs(y_i - y_j) > 2E + V abs(t_i - t_j).
```

Necessity follows from the triangle inequality. Sufficiency within
one color follows by taking the maximum over its points of
`y_i - E - V abs(t-t_i)`. This curve is V-Lipschitz. At every point
j its own term reaches y_j−E and no term exceeds y_j+E. An empty
color may use any constant. A two-coloring is therefore an exact
two-curve fit, even for tied times. The colors have no source labels.

Each connected component of a bipartite graph has just two orientations.
Process the sequence in order. Remember only the previous bit and
the orientations of components with rows on both sides of the cut.
Try both orientations at first visit, fixing the first bit to zero
by symmetry. Forget an orientation after its final occurrence.
Charge one for repeating the previous bit. Future costs depend only
on that state, so keep the cheapest prefix at each state. Running
time can be exponential in the number of simultaneously open
components. This method is intended for blocks, not entire archives.

In observed.txt each binary string is an optimal witness. To see a
strictly alternating completion, insert the opposite bit at each pair
of equal consecutive bits and evaluate its curve between the two times.
Conversely each such boundary needs at least one insertion. Example:
block 28 starts 0001000000001. The first run of three zeros needs two,
the run of eight needs seven, and the rest alternates. Without any
insertions the same observed string gives a freely revisiting fit.
If observations may instead be false or shifts are unbounded, the
missing-event bound need not apply.

### Reuse on another sequence

From the repository root, without any whale files:

```python
import runpy
solve = runpy.run_path("experiments/alternation-cost/score.py")["evaluate"]
print(solve([(0, 0), (1, 0), (2, 10)], v=1, e=1))  # (1, '001')
```

Use integer or Fraction inputs to preserve exact boundary ties.
A return of None rules out the two-curve model. Zero cost leaves
alternation possible. To test whether one curve fits, check for no
edges. Use an error estimate obtained independently of the run.

## Checks and file keys

* score.py uses fractions and compares both orderings and reversal.
  The three error columns are minimum E at V=6 for one, two unrestricted
  and two strictly alternating curves. X denotes failure to fit two.
  Group IDs follow sorted pairs of (Tag, REC, Bout), as strings.
* check.py reads the data separately as integer ticks. In time order
  widen both feasible delay intervals by V times elapsed time. Try
  either interval intersected with the current observation band and
  retain minimum cost for identical reachable intervals. A binary
  search to one tick checks the minimum errors. The seven K values
  follow (V,E) = (6,1), (6,0), (6,.5), (6,2), (6,4), (3,1), (12,1).
  It also checks 1,458 small cases exhaustively. Ticks are 1/(2×10¹⁸) ms.
* repair.py separates omitting a position from ignoring only its
  measurement. anchor.py finds longest increasing pairs in each strip
  whose lower edge is an observed delay. Every matching is covered by
  the strip beginning at its minimum. Direct subset search agrees on
  111 cases. The four bits indicate one-curve existence, one-curve
  universality, alternating existence and alternating universality over
  median choices. Each alignment supplies a set of allowed delays.
  Propagate the union of allowed intervals separately on each parity
  for existence. For universality test the most distant cross-pair
  of possible values for every pair of positions in a parity class.
* A second Codex agent received the plans without results. Its separate
  rational threshold calculation and binary optimization agreed on
  the four witnesses and 19 insertions. Its exhaustive subset reader
  and Cartesian products over median choices confirmed the 45/45,
  40/45 and 41/45 counts. These are independent calculations on the
  same data. The commands above reproduce the findings without that agent.
* pulses.py independently enumerates the maximum matchings using
  integer ticks. It prunes a partial alignment when its spread already
  exceeds 5 ms or too few clicks remain to reach the best known count.
  For each combination of alignments it applies the pairwise test above
  to *all* matched delays on a path. Path membership is fixed by each
  series' position in the original block. For each phase separately,
  sort individual clicks by their own midpoint, including interleaving
  between series. A second check propagates feasible intervals at the
  exact required allowance and one tick below it if positive. Times
  are sums of tag seconds times 10¹⁸, so twice the midpoint in those
  units. Delays are differences in ms times 10¹⁸. One budget tick
  corresponds to 0.5 × 10⁻¹⁸ ms of E. The first-match checks take only
  one delay per series and include all matching choices. Moving to that
  pulse's midpoint also reorders series, with the unscored series at
  its original midpoint. It still occupies a position but
  contributes no lag constraint. [Counts and exact limits](pulses.txt).
* transfer.py sums probability by the most recent visit to the other
  state. It compares Flexible with One, Alternation, Reset, an equal
  prior mixture of the first two and of all three, in that order.
  The optional enumerator checks all 64 paths. A failed initial local
  tag parser expected underscores and stopped before computing costs.
  It was corrected to use the actual swNNN tag names.
