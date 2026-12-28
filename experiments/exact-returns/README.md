# T-3807 · How often should A–B–A occur when the transitions are fixed?

Performed by: @weals-theater with OpenAI Codex

[Result](../../theories/current/exact-returns.md) · [Original plan](plan.md)
· [Post hoc role control](role-plan.md) · [Post hoc phase control](phase-plan.md)

## Replay

Run at repository root with Python 3.11 or later, standard library
only. Tested on 3.12. No manual decisions. Both inputs stay outside
the checkout and are checked against the [plan](plan.md). Use the
same CSVs as [T-1852](../../theories/current/coda-order-reversibility.md).

```sh
D=$(mktemp -d)
curl -fsSL 'https://raw.githubusercontent.com/Project-CETI/galapagos-spectral-properties/43ee2992c84c54217082df897c6d1fc2e1d39ff3/codasp.galapagos.20260423.csv' -o "$D/S03.csv"
curl -fsSL 'https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv' -o "$D/S19A.csv"
P=experiments/exact-returns
python3 -I "$P/examples.py"
python3 -I "$P/run.py" "$D/S03.csv" "$D/S19A.csv" > "$D/main"
python3 -I "$P/check.py" "$D/S03.csv" > "$D/check"
python3 -I "$P/roles.py" "$D/S03.csv" "$D/S19A.csv" > "$D/roles"
python3 -I "$P/phase.py" "$D/S19A.csv" > "$D/phase"
diff -u "$P/expected.txt" "$D/main"
diff -u "$P/check.txt" "$D/check"
diff -u "$P/roles.txt" "$D/roles"
diff -u "$P/phase.txt" "$D/phase"
```

Expect 600 full or short-block checks, 560 role checks, then four empty
diffs. The direct recount visits 1,455,675 daily paths. The two programs
give the same checksum for the complete Galápagos distribution and the
same upper tail .061002638. The calculations take seconds each. The
programs are separate implementations by the same agent.

[Gašper Beguš, S03](../../SOURCES.md#s03-galapagos-codas), 2023 Galápagos
catalogue, deposited 2026. The Project CETI copy matches the OSF digest.
[Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, S19A](../../SOURCES.md#s19a-retagged-deployment),
Dominica Sperm Whale Project fieldwork, 2014–16, retagged by the authors.
Separate dataset terms unclear. No source rows shared. All results use
the same samples as earlier studies. No timing link between archives.

## Reuse on an ordered series

For a sequence such as 5, 7, 5, 9, 7, let a transition be an ordered pair
of consecutive counts. A return is a triple whose outer counts agree.
Use series with **no equal adjacent symbols**. For each recording, keep
the first symbol and the transition counts. These also fix the last
symbol by conservation of arrivals and departures.

- [trails.py](trails.py) · `histogram(seq)` gives the exact number
  of compatible strings with each possible return count. From the
  current symbol, try each possible next symbol once, remove that
  transition and add a return if the next symbol equals the one before
  the current symbol. A walk getting stuck with edges left contributes
  zero. Memoize by remaining counts and the last two symbols. This can
  be expensive for long series with many distinct transitions.
- `histogram(seq, width=10)` fixes these constraints in successive
  blocks of ten symbols, retaining a short tail. The end of each block
  and start of the next are fixed, so the edge across the boundary
  is fixed too. Keep the penultimate symbol through the join and count
  both kinds of crossing triple, even though they may change.
- `combine` convolves histograms for independent series. All counts and
  decisions use integers or fractions. [check.py](check.py) rereads
  S03 and explicitly walks every allowed path without memoization.
- [contractions.py](contractions.py) · `moments(seq)` gives the number
  of strings, expectation and variance **without enumerating paths**.
  This is how the long Dominica records are checked. [roles.py](roles.py)
  also counts returns under coarser labels, e.g. returning to five
  clicks regardless of who made them. [examples.py](examples.py)
  compares with all short strings in small alphabets.

### What the random order assumes

Write m(x,y) for directed transition counts. With initial symbol fixed,
a first-order chain with time-constant transition probabilities P assigns
the same likelihood to every compatible string, the product of
P(x,y)^m(x,y). Different recordings can have different P. This is a
test on **compressed** strings. It needs no estimate of P. It does assume
that the choice of strings does not further favour some compatible paths
over others. A selective catalogue, local drift, missing calls, or a
screen using uncompressed order can violate this. Conditioning also
removes any real effect already expressed in the transition counts.

### Counting compatible strings

For a directed multigraph G with start s, terminal t and outgoing
degrees d, label the copies of every edge temporarily. Reserve a last
outgoing edge at each vertex except t. In a complete walk these reserved
edges must lead to t, since along any cycle one would have to leave a
vertex after its last exit. Conversely, if the reserved edges lead to t,
put the other outgoing edges in arbitrary order before them. Follow
each queue in order. Balance allows the walk to stop only at t. Any
remaining edges would be balanced. Any remaining nonterminal queue
would still contain its reserved edge, forcing a remaining queue all
the way to t, a contradiction.

The number of choices of reserved edges is the directed matrix tree
count. Delete row and column t of diag(d) − m and take the determinant.
To see why, expand by multilinearity in the remaining rows. Each vertex
x chooses one edge to y, giving a row with +1 at x and −1 at y before
the column removal. A cycle makes the rows dependent. If all paths
lead to t, ordering vertices by distance from t gives a triangular
matrix with diagonal ones. Loops contribute zero. This is the standard
last-exit argument for counting Euler trails.

Multiply the determinant by d(t)! and by (d(x)−1)! for each x other
than t, then divide by the product of m(x,y)! to forget the temporary
labels. Call this number N(G). Ignore isolated vertices after a
contraction except s and t. A disconnected remainder or invalid flow
has zero paths.

### Marking one or two returns

Replace a marked x → y → x by a marked loop at x. Removing those two
edges and adding the loop gives G′. Expanding that loop gives back the
marked occurrence, so its contribution is m′(x,x) N(G′). Sum over
directed x,y and divide by N(G) for the mean K. For different roles
with the same count, contract x → y → z to a marked x → z instead.

For the second factorial moment, count ordered pairs of distinct
marks. Edge-disjoint marks contract to two distinct marked loops,
even when their triples share a vertex. When both loops are at one
vertex use the number of ordered choices without replacement. An
overlap of one edge must be x → y → x → y. Replace it by a marked
x → y and multiply by two for the order of the marks. This exhausts
K(K−1). Add the mean and subtract its square to get the variance.
No independent-triple approximation is involved.

## Output details

[Main](expected.txt) gives counts and possible ranges. Only the original
S03 comparison has a decision. [Role control](roles.txt) uses F for
forward and R for raw reversal followed by collapse and reversal back.
Δ counts dates whose compressed count or role-count string changed.
[Phase comparison](phase.txt) reports how many segments vary, observed
returns K and triples L, and E(K)/E(L) across placements. The upper
tail and smallest possible upper tail are conditional on L > 0.
[phase.py](phase.py) combines the joint integer counts of (K,L) across
segments. Comparing K alone would reward placements with more triples.
The same-segment transition means were added **after** the phase scores.
