# T-3354 · Replay the forward gap warning

[Result](../../theories/current/beat-warning.md) · [#3354](https://github.com/DenisSergeevitch/whales2human/pull/3354) · [First plan e7951cbd](https://github.com/Waland2/whales2human/blob/e7951cbdeb539d4169929a2e405006065d9f8113/experiments/beat-warning/plan.md) · [Pre-score detail 22ff773e](plan.md) · [Post-score checks](audit-plan.md)

## Inputs and commands

University of New Hampshire and JASCO Applied Sciences (2020), *ADEON Raw Passive Acoustic Data*, [NOAA National Centers for Environmental Information](https://doi.org/10.25921/0ysj-0c90), via [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), accessed as derived tables on 26 December 2026. [NCEI access and citation terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data) apply. Credit the ADEON team, @abarsegov for detection and separation, @lemonleks for [T-2986](../../tools/whale-minutes.md) and the [release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes), @alitsvin for the [51 s adjustment](../id-twoarrays.md), @eugeneasib for [the panel](https://github.com/DenisSergeevitch/whales2human/pull/3063) and @wargoblin for [T-3326](https://github.com/DenisSergeevitch/whales2human/pull/3326). We rely on published detections and timing estimates. No audio, source tables or third-party code redistributed.

Run from the repository root with Python 3.12, curl and uv. The [four main hashes](plan.md#sample-and-clocks) and [locator hash](audit-plan.md#grant-the-retrospective-links) are checked automatically. The recording lists are in `experiments/whale-minutes/recordings` at `a2aac97b`. No manual choices.

```sh
set -eu
d=$(mktemp -d)
uv venv --python 3.12 "$d/env"
py="$d/env/bin/python"
uv pip install --python "$py" numpy==2.5.5 pyarrow==27.0.0
release=https://github.com/lemonleks/whales2human/releases/download/whale-minutes
for id in BLE2018-384 BLE2019-705
do
    curl -fsSL --retry 2 "$release/$id.parquet" -o "$d/$id.parquet"
done
p=experiments/beat-warning
"$py" -I "$p/run.py" "$d" "$d/strict"
"$py" -I "$p/run.py" "$d" "$d/inclusive" --inclusive
curl -fsSL --retry 2 https://raw.githubusercontent.com/wargoblin/whales2human/f82061d19c05412aa144edcc72de5c5c7f2e0713/experiments/ble-missing-middle/cases.csv -o "$d/cases.csv"
"$py" -I "$p/audit.py" "$d" "$d/cases.csv" "$d/strict"
```

- [run.py](run.py) writes `views.csv`, one row per common interval with both file stamps and offsets in seconds, and `issues.csv`, all projections including misses and blocked ones. The pair number starts at one. Seconds h and t are from common start. Columns a,b are predicted samples from common start, u,v the corresponding witness offsets. Track numbers restart with each 30 s history. The kind column gives the nominal class. Earlier and later shift A, Wminus and Wplus shift the witness readout. Strict flags the extra source check. The final columns nA, nW and separation give the [later inspection](audit-plan.md#inspect-the-five-warnings), with blank separation when either candidate set is empty.
- [audit.py](audit.py) uses those strict outputs and the pinned 90-row list. It checks all 48 centre separations and gap masks in the 24 unshifted pairs, without reselecting the cases. `recount.csv` carries the two rows per case including errors and missed warnings. The labels and later clicks used here never enter the main forecast.
- Expected [primary output](results.txt) and [diagnostic counts](recount.txt). The strict CSV SHA-256 digests in the order views, issues, recount are `39decc1e4fd30e790457d3bfc346f7b87fd5a789f114684003c43514cf384c60`, `58af2742b99831efd21ac90a3242723e2a1f58359e58562ae66bf9c2f556b96a`, `e067419f3b86f25b2c81372de5971f39e03c1d119c62d9e8bd88a3b3a63e0e6b`.

## Scope and coverage

All available paired views of these two arrays with ≥37 common seconds and filename dates 28 October through 16 November 2019. We used 191 pairs out of 319 and 363 candidate files, 39,722 common seconds, 274,102 and 294,252 filtered detections. The first recorder is AMAR384. Four 705 files began just before midnight, with common intervals entirely on 1, 2, 3 and 6 November. Keep both views together. No encounter split or fitting. All are previously inspected dates. One low-fit pair on 11 November contributes no projection. T-3063 used a whole-file quality screen, T-3326 also selected by later marks. T-1545's [reserved files](../adeon-coupling-files.csv) do not cover this period.

| 2019 UTC | File pairs | With projections | Both due | Blocked on witness | Warnings |
| --- | ---: | ---: | ---: | ---: | ---: |
| 28, 29 Oct | 10, 21 | 0 | 0 | 0 | 0 |
| 30 Oct | 19 | 5 | 11 | 3 | 0 |
| 31 Oct | 18 | 5 | 10 | 0 | 2 |
| 1 Nov | 14 | 6 | 14 | 3 | 1 |
| 2 Nov | 38 | 15 | 39 | 13 | 1 |
| 3, 4 Nov | 3, 19 | 0 | 0 | 0 | 0 |
| 5 Nov | 19 | 4 | 10 | 2 | 1 |
| 6 Nov | 13 | 7 | 35 | 12 | 0 |
| 8, 9, 10, 11, 12 Nov | 1, 1, 6, 6, 3 | 0 | 0 | 0 | 0 |
| Total | 191 | 42 | 119 | 33 | 5 |

The 3,438 overlapping histories yield 30,092 cones on two receivers. Of 18,300 possible links meeting the timing screen, 3,314 have no competing link. Of 1,769 pairs of such links, 1,161 are sufficiently separated. Their 21,986 pair, second and recorder combinations give 655 regular histories, 119 with both next marks due, 33 blocked, 11 intermediate, 70 clear and five warnings. No later exclusion. Only 4 file pairs on 4 days carry the warnings. Rotating the forecast from one recorder to the other does not create a new whale.

These are 16 kHz peak times on file clocks. The band filter, local energy maximum, one-second noise estimate and direction calibration can all affect timing. No physical offset or drift bound was available. The two-second residual search is a matching assumption. We rely on neither catalogue spacing nor absolute compass direction ([timing disagreement](https://github.com/DenisSergeevitch/whales2human/pull/3325)). No movement or verified path to a receiver whale was measured.

**Clock check after scoring.** In all five warnings the nominal witness centre falls at least 283 ms after t. The one matched control also has a later window. Across all projections, 29/119 witness windows begin before t on the nominal alignment, including 15/70 clear controls. Count rows with `b + v - 1280 < 16000*t`. The local forecast always points forward. The witness is a paired measurement. No witness mark after h entered the decision.

## Attempts to break the warning

1. Leave out the two-warning day and the mean excess is +0.078. The full omission range is −0.167 to +0.407. Both sides have as many local-only as witness-only hits. The tighter source check retains only the 5 November warning. Its matched control four seconds earlier has both marks. No other warning has a matched clear control. With the witness window 16 ms earlier the two 31 October witness hits change status in opposite directions. Moving it later changes none.
2. Displacing A's projection by −120 or +120 ms gives five warnings each, with excess −0.662 and −0.247. These select different beats. All three sets miss the support rule. Without changing the 119 projections, the [later timing bound](audit-plan.md#can-one-timing-correction-supply-enough-warnings) maximizes counts over every additive offset on the sample grid. The maximum of 9 rises to 19 if different days can choose different offsets. This does not address another forecast model.
3. The retrospective check reproduces **22 vs 6** labelled gaps, then finds **1 vs 0** local warnings with regular histories, **6 vs 4** if irregular histories are allowed. Removing 5 November removes the sole regular flag. Case 23 on that date is a useful counterexample to blanket failure. Its two earlier rhythms predict 278 samples (17.375 ms) of separation for a reconstructed 28 samples (1.75 ms). These are selected examples with known flanks, no independent trial.
4. Among actual warnings, candidate counts (local A, witness B) in the [result table](../../theories/current/beat-warning.md) order are (1,1), (1,0), (0,0), (0,0), (0,2). Only the first offers a separation to check, 981 samples against <128 needed by the picker, or at least 725 with a ±256 sample lag change. Neither the filtered marks nor these assumed lag changes exhaust real alternatives.

## Rounding and verification

The [first program](https://github.com/Waland2/whales2human/blob/e431da671a06235c6230b11d943e4b2f9423da6e/experiments/beat-warning/run.py) yielded the same five alerts but inconsistent inclusion of an exact 3° tie. A separate Codex calculation from the plan found a discrepancy in the number of projections. The [dated diagnostic plan](audit-plan.md#resolve-angular-ties-first) records the disagreement before recalculation.

| Boundary rule | Opportunities | Regular | Both due | Difference from strict |
| --- | ---: | ---: | ---: | --- |
| Original mixed rounding | 22,026 | 658 | 121 | Pair 162, h 150, 384, t 161 and 162, both blocked |
| Consistently strict | 21,986 | 655 | 119 | Primary |
| Consistently inclusive | 22,026 | 662 | 120 | Pair 80, h 40, 384, t 43, clear |

The independent implementation agreed after correction on both angular rules, the five decisions, mean losses, resampling interval, timing bounds and reconstructed examples. For every warning the public program discards future detections, inserts a mark at t and one sample later on both sides, then rebuilds the decision. All five stay fixed. This checks the calculation on the same observations. It cannot validate a particular animal or certify upstream detector completeness.
