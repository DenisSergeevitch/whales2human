# Replaying T-3360

[Result](../../theories/current/surface-ceiling.md) · [Plan](plan.md)
· [Frozen version](https://github.com/weals-theater/whales2human/blob/0cf6eb53b8ecf6ca5a1e96232c564f7907ab7c0b/experiments/surface-ceiling/plan.md)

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
Bash, Python 3.12.16 with NumPy 2.3.5 and SciPy 1.17.0, assertions on.
From the repository root run

```bash
set -eo pipefail
E=experiments/surface-ceiling
for name in surface check
do
  python3 -IB "$E/$name.py" "$D" | diff -u "$E/$name.txt" -
done
```

[Selection](marks.py) follows #3335. [Calculator](surface.py)
reads all four files. Travel distances use mm, pressure samples
round up from the exact stored floating-point value. Timing uses
integers, D units per ms in the code. Inverting the bound entails
a square root. Round it down **after** scaling by D because the
left side is then integral for every candidate, including equality.
For a fixed direction solve C·H − U·|m−H| ≤ b on either side
of m, keeping the easier order available to each comparison. A
label per series requires a common order of **ray choices** for
every pair of series, even if actual emission order changes.
Implications from all forbidden assignments give feasibility.
This also handles two marks within one series.

[Output](surface.txt) prints caps, floor microseconds and minimal
extra mm. DD and EE denote the same ray type, DE the earlier
indexed mark direct and the other reflected, ED the reverse.
Output ordinals count retained pairs starting at one within each
A line. The maximum matching has a vertex cover of equal size.
An unaffected four-way contradiction short-circuits a deletion
test. Controls use no cap (remove cross-ray bans entirely), or
replace both depths by 300 m.

[Checks](check.py) · [Expected output](check.txt). Compare against
complete binary assignments, simulate known vertical trajectories
with position changes and timing perturbations, check every pressure
window using a second arithmetic expression and test both sides of
9,600 sampled directed limits with rational substitution. Separate
Codex workers also reconstructed the pressure joins from decimal
clocks and checked the threshold table independently before review.
These are computational cross-checks on the same records.
