# Replaying T-3361

[Result](../../theories/current/free-echo.md) · [Plan](plan.md)
· [Frozen version](https://github.com/weals-theater/whales2human/blob/52ed820eef370cc3e4ed9c0a96b40c419d169783/experiments/free-echo/plan.md)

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
  The summaries convert pressure depths into upper bounds at selected
  arrivals. No angles, animal identities or source arrays included.

```text
3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371  S06/sw15_090aprh10.mat
277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8  S06/sw15_090bprh10.mat
```

## Replay

Set D to the directory containing the four files in that layout.
Bash, Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0, assertions on.
Run from the repository root.

```bash
set -eo pipefail
E=experiments/free-echo
python3 -IB "$E/free.py" "$D" | diff -u "$E/free.txt" -
python3 -IB "$E/check.py" | diff -u "$E/check.txt" -
```

[Inputs](inputs.py) and [mark extraction](marks.py) use #3360.
[Calculation](free.py) · [Expected output](free.txt). The two
bits of a mark indicate reflection at A and B respectively. For
each of 16 ordered state pairs, try each sign of the emission
increment. A zero solution can remain available above any
spacing floor in the copy model. Otherwise, for an intersection
to exist, **every** lower end must be at most **every** upper
end and both uppers must be nonnegative. Clear the two positive
denominators. All comparisons take the form a ≤ √b + √c.
If a>0 and a²>b+c, test (a²−b−c)² ≤ 4bc. This includes exact
ties. No cap is represented by an infinite radical only on the
appropriate side of a change of ray.

Floor the smaller admissible upper at nanosecond precision,
clipping to 200,001,000 ns, one grid step beyond the search.
Unrestricted edges can be omitted. Propagate domains and branch
until solved. Verify each returned assignment on the full
constraint list. Matchings are exhaustive with memoization, a
self-edge uses its own series once. “Common” in the output
refers to ray choices only.

[Tests](check.py) · [Expected output](check.txt). Include exact
boundaries and copies, exhaustive small problems and synthetic
straight-line trajectories in three dimensions. In simulation
each arrival solves the propagation equation to a moving receiver,
with a separate random clock offset per tag and injected mark
errors. The simulator checks that known assignments survive even
when arrival order changes. A separate Codex worker checked
3,001,200 clipped state limits on the original inputs (37,515
comparisons × 16 states × 5 conditions). This was a technical
cross-check of these same data.
