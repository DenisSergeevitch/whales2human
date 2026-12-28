# T-3321 · Predict one tag's median IPI from the other

[Results](../../theories/current/paired-profiles.md) · [#3321](https://github.com/DenisSergeevitch/whales2human/pull/3321)
· 26 December 2026 · @weals-theater with OpenAI Codex

[First commit](https://github.com/weals-theater/whales2human/blob/d1b185c196901b3f5866f8476affd277b21cac1a/experiments/paired-profiles/plan.md)
after [#3302](https://github.com/DenisSergeevitch/whales2human/pull/3302),
before these prediction scores. The timing links and observed pulse
values had been studied. One reused date, no holdout encounter. The
lead agent wrote the protocol, enumeration, scoring and tests. Three
subagents checked previous work, suggested safeguards and independently
implemented the replay from the inputs using dynamic programming.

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

Only sw090a/b on 31 March 2015. Group by Tag, REC, Bout as in #3302.
S01 overlaps this date. Do not count recordings on different tags or
reannotations as independent encounters.

| REC | Bout | Rows | Matched series | Matched clicks | Enough valid IPI | Forward |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| sw090a002_12388 | 10 | 34 | 34 | 156 | 33 | 22 |
| sw090b002_10922 | 8 | 34 | same | same | same | same |
| sw090a004_29065 | 17 | 45 | 42 | 226 | 31 | 21 |
| sw090b004_27614 | 15 | 44 | same | same | same | same |

The series at line 2085 on a and eleven in the second bout (2166,
2168, 2173, 2178–2182, 2186, 2190, 2192) miss the paired coverage
rule. Even for scored rows we know timing and coverage on both tags
before predicting. No agreement cutoff on the outcome and no data
from the future in forward profile fitting. Direct paths, echoes,
attribution and coverage gaps remain unresolved.

## Replay

Python 3.12.16, standard library. Set D to the directory containing the
two files. Both implementations verify SHA-256 over the exact bytes.

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  S19A/dswp-2014-2016-retagged-maor-2025.csv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  pairs.csv
```

From the repository root run in Bash. Expect no differences.

```bash
set -eo pipefail
E=experiments/paired-profiles
for name in score check verify
do
    python3 -IB "$E/$name.py" "$D" | diff -u "$E/$name.txt" -
done
```

* [views.py](views.py) adapts [#3302's alignment](https://github.com/weals-theater/whales2human/blob/7d46b48b4c5aed122b003bf6d005efe2fb375c4a/experiments/disjoint-clicks/paired.py).
  [models.py](models.py) tries all feasible cuts. [score.py](score.py)
  prints [results](score.txt) in ticks. In each row the first two pairs
  are ranks for two then three profiles. Next are their absolute errors
  then distances to the nearest boundary. In each pair the first entry
  uses a as predictor. Split 0 uses odd marks on a and even on b.
* [check.py](check.py) rereads both tables. It finds optimal partitions
  by growing prefixes rather than listing cut sets. Its [output](check.txt)
  includes the quarter scores, focus rows and deletion ranges. Direction
  a predicts b. Rounding differs by one printed decimal place.
* [verify.py](verify.py) checks the aligned clicks and compares fits,
  ranks, errors and margins for every scored row. It adds 37 ticks to
  nonmissing hidden IPI values in the test series and both sides of
  nonhistorical series, keeping coverage fixed. All 86 forward fits
  must stay unchanged. This is a leakage test, not additional evidence.
  After scoring, the [diagnostics](verify.txt) show which two rows account
  for the most absolute error going a to b with three profiles in the
  second bout, and the fitted upper center and ranks in reverse. No
  scoring rules or observations were changed for that inspection.
