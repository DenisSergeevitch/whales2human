# T-3373 · Replaying the third-path extension test

[Result](../../theories/current/third-extension.md) · [Frozen plan](plan.md)
· [Exact controls](methods.md) · [Integer proof](proof.md)

## Inputs

Use Python 3.12 with assertions enabled. The checks use only the
standard library. The full run takes several minutes. No network
access is needed after obtaining two inputs outside the public tree.

1. **`F`** is the [S19A CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
   at `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`. Require SHA-256
   `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
   Dominica Sperm Whale Project field recordings. Maor Assayag, Shane
   Gero, Orr Paradise and Roee Diamant, [Exploring statistical relations
   between coda sequences of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665)
   (2026). The [S19A ledger](../../SOURCES.md#s19a-retagged-deployment)
   records conflicting code-license descriptions and unclear separate
   dataset terms. Link only.
2. **`J`** is the [experiments/joint-paths directory](https://github.com/weals-theater/whales2human/tree/722ca1f4b0b74b90498cc76b8e63bf9900640e8e/experiments/joint-paths)
   of @weals-theater's [#3349](https://github.com/DenisSergeevitch/whales2human/pull/3349)
   at `722ca1f4b0b74b90498cc76b8e63bf9900640e8e`. We use its
   `joint.json`, `bounds.json` and `prices.json` with SHA-256
   checks in [marks.py](marks.py) and [bounds.py](bounds.py).
   The new checks read those three JSON files as data.

Both views of both encounters are on sw090a/b, 31 March 2015.
The date overlaps S01 and is fully spent. No held-out encounter.
The [selection](plan.md#prior-exposure-and-scope) uses lines
2092/2377 and 2173/2460 as examples of the two Tag, REC, Bout keys.
It reconstructs all their marks in ticks of 10⁻¹⁶ ms. The first
conversation has 34/34 rows and the second 45/44. Isolation removes
6/4 marks in the first and 16/20 in the second. No row loses
all its marks. No audio, role, pulse shape or wearer's motion enters
this analysis.

## Repeat the checks

First verify the parent maxima. `D` is the parent of a directory
`S19A` containing `F` under the original filename
`dswp-2014-2016-retagged-maor-2025.csv`. Inspect the pinned source
before running it, as for any external code. From the repository root,
with `D`, `F` and `J` set to the paths above, use Bash.

```bash
set -eo pipefail
for name in single joint prices three tight last triple/triple
do
  python3 -B "$J/$name.py" "$D" | diff -u "$J/$name.txt" -
done
python3 -IB "$J/triple/audit.py" "$D" | diff -u "$J/triple/audit.tsv" -
```

The first conversation uses the bound in `three.txt`. In the second,
`triple/triple.txt` and the separate `triple/audit.tsv` close the
earlier intervals. In order of full then isolated lists the exact
two/three counts are 170/171, 163/165, 305/308 and 284/286.
Stop if any parent check fails. The statements about every optimum
depend on these values. The new checks reconfirm the parent lower
witnesses, then use those exact maxima.

```bash
E=experiments/third-extension
python3 -IB "$E/bounds.py" "$F" "$J" | diff -u "$E/bounds.txt" -
python3 -IB "$E/controls.py" "$F" "$J" | diff -u "$E/controls.tsv" -
python3 -IB "$E/audit.py" "$F" "$J" | diff -u "$E/audit.txt" -
{ python3 -IB "$E/test_controls.py" && python3 -IB "$E/test_bounds.py"; } | diff -u "$E/tests.txt" -
```

* [Integer bounds](bounds.txt) cover every assignment. No numerical
  optimizer feeds the replay. The final five counts are the minima and
  maxima at 10, 25, 100, 500 ms and free offset.
* [Controls](controls.tsv) use only the fixed stored assignments.
  [Independent audit](audit.py) recomputes the two primary widths for
  `2173_full`, `joint`. It uses a decimal reader, explicit reflection
  of twelve singletons, a separate injection implementation and
  [interval propagation](test_controls.py) instead of graph search.
  [Columns](audit.txt) give model, width, draws, draws reaching
  three and draws recovering at least two planted pairs under every
  optimal assignment. The final column is zero without plants.
* [Synthetic tests](tests.txt) compare the graph to 1,900 exhaustive
  scores and check injections, tied gaps and skip reasons.
  [Enumeration](test_bounds.py) checks 720 price screens on 120 tiny
  examples. With six marks per side, one optimum extends by only one
  pair while another adds two. With nine, every optimum adds one
  despite a two-pair gain on refitting. Even reassignment of the old
  pairs to different curves fails to retain all seven in that example.

## Reading the controls

The header is followed by 440 data rows and comment lines beginning
with `#`. The [plan](plan.md#fixed-assignments-for-calibration)
fixes which assignments to keep. Widths label the added curve only.
Witness labels `25`, `100` and `500` identify where a saved optimum
came from. Masks repeating an earlier witness are skipped. The first
isolated input has only one stored pattern. Switching its B14 to B13
gives a different optimum, checked separately and excluded from calibration.

* `permute` rearranges labeled gaps and `translate` moves runs.
  `A0` and `B0` are the matched no-injection backgrounds. `A2` and
  `A3` anchor on A, `B2` and `B3` on B. A two-pair plant shares the
  first two pairs of its three-pair control. All 45,056 placements
  succeeded with 2,048 per direction on each of 11 witnesses.
* `R_obs` and `multirow_obs` describe the fixed, unperturbed marks.
  `R_hist` gives simulated maximum length and frequency. `ge_obs`,
  `ge2` and `ge3` give count and fraction meeting the indicated floor.
  `multirow` records whether any feasible triple spans at least two
  annotation rows on both sides. The row test is omitted on injections.
* `min/max_hits` counts how often each minimum/maximum overlap with
  the planted allocation occurs among all maximizers. `all_maxima_ge2`
  counts draws whose minimum reaches two. A dash marks an inapplicable
  entry. Monte Carlo fractions carry 95% Wilson intervals in brackets.
  Exact enumerations have no sampling interval.
* Comments give run mobility, labeled orders, unique arrangements,
  identity fractions and paired `500/inf` count histograms.
  A perturbed assignment can exceed the gain on the real lists.
  The old two-path fit is frozen throughout, even when it would no
  longer be an optimum on those perturbed marks.
