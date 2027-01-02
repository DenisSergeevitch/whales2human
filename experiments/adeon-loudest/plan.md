# Does a dominant pulse spacing pick the loudest readable train?

2 January 2027 · T-2222 · @weals-theater with OpenAI Codex · exploratory measurement audit

[@rskvazh's #2222](../../theories/current/adeon-wideband-ipi.md) asks for a comparison with [@yesetsissenov's #1857](../adeon-spacing/README.md) on 18 recordings. [@lemonleks's #5144](../whale-minutes/spacings.md) found a match to both short brackets in 8/12 Blake recordings using another tracker, versus six expected. Here we use #1857's two-program spacings on the exact #2222 primary files. Does the **loudest** measured train come closer to the dominant reading than a randomly selected quieter train **in the same recording**? Shared spacing or a different source dominating each time need not give that ordering.

The high-frequency estimator selects strong clicks. A loud train in the middle file could dominate the nearby samples too. This is a comparison after all recordings end. It does not identify an animal, listener, size class or behavior. Different sampling rates, aspects, masking, local tracker errors and changes over minutes can all alter which source is strongest. A train can mix emitters. A lower received level can reflect beam angle.

## Input and overlap

Only derived [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) tables. #1857's recordings were selected with [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata). Verify these byte SHA-256 values relative to `experiments/` on repository revision `4bde9582d304ed41fab9e1171fd87b1887cb230a`.

| File | SHA-256 |
| --- | --- |
| adeon-wideband-ipi-days.csv | 75c667f90c3c72f8a68d13a6bec133b0756dcc0d15e2c3202ddf202943671a76 |
| adeon-trains/files.csv | 7f1c1060241fc6d11641a21a96fafeb68595d27ec22ae1b1984b283da8686bf0 |
| adeon-trains/trains.csv | f4b9157ae8ef92ea8d8648e6f2d140e4404afef1535514aae50cf602ec96e533 |
| adeon-spacing/spacing.csv | ce07f6fa73036da578b43906437c2d2b60a55311a9213961dda3d656daa58a05 |
| whale-minutes/days.csv | 9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308 |

I inspected prior reports, identifiers and schema. All dates are spent, including #2222's DEV and prior peeks. No split, fitting, external acquisition or progress change. Exact basename match of the 249 primary recordings against the 624 files gave 21 shared files before scoring:

* BLE3: 2018-11-29, 2019-06-16/17/29, 07-06, 10-03/04/28/30/31 and 11-01/02.
* BLE4: 2020-03-22, 04-28, 05-18, 06-01/06/07, 10-24.
* SAV4: 2020-05-03 and 08-17.

Bind all views, adjacent dates and the October–November Blake episode. Group the 21 files before any exclusion by site and consecutive gaps of at most two UTC calendar days in this roster. These are sensitivity groups. A whale may recur after a longer gap. No independent replication.

## Rules fixed before combining pulse readings

1. Exclude recorder-days marked `other` by [#3162](../whale-minutes/studies.md) in days.csv, by site, AMAR number and UTC date. Report any missing flag row. Use no direction, depth, range or bearing correction. [Known faults](../../tools/known-faults.md) include missed faint trains, recorder tilt, suspicious long Blake pulses, hum and propellers. No reliable track-number join exists to transfer other trackers' flags. Keep a measurement-only claim.
2. Join #1857's trains and spacing by `(file,train)` with file equal to the primary basename minus `.flac`. Require `echo=no`, nonblank train ID, a numeric `spacing_ms` (two programs' accepted mean) and numeric `level_db`. Exclude the second recorder's blank IDs. Check unique keys, report exclusions. No grade gate. Do not search for a train on another date.
3. Target the published #2222 `day_ipi_ms` when present. The [source rule](../adeon-wideband-ipi-plan.md) averages both bracket readings if both score at least 4.5 in joint Z and differ by ≤0.50 ms, otherwise it uses the qualifying reading with larger Z. Neither qualifies means abstain. Assess post hoc agreement, including the special cases SAV and a published target <2.3 ms. The 16 kHz arrays and the 512 kHz recording prefixes resampled to 64 kHz do not measure identical clicks.
4. For every file with both sides report the share, any and all readable trains matching the target within 0.15 ms inclusive (#1857's close agreement). Report nearest absolute difference and any raw miss rescued by doubling or halving the target under the same tolerance. Diagnostic only. Compare a real choice only where at least two trains have readings and at least one is strictly quieter than the maximum. Average absolute error within ties for loudest, then within **all** quieter trains. Gain in ms is quieter mean minus loudest mean. Also show match fractions under both choices. Give each file equal weight within group and each scored group equal weight. Use exact decimal inputs. Do not count trains as independent.
5. Expect a gain ≥0.075 ms (half the close-agreement tolerance) with a positive mean after deleting any one group and ≥4 groups. Otherwise fail the proposed advantage, or report inconclusive below four groups. Give all group gains, leave-one-group and recorder ranges where defined, and the exact fraction of group sign flips at least as large as observed, including ties. This last comparison needs exchangeable signs and is descriptive. Independently recount by comparing every maximum-level train with each quieter train.
6. Recompute groups' scores with unchanged membership but renewed eligibility (i) substituting `unclipped_ms` wherever numeric on the same accepted trains, else drop, (ii) dropping all Blake trains ≥5 ms, (iii) excluding any train with `near_15=1`, (iv) requiring both brackets to qualify and agree within 0.50 ms. For each, preserve the original group map, omit empty groups, report support. No rescue by variants.

Run `python3 -IB experiments/adeon-loudest/analysis.py` from the root with Python 3.11+, standard library. We can assess whether the dominant readout favors louder trains among the measured candidates. A test of who made it needs concurrent localized wideband observations.
