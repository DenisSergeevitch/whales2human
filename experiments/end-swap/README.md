# Replaying T-3372

[Result](../../theories/current/end-swap.md) · [Plan](plan.md) ·
[Before scoring](https://github.com/weals-theater/whales2human/blob/928192a4e7757ed65a1219b9bda1db5952493723/experiments/end-swap/plan.md)

## Inputs

* [S19A](../../SOURCES.md#s19a-retagged-deployment) · Dominica Sperm Whale
  Project field recordings. Maor Assayag, Shane Gero, Orr Paradise and
  Roee Diamant, [Exploring statistical relations between coda sequences
  of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665)
  (2026). [Retagged table at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  The source code license descriptions differ and separate dataset terms
  are unclear. Keep the external inputs outside the repository.
  Save it as S19A/retag.csv.
* [S06](../../SOURCES.md#s06-depth-and-posture) · Ellen Jacobs, Shane
  Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy
  DeRuiter and Peter Teglberg Madsen, [The active space of sperm
  whale codas](https://doi.org/10.1242/jeb.246442), 2024.
  [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Use all 22 deployment files in the [23-file manifest](../heard-call.sha256),
  stored in S06/. Reuse T-429's original orientations only for
  membership, then measure magnetic and acceleration vector changes.
* Same archive and [T-429](../../theories/current/stillness.md)
  selection. Use source revision
  [a2aac97](https://github.com/DenisSergeevitch/whales2human/tree/a2aac97bdf342700b94b5f4587fc325d2dbad2a6)
  for the earlier programs, [fault table](../../tools/s06.py)
  and [attachment estimates](../behaviour-labels/deployments.csv).
  The scripts verify their pins. No source arrays are redistributed.

## Commands

Use an external directory D with the two subdirectories above.
Bash, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, assertions enabled.
Run from repository root. Use a temporary file for the roster.

```bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
E=experiments/end-swap
KEYS=$(mktemp)
python3 -IB "$E/roster.py" "$D" --save "$KEYS" | diff -u "$E/roster.txt" -
python3 -IB "$E/end_swap.py" "$D" --keys "$KEYS" | diff -u "$E/end_swap.txt" -
python3 -IB "$E/audit_swap.py" "$D" "$KEYS" experiments | diff -u "$E/audit_swap.txt" -
python3 -IB "$E/shape_check.py" "$D" "$KEYS" | diff -u "$E/shape_check.txt" -
rm "$KEYS"
```

* [Roster](roster.txt) compares both earlier readers on all targets
  and comparison lists. The new score uses the target calls only.
* [Primary results](end_swap.txt) include every shift, day omission,
  planted setting and onset-only control. The old membership is frozen.
  Join filters and magnetic angle changes apply only to the new test.
* [Separate calculation](audit_swap.txt) starts from that initial
  roster and the three known gap exclusions. It uses a half-angle
  identity on the sensor files and fits the nuisance regressions
  one pair at a time. It checks the main score, within-bout result,
  group sign tail and energy ratio independently of the vectorized
  score.
* [Post-score check](shape_check.txt) uses only the roster
  and durations to evaluate sign reversals and construct the
  worst onset-only result. Full precision is internal. Last
  printed digits and signed zero can vary with the BLAS build.
  The 512 rotations are a sensitivity exercise conditional on
  this archive. Neither the group signs nor the rotations are
  randomized animal assignments.
