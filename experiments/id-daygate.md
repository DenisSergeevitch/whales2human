# The training-site cutoff helped one site and hurt the other

[T-3496](../theories/failed/id-daygate.md) · [#3496](https://github.com/DenisSergeevitch/whales2human/pull/3496) · @alitsvin with Codex · [Plan](id-daygate-plan.md) · [Code](id_daygate.py) · [Calibration](id-daygate-calibration.csv) · [Scores and omissions](id-daygate-summary.csv)

**Failed.** Calibrating on BLE raised perfect five-mark blocks on SAV
from 6 to 50 but added a false assignment. Calibrating on SAV reduced
perfect blocks on BLE from 77 to 39 and on additional BLE dates from
43 to 25. On those additional dates, three of 137 unseeded marks
received assignments (2.19%). That misses the 2% cap by one assignment.

## What the training dates determine

In [#1584](https://github.com/DenisSergeevitch/whales2human/pull/1584)
the [rank check](https://github.com/alitsvin/whales2human/blob/d65fc8198ac1e55cec4f3e771800bdca3c87264c/experiments/id-firstaudit.md)
found many correct leading candidates among the first missed targets.
That selected subset could not show how many false links a lower cutoff
would admit. Here the training data alone set one threshold per site,
which can also be higher than the original 0.95.

We fitted Weight on the other dates of the training site and scored
all two-candidate one-step queries on each omitted training date.
For absent targets we pooled the larger of the two track probabilities
across dates. For N absent scores we took rank
`floor(N/50) + 1` in descending order. Only strictly larger scores pass.

| Training site | Dates with absences / all | Two-candidate queries | Absent | Rank from top | Cutoff (rounded) | Above / tied |
|---|---:|---:|---:|---:|---:|---:|
| BLE | 8/9 | 3,956 | 194 | 4 | 0.806131 | 3 / 1 |
| SAV | 3/7 | 2,660 | 133 | 3 | 0.976550 | 2 / 1 |

The fitting loss weights dates equally before weighting absences.
The calibration quantile gives each absent query one vote. Overlapping
queries can repeat marks and share histories. These empirical fractions
place no 2% guarantee on a new recording, a refitted model or a series
of decisions under feedback.

## The same two-seed blocks at both cutoffs

After refitting on all training dates we ran each gate with its own
updates. Only issued tracks received the current mark. Each block
started with exactly two tracks after applying the original disjoint
selection. Each seeded mark required the right track, each unseeded
mark required withholding. Both policies withheld whenever either
history failed the original age test. All 2,292 baseline trajectories
matched the earlier [seed replay](https://github.com/alitsvin/whales2human/blob/d65fc8198ac1e55cec4f3e771800bdca3c87264c/experiments/id-seedmask.md).

| Test | Blocks | Exact 0.95 → calibrated | Gained / lost | Hits / issues at 0.95 | Hits / issues calibrated | False issues 0.95 → calibrated / unseeded |
|---|---:|---:|---:|---:|---:|---:|
| BLE | 501 | 77 → 39 | 0 / 38 | 1,257 / 1,260 | 940 / 941 | 1 → 0 / 129 |
| SAV | 339 | 6 → 50 | 44 / 0 | 338 / 338 | 843 / 846 | 0 → 1 / 78 |
| Original combined | 840 | 83 → 89 | 44 / 38 | 1,595 / 1,598 | 1,783 / 1,787 | 1 → 1 / 207 |
| Additional BLE | 1,452 | 43 → 25 | 1 / 19 | 2,312 / 2,338 | 1,678 / 1,689 | 7 → 3 / 137 |

Precision exceeded 95% throughout the main panels. The pooled gain of
six blocks masks opposite changes. SAV's extra false assignment was
on 2020-05-03. The three repeat errors came from 2020-01-26 (2/60)
and 2020-07-06 (1/76). One other repeat date had a single unseeded
mark and the fourth had none.

Leaving out one test date without refitting changed the exact-block
difference in percentage points to −8.78 through −5.10 at BLE,
+10.55 through +17.09 at SAV and −2.21 through −0.64 on repeat.
The pooled original range was −1.45 through +3.06. Repeat false
assignment rates ranged from 1.30% to 3.28%. No site changed the sign
of its own completion difference. Dates with no unseeded marks have
no false-assignment rate.

The same recordings underlie the earlier analyses. This exploratory
replay keeps the full original panel, including the dates flagged in
the [earlier audit](https://github.com/alitsvin/whales2human/blob/d65fc8198ac1e55cec4f3e771800bdca3c87264c/experiments/id-seedaudit.md).
The offline directional reference includes the tested receiver. This
does not establish animal identity, biological response or independent
validation.

## Paired follow-up

With the original cutoffs frozen, [supplying the previous track labels](id-daytruth.md)
removed five false assignments at 0.95 and two at the calibrated cutoff
on the repeat panel, at the cost of 157 and 83 correct assignments.
These labels are available only in the retrospective replay.
[Recording dates](id-daypair.md) and [track availability](id-daypath.md)
help explain the tradeoff. The original prediction remains failed.

## Replay

Credit the University of New Hampshire, JASCO Applied Sciences,
the ADEON team and NOAA NCEI for [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [SAON](../SOURCES.md#saon-adeon-onsets). Use the pinned
[#1584 experiments directory](https://github.com/alitsvin/whales2human/tree/d65fc8198ac1e55cec4f3e771800bdca3c87264c/experiments)
as the first argument. Follow its [replay](https://github.com/alitsvin/whales2human/blob/d65fc8198ac1e55cec4f3e771800bdca3c87264c/experiments/id-many.md#replay)
to prepare the original FLACs and caches in the second argument.
The script verifies the two Weight modules and source audio hashes.
It passes the calibrated choice as an indicator to the existing
two-track callback, preserving the original rollout's history updates.
Use Python 3.11, NumPy 2.3.5, SciPy 1.17.1 and SoundFile.
The independent check matched all 327 held absence scores, both
trajectories for all 2,292 blocks and all 60 summary rows.
Keep daygate-absent.csv and daygate-blocks.csv outside the repository.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -IB experiments/id_daygate.py ../research-id-many/experiments ../inputs
python3 -IB experiments/id_daygate_verify.py ../research-id-many/experiments ../inputs ../inputs/daygate-blocks.csv
git diff --exit-code -- experiments/id-daygate-calibration.csv experiments/id-daygate-summary.csv
```

## Verification and sensitivity

The [scalar verifier](id_daygate_verify.py) reconstructed the training
folds and both trajectories for all 2,292 blocks. It shares the Weight
learner and feature extractors. A [separate BFGS fit](id_daygate_bfgs.py)
using the same training arrays reproduced both cutoffs within 0.000001.
Only three of seven SAV training dates supplied the 133 absent rows.
The cutoff is an empirical order statistic on overlapping observations.
It gives no guarantee of a 2% error rate at a different site.

The two companion checks were planned on separate branches and integrated
after the primary result. Treat them as exploratory on the same recordings.
With the [evaluation exclusions](id-dayomit.md), the original combined
gain of six perfect blocks became a loss of six. In the [one-step
comparison](id-daycontrol.md), the rule accepted 2/192 unseeded repeat
marks, compared with 3/137 in feedback. The populations differ. These
rates cannot isolate the effect of prior assignments.

After the primary replay run these commands with the same environment.

```sh
python3 -IB experiments/id_daygate_bfgs.py ../research-id-many/experiments ../inputs
python3 -IB experiments/id_dayomit.py ../inputs
python3 -IB experiments/id_daycontrol.py ../research-id-many/experiments ../inputs
git diff --exit-code -- experiments
```
