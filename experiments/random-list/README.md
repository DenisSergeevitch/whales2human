# T-3813 · Recover a count after selective omissions

Performed by: @weals-theater with OpenAI Codex

[Result](../../theories/current/random-list.md) · [First plan](plan.md) ·
[Proof](proof.md) · [Post-score plan](two-pass-plan.md)

## Score a merged block

Use A0, A1 for first-pass marks, B0, B1 for additional marks
selected independently with known probability p. Supply them in
the correct order. Both ends must be in A. Start again at each
fixed block boundary. This estimates the **total** equal edges.
It does not give a bounded proportion. No model for the first
pass, known missing counts or timestamp information is supplied.

```bash
E=experiments/random-list
python3 -IB "$E/design.py" score 1/4 A0 B1 A0
python3 -IB "$E/design.py" score 1/4 A0 A0
python3 -IB "$E/check.py"
```

Expect −3 and 1. With that hidden middle 1 found a quarter of
the time the mean is zero. [Enumeration](check.txt) checks
5,462 binary word and anchor choices through length seven per
rate, summing out choices on empty whole gaps. Checks use exact
rational arithmetic. For a complete-gap audit, use
`inspect(first, restored, p)` in [design.py](design.py).
For example first='00', restored={0:'1'}, p=Fraction(1,4).
Key 0 denotes the gap after the first A mark. The string holds
only the newly recovered interior. Never feed those clustered
recoveries into the independent-event scorer.

## Reproduce the design comparison

Same [S19A](../../SOURCES.md#s19a-retagged-deployment) as
[T-3803](https://github.com/DenisSergeevitch/whales2human/pull/3803).
Dominica Sperm Whale Project field observations, retagged by
Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant,
[2026](https://doi.org/10.1080/09524622.2026.2684665).
Save the [original unmodified CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
outside the repository and set CSV to its path. The digest in
[plan.md](plan.md) is enforced. Separate terms for the annotations
are unclear. Only aggregate results are included. No other files
or unused dates are required. Repeated animals, other tags,
S01 overlaps and the two artificial masks are not new encounters.

Bash, repository root, Linux CPython 3.12, standard library.
Leave assertions enabled. No network access by scripts.

```bash
set -eo pipefail
E=experiments/random-list
python3 -IB "$E/check.py" | diff -u "$E/check.txt" -
python3 -IB "$E/design.py" "$CSV" | diff -u "$E/results.txt" -
for name in forward hybrid mixed
do
  python3 -IB "$E/$name.py" "$CSV" | diff -u "$E/$name.txt" -
done
```

All diffs should be empty. [Main output](results.txt) gives the
number of equal edges before and after masking, the count of
hidden runs of each length (including empty gaps), both variances
and SDs, the ratio of SDs, gap SD divided by original edges and
the largest single-gap share of each variance. Omission codes
refer to the selected tag for each date. A pass on the primary
column requires both limits in the plan. [Forward check](forward.txt)
uses a second CSV reader and propagates the first and second
moments of the streaming state through each sampling decision.
The two event variances at p=1/4 are 22878126989898 and 3750.
Complete-gap variances are 594 and 41982.

[Hybrid output](hybrid.txt) uses exact bisection and gives
upper bounds before display rounding on the ratios with each
date dropped. [Independent polynomial check](mixed.txt) propagates
matrix moments and uses a separate optimizer. Both give pooled
t ≈ 0.68191223, worst variance ratio ≈ 6.87124. The two masks
were already seen when choosing this extension. This is a
sensitivity calculation with artificial omissions. The variance
requires a known benchmark list. It is not a field uncertainty
estimate from a single merge.
