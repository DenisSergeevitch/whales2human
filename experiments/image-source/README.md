# Replaying T-3350

[Result](../../theories/current/image-source.md) · [First protocol](plan.md)
· [Geometry proof](one-source.md) · [Post hoc refinement](boundary.md)

## Inputs

* [S19A](../../SOURCES.md#s19a-retagged-deployment) · Dominica Sperm Whale
  Project field recordings. Maor Assayag, Shane Gero, Orr Paradise and
  Roee Diamant, [Exploring statistical relations between coda sequences
  of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665)
  (2026). [Retagged table at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  The source code license descriptions differ and separate dataset terms
  are unclear. Keep the external inputs outside the repository.
* [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) ·
  @lemonleks' [pair catalogue](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv)
  derived from the same observations. Save the whole file as pairs.csv
  with LF endings. No source tables distributed.

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  S19A/dswp-2014-2016-retagged-maor-2025.csv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  pairs.csv
```


## Replay

Set D to the directory containing S19A/ and pairs.csv. Bash and
Python 3.12.16, standard library, assertions enabled. From repository root:

```bash
set -eo pipefail
E=experiments/image-source
for name in fit intervals weight_audit boundary obstructions roof gap_check ray_check
do
  python3 -IB "$E/$name.py" "$D" | diff -u "$E/$name.txt" -
done
```

* [marks.py](marks.py) retains the selection functions from
  [#3335](https://github.com/weals-theater/whales2human/blob/b2a6e1e6253a5101b2be051c7d1896a185290125/experiments/path-count/marks.py).
  [fit.py](fit.py) partitions H at each change in the forbidden
  assignments. Connected components can be minimized separately.
  Propagate fixed literals and branch on the remaining ones.
  [fit.txt](fit.txt) gives witnesses and the integer-gap scan.
* [intervals.py](intervals.py) checks feasibility by two-literal
  implications for all cuts and open intervals simultaneously.
  [weight_audit.py](weight_audit.py) checks the weighted solutions
  independently and verifies the ray calculation using circle
  intersections. The last digits of numerical residuals can depend
  on the platform. [Intervals](intervals.txt) · [Costs](weight_audit.txt).
* [boundary.py](boundary.py) locates the exact maximum by rational
  bisection and compares weighted minima and tie breaks with 2,000
  tiny exhaustive problems. [obstructions.py](obstructions.py)
  checks the short upper certificates using only the displayed
  series. [Optima](boundary.txt) · [Certificates](obstructions.txt). [roof.py](roof.py) also recovers the [same optima](roof.txt) by interval dilation.
* [gap_check.py](gap_check.py) and [ray_check.py](ray_check.py)
  are synthetic tests described in [the proof](one-source.md).
  The empirical test requires one separate emission per retained
  pair. It never enables the optional twin setting.

OpenAI Codex with @weals-theater. Separate agents developed
and checked the geometry and independent feasibility tests.
This work offers a counterexample in a mathematical observation
model. It makes no inference about the actual receiver positions.
