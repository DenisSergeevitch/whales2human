# When two clicks coincide at the array, are they close at either source?

[T-4535 · Article](../../theories/current/two-clocks.md) · [#4535](https://github.com/DenisSergeevitch/whales2human/pull/4535) · [Source ledger](../../SOURCES.md#s4535-two-station-timing)

An exploratory audit of two Blake Escarpment landers. Owner @astandrik with OpenAI Codex. Codex chose the tests, implemented the checks, prepared the proofs and text, and ran the independent calculations. The same agent wrote both implementations. No new field observations or human labels.

**The two clocks measure different things.** On 31 October 2019 two pulses arrived 6.75 ms apart at one array and 231 ms apart, in the same order, at the other. Under the stated direct-path and calibration assumptions, either source would have received the other pulse at least **73 ms after its own emission**. With sound speed varying only with depth, a separate bound gives **39 ms** under its own assumptions. Neither estimate is a measured reaction time.

[First plan](plan.md) · [Second plan](followup.md) · [Checks on the geometry](challenge.md) · [Additional cases](extension.md) · [Layered stress](layers-plan.md) · [Derivation and assumptions](proof.md) · [Expected counts](expected.json)

## What was known when

All plans were committed locally. The draft was opened after scoring. The [first plan](https://github.com/astandrik/whales2human/blob/fc7234cd2ea21ac63dbb1fa803dd150827c99536/experiments/two-clocks/plan.md) preceded the new angle measurements. The earlier recovery results in T-3326 were known. The [calibration](https://github.com/astandrik/whales2human/blob/aa829095f98da00adcc5cd9800d06ca3d03c5643/experiments/two-clocks/followup.md) followed the failed first test. The [range challenge](challenge.md), [additional cases](extension.md) and [refraction check](layers-plan.md) followed the calibration.

**Correction during development.** The first conversion of within-array delays pointed all rays backwards. This left the angle between two rays unchanged, but no common spatial example fitted. The [correction and six signed axis controls](https://github.com/astandrik/whales2human/commit/ec9494c7ec6dab5f4a2ce94c0b78415e2116c6a6) fix that convention. The first outcome table stayed byte-identical. Only corrected bearings enter the reported orientation tests.

## What we found, including the first failure

1. **Using only two local angular separations and two signed time gaps failed.** In 24 already selected examples, 13 had missing or ambiguous peaks at the second station and three more failed signal checks. Eight were measurable, five with the same order. No additional two-way exclusion, against at least three on two dates. Three of 55 measurable secondary pairs were already excluded by timing alone. No new exclusion there either.
2. **A constructive reason for the failure.** For each of the eight we found two point configurations with the same angles and intervals to numerical tolerance, with stations 281 m apart and sound speed 1,500 m/s. One puts the other pulse within 15 ms of B emitting. In the second both arrivals are later than the 15 ms window, even with the body allowance. All eight work with source-to-receiver distances from 10 m to 5 km, six with a 20 m minimum, four at 50 m and one at 100 m. These are counts of examples found, not upper bounds. The models can rotate separately. They deliberately discard depths, orientation to the baseline and between-station clock information. They are not recovered whale tracks. The first unrestricted examples had implausibly short ranges of 0.05 to 1.71 m, which is why we checked the distances.
3. **The direction to the other station adds information.** We estimated that direction on the other dates. With the original waveform reading and ±10° total allowance on each angle to the baseline there were four same-order exclusions. At ±15° and requiring agreement of two readings, there were **three of the original 24, on three dates**. Removing one date leaves two or three. All three also passed a third waveform reading. These are conditional examples on a selected sample. They have no population denominator.

| T-3326 case | UTC date | Gap 384, ms | Gap 705, ms | Late at both sources, at least ms | Alternative pick, ms | Layered stress, ms |
|---|---|---:|---:|---:|---:|---:|
| 3 | 2019-10-30 | 7.4375 | 178.5625 | 24 | 24 | unresolved |
| 9 | 2019-10-31 | 231 | 6.75 | 73 | 91 | 39 |
| 18 | 2019-11-01 | 5.125 | 201.3125 | 61 | 62 | 26 |

The two gap columns are measured intervals at the recorders. The other columns are conservative lower bounds calculated under assumptions. The alternate column is a separate re-pick. It is not combined with the main reading to raise the bound. For the layered test we require a common witness, all three readings and horizontal rather than slant geometry. The classification threshold is 15 ms throughout. In case 9 a pulse might have been triggered by an **earlier** click in the other train. The particular two cannot be used as evidence for a dodge in this window if the assumptions hold.

## How the limits change

* On the separate D panel (67 candidate two-track pairs), 55 passed the original checks. Five same-order examples on two dates passed the stricter ±15° and centred check. Four also passed the alternative reading. On the E panel (67 possible returns), 57 passed the original signal checks and zero gave the added exclusion. The hypotheses about paths used to select those panels are uncertain. These panels overlap by recording with the 24. Do not add their counts.
* The [extra search](extension.md) reconstructed all 28,571 eligible candidate pairs, 44 close projections, 24 matched comparisons and 20 without a control. A guided picker found ten usable middle pairs in the 24, including the same three strict examples. Using those re-picked samples the floors were 24, 71 and 62 ms. The additional 20 supplied five usable pairs but **zero** with robust common order. We did not replicate the finding on a new date. Both ±120 ms shifts in all 44 cases yielded zero accepted double peaks.
* There were 285 timing contrasts on 60 file pairs on nine dates, fewer after deleting files. Each of the three cases stayed positive after dropping any one more training date. The estimates changed, and a date split cannot make the reuse of files and the shared selection independent. The error on other timing contrasts is a check of association, not a calibrated uncertainty on the baseline.
* Of cases 3, 9 and 18, removing all files overlapping the [T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) intervals leaves 3 and 9. Removing files anywhere in the 50–55 minute hum band leaves only 3. Both exclusions together leave case 3 and D14 and D18, after recalibration. The two affected close peaks on 384 are earlier than the flagged minutes. This is a test of removing whole recordings, not evidence of interference at those peaks.
* **Refraction matters.** Two examples survive the [layered test](layers-plan.md) at a horizontal spacing of at least 250 m, 5° ray uncertainty, 10° baseline heading uncertainty and 2 ms per peak. One survives 15° baseline heading uncertainty. Zero survive 89 m, an extra 25 ms of first-path lateness, a 10° ray allowance, removal of the possible hum files, or the combined angular and lateness stress. No additional D or E case passed that strict test. Loss of a certificate says the test is inconclusive. In the homogeneous model adding 25 ms alone removes case 3 but retains 9 and 18.
* The strongest rival is a different pulse, reflector or delayed path. An exchange of the two associations on 705 gave no compatible fitted witness for the eight. A solver miss is not proof of impossibility. The large gap ratios in all three cases also fail a single flat surface return condition under the homogeneous assumptions of [T-3971](../../theories/current/echo-spacing.md). Arbitrary multipath and wrong links remain open.
* A common **spatial** example fits all eight close cases: level 281 m baseline, 868 m receiver depth, c=1,500 m/s and fixed bearing axes per deployment regime. The fits share station geometry, not a reconstructed path between episodes or a fitted absolute clock offset. Plane-wave calibration is an empirical orientation estimate. No depths, species, identities or hearing at the animals are established.

## Checks on the bearings and the split

For the three dates in the close-case table, the held contrasts give the following median absolute errors in milliseconds. Each entry uses a separate fit for each instrument's local frame. Reversing the inferred baseline while keeping the same contrasts is the negative control. These are errors of a plane-wave prediction using 281 m and 1,500 m/s. They do not estimate clock drift, survey error or the error on a single picked pulse.

| Held UTC day | Contrasts | 384 | Reversed | 705 | Reversed |
|---|---:|---:|---:|---:|---:|
| 30 Oct | 64 | 5.14 | 161.01 | 7.00 | 161.97 |
| 31 Oct | 31 | 3.97 | 296.22 | 14.61 | 310.06 |
| 1 Nov | 32 | 8.57 | 480.63 | 9.27 | 454.78 |

The 570 minutes start on 15 dates in 190 file pairs. The nine calibration dates are 28, 30 and 31 October and 1, 2, 4, 5, 6 and 11 November 2019. For 384 use only other dates on the same side of 5 November, giving five training dates before the change and two afterwards. For 705 use the other eight. The corresponding entries in `fits/main.json` are `cal[0]` and `cal[1]`, with `held`, `error` and `reverse`. The pooled fit checks whether one spatial setup is possible and does not set the held-date bounds.

The original 24 comparisons span 12 recording pairs on 30–31 October and 1, 2, 5 and 11 November. The 20 unmatched slots span 13 recording pairs, seven outside the 12, and add 6 November. They share five dates with the original group. The five D exclusions use two dates, four on 1 November. Removing that date leaves one. Abstentions remain in the starting totals.

## Use and interpretation

The goal of [the listener guide](../../theories/current/listener-summary.md) is a forecast beyond history and shared conditions. A recorder overlap can hide a click and can also be a poor proxy for what a whale heard. For each proposed pair first label **whether it is physically eligible as a near-coincidence under a specified model**. Keep the actual click in the response history. Do not relabel it as a pause, erase an inconvenient event, or use a retrospective check as a live feature. An open case is not a positive exposure. To use timing as a predictive feature, first fix a decision time, independently validate the paths and split by encounter. Compare against the recipient's prior activity and shared situation.

A decisive next validation would hide simultaneous tag arrivals on independent dates with known geometry and calibrated sound-speed profiles. Score the frozen upper label against the withheld arrival at the receiver attached to B. Count false exclusions first, stratified by direct versus reflected path. A reliable earlier arrival in a case the model excludes falsifies at least one premise. No new behavior, discovery or translation milestone is proposed.

## Reproduce without the recordings

From a checkout that includes this directory, with Python 3.12 and assertions enabled:

```sh
D=experiments/two-clocks
python3 -ISB "$D/quick.py"
python3 -ISB "$D/quick.py" --angle 15 --late 25
python3 -ISB "$D/counterexample.py"
```

The first command should return 24, 73 and 61 ms for cases 3, 9 and 18 respectively, and abstain on 1 and 24. The second should leave two. This uses [angle summaries](angles.csv) rounded to millidegrees with outward slack. It cannot check how the directions were measured or validate the motion model. [exclusions.csv](exclusions.csv) lists the eight same-order examples at 15° across both panels before requiring the alternate reading. Blank alternate values mean no confirmation.

The last command reconstructs two alternative geometries for each of the eight measured cases using only the first reading. For this post-analysis illustration, try integer source separations from 30 to 799 m, taking the first with 5 cm of slack at the station-spacing and range boundaries. Require arrival at the instant of B's emission for each of the five common-order cases, 14.5 ms after B in the other three, and 30 ms after B in the second configuration for all eight. Those settings were chosen after inspecting the examples to avoid relying on a tie at 15 ms. The checker recomputes both angles, both gaps, the 281 m spacing and all four ranges (10 m to 5 km). It ignores the two columns giving directions to the other station. This illustrates the first failure and does not change the thresholds, counts or exposure decisions.

## Full replay

Use the [repository base](https://github.com/DenisSergeevitch/whales2human/tree/f1c4ade548fa793bcfda3c71408753c62daf69b9), or an export of the files listed in [tables.sha256](tables.sha256) preserving their paths, plus this folder. Use a fresh external location. The first run obtains 50 NOAA recordings, two release Parquets, the old classification table and a two-column reuse mask. Allow 1.6 GB for inputs plus the Python environment. Network access is required only for `--fetch`. The hash checks stop on version drift. Subsequent runs can omit `--fetch` and use a new output directory.

```sh
set -eu
D=experiments/two-clocks
WORK=$(mktemp -d)
python3.12 -m venv "$WORK/venv"
P="$WORK/venv/bin/python"
"$P" -m pip install --only-binary=:all: numpy==2.3.5 scipy==1.16.3 soundfile==0.13.1 duckdb==2.0.1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
"$P" -IB -m unittest discover -s "$D" -p 'test_*.py'
"$P" -IB "$D/replay.py" "$WORK/data" "$WORK/run" --fetch
"$P" -IB "$D/recheck_wave.py" "$PWD" "$WORK/data" "$WORK/run"
"$P" -IB "$D/recheck_cal.py" "$PWD" "$WORK/data" "$WORK/run"
```

Tested with Python 3.12.14 and libsndfile 1.2.2. Expect 12 tests, including a check that rejects a perturbed counterexample. Expect the final summary, angle and decision tables to match. The optional independent time-domain interpolation should agree on 290 eligibility decisions for 145 sets of four peaks, with 516 angle differences below 10⁻⁸ degrees. The second calibration program independently matches 285 contrasts. All output arrays stay in the external folder. No human decisions are required after accepting the original links. Raw sound, derived private coordinates and intermediate file lists are not included.

For an optional kernel check use the `bin` directory of Lean 4.33.1 at commit `819816b2e0a3bf405af45ae5c7af2491d8f5bee6`. Only Std is required.

```sh
python3 -ISB "$D/lean_check.py" "$LEAN_BIN"
```

This verifies eight typed statements and rejects the two deliberate changes of inequality. See [proof.md](proof.md) for the boundary between algebra and empirical assumptions.

## Source and method credits

* [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020. Blake Escarpment 384 and 705, October–November 2019. Original archive terms and citation apply. T-3326 pins supplied 46 recordings, [four further SHA-256 values](extra.sha256) followed separate NOAA object checksums. No redistribution of audio.
* @lemonleks [T-2986](../../tools/whale-minutes.md), [release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes), @abarsegov's detector, @eugeneasib [T-3063](../two-track-minutes/audit/README.md), [T-3414](../../theories/current/ble-pair-consensus.md) and [T-3612](../ble-baseline-transfer/README.md). [T-3512](../../discoveries/two-landers.md) by @abarsegov motivates 281 m. The ship estimate in [T-3426](../ble-ship-parallax/README.md) is sensitive to clock choice. We use 250 m as an assumption. The 89 m catalogue value is a stress test. These are repeated instruments and overlapping dates.
* @wargoblin [T-3326](../../theories/current/ble-missing-middle.md) supplied cases, correspondence hypotheses, times and controls. [T-3724](../ble-pause-clock/README.md) by @ormeilu rechecked a different question in case 7. [T-4348](https://github.com/DenisSergeevitch/whales2human/pull/4348) illustrates why an extra hydrophone alone cannot establish two emitters. [T-4028](https://github.com/DenisSergeevitch/whales2human/pull/4028) tests a next-beat forecast. This study does not retest it.
* @yesetsissenov's [T-1545 closed files](../adeon-coupling-files.csv) were checked by name and have no overlap. @sergey-nechaev's [T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) at a7ecc1e supplied only 335 recording keys. Follow original terms for all derivative data. The checks do not need redistribution. The two versions of days.csv agree on the 26 relevant classifications. [Known faults](../../tools/known-faults.md) include different instrument orientations, a possible hum and uncertain field metadata. Track numbers remain local.
* Work on [path separation](https://doi.org/10.1121/1.3578454), [localization and arrival association](https://doi.org/10.3389/fmars.2022.873888) and [multimodal attribution](https://arxiv.org/abs/2609.12593) motivates independent checks. The timing filter combines existing ideas and a new conditional calculation on the T-3326 panel. No claim of priority for triangulation or of replication on independent animals.
