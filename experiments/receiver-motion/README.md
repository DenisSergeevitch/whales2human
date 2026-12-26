# Replaying T-3371

[Result](../../theories/current/receiver-motion.md) · [Plan](plan.md)
· [Frozen version](https://github.com/weals-theater/whales2human/blob/7ac7fdf7e464e5b2c92471ebdc9ae4843d102553/experiments/receiver-motion/plan.md)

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


* [S06](../../SOURCES.md#s06-depth-and-posture) · Ellen Jacobs, Shane Gero,
  Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter
  and Peter Teglberg Madsen, [The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442)
  (2024). [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Place the two 10 Hz records below under S06/. Use only p and fs.
  The summaries convert pressure depths into piecewise linear trajectories. No angles, animal identities or source arrays included.

```text
3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371  S06/sw15_090aprh10.mat
277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8  S06/sw15_090bprh10.mat
```


## Check the geometry

[Encoding, search and proof](method.md) · [Witness files](witnesses.sha256)
· [Eight runs](results.txt) · [Synthetic tests](tests.txt)
· [Separate fixed-depth replay](audit.txt)

Use an absolute path D with those inputs. Bash, Python 3.12.16,
NumPy 2.3.5, SciPy 1.17.0, assertions enabled. From repository root

```bash
set -eo pipefail
cd experiments/receiver-motion
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c witnesses.sha256
python3 -B verify.py "$D" *.json | diff -u results.txt -
python3 -B test_motion.py | diff -u tests.txt -
python3 -IB audit.py "$D" | diff -u audit.txt -
```

The two readers and certificates were written separately.
[verify.py](verify.py) checks all eight witnesses, including free
pressure adjustments. [audit.py](audit.py) extracts matches again
with the #3335 reader and checks the four nearest-mm solutions
in nanometres. It uses more bisections, so its printed upper
bounds can be marginally tighter. The additional diagnostic of
the largest change in velocity was prompted by the fitted knots.
It changes no acceptance condition.

The JSON files encode candidate motion and ray assignments,
not measurements of locations. The optional search command in
[method.md](method.md) uses the same versions and a fresh
output directory. Never use output of the search as evidence
without the separate exact checks. Other solver builds can
select different feasible examples.
