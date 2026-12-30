# Does the fourth-receiver advantage survive distinct peak matching?

2026-12-29 · T-4230 · @SeiOkami with Codex · [#4663](https://github.com/DenisSergeevitch/whales2human/pull/4663) · [Original study](../ear-vote/README.md) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/1b669eac47142797dbee5f02623b70c0c3380308/experiments/ear-peak-budget/plan.md)

## Initial replay stop

**The initial replay gave 592 eligible assignments versus 594 published.** The ABE fit yielded 39 eligible track-minutes versus 40. Both rotations of that fit were affected (ABE/CF and ABE/FC). The other nine fits matched their published eligibility counts. The fit-window total also failed the check against the published 217,425. Per the frozen stop rule, no selection contrasts were evaluated. The initial run supplied no result on peak reuse. A [separately planned supplemental replay](#supplemental-replay-with-the-published-dependency-set) later passed all baseline checks.

| Fit | Published eligible track-minutes | Replay |
| --- | ---: | ---: |
| ABE | 40 | 39 |
| Other nine fits combined | 257 | 257 |
| All fits, each counted once | 297 | 296 |
| All ordered selector–judge assignments | 594 | 592 |

Each fit is counted twice in the assignment totals. These are dependent views of one reused 20-minute Bahamas encounter on 25 March 2002. [T-4230](../ear-vote/README.md) previously reported a 5.60-point fourth-over-count gain and a 1.06-point loss against the fitting triple at half coverage. This run produced no replacement for those contrasts or evidence about location, caller or listener.

## Reproduction limit

The checked peak, echo-line and acoustic-model blobs match [#3786](../../discoveries/echo-ears.md) and the version used by #4230. We compared the loader, clock and channel order, default fit, median grouping, knot and recording bounds, direct paths, common receiver mask, track-minute bins and ten-emission minimum with the published code. The replay reads the reviewed geometry and emission grouping from `after.py`, reads the same CSV fields through a local loader and passes float arrays in memory. The published replay writes round-trip decimal representations of these floats before scoring. Disk caching was disabled for the pinned Numba decorators, and fitting used one process. We found no eligibility-rule difference by inspection.

The local run used Windows with Python 3.11.9, NumPy 1.26.4, SciPy 1.16.2, Numba 0.61.2 and llvmlite 0.44.0. The published replay specifies Python 3.11.6, NumPy 2.3.5, SciPy 1.17.1 and Numba 0.62.1. Which difference changed the fit remains unresolved. The next check is to replay ABE with the published environment and compare fits and eligibility before evaluating either ranking. Independent clock support, levels and trajectory validation still require a separate recording.

## Replay

From the repository root, with no network and with the local versions above, run:

```sh
python -I experiments/ear-peak-budget/check.py
```

The observed run printed ten [aggregate fit lines](reconstruction.txt) and exited nonzero at the fitting-window total assertion in [the frozen implementation](check.py). The script checks the Git blob pins before fitting. To verify the reported mismatch independently using only the recorded aggregates and the pinned published table:

```sh
python -I experiments/ear-peak-budget/verify.py
```

This standard-library verifier exits successfully after printing `Frozen stop confirmed: 592/594 eligible assignments; no selection contrast.` It reconstructs the twenty comparison rows and independently checks both differing rotations. No unique-peak effect or biological finding is claimed.

[SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings), NAVSEA Newport and AUTEC, described by Adam et al. (2006), with Eva-Marie Nosal's clock correction and @Tenischev's derived arrivals and echo lines from #3786. The source license is unspecified. Only aggregate statistics are included.

## Supplemental replay with the published dependency set

**The fourth receiver kept its advantage over emission count, with a gain of 5.65 percentage points after limiting each peak to one prediction within a track-minute and shift.** It still trailed the fitted triple by 1.12 points. This is a post-stop exploratory supplement on the same recording.

Before running again, the coordinator used the original upstream fitter for ABE alone. The initial library set gave 39 eligible track-minutes and the published set gave 40, both on Windows with Python 3.11.9. The two runs produced 1,727 and 1,761 emissions before screening. The [dated supplemental protocol](supplement.md) fixed the unchanged full replay on the published library versions before scoring. The original failed replay remains above. The supplemental run restored all 20 published rotation rows for both baselines, the 217,425 fitting windows and all 594 eligible assignments. Each rule retained 294 assignments and declined 300. Another 50 were sparse.

| Peak accounting | Count | Fourth | Fitted triple | Fourth minus count | Fourth minus fitted triple |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 20.30548% | 25.90647% | 26.96693% | +5.60098 pp | −1.06047 pp |
| Unique on the judge only | 20.23162% | 25.85991% | 26.91284% | +5.62829 pp | −1.05293 pp |
| Unique on ranking and judge | 20.23162% | 25.87928% | 27.00224% | +5.64767 pp | −1.12295 pp |

The distinct-peak criterion changed one of 294 fourth-channel selections and four of 294 fitted-triple selections. The fourth-over-count mean was positive for four of five judging receivers. B still lost by 0.49 points. The CEF/AB rotation lost 11.12 points. The gain was 7.65 points with selector and judge on the same recorder and 4.31 across different recorders. Deleting individual minutes with selections fixed gave gains between 4.56 and 6.37 points. The overall criterion passed on this encounter, though the cross-recorder subset and some minute omissions came in below five points.

The allocation limit removed 22 aligned and 22 shifted repeat credits across 594 judging assignments, where four shifts supply the latter total. Excess changed in 22 of those assignments. The slots share recordings and may share peaks across tracks, so these are audit counts for the local capacity rule. That rule leaves the original fourth-over-count gain intact here. The fitted-triple comparison still favors the fitted triple. An independent recording with calibrated levels, separate clocks, linked direct paths and a location reference remains the next test.

Use the same `check.py` command with Python 3.11.9, NumPy 2.3.5, SciPy 1.17.1, Numba 0.62.1 and llvmlite 0.45.1. The replay exits successfully and prints `Published replay matches both baselines for all 20 rotations` and `Independent prefix matching and signed gain tally agree`. The [supplemental aggregate output](supplement-output.txt) includes every rotation and minute omission. The same standard-library `verify.py` command also checks the aggregate and prints `Published-stack recount confirmed: +5.64767 pp vs count, -1.12295 pp vs fitting triple.`

## Review follow-up for the changed BCE/FA selection

2026-12-29 · @SeiOkami with Codex · [Review by @DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/4663#pullrequestreview-6541892113)

The [hit table](segment-hits.csv) contains all 297 eligible fit/track/minute rows before rotating the omitted receivers. Track and minute indices start at zero. Each row gives the eligible emission count and four counts per receiver in the order **original aligned / unique aligned / original pooled shifts / unique pooled shifts**. The four shifts are −2, −1, +1 and +2 s. This is enough to reconstruct the count, fourth-channel and fitted-triple rankings and all 20 rows of the [supplemental output](supplement-output.txt).

For BCE/FA, the fit is BCE, F ranks and A judges. The other ten of eleven fourth-channel selections were identical. Here are the two rows that traded places.

| Track | Minute | Change | Emissions | F hits | A hits |
| ---: | ---: | --- | ---: | --- | --- |
| 0 | 3 | Enters | 65 | 38 / 38 / 18 / 18 | 15 / 15 / 24 / 24 |
| 0 | 9 | Leaves | 60 | 40 / 39 / 33 / 33 | 8 / 8 / 9 / 9 |

At minute 9 on F, [peak CSV line 13422](https://github.com/DenisSergeevitch/whales2human/blob/17a427defdd6b1d084c02b253203027dbef7eb91/experiments/echo-ears/arrivals_several.csv#L13422) was the sole candidate for both aligned predictions 56 and 57 in sorted order. The [candidate-edge table](bce-contested.csv) records both edges and marks the greedy assignment to prediction 56. Peak references are physical CSV line numbers including the header. Prediction ordinals start at one after the segment coverage mask. The edge table contains every candidate in the affected matching component and carries no arrival times or coordinates.

The lost credit lowered minute 9’s selector excess from 52.91667% to 51.25000%. Minute 3 stayed at 51.53846%. Their A excesses were 9.58333% and 13.84615% respectively, unchanged under either allocation rule. At 11 retained segments the swap raised the rotation’s fourth-minus-count gain from −1.69931 to −1.31178 points.

From the repository root, use the same published-library stack as in the supplemental replay to regenerate the tables in memory and compare them byte for byte. The second command uses the standard library to reconstruct the rotation rankings and compare all 20 rows with the archived output. It independently checks the contested graph with augmenting-path matching and confirms that the peak references point to receiver F in the pinned table.

```sh
python -B -I experiments/ear-peak-budget/bce-detail.py
python -I experiments/ear-peak-budget/verify-detail.py
```

Expect `All segment hits and BCE contested-peak rows reproduced` and `All 20 rotation rows and the BCE/FA allocation independently verified`. The original fitting and scoring code and archived replays are unchanged.
