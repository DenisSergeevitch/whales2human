# T-4041 · Bounding regression under uncertain duplicates

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Results](../../theories/current/ambiguous-links.md) · [Plan](plan.md) ·
[Refinement plan after the first bounds](refinement-plan.md)

Codex rebuilt the samples from the text of the
[original analysis](../opening-tempo-within-whale/plan.md)
and [#4027](https://github.com/DenisSergeevitch/whales2human/pull/4027),
derived the enclosures and checked them with a direct calculation.
The [source reader](archive.py) is shared by the fit and the check.
No program from #4027 is needed.

## Replay

Use Python 3.12 with the standard library from the project root.
Save the two unchanged source files outside the repository. Replace
the paths in these commands. [Hashes](plan.md#data-and-reference-calculation)
are checked automatically. No manual row selection or random draws.

* [S01](../../SOURCES.md#s01-dominica-dialogues) ·
  [DominicaCodas.csv at 7228c8e](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv).
  Gero and the Dominica Sperm Whale Project collected and originally
  annotated the data. Sharma, Gero and the team curated the archive
  for [Sharma et al. (2024)](https://doi.org/10.1038/s41467-024-47221-8).
* [S19A](../../SOURCES.md#s19a-retagged-deployment) ·
  [retagged CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  DSWP fieldwork, [Assayag, Gero, Paradise and Diamant (2026)](https://doi.org/10.1080/09524622.2026.2684665).
  Both sources are linked only. No separate dataset license assumed.
* [Published link list](../../tools/coda-pairs.csv) by @lemonleks,
  [#3074](../../tools/coda-pairs.md), checked into this project.
  Its matches use time and may be imperfect. We allow all subsets
  of the specified endpoints, with no probability attached to a link.

```sh
python3 -I -B experiments/ambiguous-links/audit.py /path/to/DominicaCodas.csv /path/to/dswp-2014-2016-retagged-maor-2025.csv
python3 -I -B experiments/ambiguous-links/search.py /path/to/dswp-2014-2016-retagged-maor-2025.csv
python3 -I -B experiments/ambiguous-links/refine.py /path/to/dswp-2014-2016-retagged-maor-2025.csv
python3 -I -B experiments/ambiguous-links/check.py /path/to/DominicaCodas.csv /path/to/dswp-2014-2016-retagged-maor-2025.csv
```

| Output | What to check |
| --- | --- |
| [audit.txt](audit.txt) | Per-date mandatory and possible counts, slopes and gains. Main lower gains +0.040736 and +0.061365. |
| [search.txt](search.txt) | The two one-pass searches give +0.053951 and +0.055018 on the larger S19A set. |
| [refine.txt](refine.txt) | Joint training means raise the larger S19A lower bound to +0.016076. |
| [check.txt](check.txt) | Both reference scores and all 1,024 archive masks and 320 synthetic masks pass. |

The checks on archive masks vary the first eight optional lines in
each set while keeping the rest. The proof covers all selections.
Inputs are rounded log coordinates at 12 decimal places. Bounds use
rational arithmetic from those coordinates. Interval endpoints are
printed outward. The witness search uses floating point to choose
subsets and checks its finalists exactly.

## Proof

### An interval for every fitted slope

For retained rows in a cell let z = (x,y) be log opening and closing
gaps as defined in the [plan](plan.md). Write M for the sum, over
cells, of within-cell centered outer products. Adding one row z to
n existing rows in a cell of mean μ adds

```
n/(n+1) (z−μ)(z−μ)ᵀ
```

to M, by expanding the new mean. A first row adds zero. Thus with
M0 for mandatory rows and M1 for all possible rows we have
0 ≤ M−M0 ≤ D = M1−M0 in positive semidefinite order. The order
holds even though both means change.

Assume the fixed spread M0xx exceeds the regression floor. To
certify β ≥ b, test Mxy−b Mxx ≥ 0. Write this as tr(BM), with
Bxx = −b, Bxy = Byx = 1/2, Byy = 0. Every addition in the
matrix interval has form D^(1/2) P D^(1/2), 0 ≤ P ≤ I. To see
this, the null space of D is also in the null space of the
addition. Invert the square root on the range of D only.

In the eigenbasis of C = D^(1/2) B D^(1/2) only diagonal entries
of P enter tr(CP), and each lies between zero and one. Projections
onto the negative or positive eigenspace give the extrema. Since
tr(C) = w = Dxy−b Dxx and det(C) = −det(D)/4, the smaller
eigenvalue is nonpositive, the larger nonnegative. They are

```
(w ± sqrt(w²+det(D)))/2.
```

Hence the lower test is exactly L ≥ 0 and L² ≥ w² + det(D) for
L = 2(M0xy−b M0xx)+w. Replace y by −y for an upper test.
[enclose.py](enclose.py) searches an outward grid of .0001.
If M0 = M1 the ratio is exact. If even M1xx is below or at the
floor the slope is zero. When selections could cross the floor,
Cauchy–Schwarz bounds the slope magnitude by the square root of
M1yy divided by the floor, with the division inside the root.

This solves the relaxed matrix interval. Its optimizer may not
be any actual selection. Apply the same proof to each training
set after removing the target date.

### Carry the bound through changes in eligibility

Each possible training cell mean is a mean of mandatory rows plus
some optional rows. At a fixed optional count the smallest and
largest means take those rows in increasing and decreasing order
respectively. Evaluate every possible count with at least two
training rows. First do this separately for x and y.

For a held row define a = y−ȳ and v = β(x−x̄). The cell-mean
prediction has absolute error |a| and the regression has |a−v|.
For fixed v the gain |a|−|a−v| is monotone in a, in either
direction depending on the sign of v. Its extrema use the endpoints
of the a interval. For each endpoint it is concave in v, with a
peak at v = a if available. This gives bounds on each held row.

A mandatory test row needs both a fixed row and at least two fixed
training rows in its cell. At fewer than two possible training rows
it is never scored. Everything else may be optional. Apply the same
sorted-mean rule first to row bounds within date, then to dates.
Require at least one contributor at each stage. A date with any
mandatory score must contribute. Each real set of rows yields a
selection covered by this calculation. Allowing different selections
across cells and dates can only widen the bounds. All four archive
tests have mandatory dates.

### A better lower bound when both means use the same calls

The [second calculation](refine.py) uses a property of the loss.
At each fixed training set the gain is concave in β. Its minimum
over the training slope interval is therefore at an endpoint b.
For each such b,

```
|a| − |a−v| = min over s = ±1 of |a| − s(a−v)
             ≥ min over s = ±1 of max over t of (t−s)a + sv
```

for t in {−1,−7/8,…,1}. Each form on the right equals
z−mean(z) with z = (t−s)y + sbx. Subtract the largest possible
training mean of z, using the same ordered-prefix calculation.
This lower bound holds simultaneously for each t, so maximize
it over t before minimizing over s and b. Take the stronger of
the two valid lower bounds per row. The same aggregation then
applies. This argument needs no claim that the worst rows can
all occur together.

### A counterexample to using just two policies

In one cell take fixed points (0,0) and (1,1) and optional points
(1,−1) and (−1,−1). The slope is 1 on fixed rows alone and 5/11
with all rows. Adding just (1,−1) gives **zero**, below both.
[The direct check](check.py) also verifies a real intermediate
choice exceeding both endpoint policies in both samples for
both slope and held-date gain.
