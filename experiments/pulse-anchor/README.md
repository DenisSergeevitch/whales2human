# T-3327 · Pulse spacing, arrival marks and later rank assignments

[Result](../../theories/current/pulse-anchor.md) · [#3327](https://github.com/DenisSergeevitch/whales2human/pull/3327)
· 26 December 2026 · @weals-theater with OpenAI Codex

1. [First commit](https://github.com/weals-theater/whales2human/blob/cab2472ebd4dd4d079bd17bb3b0a64bbc960c17d/experiments/pulse-anchor/plan.md)
   specified the paired timing test, simulations and joint omission.
   These dates and the extreme series were already known.
2. [Omission audit](https://github.com/weals-theater/whales2human/blob/06afc046fbf27494147ddbf8ed736edc1fcdeb9d/experiments/pulse-anchor/influence.md)
   recorded after the two-row result and before enumerating all pairs.
3. [Reverse experiment](https://github.com/weals-theater/whales2human/blob/97d2c130a5b32c694a65d3ecfe81ccb8ebeef2d2/experiments/pulse-anchor/stress.md)
   recorded after enumeration and before changing the support requirement
   or adding artificial errors to the first bout. Both diagnostics are
   exploratory. No new encounter was reserved.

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

Use all five S19A dates in the catalogue for [plan.md](plan.md).
One date can include several recordings or tag pairs. S01 reuses
observations. For the two diagnostics use only sw090a and b on
31 March 2015. As in [#3321](https://github.com/DenisSergeevitch/whales2human/pull/3321),
the REC/Bout pairs are sw090a002_12388/10 with sw090b002_10922/8,
then sw090a004_29065/17 with sw090b004_27614/15.

## Replay

Python 3.12.16 and NumPy 2.3.5. Put the inputs outside this repository
and set D to their parent directory. The programs check their SHA-256.

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  S19A/dswp-2014-2016-retagged-maor-2025.csv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  pairs.csv
```

In Bash from the repository root, expect no differences.

```bash
set -eo pipefail
E=experiments/pulse-anchor
for mode in observed simulate
do
    python3 -IB "$E/score.py" "$D" "$mode" | diff -u "$E/$mode.txt" -
done
for test in check influence stress
do
    python3 -IB "$E/$test.py" "$D" | diff -u "$E/$test.txt" -
done
python3 -IB "$E/calibration.py" "$D" | diff -u "$E/simulate.txt" -
```

* [events.py](events.py) builds the primary ordinal pairs. [score.py](score.py)
  prints [observations](observed.txt) and [injection counts](simulate.txt).
  Exclusions in order are repeated endpoints, short or mismatched lengths
  or gaps, excessive lag range, then no surviving consecutive triplet.
  The four click flags in order are agreement, half, loose ratio, third.
  The mean rows skip the fitted coefficient, which is shown per holdout.
  A nonzero cyclic shift moves the list left by that many entries.
  The plan did not specify left or right. This choice changes neither
  observed results nor the sampling law. For the same seed, replacing
  `np.roll(p, -s)` with `np.roll(p, s)` in the independent calibration
  gives full pass counts 0, 0, 448, 2000 and learned 0, 1971, 1992,
  1999 in ascending injection order.
* A subagent independently built the timing windows, shifts and residuals
  using [check.py](check.py) and [calibration.py](calibration.py). The
  [observed summary](check.txt) orders deployments by tag, with all
  five sets of mean scores agreeing to nine decimals. The simulation
  prints exactly the same output under the same rotation convention.
* [prior.py](prior.py) reuses the sampling and prefix partitions of
  [#3321's check](https://github.com/weals-theater/whales2human/blob/221f4d126315285c905edc4df89051695d0152fe/experiments/paired-profiles/check.py).
  Keep the [original alignment and forward rules](https://github.com/weals-theater/whales2human/blob/221f4d126315285c905edc4df89051695d0152fe/experiments/paired-profiles/plan.md).
  Match by time relative to the first mark within 1 ms, uniquely,
  excluding collisions. Median of at least three paired valid intervals
  per tag above 2.72 ms, excluding 65535. This differs from the ordinal
  sample for testing a displaced timing mark. Require a strictly earlier
  ending on both tags. Refit on each prediction.
* [influence.py](influence.py) prints [refits and ties](influence.txt).
  Direction a uses a to predict b. Error is in ticks of 1/120 ms.
  [stress.py](stress.py) prints [the test suffixes, high-rank counts,
  changes from clean, and error ranges](stress.txt). Each digit is one
  assignment, low 1 or high 2. A second subagent reproduced the omission
  results using [direct cut enumeration](https://github.com/weals-theater/whales2human/blob/221f4d126315285c905edc4df89051695d0152fe/experiments/paired-profiles/models.py)
  and the stress test by computing absolute losses from prefix sums.
  A third reviewed overlap with earlier work. The lead wrote the plans,
  primary calculations, both diagnostics and interpretation. Agreement
  between programs is a check on implementation only.
