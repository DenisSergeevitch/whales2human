# T-3349 · Verifying the maximum counts

[Result](../../theories/current/joint-paths.md) · [Initial protocol](plan.md)
· [Additional window test](window.md)

## Inputs

* [S19A](../../SOURCES.md#s19a-retagged-deployment) · Dominica Sperm Whale
  Project field recordings. Maor Assayag, Shane Gero, Orr Paradise and
  Roee Diamant, [Exploring statistical relations between coda sequences
  of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665)
  (2026). [Retagged table at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  The source code license descriptions differ and separate dataset terms
  are unclear. Keep the external inputs outside the repository.

Use only the S19A file. Its SHA-256 digest should be
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Set D to the directory containing S19A/. Run in Bash with Python
3.12.16 and assertions enabled. Verification uses the standard library.

```bash
set -eo pipefail
E=experiments/joint-paths
for name in single joint prices three tight last part
do
  python3 -B "$E/$name.py" "$D" | diff -u "$E/$name.txt" -
done
```

1. [single.py](single.py) checks the input from #3345 on both masks.
   It exhibits one sorted matching by its omitted positions. In the
   skip band for one more pair, any feasible set is a clique of
   compatible cells. Give each cell the first color not taken by
   any compatible predecessor. Fewer colors than the target prove
   impossibility. [Counts](single.txt).
2. [joint.py](joint.py) checks exact two-path bounds, plus initial
   witnesses for three. [Derivation and optional regeneration](verification.md).
   [Output](joint.txt). [prices.py](prices.py) independently sums a
   second upper certificate by [covering incompatibilities](prices.md).
   It shares the depth filter and uses prices derived from the same
   relaxation. [Second check](prices.txt).
3. [three.py](three.py) sharpens both three-path bounds for the
   first conversation and the second isolated pool. [Extra inequalities](third.md) and
   [output](three.txt). The larger second conversation keeps bounds.
4. [tight.py](tight.py) tests all cells in each measured lag window.
   A recursive certificate is either packed weights as in joint.py
   or a cell index and two children fixing that cell to zero or one.
   Check both. Intersect with the exact two-path upper bound where
   applicable, and with the unrestricted bipartite matching count.
   A narrow-window witness can provide a lower bound for a wider
   window. [Tables](tight.txt). To regenerate bounds.json, run
   `python3 -B tight.py "$D" --build` in a separate copy of this
   directory with SciPy 1.17.0 and NumPy 2.3.5.
5. [last.py](last.py) closes the last gap of 285–286 in the widest
   isolated window with [32 branches](last.txt). A 286-pair solution
   must use B98 and B99, zero-based. If the partner of B98 is A97
   then B99 must use another. Otherwise branch on B98. For the A
   ranges 38–80 and 93–117 every branch gives at most 64. Outside
   these ranges ordinary matching gives at most 221. Thus 285 is
   exact. Numerical searches only propose weights for integer checks.
6. [part.py](part.py) further lowers the unrestricted second
   three-path ceiling to 310. [Block argument](part.md) and
   [integer check](part.txt). The earlier outputs give the bounds
   at each stage of the analysis.
7. [Unrestricted three-path certificates](triple/README.md) close
   the two remaining intervals at 308 and 286. See that page for
   exact commands, a separate reader and exhaustive synthetic tests.

@weals-theater with OpenAI Codex. Separate agents worked on the
integer verification and alternative price proof. The new numbers
come from the same date. Early attempts using unrestricted three-curve
optimization on the second conversation did not certify the maximum.
A solver timeout carries no evidential weight. The later proof
uses the initial plan's provision for stronger exact bounds.
