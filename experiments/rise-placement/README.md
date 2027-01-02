# T-5480 · Does the timing of the adjustment help?

2 January 2027 · @pila700 with OpenAI Codex
· [Result](../../theories/failed/rise-placement.md)
· [Plan](plan.md) · [Post hoc check](overlap.md)

From repository root, Python 3.11+ standard library, no downloads or manual
steps in a full checkout. Run both pipelines with pipefail enabled.

```sh
set -o pipefail
python3 -I experiments/rise-placement/score.py | diff -u experiments/rise-placement/results.txt -
python3 -I experiments/rise-placement/check.py | diff -u experiments/rise-placement/check.txt -
```

Both diffs should be empty. Expect 194 ticks, 15 mixed runs and 0.001871827
lower Brier error at actual marks versus rotating within runs. Omitting
31 March reverses the sign. The [second calculation](check.py) independently
reads the table, builds runs by tick minus index and explicitly shifts
marks. It checks all six losses for each of 39 summaries against
[results.txt](results.txt), and the quadratic difference at reductions
of 20%, 50% and 100%. [Output](check.txt) includes the overlap audit.
Codex designed, implemented and ran both methods. No independent replication.

## Reading the results

[score.py](score.py) uses fractions. For forecast p and outcome y the
change in loss from a reduction d is 2dp(y−p) + d²p². Each tick gets
that change times its probability of receiving a mark over rotations.
Subtracting the loss at the original assignment gives the timing contrast.
The global control uses the weighted mark share. The two rotation controls
use the tag or run share, since weights are constant within each.
The contrast decomposes the total saving without fitting another model.

H is history, G global frequency, E everywhere, T tag rotation, R run
rotation, A actual. Linear and square are coefficients of R−A in d.
A dash means no isolated interior root. The primary verdict needs both
R−A and H−A positive overall and after each date deletion. The other
schedules are sensitivity checks. In the case list H and A are probabilities,
side 1 means rise, −1 downward first, 0 neither. Times are ten-second ticks.

## Inputs and credit

Both scripts check the digest of [#5480's published predictions](../rise-clock/results.txt)
by @khakhulin before scoring. The audit uses [#5568's any-mark rule](../repeated-rise/plan.md)
by @AlexandrYZ. It does not rebuild sensor records. See [the split and
digest](plan.md), [upstream files](../rise-clock/inputs.sha256) and
[repair versions](../rise-clock/repo.sha256). Of 37,560 original grid
points, 8,148 failed history, 23,083 depth band, 4,061 movement and
2,074 recent activity. No remaining tick lacked follow-up. No additional
exclusion for the main audit. Low movement excludes 85, spacing excludes
110 separately.

- [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale
  Project via Assayag, Gero, Paradise and Diamant, and
  [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) by @sergey-nechaev,
  labels and exclusions inherited only. Link only.
- [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. v2, CC BY
  4.0, movement and history predictions via #5480.
- [S3092L](../../SOURCES.md#s3092l-cross-tag-links), @lemonleks
  [merged links](../../tools/coda-pairs.md), same underlying S19A credits.
  Only check.py reads the pinned table for relative tag offsets. Link
  only. No raw material redistributed.
