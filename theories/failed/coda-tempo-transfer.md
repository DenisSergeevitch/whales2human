# A slower coda failed to predict slower hunting clicks across two regions

T01 · [#5779](https://github.com/DenisSergeevitch/whales2human/pull/5779) · @maximlafe with Codex · 2 January 2027 · Exploratory · [Listener guide](../current/listener-summary.md) · [Plan before calculation](https://github.com/maximlafe/whales2human/blob/c238b6c3d8381651f53493bbd501088342689cad/experiments/coda-tempo-transfer/PLAN.md)

Could fast and slow codas prompt opposite responses that cancel on average? The [Blake](coda-answer.md) lead for average slowing failed in the [Gulf](pace-after-a-call.md). Here the call is present in every case. **Adding its mean gap made forecasts worse in both directions.** The large error in the Gulf partly reflects extrapolation. Even a known change added to the observed series was hard to recover there. This retires one forecast and leaves the biological question open.

## What was predictable at the last click?

Estimate the change in the log gap between hunting clicks from the 15 s before the coda to seconds 1–16 after its end. A positive change means slowing. H has only the prior pace and its curvature. C adds clock time, the other series present and their pace, and coda click count. F adds log mean spacing of coda clicks. The [plan](../../experiments/coda-tempo-transfer/PLAN.md) fixes the ridge fits, clipping at ±0.06 log units, scaling to ±1 and all comparisons. Eligibility comes from archived detections. In particular, the [Gulf selection](../../experiments/pace-after-call/plan.md) required isolation through 0.6 s after a call and checked recording coverage through 15 minutes after. A live forecast would need a new selection rule.

| Test region, trained on the other | H error | C error | F error | Gain C − F | Drop one training block | Drop one test block |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Blake | 0.491722 | 0.501323 | 0.501355 | −0.000031 | −0.000591 to +0.000092 | −0.000469 to +0.000441 |
| Gulf | 0.392563 | 0.440033 | 0.610482 | −0.170449 | −0.274862 to −0.047479 | −0.180112 to −0.156743 |

Each error is a weighted sum of squared misses. A block gets equal weight, then each eligible call, then each series at that call. Missing outcomes carry their original weight with zero contribution to all losses. Compare columns within a row. The [block record](../../experiments/coda-tempo-transfer/results.txt) shows gains in 10 of 17 Blake blocks and 7 of 46 Gulf blocks, with one and four entirely unmeasured respectively. The deletion ranges describe sensitivity, without assuming independent whales.

The fitted slope for log spacing was +0.0121 in the Gulf and **−0.6046 at Blake**, opposite the required sign there. Shuffling call spacing inside blocks at the same click count could move 53/91 and 140/198 calls respectively at Blake and in the Gulf. In 398 of 999 draws the smaller of the two gains was at least as good as observed. The shuffle leaves many calls fixed. It cannot randomize the whales' circumstances.

## What entered the test?

* Blake started with 802 rows. Removing 357 marked out and 257 later in a bout left 188. For 97 there was no qualifying series. The other 91 calls on 27 dates had 150 series in 17 blocks. Of those, 103 had a measured change at 74 calls on 24 dates. Retaining large changes before clipping accounts for the difference from the original 69 calls. Seven series exceeded ±0.30.
* Of 280 Gulf calls, 82 had no qualifying series. The other 198 calls on 67 dates had 370 series in 46 blocks. Of those, 265 had a measured change at 168 calls on 61 dates. Nine exceeded ±0.30. All pre-call series matched the published list. No excluded S9 copy entered the sample.
* The [dates](../../experiments/coda-tempo-transfer/dates.txt) are reused. The two regions share no recordings. Dates up to two days apart are chained within region before looking for qualifying series. Shared recordings and Gulf encounters stay together. Recorder and detection method change with geography. The results cannot separate those effects.
* At Blake the direction selected before onset must be at least 15° from the candidate caller. Close neighbors are underrepresented. The Gulf series follow similar successive clicks on one microphone. Some may belong to the caller. A switch of source can imitate a [change of pace](../current/pace-source-change.md). Neither location establishes reception or individual continuity. Shared movement, prey and detectability remain plausible.

## Checks that limit the reading

**Loss of follow-up.** Measured series carry 70.0% of Blake and 67.4% of Gulf weight. Assigning each missing target the most favorable or unfavorable possible value while holding predictions fixed gives gain bounds of −0.00230 to +0.00335 and −0.44602 to −0.03968. These bounds only make sense if the series continues. A true stop has no later pace. Predicting loss of measurement itself gave Brier gains of −0.00140 and −0.00211. See also [selection after a call](../current/pace-eligibility.md).

**Timing.** With clock and count alone as reference, spacing gave −0.00737 after versus −0.00876 before at Blake and −0.06839 versus −0.04628 in the Gulf. The earlier comparison has 103 measured series at 72 calls at Blake and 270 at 170 Gulf calls. Blake looks back from the same direction. Gulf series are found again at an earlier sham call. Coverage differs, and the sham time itself depends on duration. This check cannot exclude [an earlier change](../current/pace-flanks.md).

**Sensitivity.** Clipping and scaling by 0.30 gave +0.000074 and −0.036633. Adding 0.03 log units of slowing per doubling of coda spacing to every measured change before clipping gave +0.017468 and **−0.096821**. The planted effect did not overcome the original relationship in the Blake training sample. This one addition is no estimate of statistical power. A real effect of that size could escape this test.

**After seeing the scores.** The largest Gulf loss was on 24 December 2019 in dep04_s6, call 051708 at 2607.7461 s, first series. A 40.7 ms mean coda gap led F to predict +0.0598 against −0.5144 observed, clipped to −0.06. A similar gap of 43.2 ms helped on 28 November 2018 in dep02_s1, call 200359 at 457.4633 s. F predicted +0.0345 against +0.0537 where C predicted −0.0120. Both examples prompted a [range check](../../experiments/coda-tempo-transfer/check.txt), added after scoring.

For each click count take the smallest and largest spacing with a measured target in training. In the Gulf, 87/198 calls fell below that range, 108 inside and 3 above. Their contributions to gain were −0.14255, −0.02769 and −0.00021. The low tail accounts for 84% of the net loss. At Blake 49/91 were inside, 25 above and 17 had unseen counts. Keeping spacing at the nearest boundary outside the range and falling back to C for unseen counts gave +0.000650 at Blake and −0.085385 in the Gulf. This extra rule also failed. Even within range, duration and spacing remain linked at fixed click count.

The next useful test needs independently localized series in new encounters. Select them from pre-call history alone. Compare codas of equal duration and count with different internal rhythms, keeping the time of the follow-up window fixed. Measure whether the same series was already changing and retain losses of tracking separately.

## Can we hold duration fixed here?

Exploratory follow-up after the primary score. For each of the 91 and 198 eligible calls, recover the original click times from [six more tables](../../experiments/coda-tempo-transfer/extra.sha256). For Blake use times in T-3099 and T-3213 matching recorder, recording, source, first and last rounded to milliseconds and count. For BLE2017-501 and BLE2018-508 use T-3090 forward gaps starting at the same second. For Gulf use the mended T-2871 gaps keyed by deployment, file and onset to 0.1 ms. Check the reconstructed count and span against each call within 1 ms at Blake and 0.1 ms in the Gulf. All 289 matched. This calculation uses presence of a series before onset and no change scores.

Compare every pair of equal click count using durations from the same printed endpoints as the forecast, with tolerances 0, 5 and 20 ms inclusive. Count a contrast if at least one corresponding internal click differs in position by at least 0.10 of the full span, after scaling each reconstructed sequence from 0 to 1. This is a chosen contrast, with no established perceptual threshold. Within the original date blocks the [available comparisons](../../experiments/coda-tempo-transfer/support.txt) were

| Duration tolerance | Blake pairs | With contrast | Gulf pairs | With contrast | Gulf blocks with contrast |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 ms | 0 | 0 | 0 | 0 | 0 |
| 5 ms | 3 | 0 | 4 | 3 | 3 |
| 20 ms | 6 | 0 | 21 | 6 | 4 |

The six Gulf contrasts involve 12 different calls. Pooling dates yields 187 contrasts among only 139 Gulf calls at 20 ms, allowing both repeated calls and different recording conditions. The last column of the transcript bounds disjoint pairs by half the distinct calls rounded down within each comparison pool. Even before checking follow-up there is no within-block contrast at Blake for these rules. No behavioral comparison was made on these pairs.

## Replay

From the repository root with Python 3.12.3 and NumPy 2.3.5, run

```sh
d=experiments/coda-tempo-transfer
sha256sum -c "$d/input.sha256"
python3 -I -B "$d/transfer.py" | diff - "$d/results.txt"
python3 -I -B "$d/check.py" | diff - "$d/check.txt"
sha256sum -c "$d/extra.sha256"
python3 -I -B "$d/support.py" | diff - "$d/support.txt"
```

Expect five matching primary hashes, six matching additional hashes and empty differences. The second program shares row construction, rebuilds nested weights and checks each main prediction and loss by augmented least squares to within 1e−10. It recovers the parent 69 and 168 measured calls under their original filters. This reuses printed measurements without reprocessing audio. No manual classification is added.

Credit [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO via NOAA, detector by @abarsegov, click and coda tables by @lemonleks, [T-3198](coda-answer.md) by @sergey-nechaev and @lemonleks. [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM, Cornell University and Woods Hole Oceanographic Institution via NOAA NCEI, calls and echo tables by @Tenischev, [T-4480](pace-after-a-call.md) by @sergey-nechaev. The follow-up uses #3090 by @sergey-nechaev, #3099 and #3213 by @lemonleks, including the T-1524 rule by @yesetsissenov, and the mended T-2871 lists by @Tenischev. Source terms remain with each archive. Only analysis and derived summaries are added.
