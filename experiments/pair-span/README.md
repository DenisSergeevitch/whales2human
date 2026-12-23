# Retaining both arms of an existing match

[Findings](../../theories/current/pair-span.md) · [first plan](plan.md)
· [coverage addition](witness-plan.md) · [post hoc selection and sensor checks](composition-plan.md)

## Replay

Python 3.12 standard library. Run from this revision's repository root.
No private audio or locations, no additional model fitting. Use the
original [S01 and S19A versions](../../SOURCES.md#s01-dominica-dialogues)
and the [S19A ledger](../../SOURCES.md#s19a-retagged-deployment). Keep
the external CSVs outside the repository. The optional downloads below
use the linked public originals. Inspect the pinned #998 module before
execution. Its digest and the two data digests are checked at runtime.

```sh
set -eu
P=experiments/pair-span
D=$(mktemp -d)
O=$(mktemp -d)
mkdir "$D/S01" "$D/S19A"
G=https://raw.githubusercontent.com
curl -fsSL "$G/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv" -o "$D/S01/sperm-whale-dialogues.csv"
curl -fsSL "$G/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv" -o "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
curl -fsSL "$G/weals-theater/whales2human/7e79c5bcea97039769b9bf6b9cee09488d02a5ad/experiments/closing-support/pairs.py" -o "$D/pairs.py"
curl -fsSL "$G/sliday/whales2human/bde65b8804d73c7b022271f80384abaf8b9737cd/experiments/departure-events.csv" -o "$D/departure-events.csv"
curl -fsSL "$G/DenisSergeevitch/whales2human/9fd51e07215717dc339d3bd649c5a0ab28373ac2/experiments/recipient/windows.csv" -o "$D/windows.csv"
python3 -IB "$P/windows.py" "$D/pairs.py" "$D" "$O"
python3 -IB "$P/contrasts.py" "$D/pairs.py" "$D" "$O"
python3 -IB "$P/clocks.py" "$D/pairs.py" "$D" "$D" "$O"
python3 -IB "$P/check.py" "$D/pairs.py" "$D" "$O"
for name in spans retention floors contrasts clocks rates
do
  diff -u "$P/$name.csv" "$O/$name.csv"
done
```

Expect 3,840 S01 calls, 3,083 on selected views, 349 duplicate
flags and 238 without unique role agreement. Seven early dates
yield 88 openings and 59 alarms, the six spent late dates ten and
six. Only four earlier dates have any edge. Keep all 129 edges before
assignment and the 15 original choices. The source module is
[pairs.py](https://github.com/weals-theater/whales2human/blob/7e79c5bcea97039769b9bf6b9cee09488d02a5ad/experiments/closing-support/pairs.py).
No requalification when a contested view is hidden.

## Clocks and calculations

* [spans.csv](spans.csv) gives row keys (header is row one) and
  seconds. Start at the earlier of the two openings. End after both
  series and both two-second horizons. For the stricter proof column,
  require the first opposite start within each cap, if any, as a
  complete series. Also retain a complete row in each arm's REC ending
  at or after its deadline and starting no earlier than that arm.
  Choose the earliest qualifying end. This extra requirement is
  sufficient for a coverage witness under the old annotation rule,
  not continuous audio. An earlier-starting long series might also
  witness a deadline. Credit and earlier exclusions stay external.
* A width W with setup S admits the whole interval [a,b] if there
  is an integer m such that phi + mW + S ≤ a ≤ b ≤ phi + (m+1)W.
  For uniform phase phi, inclusion probability is
  max(0,W−S−(b−a))/W. A hypothetical instantaneous pair would have
  probability (W−S)/W. Both coordinates are relative to the same
  deployment clock. Only residues of a−S and b can change support.
  Endpoints have zero mass. [windows.py](windows.py) evaluates
  doubled integer midpoints. [contrasts.py](contrasts.py) uses
  a separate modular test for phases just below the right endpoint.
* One common phase means the same numerical offset on all tag
  clocks, not simultaneous whale behavior. For independent phases,
  combine per-date integer histograms by convolution for counts and
  Cartesian product for gains. No random sampling. No independence
  between edges or windows assumed. Inactive dates are absent from
  the average. Never treat the same social group or adjacent pieces
  as new independent replicates.
* [retention.csv](retention.csv) reports expected numbers and
  probabilities of the **count floor alone**. The three switches
  require the same REC, the suspected release cutoff, and the
  extra proof, respectively. The cutoff excludes affected arms at
  or beyond 26,800 s on 061b, 34,230 s on 085a and 30,625 s on 106a,
  from [W02](../dive.py) with its buffer. No flag is available on
  090a. When proof is enabled the witness also must precede the cutoff.
  Frozen keeps the old choices intersected with the mask. Rematch
  processes eligible alarms by file row, taking the lowest cost
  compatible peer, ties by peer row. The maximum counts each row
  once across both roles. For a selected vertex try skipping it
  and every way of matching it, recursively removing both endpoints.
* [floors.csv](floors.csv) minimizes window length for ten disjoint
  pairs on at least three dates. A separate optimally located piece
  per pair is a relaxation. For one per tag, slide its start forward
  to the first retained row. Optimal length is a difference between
  right and left endpoints on that clock. Search the ordered endpoint
  differences by monotonicity. [check.py](check.py) verifies the
  witnesses and counts distinct rows in every possible shorter
  placement at one tick below the optimum. Each pair consumes two
  rows. With the local restriction take this bound inside each REC.
* [contrasts.csv](contrasts.csv) recomputes equal-date mean gains in
  milliseconds given support. The two probabilities are unconditional
  over phases. The second requires both support and a point estimate
  strictly above 100 ms. Empty cells mean zero support. Decimals
  are rounded, so 1.0 need not be certainty. Further outputs in O
  give exact fractions for counts, tag-level summaries and edge
  frequencies. Independent event sweeps with binary integer matching
  checked all 144 count rows, 192 contrast rows and 387 edge rows.
* [clocks.py](clocks.py) uses [S94](../../SOURCES.md#s94-departure-keys)
  only for tag, date and sample. On the seven 10 Hz W02 views
  [#94](https://github.com/sliday/whales2human/blob/bde65b8804d73c7b022271f80384abaf8b9737cd/experiments/departure.py)
  requires sample + 3000 inside the pressure file. Take max(sample)/10
  plus 300 s on each. On later views take the largest exclusive
  [#2 window](../recipient/windows.csv) endpoint, never another
  suffix and never the sum of endpoints. Use zero as a trivial
  lower bound when absent. The [clock inventory](clocks.csv) and
  [omissions](rates.csv) use gross sensor-file seconds. The two
  fraction columns divide fixed pairs by a reference count rate
  and then by the lower bound on hours. They are compatibility
  calculations, not observed annotation fractions.
