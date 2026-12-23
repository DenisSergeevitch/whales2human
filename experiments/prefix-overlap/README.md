# Reproduce T-1626 · Two forecasts share one close pair

[Result](../../theories/failed/prefix-overlap.md) · [First plan](plan.md) ·
[Recorder and coverage appendix](coverage.md) · [PR #1626](https://github.com/DenisSergeevitch/whales2human/pull/1626)

## One table, standard library

Run at the repository root with Python 3.11 or later, tested on 3.12.14.
Keep inputs outside Git. Follow [Start with one file](../README.md#start-with-one-file)
or use the pinned [S01 dialogue table](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv).
The programs check the digest and print results to standard output.
They do not download data, change input files or need a local forecast export.

```sh
D="$HOME/whales2human-inputs"
C=experiments/prefix-overlap
F="$D/S01/sperm-whale-dialogues.csv"
python3.12 -IB experiments/check_inputs.py "$D" S01/sperm-whale-dialogues.csv
python3.12 -ISB "$C/audit.py" "$F"
python3.12 -ISB "$C/check.py" "$F"
```

| Check | Expected result on the six later dates |
|---|---|
| Original | 133 returns, 19 misses, 3 changes from P, gain .019921121, 6/6 |
| Omit flagged rows | 127 returns, 18 misses, 2 changes, .018768098, 5/6 |
| Baseline on flagged rows | 133 returns, 19 misses, 2 changes, .018066529, 5/6 |
| Only P–A, only A–B | 130 each, 5/6 and 6/6 respectively |
| Two distinct matches on one edge by B2 | Only 3017 omitted, 6/6 |
| First three marks only, B up to B2 | No flags, 6/6 |
| Swap 091b for 091a, then screen | 127 returns, .019495317, 6/6 |

The April rows are per-date checks. On sw091b, 2824 alone breaks
.005 for each rule among the 37 single omissions (P −.001752,
P+A .002755). Omitting 2823 alone gives .008114 and .008200.
Requiring two matches excludes neither. On sw091a the one-match
screen leaves 35 with .004751 and .005192. The two programs
check these comparisons independently of the article table.

**Inputs and eligibility.** [S01](../../SOURCES.md#s01-dominica-dialogues)
by Sharma et al. (2024), fieldwork and original annotation by the Dominica
Sperm Whale Project, with Project CETI. SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
The release lists no separate licence for the GitHub table. We provide
source locators and derived results only.

Use [#1383's exact views and dates](../shape-risk/README.md#which-records-count)
and [#88's exclusions](../../theories/failed/third-click.md#coverage-and-limits).
Each view uses all available REC sections on its tag. The program prints
starts, clicks, sections, scored and missing follow-up counts per tag.
All 509 earlier and 177 later eligible decisions have an annotated B3 in
15–600 ms. The primary 133 use 236 codas among 592 starts. The other
views of 091, 100 and 133 supply 36, 8 and 0 returns. A five-date panel
cannot pass a six-date requirement. Keep simultaneous records in the
same split. Animals may recur. All dates are [already used](../README.md#which-recordings-count).

**Two routes.** [query.py](query.py) builds triples with SQL window
functions, reconstructs arrivals as integer 100 ns ticks and computes
the neighbours from scratch. Like [#88](../third-click-plan.md), round
starts and gaps individually to µs for eligibility and distance. Keep
printed precision for the ratio and mark comparison. Condition scoring
on B3 separately from the prefix gates.

For each query, use the 15 closest examples on earlier dates, excluding
its own day. The earlier training search uses equal date weights and the
clipped step from [#1301](../risk-availability/method.md). Sweeping
the active rows in order of deviation gives a quadratic between each
two successive clipping points. The optimum is at a clipped stationary
point or endpoint. This reproduces −25,017 µs and −740277/4162040
before applying [#1305's mismatch condition](../shape-risk/method.md).
The stage, smoothing and risk target remain those in #1383.

[audit.py](audit.py) reports exact-decision scores, the affected row
numbers, leave-one-group-out ranges, all eight episode subsets, all
eight recorder views and the rounding diagnostic. The local shifts
displace one prefix after truncation. They neither introduce future
marks nor rescore shifted forecasts. Counts use each ordered pair of
source rows once. For a start rounded to .1 ms and gaps to .1 µs,
mark *k* has uncertainty at most 50 + 0.05(*k* − 1) µs. Add the two
bounds for a difference. An A–B comparison uses B's own index to
enforce B2. Keep the roster, predictions and labels fixed.

[check.py](check.py) loads the unchanged, digest-checked
[#1383 implementation](../shape-risk/run.py) and separately sweeps
rational arrival times. It compares all 686 triples, 177 later labels
and 531 probabilities, then checks counts and losses at five tolerances
(.1, .5, 1, 2 and 5 ms), five scoring policies and six dates. It also
changes the future B gap, strips later marks, tests boundary equality,
rejects a corrupted Lean input and removes one tail mark in memory.
Both implementations check the same records. Neither is an external
replication. The [#1436 comparison](../../theories/failed/shape-risk.md)
on earlier dates remains unchanged.

## Optional exact certificate

[Bound.lean](Bound.lean) uses Lean 4.33.1 and Std. With that toolchain
on the path, run from the repository root.

```sh
O=$(mktemp -d)
cp experiments/prefix-overlap/Bound.lean "$O/"
(cd "$O" && lean -j1 -o Bound.olean Bound.lean && LEAN_PATH=. leanchecker -v Bound)
```

Expect four axiom reports and a successful kernel replay.
`PrefixAudit.counts` needs no axioms. The others use only standard
Lean axioms (propext, Quot.sound and, for bound and below,
Classical.choice). An arbitrary finite list of rational mixtures has
a common positive denominator. `bound` allows new weights for every
row, `attain` exhibits the best choice and `below` compares with
1/200. The normalized 35-row table is checked against the data by
Python. Lean does not parse the CSV or certify a caller assignment.
