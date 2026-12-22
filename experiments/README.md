# Reproduce the findings

Run from the root of a clone with **Python 3.11 or newer**. We used Python 3.12.4. Keep source material outside the checkout. The commands below use the original researchers' files or small summaries of our own decisions. The [source ledger](../SOURCES.md) identifies which is which.

For the T02 [first-click timing test](../theories/current/first-beat.md), see the [inputs, commands and checks](first-beat-replay.md).

See [the skipped-turn replay](skipped-replay.md) for paired coda forecasts, missed starts and a search for overlapping pulses.

The [three-role order replay](three-order/README.md) measures sensitivity to missing starts, tests pulse separation and estimates which changes in repeat counts the pace comparison can detect.

## Start with one file

This reproduces the Dominica part of [W01](../discoveries/closing.md) and [F03](../theories/failed/one-click-left.md) from [Sharma et al.](../SOURCES.md#s01-dominica-dialogues). It needs no model, account or third-party Python package.

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S01"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/closing.py --dominica "$D/S01/sperm-whale-dialogues.csv"
```

Expect **115 eligible**, 41 without a forecast, **71/74** correct within two clicks. With close same-date comparisons, the result is 52/54 versus 32.67 expected. The exact one-click forecast gives 34/54 versus 7.83. Compare the [Pacific reversal](../theories/failed/one-click-left.md).

The [paired arrival audit](arrival-review.md) checks two alternative assignments in the May recordings and keeps the original marks.

## Other recordings

Keep `D` set as above. Make a folder for each archive you choose. Pass one or more options to [closing.py](closing.py). It checks the SHA-256 of each selected CSV or workbook before parsing it. Preserve the original bytes and line endings.

| Option | File or directory under `$D` | Expected within two | Matched vs expected |
| --- | --- | ---: | ---: |
| `--pacific` | [S02](../SOURCES.md#s02-pacific-codas) `S02/pacific_coda_data.csv` | 268/285 | 123/129 vs 105.17 |
| `--galapagos` | [S03](../SOURCES.md#s03-galapagos-codas) `S03/codasp.galapagos.20260423.csv` | 10/13 | No matches |
| `--may` | [S04](../SOURCES.md#s04-may-recordings) `S04/` with the worksheets below | 4/4 | 2/2 vs 0 |
| `--birth` | [S05](../SOURCES.md#s05-birth-encounter) `S05/Haifa_annotations.csv` | 79/84 | 72/76 vs 42.17 |

Example after downloading the [main Pacific CSV](https://osf.io/download/9hwmj/?version=2) from the credited archive and placing it in `$D/S02`.

```sh
python3 -I experiments/closing.py --pacific "$D/S02/pacific_coda_data.csv"
```

For the optional May replay, use `xlrd==2.0.2` in a virtual environment. The first worksheet gives click arrival times from column five onward. The 27 files follow the pattern `sw140a_Coda_2.xls`.

- `sw140a` numbers 2, 3, 15, 16
- `sw140b` numbers 7, 8, 11, 12, 13, 14, 25, 27, 28, 30, 31, 33, 36, 38
- `sw143a` numbers 1 through 9

We omit `sw140b` numbers 19, 21 and 26 as overlapping views. The [input checksums](inputs.sha256) are relative to `$D` and cover all 27 spreadsheets, the five source CSVs and the 12 W02 tag files. The [movement input check](#movement-input-check) covers both names of the retagged table and the 2016 tag for [recipient turns](#recipient-turns) and [pitch motion](#pitch-motion). The scripts do not fetch or execute source code.

To compare checksums for the files you have, run this from the checkout on macOS or Linux. Change the source prefix to the collection you are checking.

```sh
grep '  S04/' experiments/inputs.sha256 | (cd "$D" && shasum -a 256 -c -)
```

## Check input versions

The [launch list](launch-files.txt) selects 44 paths relative to `$D` from the [shared checksums](inputs.sha256). Adding later tags or aliases to the shared file leaves this selection unchanged. Check one file, a whole collection or several together with [check_inputs.py](check_inputs.py). It needs only Python 3.11 or newer. It reads local bytes without parsing the data or downloading anything.

```sh
python3 -I experiments/check_inputs.py "$D" S01/sperm-whale-dialogues.csv
python3 -I experiments/check_inputs.py "$D" S04
python3 -I experiments/check_inputs.py "$D" S01/sperm-whale-dialogues.csv S06
```

With the launch files these checks give **1/1**, **27/27** and **13/13** respectively. Omit the selection to check all 44 launch paths. Files outside that list are ignored, even when they have checksums in the shared file. Missing or changed inputs and unknown selections return a nonzero exit status. Retrieve the cited release from [SOURCES.md](../SOURCES.md) and check again if your copy differs.

**44/44 covers only the launch files.** Selecting `S06` checks the 12 W02 tag files. The [entry and movement replay](#entry-and-movement) checks the additional `sw16_103aprh10.mat` and the [S19A reannotation](../SOURCES.md#s19a-retagged-deployment) for the same deployment separately. The [April vertical array](#vertical-array) has its own [WAV manifest](vertical.sha256). See [which recordings overlap](../SOURCES.md#which-recordings-overlap) before combining data.

W01/F03 and W02 also verify their external inputs automatically. W01/F03 reads four CSVs and 27 workbooks across all five options. W02 with sensors uses the same dialogue CSV and 12 tag files. That makes 43 distinct files. The remaining launch file, `S01/DominicaCodas.csv`, supplied historical data for W04. The W03 and W04 scripts recompute summaries from this checkout. They cannot verify the original audio assignments. The summary scripts and `dive.py` without sensors require no external data.

The [newborn contact](#newborn-contact) and [call endings](#call-endings) readers use the same CSV checks. A local name such as `Haifa.csv` is fine if the bytes match `S05/Haifa_annotations.csv`. The manuscript has its own check.

To run the offline tests with synthetic inputs, use `python3 -I experiments/test_inputs.py`.

## Moved-boundary replay (T03)

This is an exploratory sensitivity analysis of [W01](../discoveries/closing.md), implementing the frozen plan in [PR #107](https://github.com/DenisSergeevitch/whales2human/pull/107); the result is in [PR #167](https://github.com/DenisSergeevitch/whales2human/pull/167). It reuses the same S01 development encounters and the single S05 birth encounter, so it is **not biological replication**. The scripts use only the standard library and the tracked `closing.py`; raw CSVs remain outside the checkout. The S05 [Haifa annotation CSV](../SOURCES.md#s05-birth-encounter) must be downloaded manually from its credited source and hashed before use.

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/moved_boundary_independent.py --dominica "$D/S01/sperm-whale-dialogues.csv" --birth "$D/S05/Haifa_annotations.csv" --baseline-only
python3 -I experiments/moved_boundary_independent.py --dominica "$D/S01/sperm-whale-dialogues.csv" --birth "$D/S05/Haifa_annotations.csv" --details --sweep --deletions
python3 -I experiments/moved_boundary_check.py --dominica "$D/S01/sperm-whale-dialogues.csv" --birth "$D/S05/Haifa_annotations.csv"
python3 -I experiments/moved_boundary_independent.py --self-check
```

The unjoined baseline must match W01: Dominica **71/74**, **52/54 vs 32.67**, O−E **+19.33**; birth **79/84**, **72/76 vs 42.17**, O−E **+29.83**. At the frozen 600 ms threshold, joined O−E is **+18.33** (94.8% retained) for Dominica and **+24.00** (80.4%) for birth. Any-voice O−E is **+13.67** and **+18.67**, respectively. The score rule says `survives`, but the final verdict is **`no verdict`**: literal trigger-gap cuts abstain in **74/74** and **84/84** forecasts. A separate post-forecast control recovers **66/66** and **69/69**, but does not validate trigger-gap detection. Birth is one encounter and recording deletion gives **6/17** within-deletion retention ratios below 80% (minimum **65.0%**). The first half-launch threshold on the sweep grid is approximately **2.30 s** for Dominica and **1.55 s** for birth.

For S05, `SegmentWhale` is an **overlap index**, not a proven caller; any-voice joining is a sensitivity control, and a recurring number does not establish continuity of caller. The independent checker reproduces the full report, including coverage, short-call, planted-cut, hit-to-miss, deletion, sweep and verdict logic, without importing either project module. The [results record](moved-boundary-results.md#review-comparison) includes both implementations’ counts, all 18 changed cases and all 24 date/recording omissions with omitted-forecast counts. These are calculation checks on reused encounters, not independent biological replication or uncertainty intervals.

## Which recordings count

The [Dominica dialogue file](../SOURCES.md#s01-dominica-dialogues) has 13 dates. Its development dates are 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26 and 2015-03-31. The six remaining dates from 2015-04-01 onward have already been scored. [F04](../theories/failed/dive-state.md) preserves the result. They cannot provide another unseen test. Do not select settings on them.

One event can appear on multiple tags. W01 keeps the first view of equal-length Dominica or May sequences whose gaps differ by less than 2 ms on different recorders that day. A study assigning calls to wearers must instead exclude disputed credits. Never count multiple views as independent evidence. The dialogue table is a partial annotation. An empty interval cannot establish silence.

[T-207 · First interval and preceding wearer motion](translator/README.md) reproduces the date splits and conflicting assignments from S19A, S01 and S06. The already scored dates remain exploratory.


Check the [source overlap table](../SOURCES.md#which-recordings-overlap) for shared events across archives, partial dates and the limits of the launch list. When linking a wearer to movement, check the tag and time window. For example, [dive.py](dive.py) stops 30 seconds before a suspected release flag when one is available. That pressure cutoff alone cannot establish when a tag detached.
## Next-role forecast

[T02](../theories/failed/next-role.md) uses the same [S01](../SOURCES.md#s01-dominica-dialogues) CSV and the seven development dates described above. The six later dates remain excluded. The [frozen plan](next-role-plan.md) defines the cue, four-second horizon, history features, date-wise logistic scoring, deletion sensitivity and cyclic rotation control.

```sh
python3 -I experiments/next_role.py "$D/S01/sperm-whale-dialogues.csv"
```

The command verifies the source SHA-256 before reading. Expect **1,503** candidate nonwearer rows, **230** issued opportunities, **174** scored opportunities on six dates and **56** censored rows: 51 with no marked start, two tied starts and three ambiguous targets. The date 2014-04-24 has no scored opportunities.

The primary equal-date Brier comparison is **0.210774** for history alone versus **0.219640** after adding the split flag, a gain of **−0.008866**. All six evaluable date gains are negative. The 999-draw rotation control reports mean null gain −0.000805, upper tail **0.983**, 165 movable opportunities across 25 movable blocks, 95 of them in 8 mixed blocks. A complete run also prints per-date fold scores, date-deletion scores, source-row locators, predictions, misses and counterexamples.

The first backward reselection incorrectly counted 175 scored rows because it missed the cross-role tied history at rows 1998/1999 before cue 2001. The corrected gate-2 result above is the expected output. This replay checks the same annotated recordings; it is not biological replication.

### Attribution-sensitivity replay

The [frozen sensitivity plan](next-role-sensitivity-plan.md) at commit `75e6ab2` keeps the selection and scoring contract fixed, then applies four post-selection censorship masks for the role-label concerns linked in [T02](../theories/failed/next-role.md#sensitivity-to-disputed-role-labels). With the same external CSV, run:

```sh
python3 -I experiments/next_role_sensitivity.py "$D/S01/sperm-whale-dialogues.csv"
```

Expect the unchanged unmasked selection of **230** issued opportunities, then kept issued/scored/censored counts of **229/173/56**, **224/171/53**, **219/163/56** and **213/160/53**. In that mask order, equal-date gains are **−0.008770**, **−0.008734**, **−0.007783** and **−0.007652**; rotation tails are **0.989**, **0.994**, **0.930** and **0.946**; support passes in all four. The third mask exactly reproduces the published 2014-04-29 deletion. This post hoc replay reuses the same recordings and is not biological replication.

### Fixed-model transfer replays

The fixed-model transfers in [T02](../theories/failed/next-role.md#fixed-model-transfer-coverage-in-april-and-may) are descriptive coverage-only checks. They are not independent biological replication or confirmation. Use **Python 3.12** exactly; the scripts reject other interpreter versions, keep raw inputs outside the checkout and verify source hashes before reading.

The April plan and script use `S22` for the table now listed as [S19A](../SOURCES.md#s19a-retagged-deployment). Keep the original download directory below. Fetch both pinned CSVs and run the April replay.

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S01" "$D/S22"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S22/dswp-2014-2016-retagged-maor-2025.csv"
python3.12 -I experiments/next_role_april.py "$D/S01/sperm-whale-dialogues.csv" "$D/S22/dswp-2014-2016-retagged-maor-2025.csv"
```

Expect the pinned S22 SHA-256 to verify, **134** `sw103a` rows in **14** recording segments and zero malformed or invalid recordings. The selection funnel is **87** candidates, **9** issued, **7** censored and **2** scored. Both scored rows are nonsplit; history Brier is **0.276051**, augmented Brier **0.276941**, gain **−0.000890**, and the 999-rotation upper tail is **0.531**. The correct interpretation is coverage only.

For May, place exactly the 27 launch-inventory worksheets listed under [Other recordings](#other-recordings) in `$D/S04`; do not add the overlapping `sw140b_Coda_19`, `_21` or `_26` views or any audio. Then verify every worksheet checksum, create an isolated Python 3.12 environment with `xlrd==2.0.2` and run the fixed-model transfer:

```sh
mkdir -p "$D/S04"
grep '  S04/' experiments/inputs.sha256 | (cd "$D" && shasum -a 256 -c -)
python3.12 -m venv "$D/.venv-next-role"
"$D/.venv-next-role/bin/python3.12" -m pip install xlrd==2.0.2
"$D/.venv-next-role/bin/python3.12" -I experiments/next_role_transfer.py "$D/S01/sperm-whale-dialogues.csv" "$D/S04"
```

The script itself requires Python 3.12 and xlrd 2.0.2. Expect all 27 worksheets to be inventoried, the eight blank-role worksheets and the two source-uncertain worksheets to be accounted without entering a scoring panel, and no malformed worksheet. In the primary panel expect **122** candidates, **39** issued, **11** censored and **28** scored rows, with edge exposure left 12 and right 3. On 2018-05-20 expect 19 scored rows, history Brier **0.212302**, augmented **0.215636**, gain **−0.003334**; on 2018-05-23 expect 9 scored rows, history **0.177165**, augmented **0.182824**, gain **−0.005659** and zero split openings. The primary rotation tail is **0.909**.

The alternative panel expects **92** candidates, **29** issued, **11** censored, **18** scored and rotation tail **0.917**; its 2018-05-20 arithmetic gain is **+0.005512** but every scored row is nonsplit and every outcome is nonwearer. The leave-out-25 panel expects **78** candidates, **25** issued, **10** censored, **15** scored and rotation tail **0.914**; its 2018-05-20 gain is **−0.005233**. In all panels the 2018-05-23 score is as above with zero split openings. Keep the dates separate. The equal-date means printed by the script average the date scores equally; they are distinct from the script's secondary pooled row-level score and are descriptive arithmetic summaries, not confirmation. The output is coverage only for the reasons in [T02](../theories/failed/next-role.md#fixed-model-transfer-coverage-in-april-and-may).

## Dive forecasts

[W02](../discoveries/dive.md) has two levels of reproduction.

```sh
python3 -I experiments/dive.py
```

The [45 derived events](dive-events.csv) have source row locators and three binary decisions. `fast` means the fifth click arrived under half a second from the first. `descending` means prior downward speed reached 0.9 m/s. `away` means at least 20 minutes to the next sustained visit to the top 10 m. This script recomputes **42 sound hits, 43 movement hits and 26.24 expected**. It counts every possible reassignment of fast labels within a tag and compares whole dates separately.

For the original sensor replay, download the 12 processed 2014 and 2015 `prh10.mat` files listed under S06 in [inputs.sha256](inputs.sha256) from [Jacobs et al.](../SOURCES.md#s06-depth-and-posture). Put them in `$D/S06`. Together they occupy about 577 MB. Install NumPy and SciPy in an isolated environment. The example also installs the optional May reader.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install numpy scipy xlrd==2.0.2
.venv/bin/python -I experiments/dive.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --tags "$D/S06"
.venv/bin/python -I experiments/closing.py --may "$D/S04"
```

We ran the pressure replay with NumPy 2.4.6 and SciPy 1.15.3. It reconstructs the three decisions on all 45 original rows. It replaces the first pressure sample, stops before possible tag release, and requires complete coverage. This run keeps the sample fixed. It cannot test the original caller assignments or independently reselect the excursions. The medians in the report come from the original continuous-time analysis.

## Calibrate a rare-event decision rule

[F05 check and limits](listener-sensitivity.md) · [#140](https://github.com/DenisSergeevitch/whales2human/pull/140). Zero forecast Brier .03846 vs history .05165, missing both events. A separate four-day synthetic sign rule cannot pass.

```sh
python3 -I experiments/listener_sensitivity.py
```

## Listener depth

[F05](../theories/failed/fast-listener.md) uses the [S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV from [Start with one file](#start-with-one-file) and the [S06](../SOURCES.md#s06-depth-and-posture) v2 tag files from [Dive forecasts](#dive-forecasts). Download the listed files manually to the same external `D` directory. The listener script checks SHA-256 against [inputs.sha256](inputs.sha256). It reads eleven of the twelve sensor files. The third-ranked 078b contributes only to the annotation inventory. No manual row selection or audio interpretation is needed to reproduce these calculations.

From the root with those inputs, run the following in a fresh virtual environment. Tested with Python 3.14.8 on macOS.

```sh
python3 -m venv "$D/listener-env"
"$D/listener-env/bin/python" -m pip install numpy==2.5.5 scipy==1.18.1
"$D/listener-env/bin/python" -I experiments/listener.py "$D" --details
```

[listener.py](listener.py) prints exclusions and, with `--details`, the disposition of each non-focal opening, the two predictions and both error flags at 0.5. Row numbers include the header. `first` and `fifth` indicate the first failed motion check. Positive `delta_m` means deeper. The [plan](listener-plan.md) defines the ridge fits and date split. [Further controls](listener-checks.md) reuse these dates. Expect the following before the date deletion checks for each run.

| Run | Deeper / scored | Brier gain from adding fast |
| --- | ---: | ---: |
| Primary | 2/37 | −.00001585 |
| Allow underway | 14/77 | +.01454037 |
| Alternate view | 2/35 | +.00111044 |
| Alternate allowing underway | 14/73 | +.00050714 |
| Isolated | 1/32 | +.00123607 |
| Isolated allowing underway | 5/58 | +.01338635 |

For a direct spot check, take dialogue rows 420, 904 and 466 on `sw15_061bprh10.mat`. Set `i = floor(10 * (TsTo + ICI1 + ICI2 + ICI3 + ICI4))`. With zero-based indices, subtract the median of pressure samples `i-4` through `i` from the median of `i+196` through `i+200`. Expect **+3.4735, +5.2650 and −4.1724 m**, respectively. A separate local recount using sliding medians, direct timestamp searches and augmented least squares matched all six sets of rows, depth changes and forecasts at printed precision. This is a calculation check on the same data. The command above runs the published analysis only.

## T-341 · Following a turn

[T-341](../theories/current/paired-turn-cue.md) · [Plan](paired-turn-cue/plan.md) · [Analysis](paired-turn-cue/turn.py) · [Check](paired-turn-cue/check.py)

Use an external `D` directory and the original [S01](../SOURCES.md#s01-dominica-dialogues) and [S19A](../SOURCES.md#s19a-retagged-deployment) tables below. Put the [S06](../SOURCES.md#s06-depth-and-posture) v2 `prh10.mat` files for 14_119a/b, 15_078a/c and 15_090a/b in `$D/S06`. Tested with Python 3.14.7, NumPy 2.5.3 and SciPy 1.18.1.

```sh
F=experiments/paired-turn-cue
S="$D/S01/sperm-whale-dialogues.csv"
R="$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I "$F/turn.py" "$S" "$R" "$D/S06" --details
python3 -I "$F/check.py" "$S" "$R" "$D/S06"
```

Seven of 112 paired openings qualified. None accelerated. One recipient turned with the caller, one turned against and five were neutral. The broad screen kept two accelerations out of 20, both from one pair on one date.

## T-357 · What follows a shorter reply?

[T-357](../theories/current/clarification-repeat.md) · [Plan](clarification-repeat/plan.md) · [Analysis](clarification-repeat/repair.py) · [Check](clarification-repeat/check.py)

Set `S19` to the [S19A](../SOURCES.md#s19a-retagged-deployment) retagged `dswp-2014-2016-retagged-maor-2025.csv` and `S05` to the [S05](../SOURCES.md#s05-birth-encounter) original `Haifa_annotations.csv`, both outside the tree. Python 3.14.7 standard library.

```sh
F=experiments/clarification-repeat
python3 -I "$F/repair.py" "$S19" "$S05" --details
python3 -I "$F/check.py" "$S19" "$S05"
```

Slow repeats occurred after 0/21 shorter and 2/35 equal-count replies on development. No comparable pairs met all criteria. Later dates gave 0/2 and 1/12 respectively. No eligible five-turn case tested the second prediction.

## Paired descent

[T01](../theories/current/paired-descent.md) uses the [plan](paired-descent-plan.md)
and [additional checks](paired-descent-checks.md). Follow [Start with one file](#start-with-one-file)
to set `D` and retrieve the [S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV.
From [Jacobs et al. v2](https://data.mendeley.com/datasets/msvscjgtfp/2)
([S06](../SOURCES.md#s06-depth-and-posture)), save six original files in
`$D/S06` outside the checkout. Use `sw14_119aprh10.mat`, `sw14_119bprh10.mat`,
`sw15_078aprh10.mat`, `sw15_078cprh10.mat`, `sw15_090aprh10.mat` and
`sw15_090bprh10.mat`. The script verifies every input against
[inputs.sha256](inputs.sha256). No manual pair selection. Tested on Python 3.13.1.

```sh
python3 -m venv "$D/paired-env"
"$D/paired-env/bin/python" -m pip install numpy==2.2.2 scipy==1.15.2
"$D/paired-env/bin/python" -I experiments/paired_descent.py "$D" --details
```

Expect 273 linked pairs, 97 after source checks, **0/1 fast and 0/5 slow**
eligible runs, no matched comparison. Without the onset gates expect
24/25 vs 4/72. Speed ten seconds earlier scores 97/97 on those broader
windows. Each detail row lists caller and listener tags, their S01 rows
(header is row one), tempo, selection, movement veto, run outcome and
depth (m), speed (m/s), pitch (degrees) for each tag at its first click.
Each section names its filter or time shift. A 0/0 means no opportunity.

The [coverage audit](paired-coverage-plan.md) and [sensor scan](paired-time-plan.md)
use the same files. We also verified this replay on Python 3.12.14,
NumPy 2.3.5 and SciPy 1.17.0.

```sh
python3 -IB experiments/paired_coverage.py "$D" --details
```

For each timing radius, `bracket 0` covers all 385 wearer openings.
`bracket 1` restricts the source to the span of matched starts. The
categories are original links kept, disputed credits or competing
clicks, a nearby start without a matching opening, and no nearby start.
At ±1 s expect 317 covered, 85 possibly clear and zero possible onsets.
In the separate motion scan `between` restricts the other tag to the
span of its matched starts. `inspect` lists the run start on that tag
and each inclusive interval of hypothetical first clicks in seconds
on both tag clocks. The source times use the rounded offset. Multiple
intervals may predict one run. These are targets for checking original
recordings. No sound is imputed.

## Descent reinforcement

[Descent reinforcement plan](reinforcement-plan.md) · [Results](../theories/current/descent-reinforcement.md) · [reinforcement_data.py](reinforcement_data.py) · [reinforcement_match.py](reinforcement_match.py) · [reinforcement_bounds.py](reinforcement_bounds.py) · [reinforcement_overlap.py](reinforcement_overlap.py) · [reinforcement.py](reinforcement.py) · [reinforcement_analogues.py](reinforcement_analogues.py) · [reinforcement_opposite.py](reinforcement_opposite.py) · [reinforcement_calibration.py](reinforcement_calibration.py) · [reinforcement_clock.py](reinforcement_clock.py) · [reinforcement_speed.py](reinforcement_speed.py). Use Python 3.13.5 from the root with an isolated standard-library environment. Keep the original bytes and check [source terms](../SOURCES.md) for S01 and S06 v2. Obtain the 12 S06 sensor files listed in [inputs.sha256](inputs.sha256) from [Jacobs et al. v2](https://doi.org/10.17632/msvscjgtfp.2) in data/S06. Retrieve individual numeric files or copy just those named members of the [archive](https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2). Halt if a hash differs. Full refits can take hours.

```sh
python3 -I -m venv --without-pip .venv
mkdir -p data/S01 data/S06 output/descent
curl -q -fsSL --proto '=https' --max-filesize 10000000 'https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv' -o data/S01/sperm-whale-dialogues.csv
grep -E '  S01/sperm|  S06/' experiments/inputs.sha256 | (cd data && shasum -a 256 -c -)
.venv/bin/python -I experiments/reinforcement_match.py data > output/descent/matched.txt
.venv/bin/python -I experiments/reinforcement_bounds.py data > output/descent/bounds.txt
.venv/bin/python -I experiments/reinforcement_overlap.py data > output/descent/overlap.txt
.venv/bin/python -I experiments/reinforcement.py data > output/descent/forecast.txt
.venv/bin/python -I experiments/reinforcement_analogues.py data > output/descent/analogues.txt
.venv/bin/python -I experiments/reinforcement_opposite.py data output/descent > output/descent/opposite.txt
.venv/bin/python -I experiments/reinforcement_calibration.py data > output/descent/calibration.txt
.venv/bin/python -I experiments/reinforcement_clock.py data > output/descent/clocks.txt
.venv/bin/python -I experiments/reinforcement_clock.py data --mode 1 > output/descent/refractory.txt
.venv/bin/python -I experiments/reinforcement_clock.py data --mode 2 > output/descent/pause.txt
.venv/bin/python -I experiments/reinforcement_speed.py data > output/descent/speed.txt
```

Run in order. The opposite-direction check reads matched.txt and analogues.txt. Both simulation clocks read calibration.txt. In bounds.txt look for the two zero-shift primary fixed rows, with capacities 7 and 12. In overlap.txt the 200-sample horizon gives maxima of 2,757 and 3,389 tenths of a second for twenty anchors. The primary 0 row in forecast.txt has errors 8.92736 and 9.16498. Compare screen and clock rows for simulation counts. In speed.txt, score all 0 gives the four errors for click-five speed and bound all 0 gives the best hindsight correction. The plans linked in the results distinguish exploratory follow-ups and preserve the original criteria.

## Listener annotation audit

[F05 comparisons](../theories/failed/listener-clock.md) · [plan](listener-clock-plan.md) · [script](listener_clock.py).
Use the [listener setup](#listener-depth) with just the seven primary
[S06 v2](../SOURCES.md#s06-depth-and-posture) files in `$D/S06` and
[S01 dialogues](#start-with-one-file). The filenames in [inputs.sha256](inputs.sha256)
end in `106aprh10.mat`, `114bprh10.mat`, `119bprh10.mat`, `061bprh10.mat`,
`078aprh10.mat`, `085aprh10.mat` and `090bprh10.mat`. Keep the year prefixes.
Add the [S19A table](../SOURCES.md#s19a-retagged-deployment) directly in D.
Tested with Python 3.14.6, NumPy 2.5.5 and SciPy 1.18.1.

```sh
f=dswp-2014-2016-retagged-maor-2025.csv
curl -fsSL "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f" -o "$D/$f"
"$D/listener-env/bin/python" -I experiments/listener_clock.py "$D" --details
```

Hashes are checked before analysis. Expect 2,417 unique links,
2,405 with usable intervals. Of the 44 longer S19A sequences, 25 match
S01 after removing 31 extra gaps. Expect 37 S01 and 38 S19A forecasts,
37 each after collapsing close marks. Brier savings then
−.00001585 and −.00033782. Each `==` starts a fresh selection.
`residual` prints S01 row, S19A row and extra intervals in µs.
`history change` gives both rows and the two prior (wearer, other)
counts. CSV rows include the header, sensor samples start at zero.
See [listener depth](#listener-depth) for the forecast and error columns.
No manual row edits.

## One-minute departures

For [T01](../theories/current/one-minute-departure.md), follow the [frozen plan](recipient-plan.md). Prepare the S01 file as [above](#start-with-one-file). Download the `prh` files listed under S06 in the [W02](inputs.sha256) and [additional](recipient/inputs.sha256) manifests from [Jacobs et al., v2](../SOURCES.md#s06-depth-and-posture) into `$D/S06`. The primary and alternate runs read 11 W02 sensor files (all except 078b) and nine later files. For the call-first test, only `--extra` needs `sw16_103aprh10.mat`. The archive's **Download All** ZIP also works. Keep only the listed sensor files. The program checks hashes before parsing.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install numpy==2.4.6 scipy==1.15.3
.venv/bin/python -I experiments/recipient/forecast.py "$D" --details
```

To repeat the label checks and the separate date, use [S2B](../SOURCES.md#s2b-click-spectra) and [S19A](../SOURCES.md#s19a-retagged-deployment). To preserve existing replays, the folder names and command output still use `S13` and `S14` respectively. [Compare sources by version](source-audit.md).

```sh
mkdir -p "$D/S13" "$D/S14"
curl -fLsS https://osf.io/download/8jmp7/ -o "$D/S13/codamd.csv"
curl -fLsS https://osf.io/download/eqvt5/ -o "$D/S13/clickspec.csv"
F=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/01abf1bbd6724ede58e8ae8c6710c88385349aa2/dataset/$F" -o "$D/S14/$F"
.venv/bin/python -I experiments/recipient/forecast.py "$D" --labels
.venv/bin/python -I experiments/recipient/forecast.py "$D" --extra --details
```

Tested with Python 3.12.14. `--early-only` limits the main run to training. No manual alignment or selection is required. Read `TsTo` as tag-file seconds. Sample zero is time zero. Use a trailing five-sample median, pitch in degrees and the last available sample at each decision. Files ending in `prh13` actually report 12.5 Hz. The rest report 10 Hz. Keep the W02 release buffers where available. Elsewhere we can check finite coverage but cannot independently date tag release.

| Primary records | Marks | Codas | Wearer | Short | Conflict | Coverage lost | Too deep | Turning | Within 70 s | Kept |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Seven early dates | 12,868 | 2,288 | 796 | 271 | 127 | 0 | 803 | 158 | 107 | 26 |
| Six later dates | 3,290 | 592 | 149 | 3 | 41 | 0 | 355 | 23 | 15 | 6 |
| S19A extra date | 659 | 134 | 47 | 38 | 1 | 0 | 47 | 1 | 0 | 0 |

Read exclusions left to right. Marks count annotated clicks on the chosen recorder. `--details` gives each decision and reports both squared errors on the evaluation rows. Training counts by tag (fast/slower) are 106b 1/1, 114b 0/0, 119b 0/0, 061b 1/7, 078c 3/0, 085a 2/4, 090b 3/4. Expect the following later rows, all slower and all negative.

| Date | Tag | S01 rows | Maximum depths in the next minute (m) |
| --- | --- | --- | --- |
| 1 and 7 April 2015 | 091b, 097a | None | — |
| 10 April 2015 | 100b | 3011, 3043 | 2.692, 2.501 |
| 24 April 2016 | 115b | None | — |
| 12 May 2016 | 133b | 3700, 3744, 3766 | 1.334, 1.740, 2.438 |
| 13 May 2016 | 134a | 3803 | 2.126 |

Both primary Brier scores are **1/484**. For example all ten neighbors of row 3011 have outcome zero, so its smoothed probability is 0.5/11. Its opening was slow and its outcome zero. Both forecasts therefore lose (1/22)². See [the controls and six observations of two crossings](../theories/current/one-minute-departure.md). A separate calculation parsed times as rational numbers, used explicit rolling medians, tested every 10 s window and computed losses as fractions. It matched selection and scores in all variants. This verifies the calculation on the same records.

**Attribution checks.** In each date partition match S01 to S2B by exact tabulated duration and click count, unique on both sides. All 1,058 early and 238 later matches were role 1. In `--extra`, S01 and S19A agree on all 3,733 mutually unique tag/onset roles. The focal field is blank in 157 matches on 133b, including the three scored there. These checks use overlapping annotations. An offset-supported prefix that both tags credit to their wearer remains disputed (37 on 119b, 8 on 090b, 6 on 091b). Those role-1 rows cannot trigger a forecast. Cross-tag checks use the whole day retrospectively and never enter the predictor.

## Review windows

The [coverage audit](../theories/current/dive-windows.md) reuses the setup for [one-minute departures](#one-minute-departures). Use S01, S19A and **all 22** S06 files in the [W02](inputs.sha256) and [additional](recipient/inputs.sha256) lists, including 078b and 103a. S2B is only needed for the separate label audit. For the row-level comparison download @sliday's [S94 table](../SOURCES.md#s94-departure-keys) outside the checkout. The analysis runs offline.

```sh
O="$(mktemp -d)"
curl -fLsS https://raw.githubusercontent.com/sliday/whales2human/bde65b8804d73c7b022271f80384abaf8b9737cd/experiments/departure-events.csv -o "$O/events94.csv"
.venv/bin/python -IB experiments/recipient "$D" "$O/run" --events94 "$O/events94.csv"
cmp "$O/run/primary/windows.csv" experiments/recipient/windows.csv
```

The output directory must be new to protect any completed forms. Omit `--events94 "$O/events94.csv"` if the table is unavailable. This still checks the pinned digest of the 87 early keys. Only the full command compares the **174 fast flags** directly. Expect 54 shared exits among 55 early primary dives, **5 and 27 of 94** before and after, **11 and 21 of 81** up and down, and **1,075/2,673** complete prefixes versus 230.54 expected. `cmp` should print nothing.

- `summary.json` gives counts, controls and scores. In `primary/directions.csv`, find tag 061b samples 173569 and 110812. Compare `fast_other_before10` and `fast_other_before30` (S01 row numbers). Pairs read **before after** for time windows, **up down** for depth comparisons and equal budgets. A blank pair means the comparison was unavailable. `rule94` records our reconstruction, including on later dates. The published table has early keys only.
- `daily.csv` gives the per-date counts in the [report](../theories/current/dive-windows.md#what-a-click-first-search-can-cover). `exits.csv` and `excluded.csv` list sensor decisions. `target.csv` and `away20.csv` give later predictions. `yield.csv` reports time, prefixes and shifted expectations by tag. The alternate folder uses the first suffix instead of the last on each date. The extra date, 103a, goes in the later group for this audit only.

### Event and window rules

Use the [same clocks and trailing pressure filter](#one-minute-departures). Mark the first sample deeper than 10 m after at least `ceil(5 × fs)` consecutive samples at ≤10 m. Require finite pressure and pitch from −90 to +70 s, rounding to the preceding sample. Stop at the next such shallow run. Find the first sample at ≥30 m in the next 60 s with depth >20 m through the following 10 s. Count each excursion once per half-open minute on either side. All roles enter the broad count. The original forecast still requires another role, no conflicting mark, both motion checks and 70 s spacing.

Pair the last ≥30 m sample before a shallow return if the preceding 10 s stayed >20 m, return follows within 60 s, the two crossings are ≥120 s apart and both have full ±60 s coverage. Compare the 60 s after reaching 30 m going down to the 60 s before leaving it going up. Assign each one-second slice by median filtered depth. In each 10 m band from 30 to <90 m keep the same number of seconds on each side, using the smaller available count and starting nearest the crossing. Select seconds without reference to labels.

For the [index](recipient/windows.csv) take every covered exit, including misses. Merge touching or overlapping intervals [−90, +120) s per tag. Use the same rule with +30 s for the shorter schedule. File seconds start at zero. `check_tail=1` flags an interval beyond the last ≥30 s run at ≥10 m, a conservative cutoff tested separately. For each full prefix of duration *d*, sum `max(0, L − d) / T` over merged windows of length *L* on its tag of length *T*. This is the expected coverage under one uniform circular shift of the schedule per tag. Sum over prefixes. The shift preserves the time budget and window spacing. It cannot preserve unknown annotation effort.

### Movement control

Fit the first seven dates only. At 10 m take speed over 2, 5 and 10 s, depth range over 30 s and `log(1 + seconds shallow)` capped at 60 s before taking the log. Add mean pitch over the last second and its change from five seconds earlier. Repeat with both pitch features delayed 20 s. Standardize on training rows. Minimize weighted logistic loss plus half the sum of squared slopes, leaving the intercept free. Give every training date the same total weight with mean row weight one. Average Brier error within each later date, then over dates with eligible cases. For the secondary endpoint require 1,205 s of coverage and no five-second shallow visit starting before 1,200 s.

A separate local calculation using explicit sliding medians, rational timestamps and Newton updates matched all retained exits, temporal comparisons and depth matches on both panels. Its predicted probabilities differed by less than 3 × 10⁻⁹. The commands here run the published method. Both calculations use the same observations.

### Blind review

The broad index is for locating material. For a blinded check, the operator uses `primary/operator/cuts.csv` to extract **350** shuffled 70 s clips from separately obtained, synchronized sound. First verify tag attachment, recording gaps and the audio clock. Keep the operator key, tag names, side, times and earlier marks away from raters. Give each rater only ID-named clips and a copy of `primary/rater/review.csv`. No audio is included.

Enter space-separated fifth arrivals in seconds from clip start in `fifths_s`. Score only [5, 65) s. Mark `COMPLETE` only for a fully checked, usable minute. Leave that field of times empty for a checked minute with no detections. Use `PENDING`, `UNCLEAR` or `NO_AUDIO` with no times otherwise. Only complete pairs count. The key applies the depth masks to the central minute for the matched comparison.

```sh
P="$O/run/primary"
.venv/bin/python -IB experiments/recipient/review.py "$P/operator/key.csv" "$P/rater/review.csv"
```

On the pinned inputs the blank form should give **350 pending, zero completed pairs**. A minute can be scored even if a five-second handle falls before the file start or after its end. Skip only that review clip. A clip ending exactly at file end fits. The scorer leaves incomplete pairs out. Replace the second path with a completed copy to score it. The three comparisons read down before/after, up before/after and matched down/up, respectively.

### Audit missing annotations

The [audio audit](../theories/current/annotation-coverage.md) uses the 47 [WhAM placements](recipient/wham.csv) to check coverage. Follow [the two replay paths](recipient/README.md) to verify the unmarked ascents from the tables or rebuild the audio links from all 1,501 WAVs. The separate [56-clip operator list](recipient/blind-cuts.csv) requires continuous recordings for new ratings.

## Rebuild tagged paired starts

[W03 / W02 check and limits](source-replay.md) · [#139](https://github.com/DenisSergeevitch/whales2human/pull/139). 13/13 tagged pairs matched. On 45 fixed trips sound scored 42 vs 43 for movement, or 40 vs 41 excluding two disputed calls.

```sh
python3 -I experiments/source_replay.py "$D/S01/sperm-whale-dialogues.csv"
```

## Paired starts

```sh
python3 -I experiments/paired_starts.py
```

[W03](../discoveries/paired-starts.md) uses [19 derived opportunities](paired-starts.csv). The `earlier` and `later` columns refer to source row numbers or local reconstructed May tracks. `lag_ms` is the delay from the earlier to the later start. `margin_ms` subtracts the earlier voice's first gap from that delay. `both_split` records whether both new calls met the split-five definition.

The script rotates outcomes cyclically within each recording, preserving their order. Expect **3/4 versus 0/15**, a mean of 0.98 among the four under rotation, and **3/8** at 300 ms. The rotation replay takes the acoustic analysis as input. A new interpretation of the tracks should preserve the original scoring alongside the proposed change.

## Overlapping clicks

[T-22](../theories/failed/click-separation.md) forecasts the next mark during overlapping calls. See the [original rule and later checks](separation-plan.md). From the repository root, use the [S01 CSV](#start-with-one-file) and all 27 [S04 worksheets](#other-recordings) above. For the retrospective check of one encounter save the [S05 CSV](../SOURCES.md#s05-birth-encounter) as `$D/S05/Haifa_annotations.csv`. For the earlier movement check place the seven [S06](../SOURCES.md#s06-depth-and-posture) files for 106a, 114b, 119a, 061b, 078a, 085a and 090a in `$D/S06`. Keep original names and bytes. [separation.py](separation.py) checks each input against [inputs.sha256](inputs.sha256). The only manual step is acquiring the files.

```sh
python3 -m venv "$D/separation-env"
"$D/separation-env/bin/python" -m pip install xlrd==2.0.2 numpy==2.4.6 scipy==1.15.3
"$D/separation-env/bin/python" -I experiments/separation.py "$D" --details --movement --birth
```

Tested with Python 3.12.14. For tagged timing alone omit both `--movement` and `--birth` and install just xlrd. Expect these two `total` rows in the full run. Each row gives issued, scored, earlier, later, wins, ties, losses, mean absolute errors in ms for keep, away and toward, then gain for away.

```text
total 136 106 47 59 43 0 63 23.09264 24.82309 22.49572 -1.73045
total 537 490 233 257 227 0 263 41.41971 41.82252 41.69826 -0.40281
```

`--details` lists all original predictions by file, source rows (including header), click numbers starting at one, projected times relative to forecast, signed step, observed time or unknown, gain and a flag for another role's mark within 8 ms of the outcome. It also prints scores after displacing the other voice. The movement split gives 18 scored in descent and 76 otherwise.

Add `--birth-labels` to repeat the [overlap reconstruction](#check-the-birth-labels-alone) at the original 490 scored forecast times. This option includes `--birth` and leaves the original scores unchanged. With `--details` it also lists pairs whose labels changed.

```sh
"$D/separation-env/bin/python" -I experiments/separation.py "$D" --details --movement --birth-labels
```

All 5,731 full-record labels match. With marks available at forecast time, B's label changes in 16/490 pairs and A and B have the same label in 9/490. Treat S05 as a retrospective check of annotated intervals. These labels cannot identify individual whales.

## Overdue click

Use the S01 download at the top of this page and the bundled W03 pairs.

```sh
python3 -I experiments/overdue.py "$D/S01/sperm-whale-dialogues.csv"
```

Expect [13 pairs](../theories/current/overdue.md), 2/3 opening-max hits,
2/7 first-gap hits and 1/2 whole-coda hits. Slack is B's lag minus the
timer in milliseconds. An alarm also requires A's second click still pending.
The separate repeat check prints four negative updated B1 margins and
one negative frozen B1 margin. A negative A2 margin also vetoes an alarm.

## Recipient pace

[T02 · next marked opening](../theories/failed/recipient-pace.md) tests the
[frozen forecast](recipient-pace-plan.md) and a later [hindsight bound](recipient-pace-check.md).
Use the external `D` and [S01 dialogue CSV](#start-with-one-file) above.
From [Jacobs et al., S06 v2](../SOURCES.md#s06-depth-and-posture) manually
download the `prh10.mat` files in [inputs.sha256](inputs.sha256) except
`sw15_078bprh10.mat` into `$D/S06/` with their original names. No audio or
manual event selection. [recipient_pace.py](recipient_pace.py) checks all 12
inputs before scoring. Tested on macOS with Python 3.14.11.

```sh
python3.14 -m venv "$D/pace-env"
"$D/pace-env/bin/python" -m pip install numpy==2.4.4 scipy==1.17.1
"$D/pace-env/bin/python" -I experiments/recipient_pace.py "$D" --details
```

Omit `--details` for just the counts and scores. With it, `cue` lines give
one disposition per incoming start. The tables identify previous, incoming
and next CSV rows (header = 1), arrival lag, interleaving flag, observed span,
both predictions and absolute errors in ms. For a hand check sum `ICI1` to
`ICI4` on rows 1759, 1760 and 1761: **1,178.30 / 171.20 / 1,178.43 ms**.
The first five arrivals use `TsTo` plus cumulative gaps. A competing click
must be on another row, within 2 ms and already marked at the cutoff; for
outcome quality include the 2 ms after target click five. Cross-tag disputes
are a retrospective source screen.

For activity count starts in the preceding 16 s of that exact `REC`. Use
only the immediately preceding spans for trend and other-voice history, with
missing flags for unavailable openings. Sensor sample `i = floor(10 × TsTo) − 10`
is zero based; take medians at `i−4…i` and `i−54…i−50`. Apply the release
cuts in [dive.py](dive.py). Fit on other dates only. The final `hindsight`
lines describe a separate calculation that uses outcomes.

| Run | Scored | Repeat / history / with cue, ms | Best common blend saving vs repeat, ms |
| --- | ---: | ---: | ---: |
| First instrument per date | 114 | 51.1192 / 99.8016 / 98.1129 | 0.7694 |
| Lag over 250 ms | 99 | 50.3745 / 97.9521 / 95.9743 | 0.5854 |
| No interleaving | 102 | 46.4781 / 93.6742 / 94.1644 | 1.0082 |
| Last instrument per date | 91 | 54.3801 / 118.8271 / 112.1562 | 1.8302 |

Expect **19/128** whole-date flips and **492/1,000** local rotations at least
as favorable, including the observation. A separate local check enumerated
consecutive wearer starts with decimal timestamps, solved augmented least
squares and bounded the blends by linear programming. All four row sets and
predictions agreed to printed precision. The command above reproduces the
published method; the second implementation was a calculation check on the
same recordings.

### Two tags and later dates

For the [follow-up](recipient-pace-transfer.md), keep that environment and
the S01 dialogue file. In `$D/S06/` include **all 12** S06 files in
[inputs.sha256](inputs.sha256) and the **ten additional** S06 files in
[recipient-pace.sha256](recipient-pace.sha256), from the same
[Jacobs et al. v2 archive](../SOURCES.md#s06-depth-and-posture). Use the
original names including `prh13` for `133b` and `134a`. Also fetch the
single [S19A table](../SOURCES.md#s19a-retagged-deployment) outside the checkout.
The [plan](recipient-pace-transfer.md), directory, option and output labels
retain the earlier name `S14` for this same file.

```sh
mkdir -p "$D/S14"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S14/dswp-2014-2016-retagged-maor-2025.csv"
"$D/pace-env/bin/python" -I experiments/recipient_pace.py "$D" --transfer --details
```

Fit once on the same 114 turns (cue coefficient **+0.053707**). The
six later S01 dates are already used; S19A `sw103a` is reported separately.
Use S19A roles for forecasting on that tag only. At 12.5 Hz, take six
samples ending at `floor(12.5 × (TsTo − lag))` for each lag of 1 and 6 s.
The additional sensor files have no release flag. We require finite data
and assume that the tag was still attached. We checked the following
values independently with decimal times and augmented least squares.

| Sample | Returns | Repeat / history / with cue, ms |
| --- | ---: | ---: |
| Later S01 | 24 | 18.3169 / 102.5896 / 95.3036 |
| Within those 24, two-tag candidates | 5 | 6.7564 / 181.2990 / 181.8061 |
| S19A `sw103a` (output `S14`) | 1 | 49.3361 / 78.3278 / 111.7538 |

For the [revised movement comparison](../theories/failed/recipient-pace.md#may-12-clock-check),
add `--s14-clock` to the transfer command. This requires the same files.
The 52 `clock` lines give REC, S01 and S19A line numbers and starts in
seconds. Check `Focal` against `Whale` on both S19A tags. Keep S01 roles
on `sw133a`; subtract **7,446.3355 s** for its 10 Hz sensor lookup only.
`motion` gives cue line, clock, depth, pitch and both changes. Expect
**18.3169 / 133.1726 / 128.1301** on the same 24. A separate calculation
translated all `sw133a` clicks to S19A time, rebuilt successive wearer
starts and matched the predictions and all five date omissions. Both
`133b` and `134a` already used their recorded 12.5 Hz rates.

`link` shows the three S01 lines and their matches as `line:role` or `-`.
For each anchored pair, `displaced` counts matches in bins −10 to −1 and
+1 to +10 seconds around the selected bin. Expect 6 linked cues on the
original dates and 10 later. Nine later triples reach `timing`. After
the margin in ms, read depth (m), pitch (radians) and their five-second
changes, first on the recipient tag, then on the other tag.

Hand check: subtract `TsTo` on lines 2797, 2798, 2799 from 2727, 2728,
2729 respectively. Remove the common 2,000 seconds and the differences
are 196.1, 201.1 and 196.2 ms. Interpolate the flanking differences at
2728 on the first clock; subtract that value from 201.1 to get **4.9131 ms**.
`positions_ms` repeats the subtraction at corresponding clicks 1–5. Only
position 1 controls inclusion. A separate local check searched the
four-dimensional gap vectors, solved for clock offset, drift and cue
margin as three simultaneous equations, and matched all 45 margins and
both sensor histories for each triple. See [interpretation and limits](../theories/failed/recipient-pace.md#can-we-check-who-made-all-three-calls).

## Split switch

[T02](../theories/current/split-switch.md) tests the tag wearer's next opening
after another role's fifth arrival. Reuse the S01 dialogue CSV downloaded in
[Start with one file](#start-with-one-file) and keep the source outside the
checkout. The scripts reject a changed checksum. Tested on Python 3.11.1
with NumPy 2.2.6, no manual annotations or other dependencies.

```sh
python3 -m venv "$D/split-env"
"$D/split-env/bin/python" -m pip install numpy==2.2.6
"$D/split-env/bin/python" -I experiments/split_switch.py "$D/S01/sperm-whale-dialogues.csv" --details --sensitivity
"$D/split-env/bin/python" -I experiments/split_switch_check.py "$D/S01/sperm-whale-dialogues.csv"
```

The [frozen primary plan](split-switch-plan.md) gives seven scored returns,
0/2 after split cues and 0/5 after other cues, equal-date Brier 0 vs 0.
The [broadened sensitivity](split-switch-sensitivity.md) gives 105 returns,
7/24 vs 10/81, Brier .07866787 history vs .07750676 with cue, sign-flip 42/128.
At a one-second margin the gain reverses to −.00272153. The separate
[post hoc count](../theories/current/split-switch.md#could-shifting-the-cue-produce-just-as-many-matches)
prints four blocks, 19 returns and 1 match vs 1.333333 under rotation.
Only one block can change that count. Of 270 offset combinations, 240
tie or beat it. The planned multi-date model rotation remains unavailable.
The independent checker reproduces both sets of triples and probabilities
using Decimal timestamps and an augmented least-squares design. It also
shifts the returns instead of the cues and combines the four frequency
tables. Expect `1 observed, 4/3 expected, 240/270 tied or higher`. The
checker verifies the overall mean from the split counts in each group.
Detailed case rows give source locators (header is row one), derived labels
and probabilities. Both tests are exploratory on reused dates.

With `--details`, the [timing audit](../theories/current/split-switch.md#had-the-return-already-started)
also prints excluded matches. The sole regular-to-split match with a split
cue was already underway (rows 1783/1784/1785, −568.770 ms). With any
valid prior, expect 23/30 vs 11/88 among returns already underway and
1/6 vs 5/12 in the next 250 ms. The checker recounts each band separately.
The scores above exclude both early groups.

### Prior motion and click order

The same detailed S01 command prints all 23 early matches. Read B4−A5 as
the time the second voice finished its first short gap minus the time of the
first voice's fifth click. Seven leads exceeded 2 ms, five of 15 after
screening. The checker recomputes signed margins using decimal prefix sums.

To add the [motion comparison](../theories/current/split-switch.md#does-prior-movement-explain-the-forecast-gain),
use Python 3.12 (tested with 3.12.16). Keep `D` as above. Retrieve the seven
`prh10.mat` files below from [Jacobs et al., S06 version 2](../SOURCES.md#s06-depth-and-posture).
The following uses the public **Download All** ZIP (about 3 GB) and extracts
only those files (about 328 MiB). Skip downloading and extracting if the
files already exist in `$D/S06`. Both programs check the [pinned hashes](inputs.sha256).

```sh
mkdir -p "$D/S06"
curl -fLsS https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2 -o "$D/S06-v2.zip"
for tag in sw14_106a sw14_114b sw14_119a sw15_061b sw15_078a sw15_085a sw15_090b
do
    unzip -jn "$D/S06-v2.zip" "*/${tag}prh10.mat" -d "$D/S06"
done
python3 -m venv "$D/motion-env"
P="$D/motion-env/bin/python"
"$P" -m pip install numpy==2.3.5 scipy==1.17.0
"$P" -I experiments/split_switch.py "$D/S01/sperm-whale-dialogues.csv" --details --sensitivity --tags "$D/S06"
"$P" -I experiments/split_switch_check.py "$D/S01/sperm-whale-dialogues.csv" --tags "$D/S06"
```

Expect 7/7 primary and 102/105 broader returns with coverage. For the 102,
motion-adjusted Brier is .07107497 vs .07200714. Excluding 22 triples with
competing marks or disputed history gives .08694207 vs .08698232. Read
`mark` as two CSV rows with near-coincident clicks and `history` as a flagged
earlier row. Compare the checker's `motion` and `adjusted-screened` lines by
prior, cue and target row. The last two columns are the paired probabilities.
The [primary plan](split-switch-plan.md) and [later checks](split-switch-sensitivity.md)
record what was known before each step.

## T-15 · Copy the early click count

Use the [S01 download above](#start-with-one-file), Python 3.11+ standard library only.

```sh
python3 -I experiments/count.py "$D/S01/sperm-whale-dialogues.csv" --rows
```

Expect `all 114 38 82 104 -22` (triples, disagreements, copy hits, own hits,
net) and `rotated mean hits: 61.0`. Omit `--rows` to skip the individual
forecasts. [Plan](count-plan.md) · [Failure and checks](../theories/failed/count-copy.md)

## Inside the opening

[W03 follow-up and misses](../theories/failed/inside-opening.md) ·
[Initial plan](inside-opening-plan.md) · [Later checks](inside-opening-checks.md)

From the root on a system with curl, using Python 3.14.6 here, run

```sh
D="$(mktemp -d)"
python3 -m venv "$D/env"
PY="$D/env/bin/python"
"$PY" -m pip install xlrd==2.0.2 numpy==2.5.5 soundfile==0.14.0
"$PY" -I experiments/lead-runs/fetch.py "$D" tables may
"$PY" -I experiments/inside_opening.py "$D" --details
"$PY" -I -B experiments/inside_marks.py "$D"
```

The existing downloader verifies the [29 tables](lead-runs/inputs.tsv)
and [eight FLACs](lead-runs/may-mono.tsv). Only `sw140b_Coda_25.flac`
and `sw140b_Coda_27.flac` from the latter set enter the audio check.
The forecast alone needs `tables` and xlrd. No manual labels to add.
For Windows use the environment's `Scripts/python.exe` and an external
directory. Use original bytes, including line endings.

[Forecast](inside_opening.py) · Expect 141 and 25 scores. Repeat / shared /
updated mean absolute error in ms is 16.366445 / 28.570523 / 20.312082
and 20.387737 / 19.221601 / 18.611503. Details give every scored row,
the prior rows, intervals and three errors. Count the header as row 1.
Integer nanoseconds preserve arithmetic. Sensor precision is lower.
No model fit. The whole-gap transfer control gives 276/360 as good or better.

- One tag per date, separated by the [launch rules](#which-recordings-count).
  Take the seven [S01](../SOURCES.md#s01-dominica-dialogues) development
  tags listed in the report. No later S01 dates. Transfer uses
  [S19A](../SOURCES.md#s19a-retagged-deployment) sw103a only and
  [S04](../SOURCES.md#s04-may-recordings) sw140b and sw143a, first
  sheets. Remove alternate views (540 and 88 calls), disputed sheets
  140b/27 and 143a/8 (116 calls) and 243 more on incompletely labelled
  sheets. Other same-day tags can veto wearer credits. Same length ≥4
  clicks with every gap within 2 ms triggers review and exclusion.
- Sort by start within REC or sheet. Take adjacent starts with exactly
  one role 1 (May Focal = 1). The other label can pool individuals.
  For each role require its latest prior call to have ended before A
  and started within 16 s of its own return. First gaps 15–1000 ms.
  Reject another row's marks within 2 ms of any opening click in the
  four calls. Later clashes, complete histories and cross-tag screening
  are retrospective eligibility checks. Missing marks cannot prove silence.

| First exclusion or result | Development | Transfer |
| --- | ---: | ---: |
| Recordings / calls / clicks | 103 / 2,490 / 13,969 | 27 / 445 / 2,433 |
| First in recording / incompatible roles | 103 / 1,274 | 27 / 192 |
| Invalid A2 / wrong order / third start | 4 / 894 / 3 | 1 / 190 / 1 |
| B2 already marked / missing recent history / unusable history | 18 / 26 / 1 | 4 / 5 / 0 |
| Tied start / clash by A2 / missing or out-of-range B2 | 0 / 22 / 0 | 0 / 0 / 0 |
| Double credit / later clash | 1 / 3 | 0 / 0 |
| Scored pairs / distinct calls including history / recordings | 141 / 448 / 34 | 25 / 77 / 8 |

The extra separation check requires a unique S19A match by tag,
start and each gap within 2 ms, equal count and compatible wearer
flag. Use median within-click pulse spacing from ≥2 values in 1–8 ms
or May's worksheet IPI in that range. Require ≤0.05 ms change per role
and >0.10 ms across all opposite-role comparisons. In order, unresolved,
history mismatch, insufficient separation and pass counts are
10/69/35/27 and 4/14/4/3. This check uses later data only for auditing.

[Case replay](inside_marks.py) · Expect old-beat margins +72.2484,
−20.2369 and +61.25 ms, and 2/4, 0/4 and 0/2 possible order reversals.
The May windows were selected by inspection. Keep the strongest
absolute sample differences above .003, suppress ±20 ms, then split
at the largest adjacent ratio of ranked levels. Split the earlier
groups at their largest gaps. Halving or doubling the threshold keeps
the ten difference peaks. With median-subtracted pressure instead,
halving yields 15 peaks and abstention. The [checks](inside-opening-checks.md)
specify the shape metric, decoys and timing tolerances.

**Independent calculation.** A separate local SQLite reconstruction
with window functions and mark exclusions matched all 166 sets of
locators and errors to printed precision. A grid of 100,001 weights
recovered both hindsight minima within 0.00001 ms. A separate integer
audio search, bit-mask enumeration and FFT correlations agreed on the
May locator, candidate counts, order tests and shape ranks. Grouping
samples by 20 ms of continuous quiet instead of peak separation merged
two earlier peaks, leaving +50.12 ms for May. No additional encounters.
These commands run the published methods only.

## Slower restatements

[T02 / #302](../theories/failed/slower-restatement.md) scores completed
intervening codas. Use the [S01 dialogue CSV](../SOURCES.md#s01-dominica-dialogues)
from the first example and the [S19A retagging](../SOURCES.md#s19a-retagged-deployment).
Python 3.11+ standard library only. Keep both inputs outside the checkout.

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S01" "$D/S19A"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/retag.csv"
python3 -I experiments/slower_restatement.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retag.csv" --cases --audit
```

The script verifies both SHA-256 values. Expect 1/29 vs 1/118 in S01,
+1.923 points by date, sign tail 8/16. S19A sw103a gives 0 brief
and 4 longer cases. Remove both flags for summaries only. `--cases`
lists CSV lines A, B and C (header = 1), exposure, slow and fast hits,
prior line P and prior slowing, inclusion in the disjoint and wearer
checks, and the paired A line. A dash means unavailable. The adjusted
line sums signed differences. `--audit` separately prints the overlapping
S19A lines for the two hits and one counterexample including available
prior codas. Expect eleven unique matches with agreeing focal flags.

## Fourth click

[W04](../discoveries/fourth-click.md) comes with [counts by source and day](fourth-by-day.csv). Each row records the number of sharp and mild openings, the number in each group reaching seven, the matched subset and its reference. The reference is stored in sixths because a case can have one, two or three comparison calls. Divide the sum of `expected_sixths` by six.

```sh
python3 -I experiments/fourth.py
```

The four Caribbean groups give **51/107 versus 34/1,293**, with **48/99 versus 12 expected** after matching. The summary replay does not regenerate the original pairings or the reassignment of clicks hidden by overlap. Use [the selection rules](../discoveries/fourth-click.md) and [sources](../SOURCES.md) to challenge those steps.

### Fourth click and the other voice

[T-209](../theories/failed/fourth-return.md) · [Plan and diagnostic](fourth-return-plan.md).
Place [S01](#start-with-one-file) under `$D/S01` and
[S19A](../SOURCES.md#s19a-retagged-deployment) directly under `$D`
with the command below. For May, download the
[27 S04 sheets](#other-recordings) and four [S04 audio files](../SOURCES.md#s04-may-recordings)
into `$D/S04`. Use `sw140b_Coda_11.flac`, `sw140b_Coda_13.flac`,
`sw140b_Coda_25.flac` and `sw143a_Coda_7.flac` from the
[audio manifest](third-click-audio.sha256). The replay checks the
original bytes. No manual relabeling. Tested on Python 3.14.6.

```sh
D="$HOME/whales2human-inputs"
f=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f" -o "$D/$f"
python3 -m venv "$D/return-env"
py="$D/return-env/bin/python"
"$py" -m pip install xlrd==2.0.2 numpy==2.5.5 soundfile==0.14.0
"$py" -I experiments/fourth_return.py "$D" --details
```

Append `--dev-only` to omit May and its inputs. Expect 185 early and 28
May triples. On the 27 and seven sharp cases, the delay saves 40.362
and 37.842 ms, with exact rotation tails .36955 and 1. Each `case`
line locates previous B, A and returning B by row including header,
then gives A/B roles, sharp and seven flags, history forecast, wait,
two absolute errors and saving in µs, followed by the source check.
Mild rows show the hypothetical delay as a control. Summary errors
weight dates equally and are in ms.

## Recipient latency (T-80)

The retrospective recipient next-start test is documented in [the frozen plan](recipient-latency-plan.md) and [result](../theories/failed/recipient-latency.md). The observed 10-s return selects the recipient role; this is not a real-time forecast at click five. With the pinned S01 CSV outside the checkout:

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/recipient_latency.py "$D/S01/sperm-whale-dialogues.csv" --rows
python3 -I experiments/recipient_latency.py "$D/S01/sperm-whale-dialogues.csv" --rows --exclude-disputed
python3 -I experiments/recipient_latency.py --self-check
```

The default preserves the original **127 unique recipient starts**, 24 fast and 103 slow cues, 63 starts within two seconds, gain 0.046205 log² and pooled coefficient -0.669878. The `--exclude-disputed` sensitivity excludes 41 cross-tag disputed wearer cues before pairing (only one reaches the candidate set), giving **126 unique starts**, 23/103 fast/slow, 62/126 short starts, gain 0.039539 log² and coefficient -0.601574. Both results are inconclusive; see the result page for exclusions, uncertainty and counterexamples.

## Galapagos clan mixture

[Plan](galapagos-clan-mixture-plan.md) · [analysis](galapagos_clan_mixture.py) · [independent check](galapagos_clan_mixture_check.py) · [result](../discoveries/galapagos-clan-mixture.md).
[T-203](https://github.com/DenisSergeevitch/whales2human/pull/203) fits a
non-negative mixture of the seven [S02](../SOURCES.md#s02-pacific-codas) GAL clan
length distributions to [S03](../SOURCES.md#s03-galapagos-codas). SHA-256 checked.
Standard library only, Python 3.11+.

```sh
python3 -I experiments/galapagos_clan_mixture.py --pacific "$D/S02/pacific_coda_data.csv" \
    --galapagos "$D/S03/codasp.galapagos.20260423.csv" \
    --csv experiments/galapagos-clan-mixture.csv --pboot 300 --dboot 300 --seed 202
python3 -I experiments/galapagos_clan_mixture_check.py --pacific "$D/S02/pacific_coda_data.csv" \
    --galapagos "$D/S03/codasp.galapagos.20260423.csv"
```

Expect N=687, TV at the likelihood fit 0.14076, chi-square 67.73, parametric
p=0.0033 and date-bootstrap TV 95% CI [0.083, 0.217]. The p-value treats calls as
independent; the date interval keeps S02 fixed. The first command also
prints `Direct TV minimum = 0.11334`. The check prints TV 0.14071. No
source rows republished.

## S03 misfit diagnosis

[Plan](s03-misfit-diagnosis-plan.md) · [analysis](s03_misfit_diagnosis.py) · [independent check](s03_misfit_diagnosis_check.py) · [result](../discoveries/s03-misfit-diagnosis.md).
[T-229](https://github.com/DenisSergeevitch/whales2human/pull/229) fits separate
clan mixtures to [S03](../SOURCES.md#s03-galapagos-codas) classified and
unclassified subsets, using [S02](../SOURCES.md#s02-pacific-codas) GAL clan
lengths. SHA-256 checked. Standard library only.

```sh
python3 -I experiments/s03_misfit_diagnosis.py --pacific "$D/S02/pacific_coda_data.csv" \
    --galapagos "$D/S03/codasp.galapagos.20260423.csv" \
    --csv experiments/s03-misfit-diagnosis.csv --boot 300 --seed 229
python3 -I experiments/s03_misfit_diagnosis_check.py --pacific "$D/S02/pacific_coda_data.csv" \
    --galapagos "$D/S03/codasp.galapagos.20260423.csv"
```

Expect classified n=374 TV 0.179 and unclassified n=313 TV 0.110. The
date-bootstrap intervals are [0.108, 0.269] and [0.060, 0.206]. Each subset
has its own fitted mixture and a fixed bootstrap seed. The check prints `OK: independent recount agrees on
every decisive count.` No source rows republished.

## Fourth click and turns

[T-39 report](../theories/current/fourth-turn.md) · [Plan](bend-plan.md) · [Checks and timing of decisions](bend-audit.md) · [Replay](bend.py)

The file saved as `retag.csv` is the same [S19A](../SOURCES.md#s19a-retagged-deployment)
CSV used in [Entry and movement](#entry-and-movement). Both analyses
use sw103a. For the earlier dates T-39 uses sw119a and sw090a where
T-37 used sw119b and sw090b.

Keep all inputs outside the checkout. The commands below use the same
input directory as [Start with one file](#start-with-one-file). Tested with
CPython 3.12.13, NumPy 2.4.6 and SciPy 1.15.3.

```sh
mkdir -p "$HOME/whales2human-inputs/S01" "$HOME/whales2human-inputs/S06"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$HOME/whales2human-inputs/S01/sperm-whale-dialogues.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$HOME/whales2human-inputs/retag.csv"
python3.12 -m venv "$HOME/whales2human-inputs/bend-env"
"$HOME/whales2human-inputs/bend-env/bin/python" -m pip install numpy==2.4.6 scipy==1.15.3
```

Manually download these eight original files from [Jacobs et al. v2](https://data.mendeley.com/datasets/msvscjgtfp/2)
into the S06 folder above. If using the full archive, extract just these
files without the enclosing directory. The script checks [SHA-256](inputs.sha256)
before reading. No manual annotation or matching is required.

- `sw14_106aprh10.mat`, `sw14_114bprh10.mat`, `sw14_119aprh10.mat`
- `sw15_061bprh10.mat`, `sw15_078aprh10.mat`, `sw15_085aprh10.mat`, `sw15_090aprh10.mat`
- `sw16_103aprh10.mat` for transfer

```sh
"$HOME/whales2human-inputs/bend-env/bin/python" -I experiments/bend.py "$HOME/whales2human-inputs" --transfer --events
```

Expect 633 development windows, equal-date mean absolute errors
4.410311°, 4.321174° and 4.403827° (baseline, added ratio, shifted ratio).
The 49 transfer windows give 3.837690°, 3.806647° and 3.810388°.
Omit `--events` for summaries or `--transfer` for development only.
Each detail row gives the [S19A](../SOURCES.md#s19a-retagged-deployment) CSV
line including header, log ratio, prior angle, quiet and isolation flags,
[S01](../SOURCES.md#s01-dominica-dialogues) agreement (dash when unavailable),
measured angle, three forecasts and two absolute errors. The last two
sections with squared log duration are a separate sensitivity check.
The 2016 date is now spent for this question.

For the [post hoc checks](../theories/current/fourth-turn.md#matching-within-recordings)
run the same command with `--controls` added to `--transfer --events`.
Expect 41 matched and 8 unmatched windows, with matched errors of
3.036597°, 3.134721° and 3.145680° for baseline, actual and substitute
ratios respectively. Each `Target` lists the S19A rows used as substitutes.
The original command and scores are unchanged.

## Recipient turns

[T-13](../theories/failed/recipient-turn.md) uses the [frozen plan](turn-plan.md)
and [follow-up checks](turn-checks.md). Get the S01 dialogue CSV as in
[Start with one file](#start-with-one-file). From the [S06 v2 archive](https://doi.org/10.17632/msvscjgtfp.2)
place the W02 `prh10.mat` files under `$D/S06`. The replay needs all except
`sw15_078bprh10.mat`. If using Download All, unzip outside the checkout
and place the eleven files directly in that folder. There is no need
to open the audio. The script checks each input against the [launch](inputs.sha256) and
[movement](motion-transfer.sha256) inventories. There are no manual event selections.

Run from the repository root with Python 3.12 (tested on 3.12.13).

```sh
python3.12 -m venv "$D/turn-env"
"$D/turn-env/bin/python" -m pip install numpy==2.4.6 scipy==1.15.3
"$D/turn-env/bin/python" -I experiments/recipient_turn.py "$D" --details > "$D/turn.txt"
grep -E '^(Date means|Shift mean|Date jackknife|Slow larger)' "$D/turn.txt"
awk '$1 == "primary" && $11 > $10' "$D/turn.txt"
```

The last command lists the 141 cases where adding tempo increased absolute
error. Omit `--details` for summaries and matched pairs only. Expected
date-averaged errors in degrees, in output order, are as follows.

| Set | Forecasts | History | History and tempo | Saving |
| --- | ---: | ---: | ---: | ---: |
| Primary | 310 | 7.020983 | 7.261514 | −0.240531 |
| Settled, refit | 157 | 7.010718 | 6.551424 | +0.459294 |
| Alternate tags | 311 | 9.999844 | 10.197080 | −0.197237 |
| Mixed dates, added after scoring | 291 | 7.767547 | 7.645964 | +0.121583 |

The primary shift mean is −0.034193° with upper tail 0.993. The
delete-date jackknife SE is 0.393100°. Expect 8/16 larger turns after
the slow member of a local pair. The alternate run replaces 106a,
119a, 078a and 090a with 106b, 119b, 078c and 090b respectively.

Each detail line gives set, date, S01 row (header is row one), slow flag,
previous ten-second turn, turn since click one, observed next turn,
two forecasts, two absolute errors and a post hoc three-second pre-onset
angle. The last column played no part in selection or prediction.
For a direct check on row 1777 use the 085a file. At zero-based sample
`i`, average the ten vectors through `i` with components
`(cos(pitch) cos(head), cos(pitch) sin(head), sin(pitch))` in radians.
The angle between the averages at 93983 and 94083 is 100.802413°.
At 93948 and 93978, before the first click, it is 9.164939°.

As an independent arithmetic check, a separate local implementation
parsed the intervals as fractions, screened clicks by row ID, measured
angles with the cross product and dot product, and solved augmented
least squares with a free intercept. It agreed on all 310 primary row
IDs, tempo flags, measured turns, forecasts and errors to the six
decimals printed. The included [replay](recipient_turn.py) uses decimal
times, sorted click counts, normalized dot products and a ridge solve.
Both calculations reuse the published role assignments and recordings.

### Check the prior movement and the separate date

Keep the original inputs. Add [Jacobs et al.](../SOURCES.md#s06-depth-and-posture)
`sw16_103aprh10.mat` from the same archive to `$D/S06` and the
[S19A table from Assayag et al.](../SOURCES.md#s19a-retagged-deployment).
Both files use the [same names and checksums](inputs.sha256) as
[Fourth click and turns](#fourth-click-and-turns).

```sh
F=dswp-2014-2016-retagged-maor-2025.csv
test -f "$D/retag.csv" || curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$F" -o "$D/retag.csv"
"$D/turn-env/bin/python" -I experiments/recipient_turn.py "$D" --followup --details > "$D/followup.txt"
grep -E '^(Path >=|Strict without|Fast candidate|Locked by|Transfer |Offsets)' "$D/followup.txt"
```

In the extra output, `wearer` holds out each known wearer and `strict`
refits on the 120 cases that also passed the full path check. Expect
7.063876° vs 7.322409° and 4.394317° vs 4.319137° respectively. Each
`path` line gives date, S01 row, maximum separation between any two
axis estimates and the same quantity using only estimates before onset.
Of 157 paths, 37 spanned 10° and 35 did so before onset.

The `transfer` lines identify S19A rows and recording labels. Models
trained on the original 310 cases gave 5.426264° vs 6.059135°.
All 21 test labels were slow, so all 20 shifts tied. This 2016 date has
now been scored. A separate calculation used pairwise chord lengths
to check all 157 paths and augmented least squares to check all three
additional forecast tables. The values agreed to six decimal places.

## Sixth click

[T-38](../theories/failed/sixth-click.md) tests whether the preceding voice's sixth mark improves a probability forecast for the next voice. See the [plan and later checks](sixth-plan.md). From a clone, set `D` to an external input directory as [above](#start-with-one-file). Acquire the original files manually. [sixth.py](sixth.py) checks their [SHA-256 hashes](inputs.sha256).

- [S01](../SOURCES.md#s01-dominica-dialogues) at `$D/S01/sperm-whale-dialogues.csv` and all 27 listed [S04 worksheets](#other-recordings) in `$D/S04` for the main analysis.
- For `--movement`, the [S06](../SOURCES.md#s06-depth-and-posture) version 2 `prh10.mat` files for 106a, 114b, 119a, 061b, 078a, 085a and 090a in `$D/S06`. Keep the original names.
- For `--birth`, the [S05 CSV](../SOURCES.md#s05-birth-encounter) at `$D/S05/Haifa_annotations.csv`. The 17 segments constitute one encounter, already scored.

Tested with Python 3.12.14. From the repository root run

```sh
python3 -m venv "$D/sixth-env"
"$D/sixth-env/bin/python" -m pip install numpy==2.4.6 scipy==1.15.3 xlrd==2.0.2
"$D/sixth-env/bin/python" -I experiments/sixth.py "$D" --details --movement --birth
```

Each `total` gives pairs, dates, B sixths with and without A's sixth, then equal-date baseline error, augmented error and gain. The last two errors pool all pairs.

```text
total 346 9 20/57 37/289 0.12592253 0.12946091 -0.00353837 pooled 0.11227176 0.11342045
total 1338 1 14/144 85/1194 0.05385592 0.05383498 +0.00002094 pooled 0.05385592 0.05383498
```

Expect 20 paired sixths vs 20.80367 under local rotations. The movement audit leaves 342 pairs including May and gives +0.00016573. Use `--details` to trace each forecast by recording and source row (header is row 1), including binary marks, both probabilities, gain and flags for early availability, later coverage and nearby clicks. No manual scoring is required.

## Nonlinear corrections to the third-click forecast

[Result](../theories/failed/third-shape.md) · [Plan](third-shape/plan.md) · [Derivation and replay](third-shape/method.md#reproduction)

On the same 509 recorded pairs as #88, even the best monotone
adjustment saves only 1.508 ms with the answers visible. A curve
learned away from each date increases error from 22.951 to 23.574 ms.
The replay needs the S01 and S19A annotation tables and the S04
worksheets. No birth record or audio is needed.

## Third click forecast

[T-88](../theories/failed/third-click.md) uses the [S01 file above](#start-with-one-file), checked by SHA-256. Use Python 3.11+ with the standard library. Run from the repository root, with `D` still set as above.

```sh
python3 -I experiments/third_click.py "$D/S01/sperm-whale-dialogues.csv" --cases
```

Expect **509** forecasts on seven dates. Average each date's absolute errors equally. History misses by **22.951 ms** and adjusting for the other voice by **25.502 ms**. The best single weight in hindsight saves **0.144491 ms**. The [plan](third-click-plan.md) fixes the comparison. [Additional checks](third-click-challenge.md) are exploratory.

The final CSV section gives every scored case. `p,a,b` are source row numbers counting the header as 1. Times there are microseconds. Add a quarter of `surprise_us` to `base_us` and compare with `actual_us`. The next two fields show absolute misses. `clear` flags the retrospective collision check. Omit `--cases` for totals only. No manual choices are needed to replay the annotations.

### Check the birth labels alone

Use only the [S05 CSV](#other-recordings), Python 3.11+ and the standard library. No other datasets, fitting or downloads required.

```sh
python3 -I experiments/birth_labels.py "$D/S05/Haifa_annotations.csv"
```

Expect `max inclusive matches 5731 of 5731` and two strict misses (rows 639, 4091). The [worked example](../theories/failed/third-click.md#a-reconstruction-with-the-label-column-hidden) explains why repeating numbers cannot verify a continuing voice. The transfer command below checks the effect on forecasts, including truncation at B2.

### Third click on four other dates

The [transfer](third-click-transfer-plan.md) needs the same S01 file plus the [27 S04 sheets and S05 CSV](#other-recordings), all outside the clone. Keep [S19A](../SOURCES.md#s19a-retagged-deployment) in the original replay folder `S88A`. This folder name predates the shared source ID adopted in [#37](https://github.com/DenisSergeevitch/whales2human/pull/37). For the optional waveform check, download the 13 FLACs in [this manifest](third-click-audio.sha256) from the [S04 audio folder](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE) into `$D/S04`. Keep the original bytes and filenames.

```sh
mkdir -p "$D/S88A"
f=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f" -o "$D/S88A/$f"
python3 -m venv "$D/third-env"
P="$D/third-env/bin/python"
"$P" -m pip install xlrd==2.0.2 numpy==2.4.6 soundfile==0.13.1
"$P" -I experiments/third_click_transfer.py "$D" --audio --cases
```

Tested with Python 3.12.3. Without `--audio`, only xlrd is required. The inputs are checked against SHA-256. The original **750** annotation cases give **44.706 → 44.148 ms** against **41.873 ms** for repetition, and **29 of 84** waveform passes. The [label check](../theories/failed/third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test) reproduces 640 of 644 birth forecasts from position after a reset and all 644 from timing and row order. With the birth set aside, the remaining 106 cases fall short of the required four dates. The recipient test is inconclusive.

With `--cases`, the final table gives the recording, row numbers, timings in microseconds and displaced cue where available. For May, rows refer to sheet one. The last 20 cases (`sw140a`) are the separate alternate view. They never enter the primary score or its rotation. `within` is the weakest within-call waveform correlation and `margin` is P–B similarity minus the larger of P–A and A–B. Blank cells mean no comparison. No manual reassignment of marks is required.

## Audit preliminary decisions at B1

[T02 check and limits](prefix-audit.md) · [#141](https://github.com/DenisSergeevitch/whales2human/pull/141). 194 candidates vs 174 scored pairs. All retained row IDs match #62.

```sh
python3 -I experiments/prefix_audit.py "$D"
```

## Coda continuation

[T-281](../theories/failed/partner-bits.md) tests whether the preceding
voice's first two gaps add predictive value once the next voice has
begun. Use Python 3.12 with NumPy 2.3.5. Set `D` and download
[S01](#start-with-one-file) as above. Add the pinned [S19A](../SOURCES.md#s19a-retagged-deployment)
file and keep all output outside the checkout.

```sh
mkdir -p "$D/S19A"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/retagged.csv"
python3 -IB experiments/test_partner_bits.py
python3 -IB experiments/partner_bits.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" --out "$D/bits-run"
python3 -IB experiments/partner_bits_marks.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv"
python3 -IB experiments/partner_bits_audit.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv"
```

For the original analysis, expect six passing tests. The [planned](partner-bits-plan.md) verdict
is `failed` with 364 eligible turns and a gain of −0.120433 bits per
turn. S19A sw103a gains 0.694703 on 15 turns. The [post-result checks](partner-bits-checks.md)
find a 4 µs gap in both tables and a gain of −0.043756 after removal
of the affected pair and refitting. Use a fresh output folder and keep
both the per-decision CSV and diagnostic logs private.

**Post-review [release check](../theories/failed/partner-bits.md#suspected-tag-release).**
Exclude codas ending at or after the suspected release time, then repeat
with a 30 s margin. Rebuild the sample and refit under each rule.
Both screens leave 356 turns and 1,517 decisions. The gain is −0.108538 bits per turn.

```sh
python3 -IB experiments/test_partner_bits_release.py
python3 -IB experiments/partner_bits_release.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" > "$D/release281.json"
```

## Ongoing trains

[T-11](../theories/failed/overlap.md) needs the [S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV from [Start with one file](#start-with-one-file), all 27 [S04](../SOURCES.md#s04-may-recordings) sheets and the [S05](../SOURCES.md#s05-birth-encounter) Haifa CSV from [Other recordings](#other-recordings) under the same external `D`. The script checks the launch hashes. With Python 3.11+ run from the root

```sh
python3 -m venv "$D/overlap-env"
"$D/overlap-env/bin/python" -m pip install xlrd==2.0.2
"$D/overlap-env/bin/python" -I experiments/overlap.py "$D" --details
```

[Plan and checks](overlap-plan.md). Expect 38 tagged pairs, 24 complete (12 vs 12 breaks) and 382 birth pairs, 181 complete (120 vs 125). Each `pair` line gives date, recording, recipient row, click number, entrant row, reference row, entrant lead in ms, exposed and reference outcomes, then the earlier check if possible. Rows include the header. One means a break. `end` and `conflict` are unknown. A separate local recount using full timestamp arrays and a direct match search agreed on all 420 pairs and their outcomes. No manual matching required.

### Shared click audit

[T-11 audit](../theories/failed/overlap-audit.md) · [plan and later checks](overlap-audit-plan.md)
· [code](overlap_audit.py). Python 3.11+ from the repository root.
For the birth check alone use only the standard library. Download
[S05](../SOURCES.md#s05-birth-encounter) outside the checkout.

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S05"
curl -fLsS 'https://drive.usercontent.google.com/download?id=15y5Yt0IKtH9wzFNWkyzNdDUnhp-a62Kn&export=download&confirm=t' -o "$D/S05/Haifa_annotations.csv"
python3 -I experiments/overlap_audit.py "$D" --birth-only
```

Expect 629 times shared across rows, 140 pairs sharing at least three
times and zero such pairs at each nonzero offset. Expect opposite
break labels at CSV rows 2005 and 2006, 120 vs 125 breaks in 181
complete pairs and 121 vs 126 in 183 after withholding all affected
rows and rematching. The birth ending score goes from 79/84 to 74/79.

For the full replay use the [same 29 inputs as #11](#ongoing-trains).
The optional `--workbook` check needs the original supplementary file
and openpyxl. Tested with Python 3.11.18 and 3.14.6. All inputs are hash checked.

```sh
f=41598_2025_27438_MOESM1_ESM.xlsx
curl -fLsS "https://pmc-oa-opendata.s3.amazonaws.com/PMC13022504.1/$f" -o "$D/S05/$f"
python3 -m venv "$D/audit-env"
P="$D/audit-env/bin/python"
"$P" -m pip install xlrd==2.0.2 openpyxl==3.1.5
"$P" -I experiments/overlap.py "$D" --details
"$P" -I experiments/overlap_audit.py "$D" --workbook --details
```

Expect 5,731 rows to agree and all 24 complete tagged pairs to
survive, 12 breaks on each side. With `--details`, each `pair` line
lists run, recording, B row, click number, A row, control row and
the two break flags (1 or 0, `end` or `conflict` if unknown). Rows
count the CSV or worksheet header as 1. Add one for the S05 workbook.
`entry`, `strict` and `broad` filter the original pairs successively.
The replay prints exclusions and both shifted and unshifted comparisons.
No manual reassignment is needed.

## Paired orientation

For [T-90](../theories/failed/alignment.md), start with the [S01 CSV](#start-with-one-file)
and keep `D` set. From [Jacobs et al. v2](../SOURCES.md#s06-depth-and-posture)
place the six files ending in `prh10.mat` with prefixes `sw14_119a`,
`sw14_119b`, `sw15_078a`, `sw15_078c`, `sw15_090a` and `sw15_090b` in
`$D/S06`. For the separate stress test add
[`sw15_091aprh10.mat`](https://data.mendeley.com/datasets/msvscjgtfp/2/files/f002e98a-51bc-4a7e-adf4-414984bdb90b) and
[`sw15_091bprh10.mat`](https://data.mendeley.com/datasets/msvscjgtfp/2/files/d93e9108-2c46-4301-b5cc-4563c22951cf).
The script checks the development inputs against [inputs.sha256](inputs.sha256)
and the two April traces against [recipient-pace.sha256](recipient-pace.sha256).
Only `--audit` needs the [S19A table from Assayag et al.](../SOURCES.md#s19a-retagged-deployment).
It uses the same CSV directly under `$D` and the same
[checksum](paired-opening.sha256) as the [paired opening test](#paired-opening-test).

```sh
python3.12 -m venv "$D/axis-env"
P="$D/axis-env/bin/python"
"$P" -m pip install numpy==2.4.6 scipy==1.15.3
"$P" -I experiments/alignment.py "$D" --details
"$P" -I experiments/alignment.py "$D" --details --stress
F=dswp-2014-2016-retagged-maor-2025.csv
test -f "$D/$F" || curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$F" -o "$D/$F"
"$P" -I experiments/alignment.py "$D" --details --audit
```

Expect 66 forecasts with date-mean joint errors 8.11256° vs 8.58930°,
then 23 on the already used date with 5.91375° vs 6.20651°. Each detail
line gives date, A and B tags and S01 rows (header is row 1), initial
angle, pre-call closure, then five triples in degrees. The triples give
the outcome, history forecast, adjusted forecast and their respective
absolute errors. Within each triple read joint, B alone, A alone.

The audit adds 31 closures, 17 already closing and 8 with B turning away
from A's initial axis. Each `audit` row gives S01 rows, a flag for signs
preserved across nine perturbations, ranges of joint closure and B's
closure to A's initial and final axes, then the role check. Matched rows
include S19A locators, pulse medians and reference medians in ms. Four
cases pass the sign test and none of those also passes the pulse check.
No manual labels are needed.

## Recipient acceleration

[T-18](../theories/failed/acceleration.md) tests a [fixed increase](acceleration-plan.md)
in the forecast of movement by the whale wearing the tag. Use the
[S01 download above](#start-with-one-file) and seven [Jacobs et al. S06
version 2](../SOURCES.md#s06-depth-and-posture) files. In the archive's
Files list download these individual MATLAB files into `$D/S06`.
See [S18](../SOURCES.md#s18-tag-fields) for the acceleration fields.

```text
sw14_106aprh10.mat  sw14_114bprh10.mat  sw14_119aprh10.mat
sw15_061bprh10.mat  sw15_078aprh10.mat  sw15_085aprh10.mat  sw15_090aprh10.mat
```

From the repository root, with `D` set as above, use a clean Python 3.13
environment. Tested with 3.13.14. The [script](acceleration.py) checks all eight files against
[inputs.sha256](inputs.sha256). No manual event selection is required.

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install numpy==2.4.6 scipy==1.15.3
.venv/bin/python -I experiments/acceleration.py "$D" --events
```

Both comparisons use mean squared log error averaged equally across dates.

- **Fixed +25% adjustment, 64 fast openings.** The adjustment improved 26
  forecasts and worsened 38. Error rose from **0.399618** with prior movement
  and activity to **0.428788** with the adjustment.
- **Fitted effect, all 376 eligible cases.** The sensitivity analysis estimated
  the effect of a fast opening on the training dates and evaluated it on the
  held-out date in each fold. Error was **0.393783** at baseline and
  **0.393778** with the fitted effect.

The rotation upper tail for the fixed rule is **0.5086**. Two further rotations
challenge subsets on the same dates. Omit `--events` to hide the individual
rows. Each row gives the S01 locator (header is row one), fast status, absence
of nearby competing marks, whether all four gaps reach 15 ms, the recent to
earlier activity ratio, observed log activity, three log forecasts and gain.
Negative gain marks a loss. This reconstructs the test given the published
role labels, processed sensors and W02 release cutoffs.

## Partner rhythm change

[T-271](../theories/failed/partner-shape.md) tests whether the preceding
voice's change in gap shape helps after accounting for the recipient's
history, local activity and the current opening. Use [S01](#start-with-one-file)
and Python 3.12 with NumPy 2.3.5. Keep the output folder outside the repo.

```sh
python3 -IB experiments/test_partner_shape.py
python3 -IB experiments/partner_shape.py "$D/S01/sperm-whale-dialogues.csv" --out "$D/shape-results"
python3 -IB experiments/partner_shape_audit.py "$D/S01/sperm-whale-dialogues.csv"
```

For the original analysis, expect eight tests and 98 turns on seven dates. The average date MAE
increases from 0.097598 to 0.099592. See the [original plan](partner-shape-plan.md)
and [additional checks](partner-shape-audit.md). Keep row-level predictions private.

**Post-review [release check](../theories/failed/partner-shape.md#suspected-tag-release).** Add the pinned [S19A](../SOURCES.md#s19a-retagged-deployment) file as shown below.
Exclude codas ending at or after the suspected release time, then repeat
with a 30 s margin. Rebuild the sample and refit under each rule.
On 94 turns the equal-date gain is −0.002942 under both cutoffs.

```sh
mkdir -p "$D/S19A"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/retagged.csv"
python3 -IB experiments/test_partner_shape_release.py
python3 -IB experiments/partner_shape_release.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" > "$D/release271.json"
```

## Twenty-minute listener forecast

[W02 follow-up](../theories/failed/long-return.md) · [Plan](long-return-plan.md)
· [Source checks](long-return-checks.md) · [Later controls](long-return-control.md)

For an arithmetic check without external files, run from the clone root.
Expect 34 trips, 30 correct from sound, 32 from speed, 34 from earlier
motion and 25 shared with W02.

```sh
python3 -I - <<'PY'
import csv
with open("experiments/long-return.csv") as f:
    rows = [r for r in csv.DictReader(f) if r["sample"] == "primary"]
print(len(rows), *(sum(r[k] == r["away"] for r in rows) for k in ("fast", "down")),
      sum((int(r["pre_votes"]) >= 3) == (r["away"] == "1") for r in rows),
      sum(bool(r["w02_row"]) for r in rows))
PY
```

For full reconstruction use [S01](../SOURCES.md#s01-dominica-dialogues),
[S19A](../SOURCES.md#s19a-retagged-deployment) and the 18 S06 files in
[inputs.sha256](inputs.sha256) and [long-return.sha256](long-return.sha256)
combined. Download the named MAT files from [Jacobs et al. v2](https://data.mendeley.com/datasets/msvscjgtfp/2)
to `$D/S06` (813 MB), or use the optional public file index below.
The index intermittently returned a gateway error during verification.
If unavailable, use the named files from the linked archive. Existing
MAT files are checked locally. Tested with Python 3.14.6.

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S01" "$D/S06"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
R=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$R" -o "$D/$R"
python3 -I - "$D" <<'PY'
import hashlib, json, subprocess, sys
from pathlib import Path
base = "https://data.mendeley.com/public-api/datasets/msvscjgtfp/files"
def get(url):
    return subprocess.check_output(["curl", "-fLsS", "--retry", "3", "--proto", "=https", "--", url])
index = None
for manifest in ("inputs.sha256", "long-return.sha256"):
    for line in Path("experiments", manifest).read_text().splitlines():
        digest, name = line.split()
        if not name.startswith("S06/"):
            continue
        path = Path(sys.argv[1], name)
        if path.exists():
            data = path.read_bytes()
        else:
            if index is None:
                info = json.loads(get(base+"?folder_id=root&version=2"))
                if not isinstance(info, list):
                    raise SystemExit("File index unavailable. Download S06 manually.")
                index = {r["filename"]: r["id"] for r in info}
            link = json.loads(get(base+"/"+index[path.name]+"/file_downloaded")).get("url")
            if not link:
                raise SystemExit("Download unavailable for "+name)
            data = get(link)
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(name)
        if not path.exists():
            path.write_bytes(data)
PY
python3 -m venv "$D/return-env"
P="$D/return-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -I experiments/dive.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --tags "$D/S06"
"$P" -I experiments/long_return.py "$D" --later --details
```

The caller replay should give 42 and 43 correct of 45. The
[listener replay](long_return.py) prints selection reasons, both errors,
source checks, date deletions and rotations. Expect Brier .040816 → .020397
on the main sample and .013930 when strengthening the history vote alone.
The alternate and isolated runs give 32 vs 34 of 36 and 29 vs 31 of 33.
`--later` adds 2 vs 5 of 5 on 103a and 8 vs 8 of 9 on spent dates.
No manual labels or row choices are needed.

The [decision table](long-return.csv) comes from a separate local calculation.
It split indices deeper than 10 m at runs of 50 shallow samples, used
sliding medians, decimal clocks and a distance matrix. Across all five
runs it agreed on selection, outcomes, votes and W02 overlap. The replay
checks all 48 primary and later rows against that table after prediction.
`source_row` counts the header as one in S01, or S19A for 103a.
`w02_row` links the earlier caller sample on the same excursion.
`long_votes` and `pre_votes` count long trips among five neighbors at
click five and before the call, respectively. The latter uses motion only.
The separate calculation checks reproducibility on the same recordings.
An independent decimal recount of the pulse audit also caught an exact tie
on row 950. After correction all 117 classifications across the five
overlapping runs agree.

## Delayed movement

[T-391](../theories/failed/delayed-motion.md) tests the four-second
warning from a [timing profile](../SOURCES.md#s391p-delayed-movement-comparison).
Read the [frozen plan and decisions](delayed-motion-plan.md). The four
evaluation dates are now used. Replaying them checks the calculation.

From the repository root, with Python 3.13 (tested on 3.13.13) and
`curl`, use an external directory. The optional helper retrieves
about 637 MB from the original archives and verifies SHA-256. It
leaves matching files in place. The analysis and checker run offline.

```sh
D="$(mktemp -d)"
python3.13 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -I -m pip install numpy==2.4.6 scipy==1.15.3
"$P" -I experiments/delayed_inputs.py "$D"
export OPENBLAS_NUM_THREADS=1
"$P" -I experiments/delayed_motion.py "$D" --all --details > "$D/trials.txt"
"$P" -I experiments/delayed_motion_check.py "$D" "$D/trials.txt"
```

For manual setup, put the two pinned CSVs in the S01 and S19A paths
in [this manifest](lead-runs/inputs.tsv). `S19A/sw103a.csv` is the
**whole** retagged table under that local name. Place the 12 S06
`prh10.mat` files in [inputs.sha256](inputs.sha256) and just
`S06/sw16_103aprh10.mat` from [the extra list](recipient/inputs.sha256)
under `$D/S06` with their original names from
[Jacobs et al. v2](https://doi.org/10.17632/msvscjgtfp.2).
No manual labels or downloaded code required.

- The original four dates give **391** historical calls and
  158 / 141 / 136 / 170 spikes. The four others give **612** and
  90 / 82 / 72 / 94. Each `profile-row` identifies the tag, source
  row and four indicators in that order. `selection` gives exclusions.
- Expect 184 development and 524 test triples. Each `trial` identifies
  tag, REC, source row (header is 1), two source flags, three flags
  for no prior spike, three outcomes, three probabilities before the
  increase and three gains. Triples follow the +2, +4, +6 s decisions.
  The source is S01 except for 103a. A zero match flag on 103a means
  there is no second table. Only development uses leave-date-out fits.
- `test date gains` should read `-0.008313 -0.020770 -0.013705`.
  The checker independently works from the inputs, prints the two
  example peaks and lists every .5-cutoff false alarm and miss in
  the test window. Expect **1,003** profiles and **2,124** forecasts
  checked within .000001. For the development checkpoint alone,
  replace `--all` with `--development` and also pass
  `--development` to the checker on that shorter output.

## Two-buoy pace test

[Plan](array-pace-plan.md) · [analysis](array_pace.py) · [result](../theories/current/array-pace.md).
Use [S09](../SOURCES.md#s09-whalesonic). Place the six original HDF5
files named in the [sample manifest](array-pace.sha256) in an external
directory `D`, or use the [optional range reader](array_download.py)
below with curl. It requests selected chunks from ETH, stores about
3.1 GB of decoded arrays outside the checkout and skips existing files.
The analysis validates every slice. Tested on Python 3.14.8.

```sh
python3 -m venv "$D/array-env"
P="$D/array-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 h5py==3.16.0
# Omit both download commands if using complete local HDF5 files.
"$P" -I experiments/array_download.py "$D"
"$P" -I experiments/array_download.py "$D" --transfer
"$P" -I experiments/array_pace.py "$D" --details
"$P" -I experiments/array_pace.py "$D" --transfer --details
"$P" -I experiments/array_pace.py "$D" --reset --details
"$P" -I experiments/array_pace.py "$D" --transfer --reset --details
```

Manifest keys are the recording stem, recorder, start second and length
in seconds. Hash the C-order little-endian float32 sample bytes, channel
order Tetra-A, B, C, Top under `recorders/Rec-*/channels`, 100 kHz,
before filtering and without an array header. Each `trial` line reports
date, minute start in seconds, two local path IDs, latest A, B anchor,
B return, two witness offsets, observed and baseline gaps, A and B
fractional changes, full witness flag and witness return. Times and
gaps after path IDs are sample indices or differences within the minute.
Offsets are witness minus primary, measured at latest A and estimated
from B history. Expect 32 development and 25 transfer cases, transfer
MAE 45.340 → 45.955 ms, rotation tail .691. The optional reset changes
coverage, leaving the same scored cases.

## Fourth click extension

[The extension failed](../theories/failed/fourth-click-universal.md) when we removed the opening restrictions. See the [exploratory plan and date corrections](fourth-extension-plan.md). Use Python 3.11+ with the standard library. Keep the four files listed above for Dominica, Pacific, Galápagos and birth, plus [S01 DominicaCodas.csv](../SOURCES.md#s01-dominica-dialogues) in `S01/`. The script verifies all five against [inputs.sha256](inputs.sha256) and downloads nothing.

```sh
python3 -I experiments/fourth_extension.py --self-test
python3 -I experiments/fourth_extension.py --inputs-dir "$HOME/whales2human-inputs"
python3 -I experiments/fourth_extension.py --by-date
```

The default directory is `$HOME/whales2human-inputs`. Pass `--inputs-dir` to any command to change it. The self-test checks date exclusions, duplicate views, ties, the 1.15 limit, suffix changes, padding and overflow. It checks the three actual overflow rows when S05 is present. The full replay requires all five files.

Expect **23,728/93,980** birth credits (.25248), **1,610/2,050** (.78537) with both openings inside the W04 gates, **.42176** for REG on 50 dates and **.57708** for the full Pacific sample on 188 dates. Credits are pooled, while R, gap three and opening pace are date means. `delta` compares R with gap three on the same pairs. Brackets show descriptive date intervals, except `omit` which gives the range after removing each date in turn. `votes` gives each participating long call, then each short call, equal weight within date. `--by-date` includes dates with no comparisons. Loss locators count data rows from one, excluding the header.

## Four-buoy arrival order

[F01 · December 29](../theories/failed/s09-arrival-order.md) asks whether two particular marks could represent a cue and an acoustic response. Read the [selection history](s09-order-reversal-plan.md) before interpreting the checks. The [replay](s09_order_reversal.py) uses Python 3.11+ with NumPy and SciPy. We tested Python 3.12.10, NumPy 2.5.5 and SciPy 1.18.1. Run the synthetic test without recordings.

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D"
python3 -m venv "$D/s09-env"
P="$D/s09-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -I experiments/s09_order_reversal.py --self-test
```

Expect `PASS synthetic four-buoy triangle inequality and sign reversal`.

### Extract the published slice

Use [S09, Jörg Rychen and colleagues, WhaleSonic](../SOURCES.md#s09-whalesonic), ETH Zürich, 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [archive edition 0.5](https://doi.org/10.3929/ethz-b-000722140), HDF5 format 1.1. The original recording starts at 17:12:53 UTC on 29 December 2023. Take samples [48,000,000, 60,000,000) at 100 kHz, giving 120 s from 17:20:53 UTC. Preserve float32 pressure in pascals in row order Tetra-A, Tetra-B, Tetra-C, Tetra-Top. Use the 1 Hz tracks at seconds 480 through 600 inclusive for interpolation and the 17:27:49 sound-speed cast. Keep all source files, including navigation data, private and outside the checkout.

The following optional extraction uses h5py to read selected datasets directly from the [ETH archive file](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-29--17-12-53--01-55-12.hdf5). It checks HTTP 206, byte ranges, sizes and ETag, caps transfer at 1.5 GiB, and lets HDF5 verify chunk checksums. Allow about 2.5 GiB free. Use an absent output directory. Keep the key order and fixed-width Unicode timestamps to reproduce the hashes. No downloaded code or pickled objects are needed.

```sh
"$P" -m pip install h5py==3.16.0
"$P" -I - "$D/S09" <<'PY'
import io, sys, tempfile
from pathlib import Path
from urllib.request import Request, urlopen
import h5py
import numpy as np

url = ("https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/"
       "Recordings/2023-12-29--17-12-53--01-55-12.hdf5")
etag = '"0bec7fd4992cfac22512ecd5b78ae64c"'
size, block = 28211313439, 1 << 20
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=False)

class Ranges(io.RawIOBase):
    def __init__(self, cache):
        self.cache, self.pos, self.requests = Path(cache), 0, 0

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = (0, self.pos, size)[whence] + offset
        if not 0 <= self.pos <= size:
            raise ValueError("Seek outside archive")
        return self.pos

    def readinto(self, buf):
        done = 0
        while done < len(buf) and self.pos < size:
            start = self.pos // block * block
            end = min(start + block, size) - 1
            path = self.cache / str(start)
            if not path.exists():
                self.requests += 1
                if self.requests > 1536:
                    raise IOError("Transfer limit exceeded")
                req = Request(url, headers={"Range": f"bytes={start}-{end}",
                              "If-Match": etag, "Accept-Encoding": "identity"})
                with urlopen(req, timeout=90) as r:
                    if (r.status != 206 or r.headers.get("ETag") != etag or
                        r.headers.get("Content-Range") != f"bytes {start}-{end}/{size}"):
                        raise IOError("Unexpected version or range")
                    data = r.read(end - start + 2)
                    if len(data) != end - start + 1:
                        raise IOError("Wrong byte count")
                    path.write_bytes(data)
            n = min(len(buf) - done, end + 1 - self.pos)
            with path.open("rb") as f:
                f.seek(self.pos - start)
                buf[done:done+n] = f.read(n)
            self.pos += n
            done += n
        return done

with tempfile.TemporaryDirectory() as tmp, h5py.File(Ranges(tmp), "r") as f:
    cast = f["depth_profiles/2023-12-29--17-27-49"]
    keys = ("depth", "sound_velocity", "temperature", "salinity", "z")
    np.savez(out / "sound_speed.npz", **{k: cast[k][:] for k in keys})
    for b in "ABCD":
        rec = f[f"recorders/Rec-{b}"]
        tr = rec["track"]
        values = {k: tr[k][:] for k in ("x","y","z","lat","lon","tide","depth")}
        values["time"] = tr["time"].asstr()[:].astype("<U19")
        np.savez(out / f"Rec-{b}_track_fixed.npz", **values)
        audio = np.empty((4, 12000000), dtype="<f4")
        for i, ch in enumerate(("Tetra-A","Tetra-B","Tetra-C","Tetra-Top")):
            audio[i] = rec["channels"][ch][48000000:60000000]
        np.save(out / f"Rec-{b}_480_600.npy", audio, allow_pickle=False)
PY
```

### Replay and expected results

```sh
"$P" -I experiments/s09_order_reversal.py --inputs-dir "$D/S09"
```

The default input directory is `$HOME/whales2human-inputs/S09`. The script verifies SHA-256 for all four audio arrays, four fixed-width navigation archives and one cast before analysis. It recomputes every detection. Stop and check the source version and extraction if any digest differs.

- All four elements at A give negative N minus E. All twelve at B, C and D give positive differences. The pooled differences are **−214.78, +98.15, +96.84 and +521.89 ms**.
- The nominal 0.50 m geometry yields zero triples. The exploratory 0.40 m side produces 342 predictions inside D coverage, 114 joint matches, 111 distinct D peaks and 108 distinct peaks after ambiguous windows are excluded. Corresponding means under 199 shifts are 25.99, 25.48 and 25.00.
- Two of eight close combinations reverse order with a 20 ms guard. Omission errors for the chosen marks reach 4.362 ms. The normalized surface check agrees within 0.5 ms at three buoys for E and none for N. The conditional inference depends on which arrivals were marked.

## T-21 · Audit role 1

Use the [S01 download above](#start-with-one-file). Standard library only;
tested with Python 3.13.5. Run from this checkout.

```sh
python3 -I experiments/role_audit.py "$D/S01/sperm-whale-dialogues.csv" --rows
```

Expect 225 strict links, 42 with two ones, and 126 nonoverlapping transitions.
Without `--rows` the summary still lists both disagreements. `link` gives
left and right CSV lines (header = 1), roles, right minus left start and
maximum gap error (both ms), and status. `turn` gives R (repeat) or S
(switch) per tag, first left/right lines then second left/right lines,
minimum clearance in ms and whether the stricter test applies. Turns use
the 1 ms primary linkage; a second linkage pass uses 0.5 ms.

Optional [T-15](https://github.com/DenisSergeevitch/whales2human/pull/15)
intersection: review the [pinned scorer](https://github.com/nickspopov/whales2human/blob/7912d4175244814326572c76462c05bc26717ee6/experiments/count.py)
first. Save it as `$D/count.py` outside this checkout, verify the SHA-256
below, then run:

```sh
(cd "$D" && echo 'cc295979f722d39c85ae2b876af4d8c91965dbfdcbace873414d59611f30d439  count.py' | shasum -a 256 -c -) &&
python3 -I "$D/count.py" "$D/S01/sperm-whale-dialogues.csv" --rows > "$D/count-rows.txt" &&
python3 -I experiments/role_audit.py "$D/S01/sperm-whale-dialogues.csv" --previous "$D/count-rows.txt"
```

Expect `T-15 rows, linked, double rows: 307 0 []`.
[Plan](role-audit-plan.md) · [Examples and limitations](../theories/failed/role-one.md)

## Interior click spacing

[T-319](../theories/current/interference.md) compares interior clicks
of overlapping five-click codas. Use Python 3.12 and the standard library.
Set `D` outside the checkout and obtain [S01](#start-with-one-file) as
above. Add [S19A](../SOURCES.md#s19a-retagged-deployment) under the name
`retagged.csv`. Use fresh output paths. Both scripts check the input hashes.

```sh
mkdir -p "$D/S19A"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/retagged.csv"
python3 -IB experiments/test_interference.py
python3 -IB experiments/test_interference_audit.py
python3 -IB experiments/interference.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" --out "$D/interference-run"
python3 -IB experiments/interference_audit.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" > "$D/audit.json"
```

Expect 13 passing tests. The [planned test](interference-plan.md) gave
27/282 against 28.17 pairs within 10 ms, or 6.99% vs 8.63% by date
(lower tail 0.0973, inconclusive). In the [later audit](interference-audit.md)
20 minima were below 0.1 ms. The nearest indexed IPI matched in all 18
linked pairs. Shared recordings cannot establish distinct clicks. No manual
decisions. Keep detailed outputs private.

## Source checks across branches

[T-109](source-audit.md) compares two or more local copies of `SOURCES.md` without running contributor code. [Replay the first 99 PR ledgers](source-audit.md#reproduce-the-snapshot) with Python 3.11+ and the [pinned versions](source-heads.tsv). Four proposed IDs have differing titles, and one file hash has nine ID labels.

## Recipient sex

[T-210 report](../theories/current/recipient-sex.md) · [plan and changes](recipient-sex-plan.md) ·
[forecasts](recipient_sex.py) · [independent calculation](recipient_sex_check.py)

Use an external directory `D` with [S01](../SOURCES.md#s01-dominica-dialogues)
and [S19A](../SOURCES.md#s19a-retagged-deployment) below. From the
[Jacobs et al. v2 archive](https://doi.org/10.17632/msvscjgtfp.2)
download just the following eight files into `$D/S06`. No WAVs needed.

- Development uses `sw14_119aprh10.mat`, `sw14_119bprh10.mat`,
  `sw15_078aprh10.mat`, `sw15_078cprh10.mat`, `sw15_090aprh10.mat`
  and `sw15_090bprh10.mat`.
- The separate [previously scored date](#which-recordings-count)
  uses `sw15_091aprh10.mat` and `sw15_091bprh10.mat`.

Run from the checkout. Tested with Python 3.14.6. The only manual
classification is the [fixed roster](recipient-sex-plan.md#before-scoring)
from [Tønnesen et al.](../SOURCES.md#s196t-tag-inventory).
The scorer checks the input hashes and the name, ID and date join.

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S01" "$D/Assayag" "$D/S06"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/Assayag/roles.csv"
python3 -m venv "$D/sex-env"
P="$D/sex-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -I experiments/recipient_sex.py "$D" --details > "$D/development.txt"
"$P" -I experiments/recipient_sex_check.py "$D" < "$D/development.txt"
"$P" -I experiments/recipient_sex.py "$D" --spent --details > "$D/april.txt"
"$P" -I experiments/recipient_sex_check.py "$D" --spent < "$D/april.txt"
```

Expect **62 pairs**, mean absolute error .351094 m from history (H),
.317583 using sex, .368701 updating everyone, .302958 for a flat
female weight. April 1 alone gives **22 pairs**, respectively 1.003994,
.821501, .821501 and .846713 m. On each run the `L>0` surface rule
matches every prediction using sex. The checker rebuilds the selected
pairs at the reported offsets and the eight predictions, donor depth
and observed value on each row to nine printed decimals.

`exclude` gives S01 lines in tag order, `case` gives caller then recipient
(header is line 1), pulse support, prior convergence flag, three-click
span in seconds, depths and saving in metres. Negative gain means a
miss versus H. D projects the caller's vertical change onto B, L projects
B's own change. The exact shift counts include the original arrangement.

## Young whales and tilt

[T-287 evidence and counterexamples](../theories/current/young-tilt.md)
· [plan](young-tilt-plan.md) · [scorer](young_tilt.py)
· [independent check](young_tilt_check.py)

From the repository root with curl and CPython 3.14.6, use an empty
external directory. The data require about 500 MB. Do not use Python
optimization (the checker uses assertions).

```sh
D="$(mktemp -d)"
python3 -m venv "$D/env"
PY="$D/env/bin/python"
"$PY" -m pip install numpy==2.5.5 scipy==1.18.1
"$PY" -IB experiments/young_tilt.py "$D" --fetch
"$PY" -IB experiments/young_tilt.py "$D" > "$D/dev.txt"
"$PY" -IB experiments/young_tilt.py "$D" --later > "$D/later.txt"
"$PY" -IB experiments/young_tilt_check.py "$D" "$D/dev.txt" "$D/later.txt"
```

The first command after installation uses the [T02 fetcher](lead-runs/fetch.py).
It verifies the [S01 and S19A hashes](lead-runs/inputs.tsv) and
[ten S06 files](young-tilt-files.txt) (name, SHA-256, bytes, first
and last byte within the v2 ZIP, alternate URL). For manual retrieval
put S01 `sperm-whale-dialogues.csv` in D as `marks.csv`, the entire
S19A retagged CSV as `roles.csv`, and the ten MAT files with their
original names beside them. The full archive on [Mendeley](https://doi.org/10.17632/msvscjgtfp.2)
is an alternative if individual downloads expire or the ZIP order
changes. No notebooks, saved models or data from other PRs needed.

**Manual check.** Compare the date, names and field stages in
[Tønnesen et al. Table 1](../SOURCES.md#s-t18-tag-wearers) with
`DEV` and `LATER` in the scorer. On 078 use Fork and Tweak, on 133
Jocasta and presumed Calf J. The adult comparisons are Sally and TBB,
Pinchy and Fork, TBB and Sam. The assignment of 133b is conditional.
There is no hand selection of individual calls.

### What entered the score

Use [Assayag et al.](../SOURCES.md#s19a-retagged-deployment) rows
for the two tagged views. Count clicks to the first nonpositive gap
(line 3641 stops early). Match the first two intervals, each ≥15 ms
and differing by ≤1 ms across recorders. Use the unique most common
rounded second of onset difference with ≥5 links. Every anchored
link was one-to-one. The decoys sum links at all 20 other integer
offsets within ten seconds. Rows and clicks count both views,
whereas links and scores count a call once.

| Tags | Rows / clicks | Usable openings | Possible / anchored | Offset (s) | Decoys | Both / neither focal | Young caller | Other credit | Shared marks | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 119a/b | 189 / 951 | 189 | 81 / 76 | 1870 | 1 | 37 / 13 | 0 | 0 | 0 | 26 |
| 078a/c | 240 / 1421 | 240 | 14 / 13 | 2467 | 0 | 0 / 4 | 3 | 0 | 4 | 2 |
| 090a/b | 628 / 3603 | 624 | 244 / 201 | 1450 | 4 | 8 / 108 | 0 | 0 | 5 | 80 |
| 091a/b | 247 / 1468 | 246 | 113 / 60 | 2000 | 1 | 6 / 2 | 0 | 4 | 2 | 46 |
| 133a/b | 209 / 1176 | 209 | 14 / 10 | 109 | 0 | 0 / 0 | 0 | 0 | 0 | 10 |

A needs role 1, Focal 1 and the adult's ID. B needs another role,
ID zero and no positive flag. Cross-check [S01](../SOURCES.md#s01-dominica-dialogues)
by REC, onset to 0.1 µs after the 133a correction, role and two
intervals to 1 µs. Neither filter removed further cases. Screen all
same-day tags including 078b for competing wearer credits on full
sequences (equal length, all gaps <2 ms apart). This conservative
screen can exclude similar calls at quite different times. Roles,
duplicate screening and clock anchoring are retrospective. Remove
marks shared to within 2 ms with any other row through local click
three. Every remaining link had finite sensor coverage for the full
history and follow-up. Do not infer silence from missing annotations.

Use trailing one-second medians of pressure depth and pitch in degrees
through A click one and B click three, indexed separately at 10 Hz
(12.5 Hz on 133b). Apply the [W02](dive.py) release buffers.
Compare the pair now with the same pair 10 to 180 seconds earlier
in five-second steps. Use the [plan's scales](young-tilt-plan.md)
and earlier recorded starts on each tag. The five closest states'
outcomes all end at least six seconds before prediction. This is
within-encounter history, with no fitting across dates.

**Expected checks.** `case` gives S19A and S01 lines (header 1),
tags, span, adult pitch, B pitch, H, Fixed, Pace, measured B pitch,
Pace minus observation, saving and prior approach. `shared` gives
excluded cases for sensitivity only. Expect 108 + 56 cases and 9 + 2
shared. The scorer checks predictions again on truncated histories.
The independent checker uses decimal timestamps, scalar medians,
sorted distances and linear programming for the hindsight bounds.
It checks every forecast, reports the two young savings −0.664384°
and −1.069429°, and prints `young rotation tail 13 / 20`.

## Vertical gap

[T-49 evidence](../theories/current/convergence.md) · [plan](convergence-plan.md) ·
[follow-up](convergence-checks.md) · [script](convergence.py)

Keep the [S01 CSV](#start-with-one-file) and the 12 S06 files in
[dive forecasts](#dive-forecasts) outside the checkout. Obtain the latter
manually from [Jacobs et al. v2](../SOURCES.md#s06-depth-and-posture).
The command below adds the [Assayag et al. role table](../SOURCES.md#s19a-retagged-deployment).
The script verifies all inputs. Tested with Python 3.12.16, NumPy 2.3.5
and SciPy 1.17.0.

```sh
D="$HOME/whales2human-inputs"
python3 -m venv "$D/gap-env"
"$D/gap-env/bin/python" -m pip install numpy==2.3.5 scipy==1.17.0
mkdir -p "$D/Assayag"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/Assayag/roles.csv"
"$D/gap-env/bin/python" -I experiments/convergence.py "$D" --details
```

Expect 263 links in the three supported offset bins, 127 forecasts
(35 fast), 0.670960 m mean absolute error from matched history,
0.647206 m with the fast adjustment and 0.445361 m from linear motion.
Of 140 local shifts, 38 do at least as well. Remove 19 March and
the primary saving changes from +0.023753 to −0.026870 m.
`--details` prints paired S01 rows (header 1), local roles, agreement
with both focal flags, tempo and overlap checks, prior closure,
current gap, observed closure, three forecasts and the saving in metres.
Negative savings are misses. Positive closure means a smaller gap.
It also shows which tag moved on the 15 fast pairs with one focal label.

## Extra clicks and the next start

[Instructions and date scores](extra-click/) · [Plan](extra-click/plan.md)
· [T-392](../theories/current/extra-click.md). Reproduce the S01
change counts, then use a past-only count with S06 movement and S19A
checks. The [independent calculation](extra-click/check.py) should
recover all 232 scored and 58 withheld decisions.

## Entry and movement

[Plan](entry-motion-plan.md) · [analysis](entry_motion.py) · [results](../theories/current/entry-motion.md).
Keep `D` outside the checkout. Use the [S01 dialogues](#start-with-one-file).
From [S06 v2](../SOURCES.md#s06-depth-and-posture) put eight MAT files
in `$D/S06`. Their names are `sw14_106aprh10.mat` and the corresponding
files for 14_114b, 14_119b, 15_061b, 15_078a, 15_085a, 15_090b and
16_103a. Add the [S19A](../SOURCES.md#s19a-retagged-deployment) CSV.
Every input is SHA-256 checked. Tested on Python 3.14.8.

```sh
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/dswp-2014-2016-retagged-maor-2025.csv"
python3 -m venv "$D/motion-env"
"$D/motion-env/bin/python" -m pip install numpy==2.5.5 scipy==1.18.1
"$D/motion-env/bin/python" -I experiments/entry_motion.py "$D" --details
```

Expect 399 development and 15 transfer cases, savings −.004194
and +.007085, refitted rotation tails .881 and .033. The conditional
transfer tail is 2/10. Each `trial` line gives tag, REC, wearer and
other CSV rows (one-based with header), seconds since other start,
observed log movement, baseline, update and squared-error saving.
Offsets in samples label the earlier-motion and clock controls.

## Pulse spacing and turns

Start with the [two-recorder check](../discoveries/pulse-views.md).
Python 3.11+ and the [Assayag et al. annotations](../SOURCES.md#s19a-retagged-deployment)
are enough. This is the same S19A file as in [Entry and movement](#entry-and-movement).
Here its local name is `retagged/codas.csv`. The two-recorder check
verifies the S19A table directly. The turn forecast checks each file
it uses against the [launch checksums](inputs.sha256) and the
[two additional checksums](pulse_turn_5s.sha256) for the S19A table
and `S06/sw16_103aprh10.mat`. These additions leave the 12-tag
[convergence replay](convergence.py) unchanged.

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/retagged" "$D/S01" "$D/S06"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/retagged/codas.csv"
python3 -I experiments/pulse_views.py "$D"
```

Expect 263 links and 183 usable pairs. Of 68 pairs with four non-focal
marks, 13 cross 0.20 ms on one recorder and zero on both. The script prints
every pair, then repeats the count at 1 ms, reverses the second recorder's
gap order as a decoy and checks the [selected example](../discoveries/pulse-views.md#a-pair-you-can-check-by-hand).
Row numbers in both scripts start at 2 for the first data row.

For the [five-second turn forecast](../theories/failed/pulse-turn-5s.md),
download these eight `prh10.mat` files from [Jacobs et al. v2](https://data.mendeley.com/datasets/msvscjgtfp/2)
into `$D/S06` (about 387 MiB). Alternatively choose **Download All** and
extract just these filenames into that folder. That archive also contains
unrelated audio. See [S06](../SOURCES.md#s06-depth-and-posture) for credit.

```text
sw14_106aprh10.mat  sw14_114bprh10.mat  sw14_119aprh10.mat
sw15_061bprh10.mat  sw15_078aprh10.mat  sw15_085aprh10.mat
sw15_090aprh10.mat  sw16_103aprh10.mat
```

The extra [S01](../SOURCES.md#s01-dominica-dialogues) agreement check uses
the same dialogue file as W01. From the root, keeping `D` as above, run
these commands (tested with Python 3.12.14).

```sh
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
python3 -m venv "$D/turn-env"
P="$D/turn-env/bin/python"
"$P" -m pip install numpy==2.3.5 scipy==1.17.0
"$P" -I experiments/pulse_turn_5s.py "$D" --audit --details > "$D/development.txt"
"$P" -I experiments/pulse_turn_5s.py "$D" --transfer --details > "$D/transfer.txt"
"$P" -I experiments/pulse_views.py "$D" --forecasts "$D/development.txt"
```

Expect 471 development decisions (0.30612979 → 0.30626067 mean squared
log error) and 22 on transfer (0.53740822 → 0.52352900). The transfer
date is spent. Exact rotation counts are 3/800 within segments and 8/180
when preserving speaker switches. The last command also identifies 43
matched pairs used on the first tag. All exclusions, forecasts and losses
are reproducible from the released tables and tag files. In the output,
`tick` is the zero-based 10 Hz sample, `prior5_deg` ends just before onset,
`prior1_deg` ends at issue and negative `gain` marks a worse forecast.

[Plan and decision history](pulse-turn-5s-plan.md) ·
[Forecast code](pulse_turn_5s.py) · [Matching code](pulse_views.py).
The underlying audio annotation and sensor calibration are taken as given.
A separate calculation using integer times, haversine angles and augmented
least squares reproduced all 493 selections and primary forecasts to the
printed precision. A distance matrix between opening gaps gave the same
183 pairs and pulse changes. These are arithmetic checks on the same data.

### Two wearers

For the [paired comparison](../theories/failed/pulse-turn-5s.md#two-wearers-and-the-same-calls)
add `sw14_119bprh10.mat`, `sw15_078bprh10.mat`, `sw15_078cprh10.mat`
and `sw15_090bprh10.mat` from the same [S06](../SOURCES.md#s06-depth-and-posture)
archive to `$D/S06`. Use the complete output of the matching script.

```sh
"$P" -I experiments/pulse_views.py "$D" --forecasts "$D/development.txt" > "$D/views.txt"
"$P" -I experiments/pulse_turn_5s.py "$D" --paired "$D/views.txt"
```

Of 68 pairs, expect 29 with both decisions and seven buffered disagreements
with angles printed, three of which had both decisions. Mean squared errors
for the difference between log turns are 0.86592338, 0.86232811 and
0.87446360 for baseline, own cue and exchanged cues respectively. The
independent calculation also reproduced the 29 selections, all three
residual differences before and after onset and the 14 angle comparisons.

## Pulse lag in synchronized audio

The two [audio checks](../discoveries/pulse-views.md#two-possible-delays-in-one-click)
can be run separately. Keep `D`, `P` and `retagged/codas.csv` from
[above](#pulse-spacing-and-turns). [Code](pulse_array.py) · [Plan, pilot
and correction](pulse-audio-plan.md). The script verifies SHA-256 of
the concatenated binary file digests in number order, separately for
the pilot, remaining audio and clip search.

**Can we recognize the 2014 calls?** The [S07 release](../SOURCES.md#s07-wham-clips)
contains 219 stereo 120 kHz clips at least a second long. Fetch just these.

```sh
mkdir -p "$D/S07"
rev=a2e5d6dd02fc60343e1288c33314e14e8b7aa5be
for i in $(seq 1204 1422); do
  curl -fLsS --retry 3 "https://huggingface.co/datasets/orrp/DSWP/resolve/$rev/$i.wav" -o "$D/S07/$i.wav" || break
done
"$P" -I experiments/pulse_array.py "$D" --clips
```

On each channel, seek peaks 12 ms apart at minimum and eight times the
median RMS over 0.2 ms after 2.5–20 kHz filtering. Align on every peak,
then seek all four later peaks of row 3554 or 3555 within 1 or 2 ms of
the predicted times. Expect zero matches in either order. A missed peak,
overlap or unavailable audio can all explain this. No deployment inferred.

**Can the same click favor different lags?** In [S06 v2](../SOURCES.md#s06-depth-and-posture)
choose **Download All** and save as `$D/jacobs.zip`. Extract the 30 WAV
files (5.15 GB). These are contiguous parts of one 2018 deployment.

```sh
unzip -j "$D/jacobs.zip" '*/mergedwav_master_1610883135_deployment1_file*.wav' -d "$D/S06"
"$P" -I experiments/pulse_array.py "$D" --details
"$P" -I experiments/pulse_array.py "$D" --reserve --details
```

Channels start at 1, samples at 0. The lead match uses only 200 samples.
Measure lags separately by absolute autocorrelation divided by energy.
Use the strongest delay in 1–7 ms. The [lock](pulse-audio-plan.md#lock-before-files-011030)
defines thresholds and eligibility. File 030 lasts 48 s. After correcting
that input check the first 19 evaluation files reproduced byte for byte.
Both sets are now spent. Absent count keys mean zero.

| Count | Pilot 001–010 | Evaluation 011–030 |
| --- | ---: | ---: |
| Channel 3 peaks → three-channel matches | 7,098 → 3,022 | 13,245 → 4,478 |
| Six-click groups → stable on channels 3 and 4 → also stable on 5 | 240 → 20 → 12 | 300 → 12 → 6 |
| Matches → groups with channel 4 one second late | 1,100 → 0 | 1,622 → 0 |
| Both peaks ≥0.10 → winners ≥0.30 ms apart | 922 → 203 | 1,110 → 278 |
| Winners within 0.10 ms vs one-click shift on common support | 533 vs 383 / 800 | 615 vs 421 / 929 |
| Mutual competing peaks → persist at +10 ms | 35 → 28 | 31 → 25 |
| Targets displaced −0.50 ms and +0.50 ms | 0/84 and 1/155 | 0/107 and 0/226 |

Files 023–030 contributed no groups. On evaluation the competing-peak
fraction exceeded the average of the displaced fractions by 11.15
percentage points, 9.84–12.06 after deleting any one file. Files are
dependent. A post-score control rotates channel 4 by one through five
clicks within each group. Among eligible shifted pairs the counts were
7/406, 5/427, 1/435, 3/410 and 7/405. On reference clicks eligible both
ways, aligned vs shifted counts were 15 vs 5 of 157, 14 vs 2 of 157,
13 vs 1 of 157, 18 vs 1 of 163 and 17 vs 2 of 159.

No stable group showed a change ≥0.20 ms on either primary channel at
+8 ms. At +10 ms the pilot had 20 stable groups and no such change.
Evaluation had 12 stable groups, seven stable on all three, with one
split in file 013 at sample 8881178. The absolute changes were 0.108,
0.372 and 0.260 ms. Click four at sample 9341307 on channel 3 changed
winner from 724 to 818 samples. The two strengths went from
0.1167445 vs 0.1162709 to 0.1162043 vs 0.1167413. This reduced the
last triple's range from 104 to 45 samples, crossing the 0.30 ms limit.
A second implementation using direct-form filtering and time-domain
products reproduced the evaluation counts and all 25 persistent locators.

## First arrivals and pulse spacing

[Results and exact replay](pulse-path.md#replay) · [Plans and failures](pulse-path-plan.md)
· [T-85 measurement question](../discoveries/pulse-views.md#could-a-reflection-change-the-measured-gap)

Three [S09](../SOURCES.md#s09-whalesonic) tests use 40 three-minute
buoy slices. [Fixed reflection](pulse_path.py) lost to unchanged timing
on five dates. [First direction](pulse_direction.py) improved mean
similarity by .039 on eight qualifying dates, below the .050 target.
[Forecast before any repeat](pulse_early.py) had only one qualifying
date out of six. Its optional challenge gives a common gap either sign
and finer time resolution. Run the stages separately or together.

## Young recipients

[T-238 report](../theories/failed/young-depth.md) · [Plan and decisions](young-depth-plan.md)
· [Inputs and credits](../SOURCES.md#s-t18-tag-wearers). Tested with CPython
3.14.6 and curl. Use an external directory and the original bytes. In Bash
from the repository root, run the following.

```sh
D="$HOME/whales2human-inputs/young-depth"
python3 -m venv "$D/env"
PY="$D/env/bin/python"
"$PY" -m pip install numpy==2.5.5 scipy==1.18.1
"$PY" -I -B experiments/young_inputs.py "$D"
"$PY" -I -B experiments/young_depth.py "$D" --details > "$D/development.txt"
"$PY" -I -B experiments/young_depth.py "$D" --calf --details > "$D/calf.txt"
"$PY" -I -B experiments/young_check.py "$D" "$D/development.txt" "$D/calf.txt"
```

[Download script](young_inputs.py) reuses the [#162 reader](lead-runs/fetch.py).
Retry with the same directory after any network error. If necessary, place
[S01](../SOURCES.md#s01-dominica-dialogues) sperm-whale-dialogues.csv as
`$D/dialogues.csv`, [S19A](../SOURCES.md#s19a-retagged-deployment) as
`$D/labels.csv` and [S06 v2](../SOURCES.md#s06-depth-and-posture) MAT files
for sw14_114b, 119b, sw15_061b, 078a, 078c, 085a, 090a (prh10) and
sw16_133b (prh13) in `$D/S06/` with original names. The script verifies
all SHA-256 values. No notebooks or manual call labels needed.

[Scorer](young_depth.py) prints one line per decision with S01 lines
(header 1) for current and previous calls. Negative saving means a miss
against history. Expect 14 juvenile forecasts (.812547 to .827815 m) and
54 calf forecasts (2.146311 to 2.189296 m). The [independent calculation](young_check.py)
checks 725 cases including 44 alternate and 44 reselected. Seven-date
errors are .884428 m for history and .892750 m when updating only young
whales. The alternate and reselected cases do not enter those means.
The checker also counts calls attributed to neither wearer on pairs
of tags. Expect 2 of 11 matches for Tweak and Fork and 0 of 9 for
Jonah and Jocasta. No young decision had two such calls.

The additional [clock audit](young_clock.py) uses the same directory.
The second download command adds sw16_133aprh10.mat and the author-hosted
[S-T18 PDF](../SOURCES.md#s-t18-tag-wearers) as `$D/T18.pdf`.

```sh
"$PY" -m pip install pymupdf==2.3
"$PY" -I -B experiments/young_inputs.py "$D" --clock
"$PY" -I -B experiments/young_clock.py "$D"
```

Manual choices are fixed in code. Check the roster against S-T18 Table 1
and the axis limits, black depth paths and magenta coda marks against
Fig. 1a,d. Expect plot origins at 2342.5 and 1.1 file seconds, 158/158
S01 starts in the calf periods and 0/52 S01 vs 52/52 S19A on the adult
tag. The audit lists the nine cross-tag matches and repeats the prior
movement check with clock shifts of up to one second.

## Matching and turning

[T-232](../theories/failed/matched-turn.md) · [plan and decisions](matched-turn-plan.md) ·
[analysis](matched_turn.py). Use exactly the external files in
[Entry and movement](#entry-and-movement) above. Put the eight original
S06 v2 MAT files in `$D/S06`, the [S01 CSV](#start-with-one-file) in
`$D/S01` and the S19A CSV directly in `$D`. The script checks SHA-256
against [the manifest](inputs.sha256) and the two additional hashes in
`verified`. No manual event selection. Tested on Python 3.14.6.

```sh
python3 -m venv "$D/turn-env"
P="$D/turn-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -I experiments/matched_turn.py "$D" --development
"$P" -I experiments/matched_turn.py "$D" --details
```

Expect **245** development cases and **16** transfer cases. Separate
openings → match gives .43086919 → .39816914 and .74266787 → .76522678
mean squared log error. Each detail line gives tag, S19A lines (header
1) for incoming A, previous wearer B and older B if any, zero-based
decision index, prior-turn and pulse checks, similarity, observed
degrees and four forecasts in degrees. Negative final gains are misses.

To check row 3143, add its first three intervals to `TsTo`, multiply
by ten and round down to 44287. In `sw16_103aprh10.mat`, sum the ten
vectors `(cos(p) cos(h), cos(p) sin(h), sin(p))` ending at that sample
and again at 44337, with `p` = pitch and `h` = heading in radians
(`pitch` and `head` fields). The angle between sums is 9.7751°.

## Pitch delay

[T-132 result](../theories/failed/pitch-delay.md) · [Plan and checks](pitch-delay-plan.md)
· [Script](pitch_delay.py). Tested with Python 3.14.7 on macOS.
The synthetic counterexample needs no whale data.

```sh
D="$(mktemp -d)"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.3 scipy==1.18.1
"$P" -I experiments/pitch_delay.py --synthetic
```

At .18 Hz with zero true delay, the delayed template wins **360/360**
times under the .20 Hz lower limit and **0/360** under .15 Hz.
At .30 Hz both choose the correct timing for all phases in both conditions.

Use [S19A](../SOURCES.md#s19a-retagged-deployment) for arrival times
and [S06 v2](../SOURCES.md#s06-depth-and-posture) for pitch and pressure.
Download the eight indicated MAT files individually into D or use the
full archive below (about 3 GB). The script checks SHA-256 against
[inputs.sha256](inputs.sha256) and the two T-37 hashes for S19A and
103a. No manual matching or audio interpretation required.

```sh
curl -fsSL --retry 2 'https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv' -o "$D/calls.csv"
# Skip these archive steps if you already have the eight files.
curl -fsSL --retry 2 'https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2' -o "$D/jacobs.zip"
for tag in 14_106a 14_114b 14_119b 15_061b 15_078a 15_085a 15_090b 16_103a; do
    unzip -jn "$D/jacobs.zip" "*/sw${tag}prh10.mat" -d "$D"
done
"$P" -I experiments/pitch_delay.py "$D" --details
"$P" -I experiments/pitch_delay.py "$D" --transfer --details
```

Omit `--details` for summaries. Expect 90/213 delay wins, correlation
.350118 → .349820, 52 matched pairs, 18 two-tag cases and 65/128 sign
flips. Transfer alone gives 14/23, .388356 → .401037, no matches.
The wider grid gives gains of −.085631 and −.092117. Both sets are used.

Each `event` gives tag, CSV row (header = 1), last pre-arrival sample
(zero-based), frequency, reference sample or dash, isolation and pulse
flags, ordinary and delayed correlations, then gains on the actual,
earlier, artificially shifted and reference windows. Last are extended
frequency and gain. `skip` gives the first failed screen. `link` gives
the other tag, offset shift in seconds (0 or 30) and the two CSV rows.
For row 3634 expect k=16982, reference 16000, .20 → .18 Hz and
+.715189 → −.011540 gain.

A separate Codex implementation used decimal times, direct scans,
least squares at each frequency and a different time origin. It
recovered all 236 forecast anchors, 52 control indices, two-tag
counts, synthetic wins and primary correlations within 10⁻⁹. It caught
three exactly .10 ms ties in the extra pulse screen. The
[decision log](pitch-delay-plan.md) preserves the initial result.
This checks the same measurements. The published commands run one implementation.

## Pitch timing at the first click

[T-408 result](../theories/failed/pitch-phase.md) · [Plan](pitch-phase/plan.md)
· [Inputs, commands and independent recount](pitch-phase/README.md).
With [S19A](../SOURCES.md#s19a-retagged-deployment) and
[S06 v2](../SOURCES.md#s06-depth-and-posture), expect 75/168 arrival
wins on seven development dates and 18/35 on seven later dates.
Later arrival error rose .823382 → .872037 even as the paired score
improved. Run `python3 -I experiments/pitch-phase/bound.py` without any
downloads to check why no fixed shift can pass both score thresholds
on these later pairs. The sum of the gains is at most .003923.

## Vertical array

[Plan](vertical-plan.md) · [detector](vertical.py) · [independent check](vertical_check.py) · [result](../theories/failed/vertical-order.md).
Download the `mergedwav` files from [S06 v2](../SOURCES.md#s06-depth-and-posture)
into an external directory `D` with the [original names](vertical.sha256).
The scripts check SHA-256 before opening audio. File 005 alone suffices
for the short check. All 30 take about 5.15 GB. Tested on Python 3.14.8.

```sh
python3 -m venv "$D/vertical-env"
P="$D/vertical-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -I experiments/vertical_check.py "$D" --file 5
"$P" -I experiments/vertical.py "$D" --file 5 --details
# Full deployment
"$P" -I experiments/vertical.py "$D" --details
"$P" -I experiments/vertical_check.py "$D"
"$P" -I experiments/vertical.py "$D" --details --without-geometry
"$P" -m experiments.vertical_speed "$D"
```

The [speed check](vertical_speed.py) repeats detection and tests all
2,699 matches at four assumed speeds. Expect 505, 878, 1,230 and
1,432 geometry exclusions with 1 ms slack. The original 1,536 m/s
benchmark comes from the paper’s sediment model.

Expect file 005 span 59.6701 ms at full rate, 59.6667 ms in the
detector. Full run 28 files with channel 2 zero, 2,699 matches, 1,432
geometry vetoes, one series, no pair. Ignoring geometry gives eight
series, still no eligible pair. Peak indices and lag vectors in
`train`, `wide` and `strong` rows are zero-based 72 kHz samples within
file, channels 1, 3, 4, 5 relative to 3. The next entries are signs
for 1, 4 and 5, minimum absolute correlation, largest absolute rival
and span in milliseconds. Use `--file` only for individual checks.
Rotations are informative only with at least two eligible series.

## Pacific arrival test

[Plan](pacific-arrival-plan.md) · [analysis](pacific_arrival.py) · [results](../theories/current/pacific-arrival.md).
Use [S08](../SOURCES.md#s08-hawaiian-array). Set `D` to an empty
directory outside this checkout. The sample uses about 5.2 GiB.
Python 3.14.8, libsndfile 1.2.2. The script checks the FLAC hashes.

```sh
python3 -m venv "$D/pacific-env"
P="$D/pacific-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0
while read -r hash file; do
  curl -fLsS "https://storage.googleapis.com/noaa-pifsc-bioacoustic/${file%%_*}_FLAC/$file" -o "$D/$file" || exit 1
done < experiments/pacific-arrival.sha256
"$P" -I experiments/pacific_arrival.py "$D" --details
"$P" -I experiments/pacific_arrival.py "$D" --transfer --details
"$P" -I experiments/pacific_arrival.py "$D" --extra --details
"$P" -I experiments/pacific_arrival.py "$D" --reverse --details
"$P" -I experiments/pacific_arrival.py "$D" --reverse --transfer --details
```

For manual sample auditing, look up species 46 in Species_Lookup,
match the planned detections in 1705_OdontoceteDetections and
1706_OdontocetesDetections to the respective VisualSightings and
Array sheets in the [workbook](../SOURCES.md#s08-hawaiian-array).
No manual click labels needed. Times in trial rows are 100 kHz ticks
from file start. Columns give file, condition, A and B path IDs,
latest A and B, median gap of B, projected B minus projected A,
last B gap, observed gap, possible masking, then alternative
separation and observed gap at the opposite end of the array.
Expect 72 pairs, four close forecasts at 26.455 ms MAE before and
after shifting, 26/30 wider forecasts scored. Zero pairs on the other
dates or with reversed channels.
## Matched replies

[The matched-reply test](../theories/failed/matched-reply.md) uses the [S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV from [Start with one file](#start-with-one-file) and the [S05](../SOURCES.md#s05-birth-encounter) Haifa CSV from [Other recordings](#other-recordings) under the same external `D`. It needs only the Python 3.11+ standard library and checks the launch hashes. The [plan](continuation-plan.md) was committed before scoring.

```sh
python3 -I experiments/continuation.py "$D" --transfer
python3 -I experiments/continuation.py "$D" --count-only --transfer
python3 -I experiments/continuation_s05_labels.py "$D"
```

Expect 466 development opportunities: 192/243 continuations after a match vs 180/223 after a mismatch, with a stratified difference of −0.0512. The mean leave-one-date-out gain is −0.00583 bits (2/5 dates positive). Placebo subset 243: real +0.01229 vs placebo +0.01009. The `omit-date refit` lines drop each scored date from the data and rerun leave-one-date-out: primary −0.00438 without 2015-03-02 (3/4 positive) and −0.00413 to −0.00867 without any other date; placebo subset without 2015-03-02 real −0.01456, placebo −0.04717. The earlier version printed `omit-one` values (−0.00065 without 2015-03-02) that only removed that date's test score while keeping it in training. With `--transfer`, S05 gives 856 opportunities (339/515 vs 202/341), gain −0.00073 bits, pooled difference +0.0659 and a risk difference stratified by segment (`Recording`) of +0.0332. The earlier version of the script stratified S05 by its single date, so its `MH risk difference` line printed the pooled +0.0659; the +0.033 by segment on the result page was not reproduced by the documented command until this correction. The later S01 dates give 116 (68/74 vs 36/42), gain −0.00233. Post hoc, after review: no source documents exhaustive annotation of B, so `coverage bounds` lines treat `y = 0` as unknown. Development: unknown 51 + 43, stratified −0.0512 if unannotated = silent, worst-case bounds −0.2287 to +0.1775, sign reversed by a 6.2 % relative annotation shortfall in the match arm. S05 by segment: +0.0332, bounds −0.3539 to +0.3870, 5.2 %. Later dates: +0.0458, bounds −0.0990 to +0.1448, 8.9 %. With `--count-only`: development −0.0430, −0.2260 to +0.1830, 5.3 %. The frozen-rule numbers above assume unannotated = silent. `--details` prints one `op` line per opportunity: date, recording, row of A's coda (with the header), match, placebo match and whether B continued. A separate SQLite recount reproduced all 466 development rows and both transfer tables. No manual steps. **Correction after the plan (review):** S05 `SegmentWhale` labels are overlap order, not callers ([#159](https://github.com/DenisSergeevitch/whales2human/pull/159), [#149](https://github.com/DenisSergeevitch/whales2human/pull/149), [#167](https://github.com/DenisSergeevitch/whales2human/pull/167)). In all 856 S05 opportunities B is label 2 or higher and its coda overlapped (or, in one case, tied at 1 ns with) an earlier coda; A is label 1 in 855. The S05 lines (339/515 vs 202/341, +0.0659, +0.0332, −0.3539 to +0.3870, −0.00073 bits) therefore do not measure continuation and are withdrawn as recipient evidence. The command still prints them; read them as an annotation check only. The post hoc `continuation_s05_labels.py` line should read `n 856`, `B label >= 2` 856, `A label 1` 855 and 856 with B starting while an earlier coda was active (1 ns ties). See [Why S05 was withdrawn](../theories/failed/matched-reply.md#why-s05-was-withdrawn-correction-after-the-plan).

## Two-tag stretch

[T-212 report](../theories/current/stretch.md) · [plan](stretch-plan.md)
· [analysis](stretch.py). Reuse the [vertical gap inputs](#vertical-gap).
Download the 12 S06 `prh10.mat` files listed in [inputs.sha256](inputs.sha256)
from [Jacobs et al. v2](../SOURCES.md#s06-depth-and-posture) into
`$D/S06` outside the checkout. This is the only manual step.
From the repository root, with Python 3.14 (tested on 3.14.6), run

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S01" "$D/S06" "$D/Assayag"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/Assayag/roles.csv"
python3 -m venv "$D/stretch-env"
"$D/stretch-env/bin/python" -m pip install numpy==2.5.5 scipy==1.18.1
"$D/stretch-env/bin/python" -I experiments/stretch.py "$D" --details
```

The shared [reader](convergence.py) checks all 14 hashes. Only six
sensor files supply measurements. Expect 263 links, 92 after screening,
58 forecasts and 32 upward adjustments. Date-weighted absolute errors
in degrees are 6.4009196 from history, 6.3611623 with stretch and
5.9756577 repeating B's last turn. Exact rotation tail 5119554/10160640.
The fixed rule's maximum saving on any outcomes is 0.1383546° and the
best monotone correction on the observed turns saves 0.2916484°.
`--details` prints surrounding calls, every forecast and pulse checks
by [S01](../SOURCES.md#s01-dominica-dialogues) A/B row, header 1.
Negative gain means a worse forecast. No raw measurements are written.

## Sparring tempo

[T-137](../theories/failed/sparring-tempo.md) · [Plan and calibration](sparring-tempo-plan.md).
Put the [S130](../SOURCES.md#s130-mauritius-sparring) article in an
external D. Tested with Python 3.14.8. The analysis verifies the PDF
hash and all eight counts. No figures are saved or edited.

```sh
PDF="$D/berkenbaum-v1.pdf"
curl -fLsS https://arxiv.org/pdf/2609.12593 -o "$PDF"
python3 -m venv "$D/spar-env"
P="$D/spar-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 pypdf==7.4.2
"$P" -I experiments/sparring_tempo.py "$PDF" --details
```

For the [review](https://github.com/DenisSergeevitch/whales2human/pull/137#pullrequestreview-6431635585) discrepancy run
`"$P" experiments/sparring_boundary.py "$PDF"` from the same directory.
Expect Ali 44 excluded at 606.697 ms. Adding that case alone gives
18.474 → 18.932 ms. This uses only the PDF and reviewer aggregates.

Optional comparison if the [validated table](https://sabiod.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/01_data/20230504_085452_validated_clicks.csv)
is accessible. Filter to scene 8, sort T_H0 in seconds separately
for tracks 8 and 9, export one value per line without headers to
`$D/ali.txt` (82) and `$D/daren.txt` (53). Append
`--times "$D/ali.txt" "$D/daren.txt"` to the boundary command to
compare one-based case indices and errors. The file reader was checked
with exported figure times, giving 48 cases with identical keys and
scores. The reviewer reports 49 cases and 17.799 → 17.436 ms using
the table. That step remains unverified locally.

If the default version changes, use [v1](https://arxiv.org/pdf/2609.12593v1).
Expect scenes 3 and 8, 205 forecasts, MAE 19.490539 to 19.837006 ms.
Scenes 4 and 9, 143 forecasts, 23.640800 to 24.317877 ms. Each case
gives scene, B name, A, B and stale A stem indices (one-based within
each color, zero if absent), B clock seconds, clipped A change,
observed mean gap, seven predictions in header order and saving (ms).

Tick endpoints and colors are fixed from visual inspection. A second
implementation used integer color contrasts and neighborhood comparisons
at raster row 410, then rational clock differences and a backward
history scan. It matched the 676 stem count, all 348 cases, targets and
predictions within .00000051 ms and all four corrected sign subsets.
The first sign subsets and reason for the change are in the plan.

## Two tags on one whale

[Source check](../theories/failed/two-tags.md) · [Plan](two-tags-plan.md) ·
[S160W](../SOURCES.md#s160w-norway-2019-paired-tags) ·
[S164F](../SOURCES.md#s164f-double-deployments).
Run from the root with an empty external D, Python 3.14.8 and curl.
The only manual assignments come from the field tables.

```sh
f=Supplementary_data.Rdata
curl -fsSL --retry 2 "https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/$f" -o "$D/$f"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install rdata==1.1.0 numpy==2.5.5 pandas==3.1.2 xarray==2026.12.0
"$P" -I experiments/two_tags.py "$D/$f" --details
```

Check nearest / completed errors of 0 / 154 on 558 and 133 / 251
on 1,144. The R reader warns about time classes and returns numeric
epoch seconds. The script checks the file hash and exact minute steps.
Cases print A, B, B row, prior B row, nearest, completed and guarded
A rows, signed A minus B start in seconds, absolute depth difference
in metres, B baseline mask, then B, prior B, nearest, completed and
guarded buzz flags. Rows are one-based positions in mtab. An independent
nearest-time and backward join matched all 8,378 directional rows,
depths and flags. A separate interval check matched all contradiction
counts. Reverse views reuse the same observations.

## Duration at onset

[PR #151](https://github.com/DenisSergeevitch/whales2human/pull/151)
· [Plan](duration-before-entry-plan.md) · [Results](../theories/failed/duration-before-entry.md).
Set D to an external directory containing the 27 [May worksheets](#other-recordings)
in S04. Fetch [S19A](../SOURCES.md#s19a-retagged-deployment) as below.
The script checks [May](inputs.sha256) and [CSV](paired-opening.sha256)
hashes. From the repository root with Python 3.14.8 run

```sh
f=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f" -o "$D/$f"
python3 -m venv "$D/duration-env"
P="$D/duration-env/bin/python"
"$P" -m pip install numpy==2.5.5 xlrd==2.0.2
"$P" -I experiments/duration_before_entry.py "$D" --details
"$P" -I experiments/duration_before_entry.py "$D" --details --transfer
```

Expect 402 of 839 diagnostic pairs with A still ending or continuing
at B's start. For the main forecast expect 554 and 164 starts,
History → Update .05012739 → .04849269 and .04890792 → .04753146.
Detail rows give day, file, P (0 in diagnostic), A, B, B role, B duration,
train mean and full A prediction, then Last, History and Update for
the main cases. Times in seconds, source rows count headers. No manual
matching. A separate decimal-time enumeration with augmented least squares
checked all 1,557 row selections and predictions including diagnostics.

## Overlap and count repetition

Use the S01 file from [Start with one file](#start-with-one-file). From the
repository root, use a fresh output directory outside the checkout.

```sh
python3 -I experiments/overlap_repeat.py "$D/S01/sperm-whale-dialogues.csv" --pairs "$D/pairs.csv"
```

Omit `--pairs` for console output only. The optional private CSV identifies
every match and miss by original row number. Use a new file each time.
Python 3.11+ standard library only. Expect 172 comparisons with 151 vs 146
repeats, +8.025785 percentage points averaged over six dates, and a
whole-date upper tail of 20/64. See the [plan](overlap-repeat-plan.md),
[follow-up checks](overlap-repeat-audit.md) and
[report](../theories/current/overlap-repeat.md).

### Checking the matching rule

The [audit](../theories/current/repeat-bounds.md) uses the same S01 input
and the [S19A retagged file](../SOURCES.md#s19a-retagged-deployment) saved
as `$D/retagged.csv`. Use the original bytes. Only sw103a is scored in S19A.
The [local plan](repeat-bounds-plan.md) precedes this follow-up.
Use a fresh virtual environment. Tested with Python 3.12.16.

```sh
python3 -m pip install numpy==2.3.5 scipy==1.17.0
python3 -IB experiments/test_repeat_bounds.py
python3 -IB experiments/repeat_bounds.py "$D/S01/sperm-whale-dialogues.csv" "$D/retagged.csv" --out "$D/audit225"
```

Expect seven tests, 106 disjoint pairs, equal-date limits of +4.30 and
+12.95 points, a whole-date tail floor of 0.0625 and eight tied transfer
pairs. Use an unused output path. Keep outputs private. `summary.json`
contains the aggregate and per-date checks. `witnesses.json` lists four
source rows per selected pair. `transfer_pairs.csv` lists the original-rule
matches on the transfer date. A solver failure leaves the audit unresolved.

### Suspected tag release

The [post-review sensitivity check](../theories/current/overlap-repeat.md#suspected-tag-release)
uses the S01 input and packages above. It preserves both published
analyses. Use a fresh private output path.

```sh
python3 -IB experiments/test_release_check.py "$D/S01/sperm-whale-dialogues.csv"
python3 -IB experiments/release_check.py "$D/S01/sperm-whale-dialogues.csv" > "$D/release225.json"
```

Expect four tests. The JSON reports the original scores and two cutoffs
(`flag` and `early`, 30 seconds before the flag). Each contains a fixed
recorder check and a full reselection. Counts list comparisons, repeats
after overlap, repeats in controls and distinct controls. One original
pair is affected. Holding the recorders fixed gives 171 pairs and −0.31
percentage points by date. Reselecting gives 176 and +8.03. See the
[matching bounds](../theories/current/repeat-bounds.md#after-the-release-check).
The flags are hypotheses about attachment, not verified emitter labels.

## T-328 · Stretch at an overlap

[T-328](../theories/failed/overlap-gap-repair.md) · [Plan](overlap-gap-repair/plan.md) · [Analysis](overlap-gap-repair/analysis.py) · [Check](overlap-gap-repair/check.py)

Put the [S19A](../SOURCES.md#s19a-retagged-deployment) CSV in `D` outside the checkout, the 27 [S04](../SOURCES.md#s04-may-recordings) launch spreadsheets under `$D/S04` and `sw140b_Coda_{19,21,26}.xls` under `$D/extra` for credit checks only. Use Python 3.11+ with xlrd 2.0.2. The check reads the detailed output.

```sh
F=experiments/overlap-gap-repair
CSV="$D/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I "$F/analysis.py" "$CSV" "$D/S04" "$D/extra" --details > "$D/overlap.txt"
python3 -I "$F/check.py" "$CSV" "$D/S04" "$D/overlap.txt"
```

66 cases on five dates. Mean-history MAE 25.12 → 25.90 ms. After checking possible tag release, 19.34 → 20.31 ms on 64. The apparent gain against the most recent gap disappears when two cases after a possible tag release are removed.

## Overlap without roles

[T-129](../theories/current/role-free.md) · [Plan and checks](role-free-plan.md).
In external D use the [S01](../SOURCES.md#s01-dominica-dialogues) dialogues
and [S05](../SOURCES.md#s05-birth-encounter) Haifa CSV from
[Other recordings](#other-recordings) following [inputs.sha256](inputs.sha256).
Add only the 33 [S62R](../SOURCES.md#s62r-remote-codas) Remote XLS files
from [paired-opening.sha256](paired-opening.sha256). Python 3.14.8.

```sh
python3 -m venv "$D/roles-env"
P="$D/roles-env/bin/python"
"$P" -m pip install numpy==2.5.5 xlrd==2.0.2
"$P" -I experiments/role_free.py "$D" --details
```

Expect 663/374.72542 after the directional screen, 665/653.72198
without labels or screening. The first free track crosses 1.77 in
999/999 draws, keeping original roles where possible in 1/999.
Each pair line gives file, earlier and later rows (including CSV
headers, XLS without header), labels (zero for anonymous), elapsed
seconds and whether retained for the directional comparison. File
lines give group, day or name, file, mark count, span in seconds
and counts of possible copies and close starts. For anonymous data
the directional comparison is unused.

A separate directed-pair enumeration using exact fractions for
the expectations matched all 3,047 pairs across the tables. For a
hand check, two equal one-second marks in a five-second segment have
two chances of 1/5 each. A single observed overlap gives a ratio of
2.5 if assigned different tracks. A separate simulation using sorted
endpoints, occupied-track sets and the same random uniforms matched
the four distributions and threshold counts.

## Gulf ascent test

[Report](../theories/failed/gulf-ascent.md) · [Plan](gulf-ascent-plan.md) ·
[S160W](../SOURCES.md#s160w-norway-2019-paired-tags) ·
[S174G](../SOURCES.md#s174g-gulf-trio).
Run from the root with an empty external D, Python 3.14.8 and curl.

```sh
f=Supplementary_data.Rdata
curl -fsSL --retry 2 "https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/$f" -o "$D/$f"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install rdata==1.1.0 numpy==2.5.5 pandas==3.1.2 scipy==1.18.1 xarray==2026.12.0 pypdf==7.4.2 pillow==13.0.0
curl -fsSL --retry 2 'https://espis.boem.gov/final%20reports/3041.pdf' -o "$D/swss.pdf"
"$P" -I experiments/gulf_ascent.py "$D/$f" --gulf "$D/swss.pdf" --details
```

Omit --gulf and its path for Norway only. Expect time-class warnings
as rdata returns numeric epoch seconds. Check 946 Norwegian predictions
and 429 Gulf predictions, respective average savings .003446 and
−.002938. Each detail line gives recipient, original one-based table
row or local minute from midnight, donor flags, target and both
probabilities. The automated test reads Figure 5.7.6 directly and
needs no manual marks. For an independent reading use the 1200 by 900
Im12 on PDF page 128. Record visible hollow triangle center columns
(zero based) by eye, one space-separated line per panel from top to
bottom, and supply that external text file with --manual. Approximate
crowded centers separately where visible. The hand sensitivity depends
on this judgment. The paper's exposure interval is hard-coded.

## Bahamas echo test

[Evidence gap](../theories/current/bahamas-echo.md) · [Plan](bahamas-echo-plan.md) ·
[S185B](../SOURCES.md#s185b-bahamas-tracks).
Use an empty external D, Python 3.14.8 and curl from the repository root.

```sh
u=https://glotin.univ-tln.fr/PIMC/DEMO
curl -fsSL --retry 2 "$u/VIDEO/PIMCTRACK_V30_Bahamas_demo_NORMAL_hydro1.mp4" -o "$D/Bahamas-B2.mp4"
u=$u/demo_3d/data
curl -fsSL --retry 2 "$u/hydr1_19502p.wav" -o "$D/hyd1.wav"
curl -fsSL --retry 2 "$u/coordonnees_hydros.txt" -o "$D/hydgeom.txt"
for k in 1 2 3 4 5; do
  curl -fsSL --retry 2 "$u/position_baleine_$k.txt" -o "$D/autec$k.txt"
done
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 av==19.1.0 scipy==1.18.1
"$P" -I experiments/bahamas_echo.py "$D" --details --plant
```

Check 4,467 peaks, 231 earlier peaks with candidate inverted returns,
17 hits across all tracks using 15 distinct later peaks and no passing
track. Hit lines give track, earlier sample, delay in milliseconds,
inverted correlation and alternative count including the selected hit.
Only the optional --plant control should pass track 3. The detector
uses decoded samples, so use the pinned decoder and check counts
if moving to a different platform. No manual assignments.

## Guadeloupe echoes

[Path check](../theories/current/guadeloupe.md) · [Plan](guadeloupe-plan.md) ·
[S188G](../SOURCES.md#s188g-guadeloupe-echoes). From the repository root
with Python 3.14.8, curl and an empty external directory D. Allow about
0.82 GB downloaded and 1.16 GB of WAVs plus the environment. If the
server declines ranges, extract the 25 [listed](guadeloupe.sha256)
WAVs from ZIP 121020 into D and omit --download.

```sh
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0
"$D/env/bin/python" -I experiments/guadeloupe.py "$D" --download --details
"$D/env/bin/python" -I experiments/guadeloupe.py "$D" --plant
```

Check 1,343 inverted matches, 1,159 kept, 74 regular histories,
zero qualifying pairs. The 27 recent lines give minute, last samples
and periods for A then B (two starts followed by two periods), shared
count and signed range separation in samples. No shared count is zero.
Train lines give four starts, four lags and median period in samples.
History lines give distinct starts, windows sharing a mark and largest
reuse count. Strongest lines give peak indices, aligned lag, filtered
cosine, raw and filtered correlations. With --plant only, expect
150/150 recovered and 19 scored cases in the first minute. No manual
assignments. No measurements from injected signals enter the field test.

## Sparring level

[T-195](../theories/failed/sparring-level.md) · [Plan](sparring-level-plan.md) ·
[S130](../SOURCES.md#s130-mauritius-sparring). Use an empty external D,
Python 3.14.8 and curl from the repository root.

```sh
curl -fsSL --retry 2 https://arxiv.org/pdf/2609.12593v1 -o "$D/berkenbaum.pdf"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 pypdf==7.4.2
"$P" -I experiments/sparring_level.py "$D/berkenbaum.pdf" --details
"$P" -I experiments/sparring_level.py "$D/berkenbaum.pdf" --bottom
```

Check scenes 3 and 8, 135 and 50 forecasts, mean absolute dB error
1.659183 → 1.838120 weighted equally by scene. With --bottom expect
1.892784 → 2.056275. No clear cutoffs. The two stress scenes give
150 cases. Case lines give scene, B name, one-based A and B ends,
B minus target, A adjustment, then residuals for last, six, reversed,
stale, own trend and both. Equal rows count scenes. Future columns
are B, earlier A and future A. The code checks the PDF hash and
track totals. No manual mark changes or figures written.

## Regional rhythm

[T-204 result](../theories/failed/regional-rhythm.md) · [Plan and audit decisions](regional-rhythm-plan.md) · [Code](regional_rhythm.py)

Use Python 3.14 (tested on 3.14.6). Prepare the external directory
`D` as in [Other recordings](#other-recordings). Use the original
bytes. The script checks [launch hashes](inputs.sha256), the
[S19A](../SOURCES.md#s19a-retagged-deployment) hash and
[audio hashes](early-audio.sha256) before reading the files.

* Development needs both [S01](../SOURCES.md#s01-dominica-dialogues)
  CSVs in `S01`, [S02](../SOURCES.md#s02-pacific-codas) v2 in `S02`,
  the seven [S06](../SOURCES.md#s06-depth-and-posture) v2
  `prh10.mat` files for 106a, 114b, 119b, 061b, 078a, 085a and 090b
  in `S06`, and the S19A CSV at the root of `D` as in [Early entry](#early-entry).
* Transfer adds the 27 launch [S04](../SOURCES.md#s04-may-recordings)
  worksheets in `S04`. For the optional waveform check, add ten mono
  FLACs there. Use stems `sw140a_Coda_2` and 3, `sw140b_Coda_11`,
  12, 13 and 25, and `sw143a_Coda_3`, 4, 5 and 7.

```sh
D="$HOME/whales2human-inputs"
python3 -m venv "$D/region-env"
P="$D/region-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 xlrd==2.0.2 soundfile==0.14.0
"$P" -I experiments/regional_rhythm.py "$D" --details
"$P" -I experiments/regional_rhythm.py "$D" --transfer --details
"$P" -I experiments/regional_rhythm.py "$D" --audio --details
```

Expect 1,756/3,390 versus 73/7,005 for five clicks. Primary Brier
errors are .048514 → .053401 on 86 and .232644 → .229692 on 32.
`--details` prints every triple, counting the header as row one.
Read prior B, A, next B in time order. The three binary fields show
their opening patterns. Lead is seconds from A's fifth click.
`isolated` gives the call separated by the pulse check, if any.
Positive savings favor doubling. `--audio` includes transfer and
prints 30 waveform checks. Only one passes, on 140b sheet 25.
No hand labeling or fitted model files needed.

## Click levels and gaps

[T-243 report](../theories/failed/quieter.md) · [Plan](quieter-plan.md)
· [Buzz tables](../SOURCES.md#s101b-buzz-tables)
· [Click detections](../SOURCES.md#s243c-individual-buzz-clicks).
From the repository root, use a POSIX shell and Python 3.14
(tested with 3.14.6). Keep the three original archives outside the
checkout. The scripts verify their SHA-256 values. No manual labeling.

```sh
D="$HOME/whales2human-inputs/quieter"
mkdir -p "$D"
base=https://public-pages-files-2025.frontiersin.org/articles/417124/file
for i in 1 2 3; do
  name="clicks-$i.zip"
  if [ "$i" = 1 ]; then name=buzz.zip; fi
  curl -fLsS --retry 2 "$base/data_sheet_${i}.zip/417124_supplementary-materials_datasheets_${i}_zip/1" -o "$D/$name" || exit 1
done
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -I experiments/quieter.py "$D" --train
"$P" -I experiments/quieter.py "$D" --details > "$D/forecasts.txt"
"$P" -I experiments/quieter_check.py "$D" < "$D/forecasts.txt"
```

[quieter.py](quieter.py) uses 315 training cases. The transfer log has
one `skip` line per excluded mark and one `case` line per scored B in
the primary run. These give B, previous B (P), earlier donor (A), age
in seconds, triple counts, observed scores, five predictions and the
last two squared errors. All IDs come from the first column of btab.
Expect 62 and 134 forecasts, 81 closer and 115 worse. Equal-recipient
then equal-deployment error rises from .008881438 to .009015196.

[quieter_check.py](quieter_check.py) reads that log from standard input.
It checks time differences and recounts the triples on all 278 distinct
test prefixes directly from the click arrays, then recomputes losses
from the printed forecasts. It also prints the example counts, the
finite-peak check and 16 + 15 strict next starts. A separate development
check rebuilt the pairs forward from A, used datetime clocks and solved
ridge by augmented least squares. The 315 training and 196 transfer
rows agreed within 1e−12. All checks use the same source observations.

## Regular click time

[Report](../theories/failed/regular-time.md) · [Plan](regular-time-plan.md) ·
[S148M](../SOURCES.md#s148m-norwegian-minute-records).
From the root with an external D and Python 3.14.8.

```sh
python3 -m venv "$D/regular-env"
P="$D/regular-env/bin/python"
"$P" -m pip install rdata==1.1.0 pandas==3.1.2 numpy==2.5.5 xarray==2026.12.0
F="$D/Manuscript_mtab_etab.Rd"
curl -fsSL --retry 2 https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$F"
"$P" -I experiments/regular_time.py "$F" --transfer --details
"$P" -I experiments/regular_time.py "$F" --transfer --details --own
```

Omit `--transfer` for the fit group only. The reader warns about R
POSIX classes and supplies numeric seconds. The code checks the file
digest, 60 s spacing, recording origins and duration bounds. Expect
761 training rows, then 141 and 181. Primary MSE 119.979 → 119.432
and 166.754 → 165.983. With `--own`, 117.274 → 116.540 and 165.387 →
165.330. MSE columns give last, B only, baseline, updated, reverse
and mean update. The baseline uses both whales unless `--own`.

The two letters after the deployment day give donor then recipient.
Row lines give A and B archive row names, A observed and expected,
last and observed B, B-only prediction, baseline, updated prediction
and squared error saved. An independent forward search from each A
minute and augmented least squares with reordered features agreed on
all 1,083 keys and both sets of predictions and savings within .00000051.
A fresh environment reproduced the printed results. No manual joins.

## Gulf click clock test

[Report](../theories/failed/gulf-click-clock.md) · [Plan](gulf-click-clock-plan.md) ·
[S174G](../SOURCES.md#s174g-gulf-trio) · [S180C](../SOURCES.md#s180c-gulf-clocks).
Use an empty external D, Python 3.14.8 and curl from the repository root.

```sh
curl -fsSL --retry 2 'https://www.cetus.ucsd.edu/docs/reports/HildebrandNRDA-July2012.pdf' -o "$D/bars.pdf"
curl -fsSL --retry 2 'https://www.marinebioacoustics.com/files/2009/Miller_et_al_2009.pdf' -o "$D/check.pdf"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 pypdf==7.4.2 pillow==13.0.0
"$P" -I experiments/gulf_click_clock.py "$D/bars.pdf" "$D/check.pdf" --details
```

Check the published tag names and times manually against the listed
tables. Read the diamond in Miller Figure 4 for positive buzz rates in
both exposure phases. The program measures Figure 1 and Hildebrand
Figure 8 using their original JPEG columns. Expect maximum boundary
error 4.63 min on 165b, 35 and 38 field-compatible decisions on
254b/c and Brier saving −.002251. Each case lists alignment,
recipient, native x, bout age, donor flags, target and probabilities.

## Birth layers

[Plan](birth-layer-plan.md) · [Results](../theories/current/birth-layers.md) ·
[S05](../SOURCES.md#s05-birth-encounter). From the repository root
with Python 3.14.8 and an empty external directory D.

```sh
python3 -m venv "$D/layer-env"
P="$D/layer-env/bin/python"
"$P" -m pip install openpyxl==3.1.5
curl -fsSL --retry 2 'https://pmc-oa-opendata.s3.amazonaws.com/PMC13022504.1/41598_2025_27438_MOESM1_ESM.xlsx' -o "$D/birth.xlsx"
"$P" -m experiments.birth_layers "$D/birth.xlsx" --export "$D/birth.csv" > "$D/layers.txt"
"$P" -m experiments.birth_layers "$D/birth.csv" | diff - "$D/layers.txt"
"$P" -I experiments/closing.py --birth "$D/birth.csv"
```

The optional export requires a new file. Compare it with the Drive
version using `cmp "$D/birth.csv" "$D/Haifa_annotations.csv"` if present.
The CSV replay alone uses the standard library. Expect 79/84 in
closing.py and no differences between the two layer reports. In
layers.txt each lag tuple gives count, counts strictly below 0.3,
0.6 and 1 s and median seconds. Segment and layer lines show hits,
then comparisons, median ratio and ratio with that group removed.
CSV row numbers include the header. Expect 68/77 and 49/77 identical
successors for first free and recent reuse. Both follow-up rules give
77/77 and 15/77 below 0.6 s. Highest active plus one including touches
gives 5,731/5,731 labels vs 5,729 under strict overlap. No manual matching.

An independent check using positional fields from the Drive CSV,
integer opening thresholds, a fixed list of candidate layer numbers
and a search over all later starts agreed on all short counts,
transition counts, switch totals, median ratios and successor totals.

## Duet history

[Plan](duet-history-plan.md) · [Results and bounds](../theories/failed/duet-history.md).
Use [S272S](../SOURCES.md#s272s-duet-transitions), [S19A](../SOURCES.md#s19a-retagged-deployment)
and [S04](../SOURCES.md#s04-may-recordings). Set D to an external
directory. Put the 27 May sheets under `$D/S04` as in
[Other recordings](#other-recordings) plus the matching FLACs for
`sw140b_Coda_11` and `sw140b_Coda_25` for the optional audio check.
Run from the root, tested with Python 3.14.8.

```sh
curl -fLsS 'https://dalspace.library.dal.ca/bitstreams/561cd314-253f-446a-ae6e-74026c43ed13/download' -o "$D/schulz.pdf"
shasum -a 256 "$D/schulz.pdf"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/dswp-2014-2016-retagged-maor-2025.csv"
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install numpy==2.5.5 xlrd==2.0.2 scipy==1.18.1 soundfile==0.14.0
"$D/env/bin/python" -m experiments.duet_history "$D" --details --audio
```

Check PDF hash against S272S. Manual step for the historical inputs
to `bounds` only. In each table (PDF pages 130 and 132) sum the cells
by row, ignoring significance superscripts. Sum the second row, the
second column and their intersection. The binary error count is the
two totals summed minus twice the intersection. Expect (69, 38, 41,
37) and (125, 34, 30, 28) for table, row, column and intersection.
Then the program calculates sharp bounds. Modern files are checked
on read. No manual labels added.

Expect 294 and 72 forecasts. Case lines give date, file, cue, last
wearer and target row numbers including header, three binary types
in that order, Shared numerator and denominator, overlap, pulse
separation and three contested flags. Loss order is constant, A,
last B, average, Shared, Shared plus A, Shared plus B again and
Shared plus a non-split. Rotations show average rotated minus
observed loss. Audio uses the exact [early entry](early_entry.py)
screen. Expect one pass and eleven uncertain. Use `--dev` without
`--audio` to score only the first seven dates.

## Background tempo

[Plan](background-tempo-plan.md) · [Results and checks](../theories/failed/background-tempo.md)
· [Code](background_tempo.py). Use Python 3.11+ (tested with
3.14.8). Set D to an external directory containing [S04](../SOURCES.md#s04-may-recordings)
under S04 as in [Other recordings](#other-recordings). For
`--audio` add [matching FLACs](early-audio.sha256) for sw140a
2, 3, 15, 16, sw140b 11, 12, 13, 25 and sw143a 2, 3, 5, 7.
From the root retrieve [S01](../SOURCES.md#s01-dominica-dialogues)
and [S19A](../SOURCES.md#s19a-retagged-deployment).

```sh
mkdir -p "$D/S01"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/dswp-2014-2016-retagged-maor-2025.csv"
python3 -m venv "$D/tempo-env"
"$D/tempo-env/bin/python" -m pip install numpy==2.5.5 xlrd==2.0.2 scipy==1.18.1 soundfile==0.14.0
"$D/tempo-env/bin/python" -m experiments.background_tempo "$D" --details --audio
```

All inputs verified against hashes. Expect 1,018 pairs for #269
and 897 distinct targets, then 487 and 133 wearer starts. Omit
`--audio` and add `--dev` for S01 alone. Loss columns give Repeat,
Own, Latest, Older, Background and the retrospective constant.
The rotatable subset also gives average rotated error. `case`
prints date, file, target row, A and B row lists (including header,
ordered by onset), observed log tempo, first five predictions and
squared error of Latest minus that of Background. `audio` prints
file, earlier A row, B target, whether B sped up, same saving,
within and across similarities and status, or weak. Join pass
lines to cases by file and target. Average their savings by day,
then repeat without keys listed as `contested`. Expect 15 and
12 cases. No manual annotation required.

## Deep cadence

[Plan and decisions](deep-cadence-plan.md) · [Results and controls](../theories/failed/deep-cadence.md)
· [S01](../SOURCES.md#s01-dominica-dialogues), [S06](../SOURCES.md#s06-depth-and-posture), [S19A](../SOURCES.md#s19a-retagged-deployment).
From the repository root with Python 3.14.8 and D set to an empty
external directory. Leave the source files and logs there.

```sh
mkdir -p "$D"
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/sperm-whale-dialogues.csv"
file=dswp-2014-2016-retagged-maor-2025.csv
curl -fsSL --retry 2 "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$file" -o "$D/$file"
base=https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files
curl -fsSL --retry 2 "$base/85d44da1-2cd0-4687-88bf-d35bede7abf4/file_downloaded" -o "$D/sw15_061bprh10.mat"
curl -fsSL --retry 2 "$base/9721f3a7-6bb0-4a2d-b97c-3c38c320ae64/file_downloaded" -o "$D/sw15_097aprh10.mat"
curl -fsSL --retry 2 "$base/7afdebfe-4510-4aac-b3ce-c891c653445e/file_downloaded" -o "$D/sw16_103aprh10.mat"
curl -fsSL --retry 2 "$base/92ff96cd-594c-4ec4-a3cd-61081fb17c0f/file_downloaded" -o "$D/sw16_115bprh10.mat"
curl -fsSL --retry 2 "$base/49580b0b-3642-43a8-a8ea-f467cbbda7a3/file_downloaded" -o "$D/sw16_134aprh13.mat"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -I experiments/deep_cadence.py "$D" > "$D/cadence.log"
"$P" -m experiments.cadence_check "$D" "$D/cadence.log"
grep -v '^trial ' "$D/cadence.log"
```

Expect 40 trials on 061b and none on four additional dates.
Trial rows give seconds, run, rise, other and own counts, change
and guarded change, shared-click flag, depth, 10 and 30 s speeds,
pitch and its change, motion and context forecasts. The seven
errors compare motion, context, each with the increase, adding
every time, the reverse cue and a one-second guard. Context gives
.194770 before and .192761 after the increase. A separate reader
checks the 40 trials, forecasts and within-role tests.

## Bleik slow clicks

[Plan and decisions](bleik-plan.md) · [Results and controls](../theories/failed/bleik-clangs.md)
· [S382B](../SOURCES.md#s382b-bleik-stereo).
Python 3.14.8 at the repository root, D an empty external directory.
The download is 1.49 GB. Keep the WAV and logs outside this tree.
The first script verifies the digest before reading any samples.

```sh
mkdir -p "$D"
base=https://elsevier.digitalcommonsdata.com/public-files/datasets/98j23jpzfn/files
curl -fsSL --retry 2 "$base/18cffda6-7c75-42b6-a689-cd27a3d128a5/file_downloaded" -o "$D/bleik.wav"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0
"$P" -I experiments/bleik.py "$D/bleik.wav" --details --later > "$D/bleik.log"
"$P" -I experiments/bleik_check.py "$D/bleik.wav" "$D/bleik.log"
grep -v '^pair ' "$D/bleik.log"
```

Expect 80 and 188 raw pairs, 8 and 38 passes, 4 and 7 decisions
and no cue. Pair lines give file seconds, local peak frames, filter
outcome, band codes (−1 outside, 0 to 2 shortest to longest),
relative levels, lags in ms, correlations and half-lag rivals.
Decision lines give block start, band, B, issue and deadline in local
frames (2100/s), empty and cue indicators, context and rivals
(offset in s, rejection). Errors compare context, updated, always
predict a return, always increase, earlier cue and reversed update.
For planted trials, rows are input bands and columns detected bands.
The checker reads PCM and recounts the upper limit on possible cues.

## Martinique

[Plan and decisions](martinique-plan.md) · [Results and controls](../theories/failed/martinique.md)
· [Laurent et al.](../SOURCES.md#s424m-martinique).
Python 3.14.8 at repository root. Set D to an empty external
directory. The main test and XML recount use the workbook only.
The [manifest](martinique.sha256) pins the ten clips.

```sh
mkdir -p "$D"
base=https://pmc-oa-opendata.s3.amazonaws.com/PMC12269786.1
n=peerj-13-19614-s011.xlsx
curl -fsSL --retry 3 "$base/$n" -o "$D/$n"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install openpyxl==3.1.5 numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0
for s in early april; do
  "$P" -I experiments/martinique.py "$D" "$s" > "$D/$s.log"
  grep -E '^(date|mean|omit|conflicts)' "$D/$s.log"
done
"$P" -I experiments/martinique_check.py "$D"
while read -r n sha; do
  curl -fsSL --retry 3 "$base/$n" -o "$D/$n"
done < experiments/martinique.sha256
"$P" -m experiments.martinique_audio "$D"
"$P" -m experiments.martinique_weight "$D"
```

[Main analysis](martinique.py) prints each track's first row,
file key, reported IPI, agreement flag, number of marks,
populated intervals and overrun count. Trial variant 0 uses
complete matching keys, 1 deliberately pairs by printed name
only among complete keys. After variant come block start rows,
A and B issue rows, target row (−1 if absent), state, B
median, B latest, clipped A change, actual gap, A age, strict,
spaced, prior differences present and target difference present.
Times in trial rows use µs. Date rows give date, scored,
unresolved, populated target intervals, gains and losses,
then ms errors for median, companion, reverse, own, repetition
and adjusted repetition. Expect 564 early and 1,309 April
scores, with errors 46.660 → 46.847 ms in April.

[XML verification](martinique_check.py) checks primary trials
and recomputes median, update and repetition errors.
[Clip check](martinique_audio.py) prints track, clip, offset
in ms, available, first and second channel hits for fit then
test, alternate offset and held hits, and best other-date hits.
[Weight sensitivity](martinique_weight.py) gives the right
derivative at zero, optimal coefficient in [0,1], error at
zero and at that coefficient, and hindsight saving.

## Confirmed starts

[Plan and decisions](confirmed-plan.md) · [Results and controls](../theories/failed/confirmed.md)
· [Recognition gate](confirmed.py) · [Recount](confirmed_check.py) · [Assignment checks](confirmed_roles.py).

Use Python 3.14.8 at the repository root. Set D to a directory
outside this tree. First place the 27 original [S04](../SOURCES.md#s04-may-recordings)
.xls files listed in [inputs.sha256](inputs.sha256) in its S04
subdirectory. Preserve the bytes. The two downloads below are
[S01](../SOURCES.md#s01-dominica-dialogues) and
[S19A](../SOURCES.md#s19a-retagged-deployment). The programs
check all pins. For the earlier comparison alone omit the May
sheets, the second download and all calls after early.log.

```sh
mkdir -p "$D/S01"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/dswp-2014-2016-retagged-maor-2025.csv"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 xlrd==2.0.2 scipy==1.18.1
"$P" -m experiments.confirmed "$D" > "$D/early.log"
"$P" -m experiments.confirmed "$D" --later > "$D/later.log"
grep -E '^(gate|mean all|rotate)' "$D/early.log" "$D/later.log"
"$P" -m experiments.confirmed_check "$D"
"$P" -m experiments.confirmed_roles "$D"
```

Scope gives tag or day, recordings, series, clicks and final anchors.
Gates are instant, confirmed, confirmed without March 2 training
and constant 500 ms. For each date read interval count, steps,
hits, then mean losses for counts, onset and recognition in nats
and gain over counts. The one and screen rows restrict evaluation.
Cases print the day, recording, B role, two source rows, screen flag
and losses. Rotation prints role groups, observed gain, minimum,
median, 95th percentile, maximum and plus-one tail.

Expect 2.829640 → 2.825148 earlier, 3.143851 → 3.135957 later
after waiting. The scalar check reuses file decoding, recipient
history and keys, verifies all companion features in 54,425 steps
and repeats the main fits with L-BFGS within .000002. Role lines
give the fit, day, intervals, steps, hits and four losses including
both sets of bands together. Expect 606 and 200 screened role-1
intervals. Alternative lines compare eight and 15 intervals on
two tags with one six-date fit.

## First voice

[Plan and decisions](first-voice-plan.md) · [Results and controls](../theories/failed/first-voice.md)
· [S01](../SOURCES.md#s01-dominica-dialogues), [S19A](../SOURCES.md#s19a-retagged-deployment).
From the repository root with Python 3.14.8 and D set to an empty
external directory. Leave both source files and logs there.

```sh
mkdir -p "$D"
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/DominicaCodas.csv"
file=dswp-2014-2016-retagged-maor-2025.csv
curl -fsSL --retry 2 "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$file" -o "$D/$file"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -I experiments/first_voice.py "$D" > "$D/dev.log"
"$P" -I experiments/first_voice.py "$D" --later > "$D/later.log"
"$P" -I experiments/first_voice_check.py "$D" "$D/dev.log" "$D/later.log"
"$P" -I experiments/first_voice.py "$D" --audit-clocks
curl -fLsS --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/sperm-whale-dialogues.csv"
"$P" -I experiments/first_voice_gaps.py "$D"
"$P" -I experiments/first_voice.py "$D" --recover > "$D/positive.log"
"$P" -I experiments/first_voice.py "$D" --recover --later > "$D/positive-later.log"
"$P" -I experiments/first_voice_check.py "$D" "$D/positive.log" "$D/positive-later.log" --recover
grep -v '^trial ' "$D/dev.log" "$D/later.log"
```

Expect 184 known and five unknown development cases in the original
audit. Main decisions give 45 development and 13 later. Trial rows
give date, CSV lines for A, W and C, different flag, target line
(zero for no marked start with later follow-up) and timing forecast.
The three errors compare timing, adjusted and opposite. The second
reader gives hits and totals for similar then different, date-adjusted
difference and six errors for timing, adjustment, always subtract,
always add, .5 and .5 with adjustment. It verifies all 58 first
choices and checks that line 396 excludes its whole recording.
The optional positive-gap sensitivity also needs S01 dialogues.
Expect 3,930 count-complete rows and a second check of 83 and 16
predictions. All source line numbers count the header as one.

## Calf stay

[Plan](calf-stay-plan.md) · [Results](../theories/current/calf-stay.md)
· [Hashes](calf-stay.sha256). From the repository root with Python
3.14.8 and D set to an empty external directory. Allow 1 GB plus
the environment. The first script checks all 17 files. No manual marks.

```sh
mkdir -p "$D"
raw=https://raw.githubusercontent.com
curl -fsSL --retry 2 "$raw/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv" -o "$D/sperm-whale-dialogues.csv"
file=dswp-2014-2016-retagged-maor-2025.csv
curl -fsSL --retry 2 "$raw/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$file" -o "$D/$file"
tags=https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files
curl -fsSL --retry 2 "$tags/2c31b89a-60b6-49cf-8d41-097e9b534d3e/file_downloaded" -o "$D/sw14_106aprh10.mat"
curl -fsSL --retry 2 "$tags/ce2011a4-318c-44a0-bd69-f294450fe6d8/file_downloaded" -o "$D/sw14_106bprh10.mat"
curl -fsSL --retry 2 "$tags/db0de7b4-56c8-41eb-826a-b4d0aa7cbc72/file_downloaded" -o "$D/sw14_119aprh10.mat"
curl -fsSL --retry 2 "$tags/aee25f53-1201-420d-abaf-8125b012f5c8/file_downloaded" -o "$D/sw14_119bprh10.mat"
curl -fsSL --retry 2 "$tags/db5224fd-a9de-4309-a43d-734e19d1a3d3/file_downloaded" -o "$D/sw15_078aprh10.mat"
curl -fsSL --retry 2 "$tags/945a363a-72c7-4a28-ae5b-ab2817e8841a/file_downloaded" -o "$D/sw15_078bprh10.mat"
curl -fsSL --retry 2 "$tags/ada762ea-9210-4f48-af5c-1316204ad967/file_downloaded" -o "$D/sw15_078cprh10.mat"
curl -fsSL --retry 2 "$tags/b3458fd3-b4bd-416a-ac1f-814f1c34def1/file_downloaded" -o "$D/sw15_090aprh10.mat"
curl -fsSL --retry 2 "$tags/47108743-c5e1-4ebc-a4c4-f35ef2bf8df0/file_downloaded" -o "$D/sw15_090bprh10.mat"
curl -fsSL --retry 2 "$tags/f002e98a-51bc-4a7e-adf4-414984bdb90b/file_downloaded" -o "$D/sw15_091aprh10.mat"
curl -fsSL --retry 2 "$tags/d93e9108-2c46-4301-b5cc-4563c22951cf/file_downloaded" -o "$D/sw15_091bprh10.mat"
curl -fsSL --retry 2 "$tags/141fb6c6-4764-43b6-bcc4-3dc6b68ce10c/file_downloaded" -o "$D/sw15_100aprh10.mat"
curl -fsSL --retry 2 "$tags/a877ae86-bd37-4646-88f6-29ead14f2e7e/file_downloaded" -o "$D/sw15_100bprh10.mat"
curl -fsSL --retry 2 "$tags/d0af1f15-e019-4f98-baca-01ae7c4bf321/file_downloaded" -o "$D/sw16_133aprh10.mat"
curl -fsSL --retry 2 "$tags/b844b5a5-d3e9-494b-a6b0-780dfed8e99d/file_downloaded" -o "$D/sw16_133bprh13.mat"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -I experiments/calf_stay.py "$D" > "$D/stay.log"
"$P" -I experiments/calf_posture.py "$D" "$D/stay.log"
cat "$D/stay.log"
```

Expect 12 cases, 12 correct from tempo, 10 from recipient speed alone,
12 from either speed. No 2016 recipient survives the exclusions.
The case lines give S01 row, A, B, fast, both speeds in m/s, B pitch
in degrees, visit delay in seconds, mapped B onset and fifth click
in ns and matching B rows with signed fifth-click residuals in ns.
The check reports sound, speed and speed with pitch, then depth,
time since shallow and peak depth alone and each with speed.
Expect 12, 10, 10, 10, 8, 10, 12, 11, 12. Path shortfalls in ms are
at 1,536 then 1,600 m/s, each for the observed gap then 20 m less.

## Second sensor

[Results](../theories/failed/second-sensor.md) · [Plan and decisions](second-sensor-plan.md)
· [Clock and comparison](second_sensor.py) · [Independent refit](second_sensor_check.py).
Run at repository root with Python 3.14.8 and D set to an empty
external directory. Get Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment)
and 21 Jacobs et al. [S06](../SOURCES.md#s06-depth-and-posture) v2 files,
about 1 GB. The DOI archive occasionally returned a JSON error
with HTTP success. The shell checks bytes and retries. If necessary
obtain the named files manually from the credited release and
rerun with the same D. Both [original pins](inputs.sha256) and
[later pins](recipient-pace.sha256) are checked by the scorer.
The retagged file is named S14 in that older manifest.

```sh
mkdir -p "$D"
file=dswp-2014-2016-retagged-maor-2025.csv
curl -fsSL --retry 2 "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$file" -o "$D/$file"
base=https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files
while read -r name id; do
  sha=$(awk -v path="S06/$name" '$2 == path { print $1; exit }' experiments/inputs.sha256 experiments/recipient-pace.sha256)
  for suffix in '' '?version=2' '' '?version=2'; do
    if [ -f "$D/$name" ] && printf '%s  %s\n' "$sha" "$D/$name" | shasum -a 256 -c -; then
      break
    fi
    curl -fsSL --retry 3 "$base/$id/file_downloaded$suffix" -o "$D/$name.part" || continue
    if printf '%s  %s\n' "$sha" "$D/$name.part" | shasum -a 256 -c -; then
      mv "$D/$name.part" "$D/$name"
    else
      sleep 3
    fi
  done
  printf '%s  %s\n' "$sha" "$D/$name" | shasum -a 256 -c - || exit 1
done <<'FILES'
sw14_106aprh10.mat 2c31b89a-60b6-49cf-8d41-097e9b534d3e
sw14_106bprh10.mat ce2011a4-318c-44a0-bd69-f294450fe6d8
sw14_114bprh10.mat 389922a9-6923-407e-8d69-f834061e4108
sw14_119aprh10.mat db0de7b4-56c8-41eb-826a-b4d0aa7cbc72
sw14_119bprh10.mat aee25f53-1201-420d-abaf-8125b012f5c8
sw15_061bprh10.mat 85d44da1-2cd0-4687-88bf-d35bede7abf4
sw15_078aprh10.mat db5224fd-a9de-4309-a43d-734e19d1a3d3
sw15_078bprh10.mat 945a363a-72c7-4a28-ae5b-ab2817e8841a
sw15_078cprh10.mat ada762ea-9210-4f48-af5c-1316204ad967
sw15_085aprh10.mat 20d25476-9dbb-46b5-bffc-28552848707f
sw15_090aprh10.mat b3458fd3-b4bd-416a-ac1f-814f1c34def1
sw15_090bprh10.mat 47108743-c5e1-4ebc-a4c4-f35ef2bf8df0
sw15_091aprh10.mat f002e98a-51bc-4a7e-adf4-414984bdb90b
sw15_091bprh10.mat d93e9108-2c46-4301-b5cc-4563c22951cf
sw15_097aprh10.mat 9721f3a7-6bb0-4a2d-b97c-3c38c320ae64
sw15_100aprh10.mat 141fb6c6-4764-43b6-bcc4-3dc6b68ce10c
sw15_100bprh10.mat a877ae86-bd37-4646-88f6-29ead14f2e7e
sw16_103aprh10.mat 7afdebfe-4510-4aac-b3ce-c891c653445e
sw16_115bprh10.mat 92ff96cd-594c-4ec4-a3cd-61081fb17c0f
sw16_133aprh10.mat d0af1f15-e019-4f98-baca-01ae7c4bf321
sw16_134aprh13.mat 49580b0b-3642-43a8-a8ea-f467cbbda7a3
FILES
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -I experiments/second_sensor.py "$D" > "$D/earlier.log"
"$P" -I experiments/second_sensor.py "$D" --later > "$D/all.log"
grep -E '^(summary|date both|rotation|omit both)' "$D/all.log"
"$P" -I experiments/second_sensor_check.py "$D" "$D/all.log" > "$D/check.log"
tail -8 "$D/check.log"
"$P" -I experiments/second_balance.py "$D" "$D/all.log"
```

Count lines give tag, wait flag (0 end, 1 half second with release
guard), cue flag, candidates, eligible, pitch delays, paired outcomes,
calibration checks and exclusions. Outcome digits give pitch then M,
1 for delayed and x for unverified. Cue rows give tag, wait flag,
S19A line, issue and deadline sample indices, pitch delay, paired
code, relative error, depth-rate class and no-new-click flag.
Matched rows give tag, cue line, five grid seconds and six codes.
Date rows give ordinal day, sets, informative sets, hits on cued
moments and control slots, distinct controls and gain. Summary
lines also give dates and winning dates before gain.

Expect 54 sets, 7 joint delays and 37 in controls, then 23 sets,
1 and 6. The check independently reads the logged locators,
computes deadlines with decimals, uses a direct-form filter and
augmented least squares, and recounts the resulting judgments.
Late rows give tag, wait, source line, code, issue, last allowed
sample, projected crossing through the extended deadline (inf
if absent) and calibration error. Final rows show counts and
gains with −.1, zero and +.1 period changes to that deadline.
Expect central gains −.03329770 and −.00152646. The [review
check](second_balance.py) gives sets, cue hits, control hits and
gain. Expect 12 and 3 distinct late controls. Under fixed totals
and independent doubled odds the chance of both gains being
positive is .39096.

## Paired swing

[Evidence](../theories/failed/paired-swing.md) · [Plan and recorded decisions](paired-swing-plan.md)
· [Scorer](paired_swing.py) · [Reconstruction](paired_swing_check.py).
From repository root with Python 3.14.8 and D set to an empty
external directory. Get Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment)
and eight Jacobs et al. [S06](../SOURCES.md#s06-depth-and-posture)
v2 sensor files (about 400 MB). Both [launch](inputs.sha256)
and [additional](recipient-pace.sha256) checksum lists are used.
S19A appears as S14 in the latter. The download loop retries
short error responses. If unavailable, obtain the same named
files from the v2 release. The fifth pair has no eligible roles
and needs only the annotation table.

```sh
mkdir -p "$D"
file=dswp-2014-2016-retagged-maor-2025.csv
curl -fsSL --retry 2 "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$file" -o "$D/$file"
base=https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files
while read -r name id; do
  sha=$(awk -v path="S06/$name" '$2 == path { print $1; exit }' experiments/inputs.sha256 experiments/recipient-pace.sha256)
  for suffix in '' '?version=2' '' '?version=2'; do
    if [ -f "$D/$name" ] && printf '%s  %s\n' "$sha" "$D/$name" | shasum -a 256 -c -; then
      break
    fi
    curl -fsSL --retry 3 "$base/$id/file_downloaded$suffix" -o "$D/$name.part" || continue
    if printf '%s  %s\n' "$sha" "$D/$name.part" | shasum -a 256 -c -; then
      mv "$D/$name.part" "$D/$name"
    else
      sleep 3
    fi
  done
  printf '%s  %s\n' "$sha" "$D/$name" | shasum -a 256 -c - || exit 1
done <<'FILES'
sw14_119aprh10.mat db0de7b4-56c8-41eb-826a-b4d0aa7cbc72
sw14_119bprh10.mat aee25f53-1201-420d-abaf-8125b012f5c8
sw15_078aprh10.mat db5224fd-a9de-4309-a43d-734e19d1a3d3
sw15_078cprh10.mat ada762ea-9210-4f48-af5c-1316204ad967
sw15_090aprh10.mat b3458fd3-b4bd-416a-ac1f-814f1c34def1
sw15_090bprh10.mat 47108743-c5e1-4ebc-a4c4-f35ef2bf8df0
sw15_091aprh10.mat f002e98a-51bc-4a7e-adf4-414984bdb90b
sw15_091bprh10.mat d93e9108-2c46-4301-b5cc-4563c22951cf
FILES
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -I experiments/paired_swing.py "$D" > "$D/earlier.log"
"$P" -I experiments/paired_swing.py "$D" --later > "$D/all.log"
grep -E '^(clock|filter|result)' "$D/all.log"
"$P" -I experiments/paired_swing_check.py "$D" "$D/all.log"
```

Clock rows give day, gap matches, best support and offset, clock
matches, exclusions and eligible pairs. Case rows in all.log
give A, B, table lines, B issue in seconds, signed control shift,
match distance, three swings (older, previous, next) in degrees
at cue and control, recording bracket flag, overlap flag, reuse
flag and three wins (before, raw, change). Result rows give
cases, dates, wins, equal-date win shares (change, before, raw),
log loss, saving versus even odds and sign-flip tail. Earlier
and later should give 24/50 and 12/28 with gains −.0359948
and −.1084020 nats.

The second script checks all 78 control shifts and three outcomes
independently. Verified rows repeat the primary results through
the saving versus even odds. Date rows give counts and wins for primary,
earlier controls, within 30 s and both restrictions together.
Common gives the intersection size and wins in that order.
All-win counts cues winning under every selection.

## Lone arrival

[Evidence](../theories/failed/lone-arrival.md) · [Plan and decisions](lone-arrival-plan.md)
· [Scorer](lone_arrival.py) · [Second calculation and audio](lone_check.py).

From the repository root with Python 3.14.8 and D set to a new
external directory. Put the 27 first-sheet [S04](../SOURCES.md#s04-may-recordings)
.xls files in "$D/S04" with original names as in [inputs.sha256](inputs.sha256).
Include seven FLACs in the same folder for the last command.
Use sw140a clips 2 and 15, sw140b 11, 12, 13 and 25, sw143a
7 from [may-audio.sha256](may-audio.sha256). The first two runs
need only [S19A](../SOURCES.md#s19a-retagged-deployment), checked
against [paired-opening.sha256](paired-opening.sha256).

```sh
mkdir -p "$D/retagged"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/retagged/dswp-2014-2016-retagged-maor-2025.csv"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 xlrd==2.0.2 soundfile==0.14.0
"$P" -m experiments.lone_arrival "$D" > "$D/early.log"
"$P" -m experiments.lone_arrival "$D" --conventional > "$D/contrast.log"
"$P" -m experiments.lone_arrival "$D" --later > "$D/later.log"
grep -E '^(score (earlier|later|May) |control)' "$D/"*.log
"$P" -m experiments.lone_check "$D" "$D/later.log"
```

Roster gives raw and selected series, B, blocked B and records.
Case rows give day, record, source line (sheet row in May), flags
(primary, any rank, older, ≥100 ms lead, collision), observed log
seconds and five predictions. Scores give openings, records, the
five flag counts, helped, then mean squared errors for Last,
Median, Own, Shared, delay, reverse, any rank, older, ≥100 ms and
the primary saving. Controls give rotation tail and date omission
range. Expect 40/82 and 6/17 helped, then 16/18 in May. The
second script checks all 1,110 cases, prints sample, flags and
A2 by B2 counts, savings and ceilings in baseline order. Wave
flags are sharp A1, B1, B2, all three, IPI separation and both
checks. Totals should be 17, 18, 18, 17, 10, 10. Pulse gives
absolute worksheet IPI differences in ms. Bias gives n, helped,
mean log residual and median actual gap in ms, flagged then
unflagged above 400 ms prior Median then at or below it. Decoy
gives expected saving and simulated fraction reaching .000379.
Expect .000424, .000344 and .000294 for slow, mix and clip.

## ADRIFT hours

[Evidence](../theories/failed/adrift-hours.md) · [Plan and decisions](adrift-hours-plan.md)
· [Scorer](adrift_hours.py) · [Independent check](adrift_check.py).

From the repository root with Python 3.14.8 and D set to a new
external directory. Get four [Rankin et al. tables](../SOURCES.md#s441a-adrift-encounters)
(about 86 MB). The R reader uses numeric epoch seconds directly.

```sh
set -eu
base=https://raw.githubusercontent.com/SAEL-SWFSC/Adrift/b2a26508f8e19e3606fb503770e9b51c05ca07d9/data
for f in pmBin_adrift.rdata ADRIFT_pmLogs.rds PmMasking.rds; do
  curl -fsSL --retry 3 "$base/Pm/$f" -o "$D/$f"
done
curl -fsSL --retry 3 "$base/AllDetections_wGPS.csv" -o "$D/AllDetections_wGPS.csv"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install rdata==1.1.0 numpy==2.5.5 pandas==3.1.2 xarray==2026.12.0
"$P" -m experiments.adrift_hours "$D" > "$D/scores.log"
"$P" -m experiments.adrift_check "$D" > "$D/intervals.log"
cat "$D/scores.log" "$D/intervals.log"
```

Look for 8,143 keys, five joint hours and four scored warnings.
Joint gives validity, maximum overlap in seconds, B active at
first slow start, B ended earlier, the same three after shrinking
intervals, then carryover and fresh B start next hour. Score rows
give cases, deployments, breaks, Own, Context, increased and
decreased risk Brier losses, then saving. Forward warned Context
.566594 becomes .463027. Reverse .376815 becomes .329044.

The check expands 266 intervals, reports hours outside the effort
grid and gives signed gaps (negative if B ends first). Nearest
covers all 11 slow intervals, first as published then expanded.
The last comparisons give training and test sizes, warnings,
overall and warned scores before and after the increase. Placements
give matching restriction, options, tail count, total and fraction.
Expect 344/1,920 after matching the last five minutes.

## Interleaved starts

[Result](../theories/failed/interleaved-start.md) · [Plan and decisions](interleaved-start-plan.md)
· [Scorer](interleaved_start.py) · [Independent check](interleaved_check.py).

From the repository root with Python 3.14.8 and D set to a new
external directory. Download the following files with the paths
and hashes in [inputs.sha256](inputs.sha256), [paired-opening.sha256](paired-opening.sha256)
and [may-audio.sha256](may-audio.sha256) relative to D.

- [S01](../SOURCES.md#s01-dominica-dialogues) S01/sperm-whale-dialogues.csv
  and [S05](../SOURCES.md#s05-birth-encounter) S05/Haifa_annotations.csv.
- [S04](../SOURCES.md#s04-may-recordings) 27 launch .xls files
  in S04. Use sw140a clips 2, 3, 15, 16, sw140b clips 7, 8,
  11, 12, 13, 14, 25, 27, 28, 30, 31, 33, 36, 38 and sw143a
  clips 1–9 (only the manifest entries). Seven .flac files
  in that directory are required too, sw140a clips 2 and 15,
  sw140b 11, 12, 13 and 25, sw143a 7.
- [S62R](../SOURCES.md#s62r-remote-codas) 33 .xls files in Remote.
  The first two runs only use S01 and [S19A](../SOURCES.md#s19a-retagged-deployment)
  downloaded below.

```sh
f=dswp-2014-2016-retagged-maor-2025.csv
curl -fsSL --retry 3 "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f" -o "$D/$f"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 xlrd==2.0.2 soundfile==0.14.0
"$P" -I experiments/interleaved_start.py "$D" > "$D/dev.log"
"$P" -I experiments/interleaved_check.py "$D" "$D/dev.log"
"$P" -I experiments/interleaved_start.py "$D" --later > "$D/all.log"
grep -E '^(error (dev|later|May|CETI22|CETI23|birth) |rotation|oracle)' "$D/all.log"
"$P" -I experiments/interleaved_check.py "$D" "$D/all.log" > "$D/check.log"
grep -E '^(independent|changed|wave |blocks|slack)' "$D/check.log"
"$P" -I experiments/interleaved_start.py "$D" --later --strict > "$D/strict.log"
"$P" -I experiments/interleaved_check.py "$D" "$D/strict.log" --strict > "$D/check-strict.log"
grep '^error birth ' "$D/strict.log"
```

Case rows give panel, date code, record, B and A lines, collision
and copy flags, lead, wait, observed gap and seven forecasts in
ms. Error rows give n, records, collision and copy counts, wins,
losses, errors for Hold, Half, Copy, Reverse, Last, Pool and
Shared, and saving over Hold. Rotation gives variable rows,
n in nonsingletons, upper tail and errors on those nonsingletons
for Hold, Half and median of other leads. Oracle prints the best
weight, error and saving with hindsight. Independent rows give
n and errors for Hold, Half, Last, halfway from Last and halfway
from Hold toward an older A. Expect 68, 9 and 16 tagged cases,
7, 21 and 230 anonymous. In May expect 13 rows moved and tails
.002 and .708. Strict birth should retain 228. For the review
checks run the following. L is the later.log generated by the
[separate #439 replay](https://github.com/vezmenov/whales2human/blob/6b9424379a9aa8598e0084a6bff595f0982bb309/experiments/README.md#lone-arrival).
Only the optional overlap check needs it.

```sh
grep -E '^(resample|floor|free|bind|contribution)' "$D/check.log"
python3 - "$L" "$D/all.log" <<'PYTHON'
import math, sys
flags = {(r[2], r[3]): float(r[11]) for r in map(str.split, open(sys.argv[1]))
         if r[0] == 'case' and r[4] == '1'}
for p in ['dev', 'later', 'May']:
    keys = {(r[3], r[4]) for r in map(str.split, open(sys.argv[2]))
            if r[0] == 'case' and r[1] == p}
    print(p, len(keys), len(keys & flags.keys()))
    if p == 'May':
        print(sum(flags[k] > math.log(.4) for k in keys))
PYTHON
```

Expect 68, 9 and 16 matches and 14 May slow histories.
Resample gives group count, percentile pairs for savings over
Hold then Last and fractions nonpositive. Floor gives binding
count, median actual interval and both savings. Bind and free
give counts, Hold, Half and Last errors and both summed savings.
Contribution gives counts and both summed savings by date.

## Approaching clicks

[Result](../theories/current/approach-click.md) · [Plan and frozen models](approach-click-plan.md)
· [Scorer](approach_click.py) · [Independent check](approach_check.py).

From the repository root with Python 3.14.8 and D set to a new
external directory. Download the following with paths and hashes
in [inputs.sha256](inputs.sha256), [paired-opening.sha256](paired-opening.sha256)
and [may-audio.sha256](may-audio.sha256) relative to D.

- [S04](../SOURCES.md#s04-may-recordings) 27 launch .xls files
  and five .flac files in S04, sw140a clip 15, sw140b 11, 13,
  25 and sw143a 7.
- [S62R](../SOURCES.md#s62r-remote-codas) 33 .xls files in Remote,
  plus [S05](../SOURCES.md#s05-birth-encounter) S05/Haifa_annotations.csv.
  The training run uses only [S19A](../SOURCES.md#s19a-retagged-deployment)
  downloaded below.

```sh
f=dswp-2014-2016-retagged-maor-2025.csv
curl -fsSL --retry 3 "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f" -o "$D/$f"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 xlrd==2.0.2 soundfile==0.14.0
"$P" -I experiments/approach_click.py "$D" > "$D/train.log"
grep -E '^(counts|flags|learn|cv|model)' "$D/train.log"
for panel in may anonymous; do
  "$P" -I experiments/approach_click.py "$D" "$panel" > "$D/$panel.log"
  grep -E '^(counts|flags|rotate|score (May|sw14(0|3)(-cue)? |CETI2(2|3)(-cue)? |birth))' "$D/$panel.log"
done
"$P" -I experiments/approach_check.py "$D" "$D/may.log" "$D/anonymous.log"
```

Case rows give record, B line, zero-based position, A line and
number of A marks available (0 if none), seven features, raw
error and four forecasts. Score rows give cases, codas,
projectable, positive and negative x, clipped, MSE for M0, M1,
strict M0 and M1, M0−5x, M0+5x and repetition, gain and win/loss
counts. Rotation gives rows in nonsingletons, observed and
median displaced gain, tail. Independent rows show the four
model errors and M1 with x zeroed. Influence −2 omits the
largest M0 error, −1 the largest gain. Future counts active,
A continuation, within 25 ms of A forecast, B forecast and
actual B, and target clashes. Expect 4116 training cases,
819 May cases and 17 active. May future counts 17, 8, 5, 4, 2, 0.

## Paired turns

[Result](../theories/failed/turn-window.md) · [Plan and correction](turn-window-plan.md)
· [Scorer](turn_window.py) · [Independent check](turn_window_check.py)

Run from the root with Python 3.14.8 and D set to a new external
directory. Get [S19A](../SOURCES.md#s19a-retagged-deployment) and
eight [S06](../SOURCES.md#s06-depth-and-posture) v2 files. The
scorer checks [inputs](inputs.sha256), [paired openings](paired-opening.sha256)
and [recipient pace](recipient-pace.sha256) in order. The last list
keeps both April 1 tags verifiable if their duplicate entries leave
the first list, as [@weals-theater pointed out](https://github.com/DenisSergeevitch/whales2human/pull/454#issuecomment-7906131793).

```sh
mkdir -p "$D"
file=dswp-2014-2016-retagged-maor-2025.csv
curl -fsSL --retry 2 "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$file" -o "$D/$file"
base=https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files
while read -r name id; do
  sha=$(awk -v path="S06/$name" '$2 == path { print $1; exit }' experiments/inputs.sha256 experiments/recipient-pace.sha256)
  for suffix in '' '?version=2' '' '?version=2'; do
    if [ -f "$D/$name" ] && printf '%s  %s\n' "$sha" "$D/$name" | shasum -a 256 -c -; then
      break
    fi
    curl -fsSL --retry 3 "$base/$id/file_downloaded$suffix" -o "$D/$name.part" || continue
    if printf '%s  %s\n' "$sha" "$D/$name.part" | shasum -a 256 -c -; then
      mv "$D/$name.part" "$D/$name"
    else
      sleep 3
    fi
  done
  printf '%s  %s\n' "$sha" "$D/$name" | shasum -a 256 -c - || exit 1
done <<'FILES'
sw14_119aprh10.mat db0de7b4-56c8-41eb-826a-b4d0aa7cbc72
sw14_119bprh10.mat aee25f53-1201-420d-abaf-8125b012f5c8
sw15_078aprh10.mat db5224fd-a9de-4309-a43d-734e19d1a3d3
sw15_078cprh10.mat ada762ea-9210-4f48-af5c-1316204ad967
sw15_090aprh10.mat b3458fd3-b4bd-416a-ac1f-814f1c34def1
sw15_090bprh10.mat 47108743-c5e1-4ebc-a4c4-f35ef2bf8df0
sw15_091aprh10.mat f002e98a-51bc-4a7e-adf4-414984bdb90b
sw15_091bprh10.mat d93e9108-2c46-4301-b5cc-4563c22951cf
FILES
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -I experiments/turn_window.py "$D" > "$D/earlier.log"
"$P" -I experiments/turn_window_check.py "$D" "$D/earlier.log"
"$P" -I experiments/turn_window.py "$D" --april > "$D/all.log"
"$P" -I experiments/turn_window_check.py "$D" "$D/all.log" --april
grep -E '^(flow|date primary|summary|omit primary|wearers)' "$D/all.log"
```

Case gives pitch sign, A and B CSV lines, tight, spaced and
B-start flags, six sets of lags in tenths of a second and
six triples of prior, observed and predicted rates in degrees
per second. Order is A then B, each at onset, −6 and +6 s.
Date gives method, day, n, wins, losses, onset triples for A
and B, uncut losses for A and B, cut losses in the same order,
gains A, B and B minus A and those three centered on adjacent
origins. Summary weights dates equally. Omit drops the indicated
date (zero based) and gives the last six numbers. Recount gives
gains A, B and B minus A, the latter at −6, +6 and centered,
then uncut B loss. Average True uses persistence. Look for 60
earlier and 101 total pairs, primary B minus A −.125086 then
−.092077. Positive pitch gives −.084693 overall.

The full check also prints post-review diagnostics. Bias gives n,
B mean log residuals at −6, 0 and +6 s, and largest share of B
loss. Association gives gain versus residual, then prior rate
versus residual for A and B on log and original scales. State
splits calls by prior B above forecast then the rest. Small and
large give the contribution of the two small dates and the mean
of the other two (A, B and difference). Needed gives the two
April thresholds and april_max_b assumes zero observed B rate.
Bouts gives count, positive count, mean and resampling limits.
Calibration gives equal-date, equal-call then per-date contrasts.

To reproduce the [April clock sensitivity](../theories/failed/turn-window.md#april-clock-sensitivity)
after the full run, keep the same files and use the optional flag.

```sh
"$P" -I experiments/turn_window_check.py "$D" "$D/all.log" --april --clocks
```

Span gives tag, count and the earliest and latest scored onsets in
seconds. Example gives shifts on 091a and 091b in seconds, two CSV
lines and B's prior, observed and predicted rates. Clock gives those
shifts, April count, B gain, B minus A, B cut loss, B persistence
loss, then both gains over four dates. Expect 41 pairs each time
and April contrasts +.006951, −.024450 and +.004808 respectively.

## Two wearer starts

[Result](../theories/current/twin-start.md) · [Plan](twin-start-plan.md)
· [Scorer](twin_start.py) · [Independent check](twin_start_check.py)

Run from the root with Python 3.14.8 and D set to a new external
directory. Get [S19A](../SOURCES.md#s19a-retagged-deployment) and
eight [S06](../SOURCES.md#s06-depth-and-posture) v2 files. The
scorer verifies [hashes](inputs.sha256).

```sh
mkdir -p "$D"
file=dswp-2014-2016-retagged-maor-2025.csv
curl -fsSL --retry 2 "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$file" -o "$D/$file"
base=https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files
while read -r name id; do
  sha=$(awk -v path="S06/$name" '$2 == path { print $1; exit }' experiments/inputs.sha256)
  for suffix in '' '?version=2' '' '?version=2'; do
    if [ -f "$D/$name" ] && printf '%s  %s\n' "$sha" "$D/$name" | shasum -a 256 -c -; then
      break
    fi
    curl -fsSL --retry 3 "$base/$id/file_downloaded$suffix" -o "$D/$name.part" || continue
    if printf '%s  %s\n' "$sha" "$D/$name.part" | shasum -a 256 -c -; then
      mv "$D/$name.part" "$D/$name"
    else
      sleep 3
    fi
  done
  printf '%s  %s\n' "$sha" "$D/$name" | shasum -a 256 -c - || exit 1
done <<'FILES'
sw14_119aprh10.mat db0de7b4-56c8-41eb-826a-b4d0aa7cbc72
sw14_119bprh10.mat aee25f53-1201-420d-abaf-8125b012f5c8
sw15_078aprh10.mat db5224fd-a9de-4309-a43d-734e19d1a3d3
sw15_078cprh10.mat ada762ea-9210-4f48-af5c-1316204ad967
sw15_090aprh10.mat b3458fd3-b4bd-416a-ac1f-814f1c34def1
sw15_090bprh10.mat 47108743-c5e1-4ebc-a4c4-f35ef2bf8df0
sw15_091aprh10.mat f002e98a-51bc-4a7e-adf4-414984bdb90b
sw15_091bprh10.mat d93e9108-2c46-4301-b5cc-4563c22951cf
FILES
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -I experiments/twin_start.py "$D" > "$D/earlier.log"
"$P" -I experiments/twin_start_check.py "$D" "$D/earlier.log"
"$P" -I experiments/twin_start.py "$D" --all > "$D/all.log"
"$P" -I experiments/twin_start_check.py "$D" "$D/all.log" --all
grep -E '^(date main|pair main|summary|wearers)' "$D/all.log"
```

Wearers gives total/valid starts. Pair gives run, recipient, time in
quarter seconds, then for recent and older forecasts the B, A and
next B lines (header 1), age in ns and hit, followed by match distance.
Date gives comparisons, wins, ties, losses, gain and flow. Summary
gives represented dates, mean gain, sign-flip tail and gains dropping
each represented date in order. Low and high change the clock by
−100 and +100 ms. Numbers move A marks by that many seconds. Clean
screens for shared clicks. Check for 2 then 12 verified pairs, all
ties. The checker gives clock seconds, support, exclusions, then
ceilings on total and discordant pairs at the fixed age cut and
allowing a different cut per group, cycles and hits.

## Shared continuation errors

[Result](../theories/failed/shared-error.md) · [Plan and revisions](shared-error-plan.md)
· [Scorer](shared_error.py) · [Independent check](shared_error_check.py)

Run from the root with Python 3.14.8 and D set to a new external
directory. Put the 27 [May worksheets](#other-recordings) in
`$D/S04`. Get [S01](../SOURCES.md#s01-dominica-dialogues) and
[S19A](../SOURCES.md#s19a-retagged-deployment) as below. The
scorer verifies [dialogue and May](inputs.sha256) and
[retagged](paired-opening.sha256) hashes.

```sh
mkdir -p "$D/S01"
curl -fsSL --retry 3 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
file=dswp-2014-2016-retagged-maor-2025.csv
curl -fsSL --retry 3 "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$file" -o "$D/$file"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 xlrd==2.0.2
"$P" -I experiments/shared_error.py "$D" > "$D/dev.log"
"$P" -I experiments/shared_error_check.py "$D" "$D/dev.log"
"$P" -I experiments/shared_error.py "$D" --later > "$D/all.log"
"$P" -I experiments/shared_error_check.py "$D" "$D/all.log" --later
grep -E '^(flow|score|reverse|controls|repeat)' "$D/all.log"
```

Case gives sample, day, REC or sheet, B, A and previous B lines
(0 if missing), target collision, absolute pulse spacing difference
(−1 if missing), B gap two, capped gap, nearest estimate, prior B
error, own forecast, A error and observed mean, all times in ms.
Flow gives the cap and exclusions. Score gives n, wins, losses,
absolute errors for gap two, capped, nearest, own and updated,
then saving and monotone ceiling. Reverse gives opposite saving
and ceiling, both directions by case and own gain over nearest.
Repeat gives the double own error score, its loss minus updated
loss and total primary saving. In the full log, type-check gives the
B line, source line (B, A, previous B in order), S19A label and
gap range in ms. Expect fifteen 5R3 rows. Own-only gives the post hoc
weight, clip and date-averaged error in ms, including 21.2434632
later for weight .5 and clip 40. Controls gives sign tail counts,
recordings, movable groups, rotation tail counts and mean shifted
loss. Check 297, 48, 56 scored cases and ceilings .097620, 3.720143,
1.394529 ms. The second program checks both directions from scratch.

## Matched returns

[Result](../theories/failed/matched-returns.md) · [Plan and corrections](matched-returns-plan.md)
· [Scorer](matched_returns.py) · [Checker and bounds](matched_returns_check.py)

From the repository root with Python 3.14.8. Put the [27 original
S04 worksheets](#other-recordings) in S04 under an external directory
D. Both CSVs are fetched below. All hashes are checked by the scorer.
The checker reads the saved logs.

```sh
mkdir -p "$D/S01" "$D/retagged"
curl -fsSL --retry 3 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
curl -fsSL --retry 3 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/retagged/codas.csv"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install xlrd==2.0.2
for panel in early later may; do
  for mode in raw sections local; do
    if [ "$mode" = raw ] && [ "$panel" != early ]; then continue; fi
    f="$D/$panel-$mode.log"
    "$P" -I experiments/matched_returns.py "$D" "$panel" "$mode" > "$f" || exit 1
    grep -E '^(sections|flow|date|all|drop)' "$f"
    "$P" -m experiments.matched_returns_check "$D" "$panel" "$mode" "$f" || exit 1
  done
done
```

Raw retains the original recording key. Sections restores three
recording sections on March 2. Local also splits after gaps over
30 s. Pair gives date, recording, tick number (units of 0.5 s),
hit start and next line, comparison start and next line, exact
baseline flag match and the two sets of four weights in order
(base, recent, older, future). Hit gives date, recording, tick,
start and next line, comparisons, helped, harmed, four mean
losses and exact-match gain if available. Flow gives exclusions.
Date gives hits, hits with exposure contrasts, four mean losses,
matched hits and matched gain. All, omit and drop show date count,
hits, hits and dates with a contrast, base and recent losses,
recent, older and future gains, matched hits and gain, sign-flip
numerator and denominator. Verified gives pair count, hits, hits
with exposure contrasts before and after matching, helped and
harmed pairs and equal-pair gain. Optimum gives multiplier, maximum
saving and initial slope. Expect 6,215, 99 and 1,266 verified
section pairs with primary gains −.002155, +.006970 and −.000297.
The early optimum is 1. The raw early run gives 9,952 pairs.

Sensitivity gives the date with most pairs, its pair count, the number
of cued hits with a contrast across the panel, observed gain using
one probability per full set and expected pairwise gain if the updated
weights were true. These post hoc checks use the same commands.
Expect 30, 1 and 17 cued hits with a contrast in sections mode and
expected gains .001449, .000811 and .003184, all below .005.

## End warning

[Result](../theories/current/end-warning.md) · [Plan and challenges](end-warning-plan.md)
· [Scorer](end_warning.py) · [Recount](end_warning_check.py)
· [Lead comparison](end_warning_lead.py)

From the repository root with Python 3.14.8 and external directory D.
Put the [27 launch sheets](#other-recordings) and corresponding
[27 FLACs](may-audio.sha256) in its S04 folder with the original
names. See [Gubnitsky et al.](../SOURCES.md#s04-may-recordings) for
both folders. The scorer checks every hash. The fixed exponents
and hazard multiplier in the [plan](end-warning-plan.md) are inputs.
No fit or other PR checkout is needed.

```sh
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install xlrd==2.0.2 soundfile==0.14.0
"$P" -I experiments/end_warning.py "$D" > "$D/main.log"
grep -E '^(flow|day|sheet|omit|overall)' "$D/main.log"
"$P" -I experiments/end_warning_check.py "$D" "$D/main.log"
"$P" -m experiments.end_warning_lead "$D" > "$D/lead.log"
grep -E '^(lead|delete 250)' "$D/lead.log"
```

Event gives sheet, origin and target lines, elapsed nanoseconds,
risk count, warning count, four actual flags, two base losses and
four gains. The order is pause, older pause, true end and guarded
true end. Sheet and day give both bases, updated loss and those
four gains. Omit gives the two-date gain deleting one clip.
Overall gives average gain, date tail and rotation tail (numerator
then denominator) and mean rotated gain. Expect .009143, 1/4 and
22/1000. Challenge gives tag or date, n, the same four gains,
onset, projected, future, projected-match, pace, duration-match
gains, projected-match contrasts and range deleting one clip.
Rotation 1466 uses a common clock shift per clip. Expect 181
verified events. Lead gives day, advance in nanoseconds, n,
per-row, pooled and uniform pooled gains, actual pooled warnings
and events with a pooled contrast. Delete gives those three gains
for the remaining clips on that date. Expect −.004254 per row
on May 23 with 250 ms advance.

## Two-tag pauses

[Result](../theories/current/two-tag-pause.md) · [Plan](two-tag-pause-plan.md)
· [Scorer](two_tag_pause.py) · [Rebuild](two_tag_pause_check.py)

Run from the root with Python 3.14.8 and Bash. Set D to a new external
directory. Get [S19A](../SOURCES.md#s19a-retagged-deployment) and
eight [S06](../SOURCES.md#s06-depth-and-posture) v2 files. The
scorer verifies [hashes](inputs.sha256).

```sh
mkdir -p "$D"
file=dswp-2014-2016-retagged-maor-2025.csv
curl -fsSL --retry 2 "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$file" -o "$D/$file"
base=https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files
while read -r name id; do
  sha=$(awk -v path="S06/$name" '$2 == path { print $1; exit }' experiments/inputs.sha256)
  for suffix in '' '?version=2' '' '?version=2'; do
    if [ -f "$D/$name" ] && printf '%s  %s\n' "$sha" "$D/$name" | shasum -a 256 -c -; then
      break
    fi
    curl -fsSL --retry 3 "$base/$id/file_downloaded$suffix" -o "$D/$name.part" || continue
    if printf '%s  %s\n' "$sha" "$D/$name.part" | shasum -a 256 -c -; then
      mv "$D/$name.part" "$D/$name"
    else
      sleep 3
    fi
  done
  printf '%s  %s\n' "$sha" "$D/$name" | shasum -a 256 -c - || exit 1
done <<'FILES'
sw14_119aprh10.mat db0de7b4-56c8-41eb-826a-b4d0aa7cbc72
sw14_119bprh10.mat aee25f53-1201-420d-abaf-8125b012f5c8
sw15_078aprh10.mat db5224fd-a9de-4309-a43d-734e19d1a3d3
sw15_078cprh10.mat ada762ea-9210-4f48-af5c-1316204ad967
sw15_090aprh10.mat b3458fd3-b4bd-416a-ac1f-814f1c34def1
sw15_090bprh10.mat 47108743-c5e1-4ebc-a4c4-f35ef2bf8df0
sw15_091aprh10.mat f002e98a-51bc-4a7e-adf4-414984bdb90b
sw15_091bprh10.mat d93e9108-2c46-4301-b5cc-4563c22951cf
FILES
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -I experiments/two_tag_pause.py "$D" > "$D/main.log"
grep -E '^(skip|flow|order|credits|date main|mean|gain main)' "$D/main.log"
"$P" -I experiments/two_tag_pause_check.py "$D" "$D/main.log" > "$D/check.log"
grep -E '^(verified|average|only|anchor|jitter|residual|matched main)' "$D/check.log"
```

Flow counts waits except fields ending in ticks. Tick gives B tag,
B origin and target lines (header 1), elapsed quarter seconds, outcome,
recent A line (−1 if absent), clean flag, local then remote warnings,
the eight shifted warnings in order (ms), both baseline logits and
full minus updated loss. Date gives waits, ticks, starts, warned waits,
warned ticks, observed and expected warned starts and five losses.
Mean gives equal-date losses with sign tail counts. Gain compares all
columns to full. Expect .007071 for pause and .006748 for own.

The checker prints links with start residual and largest gap difference
in ms. Only gives alignment shift, tolerance, disputed lines, exclusive
ticks, unique A lines, disputed A lines and disputed roles (B origin,
T target, A warning). Expect 549 direct anchor links in ticks and
three residuals, zero at −.005 s. Fit gives wait count, coefficients
without and with local status and six savings. Average lists the same
savings, fixed vs full and own, fitted vs full, fitted and fixed over
a fitted local model, then remote-only adjustment over full. Cross
gives remote and local flags, ticks, hits and expected hits. Matched
gives starts with competitors, those with a contrast and conditional
gain per competing start. Expect 4,844 verified ticks.

## Bottom pressure test

[Plan](bottom-pressure-plan.md) · [analysis](bottom_pressure.py) · [results](../theories/current/bottom-pressure.md).
Use [S09](../SOURCES.md#s09-whalesonic). Set `D` to an empty directory
outside the checkout. The ten original FLACs use about 3.1 GiB.
Skip the downloads if the files and `channels.yaml` are already
there. The optional [buoy check](bottom_buoys.py) uses public byte
ranges via curl. Omit `--remote` to read the original HDF5 in `D`.
Python 3.14.8, libsndfile 1.2.2. All sample hashes are checked.

```sh
python3 -m venv "$D/bottom-env"
P="$D/bottom-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0 h5py==3.16.0
url=https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/BottomHydrophones
while read -r hash file; do
  curl -fLsS --retry 2 "$url/flac/$file" -o "$D/$file" || exit 1
done < experiments/bottom-pressure.sha256
curl -fLsS "$url/channels.yaml" -o "$D/channels.yaml"
"$P" -I experiments/bottom_pressure.py "$D" --transfer --details --audit
"$P" -I experiments/bottom_pressure.py "$D" --next --details --audit
"$P" -I experiments/bottom_pressure.py "$D" --extra --details --audit
"$P" -I experiments/bottom_buoys.py "$D" --remote --bounds
```

The first command includes development. Expect 27/32 transfer
forecasts verified, 20/26 on the next file and 43/55 on extra
dates. The December 19 gain flips from +.001111 to −.006296
under the alternative pulse check. Zero of four buoys corroborate
the candidate. No manual pulse decisions needed for replay.

Trial lines give day (`next` means December 19 at 22:10), A and B
path IDs, three A and three B arrival times, B period, number of
sensors showing a rise on A, B and earlier A, baseline probability,
status and observed gap (zero for missing). Times and gaps use
50 kHz ticks from file start. The audit prints B reference time,
candidate triplet, shifted sensor offset in ms in the shift field,
timing errors and waveform correlations. On a `supported` line the
shift follows the B reference tick and error is in ticks. Rejected
peaks name the sensor, tick, RMS/background ratio and competing
peak offset. Buoy lookup uses Tetra-A at 100 kHz on each recorder
from 852 to 874 seconds, hashing little-endian float32 bytes.

## Spectra across receivers

[T-202](../theories/failed/sensor-shape.md) · [Plan](sensor-shape-plan.md)
· [Scorer](sensor_shape.py). Use the original files outside the
checkout. Tested with Python 3.14.7 and libsndfile 1.2.2.

For [S04](../SOURCES.md#s04-may-recordings), take both the first-sheet
workbooks and the corresponding mono FLACs in the linked public
folders. Download `sw140a_Coda_{2,3,15,16}` and
`sw140b_Coda_{19,21,26}`, one .xls and .flac per stem, to the same
directory D. [Exact names and SHA-256](sensor-shape.sha256).
Include the three b files omitted in the launch replay. The code
matches rows automatically. Leave the worksheets in original order.

```sh
D="$HOME/whales2human-inputs/T202"
mkdir -p "$D"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.3 scipy==1.18.1 soundfile==0.14.0 xlrd==2.0.2
# Put the 14 S04 files in D before running this line.
"$P" -I experiments/sensor_shape.py "$D" --details
```

For [S09](../SOURCES.md#s09-whalesonic), only two files from the
[bottom manifest](bottom-pressure.sha256) are required (about
614 MB). The two arms can run separately. Both verify hashes.

```sh
url=https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/BottomHydrophones/flac
for day in 19 21; do
  file="2023-12-$day--22-00-00.flac"
  curl -fLsS --retry 2 "$url/$file" -o "$D/$file" || exit 1
done
"$P" -I experiments/sensor_shape.py "$D" --north --details
```

Expect 9 + 13 timing links. R compares the same click across sensors,
C different clicks on one sensor, X exchanged links across sensors.
The first `both primary` line gives 0/4 wins against each, median
R/C 1.059975. Ignoring roles gives 2 and 1 wins in 10 comparisons.
Norway gives 14/18 and 28/29 against C, 16/18 and 29/29 against X,
equal-date R/C .756576. Strict and short are separate sensitivities.

`link` prints files, one-based worksheet rows including the header,
focal flags, length, worst gap discrepancy and onset residual in
60 kHz ticks. `case` gives the two linked row pairs or path IDs
and two triples of 50 kHz ticks from file start, rule and usable
index count, then distances and ratios. `index` shows minimum peak
to background ratio, clipping flag and shifted ratio.

## Level and delay on two tags

[Question and result](../theories/failed/level-delay.md) · [plan](level-delay-plan.md)
· [S04 credits and originals](../SOURCES.md#s04-may-recordings).
Use the same [14 files](sensor-shape.sha256) as the [May spectrum
test](#spectra-across-receivers) immediately above. Put the seven
workbooks and their seven corresponding 60 kHz mono FLACs directly
in `$D/S04`. The b clips 19, 21 and 26 are overlapping views for
this measurement. Both programs verify these inputs. The first
imports [#202](sensor_shape.py) for reading, matching, pairing
and sampling windows, leaving its code and pins unchanged.

Tested with Python 3.12.14 and FFmpeg 7.1.5 on PATH for the second
decoder. From the repository root, with external input directory D

```sh
python3.12 -m venv "$D/level-env"
P="$D/level-env/bin/python"
"$P" -m pip install numpy==2.3.5 scipy==1.17.0 soundfile==0.14.0 xlrd==2.0.2
export OPENBLAS_NUM_THREADS=1
"$P" -I experiments/level_delay.py "$D/S04" --details > "$D/level.txt"
grep -E '^(pair primary|total blind|bound|ppm|five pairs|rotation)' "$D/level.txt"
"$P" -I experiments/level_delay_audit.py "$D/S04" "$D/level.txt"
```

The scorer first checks positive, negative and ambiguous synthetic
examples under two gain and clock settings. For each `pair` read mode,
selection, file stems, X rows a/b, Y rows a/b, positions used, positions
with clipping, ΔL in dB, ΔD and time limit in ms, then the decision.
A missing score means fewer than two usable positions. A vote
requires both margins. Expect 7/10 blind sign agreements but no votes.
The opposite-credit comparisons reuse four of these ten pairs.
The `no_clip` screen removes clipped positions alone. Expect seven
supported pairs from two windows and one vote from one window,
versus ten pairs from two windows and no votes in the primary test.
Both recording windows belong to the same date.

Each `bound` line gives the number of candidate pairs, signal-supported
pairs, level and timing passes separately, joint passes, maximum disjoint
joint passes and minimum and maximum correct among sets of that size.
Expect zero primary joint passes in 36 and 78 choices and one
clipping-only pass at a15/b19 rows 13/10 and 18/14. Both programs give
54.00002 ppm to five decimals for the retrospective five-pair limit.
The audit reconstructs the worksheet links from the original rows
and checks the primary and clipping-only contrasts, including the
repeated comparisons in the two panels. No manual pair selection.

## Clip boundary check

[T-133](../theories/failed/window-timing.md) asks whether an isolated excerpt's length can give away a marked ending. Use the [S01 file](#start-with-one-file) and [S07 audio](../SOURCES.md#s07-wham-clips). This is a historical archive test. [First plan](window-check-plan.md) · [Length-blind lookup](window-identity-plan.md) · [Later challenges](window-guard-plan.md).

Use a fresh external directory `D` as at the top of this page. The following download gets the 1,501 original WAVs (585 MB) from the pinned public release. Skip the loop if you have those files already. Keep filenames and bytes unchanged.

```sh
mkdir -p "$D/S07"
(
  set -e
  u=https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be
  i=1
  while [ "$i" -le 1501 ]; do
    curl -fLsS --retry 3 "$u/$i.wav" -o "$D/S07/$i.wav"
    i=$((i+1))
  done
)
uv venv --no-project --python 3.12 "$D/window-env"
P="$D/window-env/bin/python"
uv pip install --python "$P" numpy==2.4.6 scipy==1.15.3
"$P" -I experiments/window_check.py "$D" --cases > "$D/window.txt"
"$P" -I experiments/window_identity.py "$D"
```

Tested with Python 3.12.3 and uv 0.13.9. A Python environment with the same NumPy and SciPy versions also works. Each script verifies S01 and the combined WAV checksum. No network calls or manual labels in the scoring code.

1. In `window.txt`, expect 599 shared pairs and 118/880 primary end hits against 363/31,680 displaced positions. The score is the difference in percentage points. Each shifted position competes against all 36 others, including the original prediction. The W03 search gives 12 decoy matches across three overlap groups and no true pattern. `--cases` adds two CSV sections. The first gives identical runs in zero-based PCM frames. The second gives every channel's component and winning offset in milliseconds, 0 for a central hit, `none` for no qualifying peak and `abstain` for incomplete coverage.
2. The second command rebuilds the 120 kHz components and matches one-second excerpts. It prints both channel counts, links missing exactly one mark, and every concordant row including misses. Expect 398 reference patterns, 13 links and **10/12** duration hits vs **0/132** displaced. The alternative gap reading gives 9/10. The sensitivity table gives signed error in samples, competing headers and flags for unseen endpoints and reverse matches.

The first run stopped at CSV export because of a missing import. Fixing the import left all scores and 599 overlap rows unchanged. Separate implementations checked all 2,634 channel rows, the duplicate grouping and the timing links. The independent grid check initially verified only three pairs because of an implementation error. After correction, it agreed with the peak search on all 599. A separate search using direct window sums and offset intersections reproduced all W03 detections.

## Count order

[T-284](../theories/failed/count-order.md) tests whether the older of two
past count classes improves a within-role forecast. Set `D` and obtain
[S01](#start-with-one-file) as above. Add the [S19A](../SOURCES.md#s19a-retagged-deployment)
file. Use Python 3.12 with NumPy 2.3.5 and new output paths outside the checkout.

```sh
mkdir -p "$D/S19A"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/retagged.csv"
python3 -IB experiments/test_count_order.py
python3 -IB experiments/count_order.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" --out "$D/count-run"
python3 -IB experiments/count_order_audit.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" --out "$D/count-checks.json"
python3 -IB experiments/count_order_repeats.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv"
```

For the original analysis, expect six passing tests. The [planned](count-order-plan.md) verdict is
`failed`. On 582 S01 targets the equal-date gain was −0.022709 bits.
The pair-preserving upper tail was 0.9064. The [copying check](count-order-checks.md)
and [neighbor count](count-order-repeats.md) are post-result diagnostics.
They give 636 repeats in 720 pairs against 598.72 expected under a local
composition shuffle. Keep all row-level files private.

**Post-review [release check](../theories/failed/count-order.md#suspected-tag-release).**
Exclude codas ending at or after the suspected release time, then repeat
with a 30 s margin. Rebuild the sample and refit under each rule.
Both screens leave 568 triples. The gain is −0.016363 bits per target and the pair-preserving upper tail is 0.3169.

```sh
python3 -IB experiments/test_count_order_release.py
python3 -IB experiments/count_order_release.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" > "$D/release284.json"
```

## Masked overlap check

[Measurement audit](masked-overlap.md) · [plan](masked-overlap-plan.md)
· [original masking study](../theories/failed/masked.md). Use the
original [S05 table](../SOURCES.md#s05-birth-encounter) stored under
an external directory D. Python 3.11+ standard library only.
The full sample runs without fitting any model.

```sh
python3 -I experiments/masked_overlap.py "$D/S05/Haifa_annotations.csv"
```

Expect 1,419 masks. The original two rules settle 117 positive
and 280 negative cases without error. A displaced-duration control
makes 20 mistakes. The count rule from [the review](https://github.com/DenisSergeevitch/whales2human/pull/437#issuecomment-7899224015)
adds 302 positive cases. Omitting the file argument runs the tiny
examples only. The hashes labelled `seal` cover the diagnostic
decisions before checking them against target endpoints.

For the optional clipping sensitivity also supply the
[S01 dialogue CSV](#start-with-one-file) and [S19A table](../SOURCES.md#s19a-retagged-deployment)
as for [the original analysis](#missing-coda). These commands use
no original notebooks, models or third-party code.

```sh
python3 -I experiments/masked_columns.py "$D/S05/Haifa_annotations.csv" \
  "$D/S01/sperm-whale-dialogues.csv" "$D/Assayag/roles.csv"
```

Expect 326 training masks. Two values in the first five columns
hit a clipping limit. The same 117, 280 and 302 conclusions survive.

The optional [selection and model check](masked_selection.py)
uses those same inputs and NumPy 2.4.6. Run from the repository
root. It prints file totals and independently rebuilds the original
birth comparison.

```sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/masked_selection.py "$D/S05/Haifa_annotations.csv" \
    "$D/S01/sperm-whale-dialogues.csv" "$D/Assayag/roles.csv"
```

Expect 134 of the 889 original survivors to reach the next start.
Edit loss falls from 0.346385 to 0.342964 with the richer design.
Use the hidden call’s order within each file for the displaced
duration control.

## Missing coda

[T-114](../theories/failed/masked.md) · @weals-theater with OpenAI Codex · [#114](https://github.com/DenisSergeevitch/whales2human/pull/114) · [Plan](masked-plan.md)

In the external directory `D`, place the [S01 dialogue CSV](#start-with-one-file),
[all 27 S04 worksheets and the S05 Haifa CSV](#other-recordings) and the
[S19A retagged CSV](../SOURCES.md#s19a-retagged-deployment) as `Assayag/roles.csv`.
Keep the original bytes. The [script](masked.py) checks the
[launch hashes](inputs.sha256) and the retagged file's hash.

Run from the repository root in a Python 3.12 virtual environment.

```sh
python3 -m pip install numpy==2.3.5 xlrd==2.0.1
python3 -I experiments/masked.py "$D" --transfer --details > "$D/masked.txt"
python3 -I experiments/masked_check.py "$D" "$D/independent.jsonl" --transfer --check "$D/masked.txt"
python3 -I experiments/masked_audit.py "$D"
```

Expect 326 development and 63 transfer windows. The 2023 birth recording
adds 1,419 masks from one encounter. The [independent replay](masked_check.py)
checks 1,808 trains to within 1e-8. [Additional checks](masked_audit.py)
enumerate rotation combinations and report count and rapid-train controls.
Compare the date-averaged
edit loss with and without the other voice's rhythms. A positive difference
(base minus augmented) favors adding those rhythms. The detailed output
keeps individual reconstructions and source rows outside the checkout.
Each JSON line begins with `{`. Times are elapsed seconds after the first
click, which is omitted. The four flank IDs give previous B, next B,
previous A and next A in that order. See [the extra comparison](masked-checks.md).

## Three earlier codas

[T-152](../theories/failed/dialogue-history.md) · [Plan](dialogue-history-plan.md) ·
[Post hoc check](dialogue-history-check.md). Keep `D` outside the checkout.
Use the S01 dialogue CSV from [Start with one file](#start-with-one-file).
For transfer, manually download all 27 original S04 spreadsheets and the
S05 CSV as in [Other recordings](#other-recordings), plus the S19A CSV
below. No manual labeling. The [script](dialogue_history.py) verifies
[launch hashes](inputs.sha256) and the [S19A hash](../SOURCES.md#s19a-retagged-deployment)
before use. Tested with Python 3.14.7 from the repo root.

```sh
python3 -m venv "$D/dialogue-env"
py="$D/dialogue-env/bin/python"
"$py" -I -m pip install numpy==2.5.3 xlrd==2.0.2
"$py" -I experiments/dialogue_history.py "$D"
f=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f -o "$D/$f"
"$py" -I experiments/dialogue_history.py "$D" --transfer --details > "$D/dialogue.txt"
"$py" -I experiments/dialogue_history.py "$D" --transfer --project
```

Expect 184 development, 45 transfer and 600 birth cases. Latest minus
ordered squared error averages −.176595, −.730342 and −.210614.
With `--project` expect −.063856, −.144594 and −.181538. All development
and transfer dates are scored once per case within a run. Replays use
the same data.

`flow` lists first exclusions per date (missing entries are zero).
`check` gives contributing records, cases with distinct older vectors
and counts of invalid predictions in model order. Each `case` gives
date, recording, three A rows oldest first, prior B row, target B row
(one-based with header), four observed additional counts, 24 predictions
and six squared errors in repeat, own, latest, mean, ordered, swapped
order, possible echo flag and lag in seconds. A miss relative to latest
has fifth error greater than third. The echo and 500 ms checks filter
test cases only. Leave-one-record ranges keep all dates represented.

## Later repertoire

[Plan](later-repertoire-plan.md) · [analysis](later_repertoire.py) · [results](../theories/failed/later-repertoire.md).
Set D to an empty directory outside this checkout. Python 3.14.8
and curl. The script checks the hashes of [S01](../SOURCES.md#s01-dominica-dialogues)
and [S82R](../SOURCES.md#s82r-recording-identifiers).

```sh
mkdir -p "$D/S01"
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install openpyxl==3.1.5
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/S01/DominicaCodas.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/Database-for-ship-noise/3c0fe9dc49c08c315995ae92e4de9045e07f2b82/Results.xlsx -o "$D/Results.xlsx"
"$D/env/bin/python" -I experiments/later_repertoire.py "$D" --details
```

Expect 80 issued, 18 without later observations. Savings .00417042
on 21 early targets and −.00390470 on 41 later ones. Rotation tails
.006 and .924. Details give unit, recipient, both dates, counts,
target fraction, five forecasts, saving, companion counts and number
of unknown calls in shared recordings. No manual matching.

## Caller identification across dates

[T-182](../theories/failed/acoustic-id.md) · [Plan](acoustic-id-plan.md)
· [Scorer](acoustic_id.py). Requires Python and NumPy ≥1.22
(tested with Python 3.14.7 and NumPy 2.5.3).
Read the [S19A](../SOURCES.md#s19a-retagged-deployment),
[S58B](../SOURCES.md#s58b-spectral-labels) and
[S182C](../SOURCES.md#s182c-click-spectra) terms first.
Run from the repository root and keep originals outside the checkout.

```sh
D="$HOME/whales2human-inputs/T182"
mkdir -p "$D"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/dswp-2014-2016-retagged-maor-2025.csv"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/codamd.csv -o "$D/codamd.csv"
curl -fLsS https://osf.io/download/eqvt5/ -o "$D/clickspec.csv"
python3 -I experiments/acoustic_id.py "$D"
python3 -I experiments/acoustic_id.py "$D" --later
python3 -I experiments/acoustic_id.py "$D" --complete
python3 -I experiments/acoustic_id.py "$D" --complete --later
```

The script verifies three SHA-256 digests. No manual matching.
Expect full model PTS hits 26/297 and outsider names 22/657,
then 0/87 and 21/137. Scores .5253 and .4011 vs pulse alone
.4876 and .5150. The optional complete-index sensitivity scores
.5253 and .3789. Add `--details` to print each eligible S19A
row (header is 1), coda number, credited name, enrollment and
all guesses. A dash means unknown. PTR shifts spectra within
tags. Read `remove` on enrolled queries only. A missing rate
or score (`nan`) means a group has no eligible cases.

## Close lead

[Plan](close-lead-plan.md) · [analysis](close_lead.py) · [result](../theories/current/close-lead.md).
Use [S09](../SOURCES.md#s09-whalesonic) and [S87M](../SOURCES.md#s87m-norway-annotations).
Set D to an empty external directory. Allow about 4 GB of space.
Tested with Python 3.14.8, curl and libsndfile 1.2.2. The
[reader](lead_download.py) fetches public ranges. Add `--local`
to its two calls to use full original HDF5 files already in D.

```sh
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0 h5py==3.16.0
url=https://zenodo.org/api/records/24194869/files
for f in 2023-12-19--22-10-13--fully_annotated_clip.wav annotated_no_orca_clicks.csv annotated_with_orca_clicks.csv; do
  curl -fsSL --retry 2 "$url/$f/content" -o "$D/$f" || exit 1
done
"$P" -I experiments/lead_download.py "$D"
"$P" -I experiments/close_lead.py "$D" --details
"$P" -I experiments/lead_download.py "$D" --transfer
"$P" -I experiments/close_lead.py "$D" --transfer --details
"$P" -I experiments/lead_local.py "$D"
```

[Checksums](close-lead.sha256) for WAV and CSV use file bytes.
For NPY use the decoded little-endian float32 sample bytes,
no header. IDs 0–9 follow FILES in the reader, then the buoy letter.
IDs 2 and 4 lack a primary channel and are skipped. Local checks
use A, B, C, Top in that order on each of three buoys.

Expect zero residual ticks on the 28 alignment checks. Trial lines
give path A and B reference ticks, signed leads on buoys B, C, D,
median and observed interval (zero for missing), all in 10 µs
ticks relative to excerpt start. Error order follows the results
table. Expect 12 manual-supported forecasts, 15 automated, one
later, zero primary transfer and three additional. The nine
extra channels in the [local check](lead_local.py) give no buoy
passing all criteria. No manual matching.

## Repeated buzzes and vertical reversals

[T-179 report](../theories/failed/repeated-buzz.md) · [plan](repeated-buzz-plan.md)
· [analysis](repeated_buzz.py) · [second calculation](repeated_buzz_check.py).

Use an empty directory outside the clone. Run from the root. Tested on
Python 3.14.6. Both scripts verify the original [S148M](../SOURCES.md#s148m-norwegian-minute-records)
and [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) bytes. The
[2017 time limits](../SOURCES.md#s101t-paired-tag-times) are in the code.
No manual event choices or R execution.

```sh
D="$HOME/whales-t179"
mkdir -p "$D"
curl -fsSL --retry 2 https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/Manuscript_mtab_etab.Rd"
curl -fsSL --retry 2 https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/Supplementary_data.Rdata"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 pandas==3.1.2 rdata==1.1.0 pyreadr==0.5.9 scipy==1.18.1
"$P" -I experiments/repeated_buzz.py "$D" --details > "$D/train.txt"
"$P" -I experiments/repeated_buzz_check.py "$D" "$D/train.txt"
"$P" -I experiments/repeated_buzz.py "$D" --transfer --details > "$D/test.txt"
"$P" -I experiments/repeated_buzz_check.py "$D" "$D/test.txt" --transfer
```

Expect 17/178 training and 129/832 test reversals. Test log loss
.372745 → .374465, rotation tail .4835. The rdata warnings about
POSIXct and POSIXt reflect use of numeric Unix seconds. The checker
reads timestamps with pyreadr, starts at A, fits by BFGS and checks
the cases, probabilities and losses. Its post hoc check removes
41869–70 from the similar-depth cases, changing +.001373 to −.002843.

In each output, the final CSV lists every forecast. `row` is B's R
row name at forecast time, `anchor` and `repeat_row` are A's two R
row names. Hour is the integer Unix hour, lag in seconds since A's
second minute ended. Prior, last and change are consecutive B depth
changes in metres, positive down. Gap is A end depth minus B forecast
depth. The flags are repeat, observed reversal y and earlier reversal
pre (blank if ineligible). q estimates repeat probability, c is C's
log odds, r is repeat minus q. H, C, F and opposite are probabilities,
gain is C loss minus F loss. Matched row is the other B case in
the local comparison. The summary's bound gives the slope of loss at
zero, best nonnegative coefficient and resulting saving.

## Midpoint forecast

[T-91](../theories/failed/midpoint.md) reuses only the [S01 dialogues](../SOURCES.md#s01-dominica-dialogues).
Follow [Start with one file](#start-with-one-file) above for the pinned download.
With Python 3.11+ and the standard library, run from the checkout root.

```sh
python3 -I experiments/midpoint.py "$D/S01/sperm-whale-dialogues.csv" --cases
```

Omit `--cases` for a summary. The script checks the original bytes, then
rebuilds each forecast from the annotations without manual selections.
The final CSV section lists the date, B and A row numbers (header = 1),
B click number, previous gap p, A lag x, observed next gap y, forecasts,
absolute misses and echo flag. All time columns there are in microseconds.
Blanks mean unavailable, including a rotated forecast for a singleton.

Of 3,030 rows on seven dates, the chosen tags contain 966 role-1 calls.
The cross-tag screen removes 125. Among the remaining 841 calls, check
4,081 clicks after the first. Exclude 1,544 for pace, 434 for a return
already marked and 43 for conflicts. Another 1,636 have no incoming mark
in the window, 57 have multiple, 103 arrive too early and 72 qualify after
an earlier opportunity in the same call. The pool for matching has 1,330
examples before leaving each date out.

Expect 192 opportunities, 48 missing next marks and four more with too
few matches. On **140** scores, date-mean absolute errors in milliseconds
are **20.8105 history, 24.7140 midpoint, 23.3133 reverse, 17.2516 repeat**.
The midpoint rule helped 62, tied 3 and hurt 75.

The [original plan](midpoint-plan.md) was committed at
[`91013c1`](https://github.com/abarsegov/whales2human/commit/91013c15acd499b35e24b94b1362ab7934dace20).
OpenAI Codex chose the test, implemented the replay and prepared the report
for @abarsegov. A second agent implemented the plan from the CSV without
seeing the primary code. All 140 scored row pairs, click positions, gaps,
lags, predictions and echo flags agreed. This checks the calculation on
the same recordings. It cannot verify the source labels.

The [later checks](midpoint-checks.md) were fixed at
[`8e8ba83`](https://github.com/abarsegov/whales2human/commit/8e8ba83abb4e2b80ebefbf4482ed8da0da1418dc).
To reproduce them independently from the case table, average absolute
errors for `(3p + 2x) / 4` over the same scored calls within each date,
then average dates (23.6088 ms). For the 46 missing y values with both
predictions, set y first to history and then to midpoint. Combine with the
140 observed cases in each run. The two date-mean gains are −4.5820 and
+1.7054 ms. These are limits under assumed continuation.

### Recovering missing clicks

For the [audio audit](../theories/failed/midpoint.md#searching-for-the-48-continuations),
keep the S01 input above. Add the [S19A table](../SOURCES.md#s19a-retagged-deployment),
[S91B workbook](../SOURCES.md#s91b-dswp-source-workbook) and all 1,501 WAVs
from [S07](../SOURCES.md#s07-wham-clips) outside the checkout. The commands
below use curl and a shell with `seq`. Allow about 585 MB for the audio.

```sh
mkdir -p "$D/S07"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/assayag.csv"
curl -fLsS 'https://drive.google.com/uc?export=download&id=1inSyh4nKBb7OMDxmoIfLDGprkYoWH37f' -o "$D/Shane_Annotations.xlsx"
release=a2e5d6dd02fc60343e1288c33314e14e8b7aa5be
for i in $(seq 1 1501); do
  curl --retry 3 -fLsS "https://huggingface.co/datasets/orrp/DSWP/resolve/$release/$i.wav" -o "$D/S07/$i.wav" || break
done
python3 -m venv "$D/venv"
"$D/venv/bin/python" -m pip install numpy==2.3.5
"$D/venv/bin/python" -I experiments/midpoint_recovery.py "$D/S01/sperm-whale-dialogues.csv" "$D/assayag.csv" "$D/Shane_Annotations.xlsx" "$D/S07"
```

Tested with Python 3.12.14. The [script](midpoint_recovery.py) checks the
input hashes, including the SHA-256 of the concatenated lowercase SHA-256
strings of WAVs 1 through 1501 in numeric order. It reads the workbook's
XML directly. The [first search plan](midpoint-recovery-plan.md) and
[additional checks](midpoint-link-check.md) preserve the order of decisions.

Each missing case lists the original B row, the Assayag row, the boundary
check and the workbook row, length and comparison. Then come the count of
four-mark hits, the clips with at least two other-role marks and the number
of such decoy alignments. Each clip entry gives the file number, anchor
in seconds, supporting marks, remaining milliseconds, earlier-prefix and
cue checks (1 = pass), and number of similar waveforms out of three.
Only a candidate passing all gates would need individual stereo review.

Expect 12 supported rows, nine with 500 ms of follow-up vs four reversed,
and **zero verified additions**. The 140-case scores stay fixed. The
separate 141-case boundary comparison gives history 21.2300 ms and
midpoint 25.1698 ms. To locate the missing excerpts, append
`--windows "$D/windows.csv"` to the last command with a new output path.
This writes all 48 row pairs across 21 REC groups in seconds on the S01
clock, with 100 ms of padding around the required history and follow-up.
The recording team would need to confirm the mapping to raw sample times.

## Shared foraging

[Plan](shared-foraging-plan.md) · [analysis](shared_foraging.py) · [results](../theories/failed/shared-foraging.md).
Use [S23](../SOURCES.md#s23-norway-sonar-states) and [S95T](../SOURCES.md#s95t-norway-deployment-clocks).
Use an empty external directory D, Python 3.14.8 and curl.
Table 1 clock values are in the script. The second run shifts all three
clocks two hours earlier as in #148. Scores must agree. No manual matching.

```sh
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
file=spermwhale_sonar_state_series.csv
curl -fsSL --retry 2 "https://zenodo.org/api/records/5014421/files/$file/content" -o "$D/$file"
"$P" -I experiments/shared_foraging.py "$D/$file" --details
"$P" -I experiments/shared_foraging.py "$D/$file" --details --recording
```

Expect 7,182 training rows and 654, 652 and 658 target minutes.
Brier .06676689 to .06695817, shift tail .864. The ten-minute
alternative saves .00017082 and the joint upper tail is .194.
Each minute line prints tag, target and two donor window starts
in seconds since midnight July 18 on the selected clock, cue, outcome and the six
probabilities in the order of the forecast table. Donors are
alphabetical excluding the recipient. All source hashes checked
by the script for the input CSV.

For [PR #157](https://github.com/DenisSergeevitch/whales2human/pull/157),
compare the same tags against [S148M](../SOURCES.md#s148m-norwegian-minute-records)
using D, P and file above.

```sh
curl -fsSL --retry 2 https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/Manuscript_mtab_etab.Rd"
"$P" -m pip install rdata==1.1.0 pandas==3.1.2 xarray==2026.12.0
"$P" -I experiments/foraging_depth_clock.py "$D/$file" "$D/Manuscript_mtab_etab.Rd"
```

Expect 1,054, 679 and 652 common rows. Median absolute differences
in first depth are .138, .155 and .183 m on elapsed time. The R reader
warns about the timestamp class and returns numeric epoch seconds.
The script checks them against each origin. A separate nearest-time
search through all rows recovered all counts, medians and worst rows.

## Feeding buzzes after a gap

[T-368 report](../theories/failed/buzz-direction.md) · [plan](buzz-direction/plan.md)
· [decisions and correction](buzz-direction/decisions.md) · [scorer](buzz-direction/score.py)
· [separate check](buzz-direction/check.py) · [sources](../SOURCES.md#s368p-buzz-direction-comparison).

From the repository root in a POSIX shell, with curl and Python 3.13
(tested with 3.13.13). Use an external directory for inputs and output.
Download links, versions and terms are in [S148M](../SOURCES.md#s148m-norwegian-minute-records)
and [S160W](../SOURCES.md#s160w-norway-2019-paired-tags). The scorer
checks SHA-256 before decoding either table. No R code or manual matching.

```sh
D=$(mktemp -d)
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install rdata==1.1.0 numpy==2.5.5 pandas==3.1.2 xarray==2026.12.0
curl -fsSL --retry 2 https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/Manuscript_mtab_etab.Rd"
curl -fsSL --retry 2 https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/Supplementary_data.Rdata"
"$P" -I experiments/buzz-direction/score.py "$D" --details > "$D/run.txt"
"$P" -I experiments/buzz-direction/check.py "$D" "$D/run.txt"
grep -E '^(audit pooled|screen|result|equal groups|shifts|RETIRE)' "$D/run.txt"
```

With `--synthetic` the scorer needs only the environment. With `--dev`
it reads only S148M. The full run prints all 905 forecasts as `row`
lines in the external file. The header gives A and B deployment IDs
and original R row names, gap in seconds after A's minute, cue, target
and later control (nan if missing), three probabilities for B, the
context estimate *q* for A and log loss saved. Read in header order
`own context q updated saved`. A negative saving means the update
hurt. The checker uses the same decoder, scans from A in seconds
instead of from B in tenths of a second and independently solves
the regressions by weighted least squares. Expect `Verified 905 rows`
to within 1e-9 and 11,050 exact transposes out of 11,795 forward
pairs in the separate [#339](https://github.com/DenisSergeevitch/whales2human/pull/339)
audit.

Compare the [exclusions and earlier scores](buzz-direction/README.md).
The 2019 log loss goes from .412978 to .402993 on 411 decisions
with 51 starts. Expect 21/999 shifts matching or beating the observed
saving, a gain on one of four pairs and the final line `RETIRE`.

## Return clock

[Plan](return-clock-plan.md) · [analysis](return_clock.py) · [result](../theories/current/return-clock.md).
Use the S01 dialogues and all 27 S04 worksheets [above](#other-recordings).
Keep `D` outside the checkout. Add the [S19A](../SOURCES.md#s19a-retagged-deployment)
table. All inputs are checksum checked. Tested on Python 3.14.8.

```sh
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/dswp-2014-2016-retagged-maor-2025.csv"
python3 -m venv "$D/clock-env"
"$D/clock-env/bin/python" -m pip install numpy==2.5.5 scipy==1.18.1 xlrd==2.0.2
"$D/clock-env/bin/python" -I experiments/return_clock.py "$D" --details
```

After the [two-tag correction](../theories/current/return-clock.md#two-tag-correction),
expect 493 development returns (+.0000501 bits) and 133 transfer returns
(+.0272439, shift tail .012). Details show conflicting links and abstained
windows before the retained trials. Add `--original` for the first estimates.
The original run has 523 development returns (+.0058412 bits), 133 transfer returns
(+.0288154 bits), shift tail .010. Last digits can vary with math libraries.
Each `trial` line gives date, recording, 1-based anchor and return rows
(including the header), seconds, flag for A within 100 ms before return,
baseline bits, updated bits and savings. Post hoc checks follow. Use
`--development-only` to skip transfer and diagnostics.

## Pursuit rate

[PR #101](https://github.com/DenisSergeevitch/whales2human/pull/101)
uses [S101B](../SOURCES.md#s101b-buzz-tables) with clock origins in
[S95T](../SOURCES.md#s95t-norway-deployment-clocks) and
[S101T](../SOURCES.md#s101t-paired-tag-times). Set D to an empty directory
outside the checkout. Run from the repository root with Python 3.14.8.

```sh
curl -fLsS 'https://public-pages-files-2025.frontiersin.org/articles/417124/file/Data_Sheet_1.ZIP/417124_supplementary-materials_datasheets_1_zip/1' -o "$D/feed1.zip"
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install numpy==2.5.5
"$D/env/bin/python" -I experiments/pursuit_rate.py "$D/feed1.zip" --details
"$D/env/bin/python" -I experiments/pursuit_rate.py "$D/feed1.zip" --transfer --details
"$D/env/bin/python" -I experiments/pursuit_rate.py "$D/feed1.zip" --transfer --recording --details
```

[Plan and changes](pursuit-rate-plan.md) · [Results](../theories/failed/pursuit-rate.md).
The last command checks the [S101C](../SOURCES.md#s101c-clock-comparison)
clock correction. Expect 27 unfinished July 1 cues, 75 + 127 revised
cases and .2793596 → .2755740 with tail .394. No minute file needed.
The original commands retain 294 development and 81 + 128 reserved series. Expected reserved
MSE .2776124 → .2744747 with tail .224. Each detail line gives B, its
history and A row keys, B clock seconds from deployment midnight, lead,
A peak Hz, observed log activity, C, update, shared adjustment and
squared error saving. The last two model checks are labeled post hoc.
The archive hash is checked before reading the CSV. The only manual
inputs are the cited clock and run times. An independent recount used
calendar datetimes, decimal seconds, sorted end-time lookup and augmented
least squares. All 503 selections, C values, updates and the recent-history
errors agreed to the reported precision.

For a direct check on [the minute archive](../SOURCES.md#s101c-clock-comparison)
using the same environment and D, run

```sh
curl -fsSL --retry 2 https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/Manuscript_mtab_etab.Rd"
"$D/env/bin/python" -m pip install rdata==1.1.0 pandas==3.1.2 xarray==2026.12.0
"$D/env/bin/python" -I experiments/pursuit_origins.py "$D/Manuscript_mtab_etab.Rd" "$D/feed1.zip"
```

Expect 182a offset −282 s, 141/141 versus 21/141, and 186b
+5 s, 278/278 versus 264/278. The reader warns about POSIX time
classes and returns numeric seconds. The script checks the implied
origin on every minute against the reported offsets.

## May waveform audit

For [T03](../theories/current/may-boundaries.md) put the 27 May worksheets from [Other recordings](#other-recordings) and the [matching FLAC files](may-audio.sha256) from [S04](../SOURCES.md#s04-may-recordings) together under `$D/S04`. Use the same stems and skip the three duplicate excerpts. The script checks SHA-256. From the root with Python 3.14.8 run

```sh
python3 -m venv "$D/pulse-env"
"$D/pulse-env/bin/python" -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0 xlrd==2.0.2
"$D/pulse-env/bin/python" -I experiments/closing.py --may "$D/S04"
"$D/pulse-env/bin/python" -I experiments/boundary.py "$D"
```

The [plan](boundary-plan.md) fixes the windows and thresholds. Expect 12 eligible calls, eight abstentions, four annotation hits. At .70 expect zero triples in the four forecast windows, recovery of 2/3 marked triples in the matched set and 5/6 in the broader set. The sets overlap. Read each line as time in ms from the anchor and second-highest absolute normalized waveform match. An asterisk means a mark from another row within 2 ms. Row numbers include the header. Search uses the same two-pass fourth-order Butterworth bandpass on templates and candidates, no hand corrections. A separate computation with explicit sample windows and dot products matched all 19 searches and 19 shifted windows.

## The other voice's own timing

[T02 result](../theories/failed/recipient-clock.md) · [plan and later
diagnostics](recipient-clock-plan.md). Keep the [S01 dialogue
CSV](#start-with-one-file) and [27 S04 worksheets](#other-recordings)
in the external directory D above. Add only the [S19A
CSV](../SOURCES.md#s19a-retagged-deployment) below. Tested with Python
3.12.14. Run from the repository root.

~~~sh
mkdir -p "$D/retagged" "$D/audit"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/retagged/codas.csv"
python3.12 -m venv "$D/clock-env"
P="$D/clock-env/bin/python"
"$P" -m pip install numpy==2.3.5 scipy==1.17.0 xlrd==2.0.2
export OPENBLAS_NUM_THREADS=1
"$P" -I experiments/recipient_checks.py
"$P" -I experiments/recipient_clock.py "$D" --details > "$D/audit/clocks.txt"
"$P" -I experiments/recipient_forecast.py "$D" --details > "$D/audit/forecast.txt"
"$P" -I experiments/recipient_checks.py "$D" > "$D/audit/checks.txt"
"$P" -I experiments/recipient_audit.py "$D" "$D/audit/clocks.txt" "$D/audit/forecast.txt"
grep '^transfer delayed' "$D/audit/clocks.txt"
grep '^loss primary transfer' "$D/audit/forecast.txt"
grep -E '^(same|past|both) transfer' "$D/audit/checks.txt"
~~~

The first check uses no whale files. Expect nine synthetic delayed pairs
against nine at equal elapsed time for steady clocks, then nine against
0.25 with a changing pace and an imposed response. The remaining calls
check SHA-256 before parsing. Use the first S04 worksheet, Focal from
column two and first and last marked clicks from column five onward.
For CSVs use Whale, TsTo and the sum of positive intervals through
nClicks. Round each time or gap to integer nanoseconds. No manual
assignment. The one-second padding on either side is for rotations
only. With padded span L use shifts 5 + k(L−10)/200 s for k = 0…199.

- Expect 107 vs 74.705, then 97 vs 59.810 shifted and 93.02951
  age-matched on 396 opportunities. Each anchor row starts with date,
  recording, source row (header 1), other role, prior start category,
  exclusion and number of comparisons. Five groups give observed,
  rotated, same-age, nearest and filtered counts. Each group gives
  delayed all, delayed first, early all and early first. Missing
  controls print nan.
- Expect 543 later intervals and loss 3.18135, 3.17631 and 3.18354.
  Each bin row gives date, recording, current and next source rows,
  role, zero-based quarter, hit, fixed and true ending flags, then
  three probabilities. Loss lines end in each simpler model's loss
  minus the full model's loss. Positive favors the full model.
  Risk rows count marks, intervals, unclosed intervals, nonpositive
  gaps and gaps over ten seconds. Exposure rows list bins, hits,
  flagged bins, their hits and the three expected hit counts.
- On the same 396 opportunities expect 76.05858 for a random moment
  per interval and 59.85377 weighted by available time. With earlier
  comparisons only, expect 91 vs 83.70660 on 372 opportunities.

The [independent audit](recipient_audit.py) reads the same source files
and the two detailed logs. It imports none of the scoring scripts.
It checks 6,902 opportunities using direct time differences, rebuilds
the 54,425 forecast bins, refits the three primary models with Newton’s
method and separately integrates the random placements. Expect all
labels to match and the maximum probability difference to be below
0.00001. The date loss tolerance is 0.000001. Keep assertions enabled.

## Coda and first-click clocks

[T-126](../theories/current/coda-sonar.md) · [Plan and checks](coda-sonar-plan.md).
In external D put the 12 [Haifa](../SOURCES.md#s62r-remote-codas) WAV and
XLS pairs under Remote, as in [coda-sonar.sha256](coda-sonar.sha256).
Use the original files without spreadsheet conversion. Add the
[IPI workbook](../SOURCES.md#s120-dominica-pulse-intervals) at the root of D.
Tested under Python 3.14.8 and libsndfile 1.2.2.

```sh
curl -fLsS https://raw.githubusercontent.com/Project-CETI/Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/IPI_dataset.xlsx -o "$D/IPI_dataset.xlsx"
python3 -m venv "$D/sonar-env"
P="$D/sonar-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0 openpyxl==3.1.5 xlrd==2.0.2
"$P" -I experiments/coda_sonar.py "$D" --split dev --details --diagnostic
"$P" -I experiments/coda_sonar.py "$D" --split reserve --details --diagnostic
```

Expect 0 and 165 raw forecasts, none with verified clocks. Only
CETI23-225 passes the separate crop check (20 s, 86/92 odd wins,
56 shared peaks). Each case gives March day, name, IPI sheet, three
IPI rows, recent and older coda rows (zero absent), next gap in ms,
outcome, probabilities, no shared marks, stable phase IPI and clock
flags. Match lines give file, sheet, IPI row, coda row and click,
absolute difference in ms, equality and both sample indices. Reuse
lines for the 20 s diagnostic give IPI row, coda row and click,
excerpt time, signed difference in ms, both filtered and both raw
sample indices. Rows include any header, samples start at zero.

A separate calculation read PCM with the standard wave module,
bounded coverage by exhaustive windows, evaluated the 165 triples
with exact fractions and checked all 164 rotations. A direct-form
filter with explicit sample windows matched the odd and even counts
on 225 at 0 and 20 s and all 56 pairs of raw and filtered peaks.
No manual selection or audio export.

## Azores turns

[T-117](../theories/failed/azores-turn.md) · [Plan](azores-turn-plan.md).
Put [S01](../SOURCES.md#s01-dominica-dialogues) dialogues and all 27
[S04](../SOURCES.md#s04-may-recordings) first sheets from
[Other recordings](#other-recordings) under external D following
[inputs.sha256](inputs.sha256). Add [S19A](../SOURCES.md#s19a-retagged-deployment)
and [S117A](../SOURCES.md#s117a-azores-audit) as below. Tested with
Python 3.14.8. The last two commands add the optional soundtrack
check (1.10 GB). All hashes are checked on read.

```sh
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/dswp-2014-2016-retagged-maor-2025.csv"
curl -fLsS 'https://osf.io/download/y3htf/?version=1' -o "$D/Aco_audit_case1.csv"
python3 -m venv "$D/turn-env"
"$D/turn-env/bin/python" -m pip install numpy==2.5.5 scipy==1.18.1 av==19.1.0 xlrd==2.0.2
"$D/turn-env/bin/python" -I experiments/azores_turn.py "$D" --details
curl -fLsS 'https://osf.io/download/fvwcd/?version=1' -o "$D/Case1.mp4"
"$D/turn-env/bin/python" -I experiments/azores_turn.py "$D" --audio
```

Expect 1,582 and 21 forecasts with savings −.0183766 and −.0325946.
Each case gives day, file, anchor and next row including header, seconds
apart, roles (1 = focal), history rows, four probabilities in report
order and saving. The first soundtrack pass stopped because 62 one-tick
steps break exact continuity at 44.1 kHz. Filter the decoded signal
continuously and bin peaks by frame presentation times without padding.
Expect .656, .607, .828 in offset order 0, −1, +1 seconds. A separate
backward search and exact fractions reproduced every selection, role
and probability within .000000051. A whole-signal direct-form filter,
separate window selection and rank statistic matched all three results.

## Entry timing

[T02-10](../theories/failed/entry-density.md) tests early versus later marked returns. The [plan](entry-plan.md) records the stages. For the main result, use the [S01 download above](#start-with-one-file) and Python 3.12. We tested on 3.12.14.

```sh
python3 -m venv "$D/entry-env"
P="$D/entry-env/bin/python"
"$P" -m pip install numpy==2.4.6 scipy==1.15.3 xlrd==2.0.2
"$P" -I experiments/entry.py "$D" --details
```

Expect 95 scored entries, 9/20 early after dense openings and 32/75 after sparse ones. Mean date Brier loss is **0.24900034** from history and **0.26950607** with density. Smaller is better. The rotation tail is 2/24. Removing the busiest day and refitting gives 0.24724012 and 0.25858596.

Each optional switch adds one check. For a full replay prepare all three.

- `--transfer` uses the [S19A](../SOURCES.md#s19a-retagged-deployment) CSV downloaded below. The one 2016 forecast lacks a marked return in range.
- `--sensors` uses the [Jacobs et al. S06 version 2 archive](https://data.mendeley.com/datasets/msvscjgtfp/2). In `$D/S06` place the seven files with suffix `prh10.mat` and stems `sw14_106a`, `sw14_114b`, `sw14_119a`, `sw15_061b`, `sw15_078a`, `sw15_085a`, `sw15_090a`. With `--transfer` also include `sw16_103a`. All 95 development histories have movement data. Loss rises from 0.26566379 to 0.29025078.
- `--may` uses the [27 original S04 worksheets](#other-recordings) in `$D/S04`. Expect 28 returns, loss 0.18112011 and 0.17294205, rotation tail 8/8. The replay compares onsets within a sheet, never across sheets.

```sh
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/01abf1bbd6724ede58e8ae8c6710c88385349aa2/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/retagged.csv"
"$P" -I experiments/entry.py "$D" --details --transfer --sensors --may
```

The [shared checksums](inputs.sha256) cover the launch and transfer files. The replay verifies the local file `retagged.csv` against the `retag.csv` digest and checks `S06/sw16_103aprh10.mat` when transfer and sensors are both enabled. The S19A CSV and the extra S06 tag cover the same sw103a deployment used in [#37](#entry-and-movement). No manual relabelling is needed. The first six counts per tag are marks across views, selected marks, recording segments, clicks, disputed wearer marks and wearer starts. The May count starts after unlabelled and disputed sheets are removed. `--details` prints source rows (header = 1) for the previous wearer call, incoming cue and return, plus both probabilities. H and A mark errors at 0.5 for history and the added cue, respectively. F flags at most 200 ms of lead, C a competing start by forecast, E a possible echo, I an intervening start through return and X a competing click within 2 ms. See [the report](../theories/failed/entry-density.md) for all exclusions and the interpretation of the checks.

## Pulse repeat

[T-192](../theories/failed/pulse-repeat.md) tests a warning on two
different IPI fields from the ones that produced it. Run with Python
3.11+ and the standard library from the repository root. The script
verifies both SHA-256 values against the pinned releases of
[Sharma et al., S01](../SOURCES.md#s01-dominica-dialogues) and
[Assayag et al., S19A](../SOURCES.md#s19a-retagged-deployment).

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S01" "$D/S19A"
A="$D/S01/sperm-whale-dialogues.csv"
B="$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$A"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$B"
python3 -I experiments/pulse_repeat.py "$A" "$B" --details
python3 -B -m unittest discover -s experiments -p 'test_pulse_repeat.py'
```

Start from 2,442 S01 calls in 98 REC labels on the seven
[planned tags](pulse-repeat-plan.md). Of 2,253 consecutive triples
exclude 1,389 other role patterns, five ties and eight returns over
16 seconds. Of 851 candidates, 287 lack a matching REC and decimal
start for at least one A and seven lack valid opening IPIs. No
ambiguous links, first-gap mismatches or unseen second clicks remove
additional cases. Require a unique match on each end, identical
positive first gaps and IPI fields in [1, 7] ms. Of 557 decisions,
421 abstain at or below 0.10 ms. For scoring, both versions must
reach click four with matching positive second and third gaps and
valid IPIs in slots 3 and 4. Of 421 unflagged cases, eight are short
and six fail gap agreement, leaving 407 potential controls alongside
the 127 scorable warnings.

Expect 60/127 hits from 136 warnings, 54/115 with substitutes,
29/57 without reuse, 23/45 with stable openings and 21/34 with strict
marks. The [post hoc direction check](pulse-repeat-control.md) gives
44/65. All five tests should pass. No manual choices. The optional
`--details` lists each S01 endpoint pair, its status, both changes
when measurable, substitute hits/count for scored warnings and the
[#176](https://github.com/DenisSergeevitch/whales2human/pull/176)
disagreement marker. Row numbers start at one after the header.
The script checks the earlier 144-window digest, 75 full matches and
27 distinct disagreements only after scoring. A pulse difference alone
cannot justify changing a caller label.

## Remote voice test

[T-166](../theories/failed/remote-voice.md) · [Plan](remote-voice-plan.md) ·
[Post hoc checks](remote-voice-check.md) · [Code](remote_voice.py).
Python 3.11+ standard library, tested with 3.14.7. From the repo root,
place the two releases from [S19A](../SOURCES.md#s19a-retagged-deployment)
and [S58B](../SOURCES.md#s58b-spectral-labels) outside the checkout.
The script verifies both SHA-256 hashes. No manual matching.

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D"
f=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f" -o "$D/$f"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/codamd.csv -o "$D/codamd.csv"
python3 -I experiments/remote_voice.py "$D"
python3 -I experiments/remote_voice.py "$D" --later --details > "$D/voice.txt"
```

Expect 9/18 recovered and 43/79 falsely named in development, then
0/19 and 9/16 on the historical replay. The full reference library
can return only ATWOOD and FORK. `flow` counts first exclusions.
An omitted key is zero. Rates weight contributing dates equally.
Dashes denote no prediction or an undefined rate.

`case` gives date, receiving and focal S19A rows (header = 1),
checked name, enrollment flag, three-click prediction, nearest,
first click only, source view, correct name removed, prior dates
only, tight match and missing IPI flags. Compare the prediction
with the checked name when enrolled and with a dash otherwise.
`focal_case` gives date, focal row, checked name, enrollment and
prediction. `rival` lists closest library entries and distance.

**Optional Italian check.** Transcribe Tables 1–2 of the
[Pace et al. poster](../SOURCES.md#s166i-italian-photo-identification)
into `$D/poster_ipi.txt` as 90 whitespace-separated rows, no header,
one line per click. Keep only year, name (Norma or Brunone), selected
click number and IPI in ms. Decimal commas and points both work.
Ignore averages. The code checks a normalized digest. Run

```sh
python3 -I experiments/remote_voice.py "$D" --italy
```

Expect 15 single and 455 triple abstentions per held animal-year.
The two final columns give forced-nearest hits and false names
after removing the true template. The same 15 clicks supply each
set of 455 triples.

## Early entry

[T-108](../theories/failed/early-entry.md) · [Plan and checks](early-entry-plan.md).
Put the [S01](../SOURCES.md#s01-dominica-dialogues) dialogues,
[S05](../SOURCES.md#s05-birth-encounter) Haifa annotations and
[S04](../SOURCES.md#s04-may-recordings) first sheets from
[Other recordings](#other-recordings) under external D following
[inputs.sha256](inputs.sha256). Place the matching mono FLACs in
`D/S04` using [these stems](early-audio.sha256). Only sw140b_Coda_11
and sw143a_Coda_4 are opened. Add the [S19A](../SOURCES.md#s19a-retagged-deployment)
file below. Tested with Python 3.14.8.

```sh
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/dswp-2014-2016-retagged-maor-2025.csv"
python3 -m venv "$D/early-env"
"$D/early-env/bin/python" -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0 xlrd==2.0.2
"$D/early-env/bin/python" -I experiments/early_entry.py "$D" --details
```

Expect 433 development and 108 transfer rows, Brier savings −.0009315
and +.0004855. A case line gives date, recording, anchor, next start,
last qualifying entrant (row numbers include the header), outcome,
history and updated probabilities, both with phase, older placebo
probability and saving. Audio lines give A and B rows, outcome, gain,
within and across similarities. No manual peak choices. A separate
scan with explicit triples and Newton updates reproduced the row
sets and all five probabilities to .0000002 on 2,513 cases including
both birth versions. The first independent parser assumed a gap on
every row and stopped at a singleton. Retaining that onset agreed
with the primary code. Independent sample-by-sample peak searches
and dot products reproduced the four similarity values.

## Newborn contact

[Plan](newborn-contact-plan.md) · [Results](../theories/failed/newborn-contact.md) ·
[S237M](../SOURCES.md#s237m-newborn-contacts) and [S05](../SOURCES.md#s05-birth-encounter).
Run from the root with an empty external directory D. Python 3.14.8.

```sh
python3 -m venv "$D/contact-env"
P="$D/contact-env/bin/python"
"$P" -m pip install pymupdf==2.3 openpyxl==3.1.5
curl -fsSL --retry 2 'https://nul.repository.guildhe.ac.uk/id/eprint/2887/1/Science_Maalouf_sperm-whale-birth-nonkin-cooperation.pdf' -o "$D/birth-accepted.pdf"
curl -fsSL --retry 2 'https://pmc-oa-opendata.s3.amazonaws.com/PMC13022504.1/41598_2025_27438_MOESM1_ESM.xlsx' -o "$D/birth.xlsx"
"$P" - "$D" <<'PY'
import csv, openpyxl, sys
from pathlib import Path
root = Path(sys.argv[1])
book = openpyxl.load_workbook(root / "birth.xlsx", read_only=True, data_only=True)
with (root / "Haifa.csv").open("x", encoding="utf-8", newline="") as out:
    csv.writer(out).writerows(book.active.iter_rows(min_row=2, values_only=True))
book.close()
PY
"$P" -m experiments.newborn_contact "$D/birth-accepted.pdf" "$D/Haifa.csv" --curve --details
```

Expect 599, 424 and 118 colored points plus 309, 71 and 86
unavailable points. Use PDF page 30, foreground panel S8D, filled
markers only. Their first path point lies 0.163 pt below the
center (0.326 for missing). Use the 0 and 5 ticks at y 236.422
and 194.624 pt from the top. The three panels share the minute
scale. The code checks every foreground line endpoint against
markers, with maximum discrepancy 0.0131 pt. No manual matching.

Expect 132 visible triples and 105 nominal forecasts. The 16 fast
updates break even. Case lines give seconds relative to delivery,
the panel reference tick, three counts in sixths, recording, CSV
row counting the header, fast flag and saving in 24ths of a contact.
Shift lines give seconds, forecasts, fast forecasts and mean saving.
Sixty of 121 common shifts improve on History.

A separate pypdf 7.4.2 check read the strokes in the decoded PDF stream
in bottom-up coordinates. Using the 4 and 12 minute ticks in the
first panel and 24 and 33 in the second, an exhaustive nearest-time
search and positional CSV parsing recovered all 105 rows and count
triples, 1,947 error units for each rule (History and Fast), the
shift range and the adverse example.

## Next opening

[PR #5](https://github.com/DenisSergeevitch/whales2human/pull/5) uses the [S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV from [Start with one file](#start-with-one-file) and all 27 [S04](../SOURCES.md#s04-may-recordings) worksheets from [Other recordings](#other-recordings) under the external directory `D`. The script verifies their hashes. No audio or manual reassignment is needed. From the root with Python 3.11+ run

```sh
python3 -m venv "$D/gap-env"
"$D/gap-env/bin/python" -m pip install xlrd==2.0.2
"$D/gap-env/bin/python" -I experiments/next_gap.py "$D" --details
```

[Expected scores](../theories/failed/latest-gap.md) after the source audit are 213 returns at 46.4600 and 34.9210 ms (216 alternate). The script first prints 47 candidate links with 90 flagged rows across tags, then both original runs, both audited runs and the two unchanged May runs. Original scores are 215 returns with context and updated errors of 44.3280 and 32.8560 ms, then 61 May returns at 37.1698 and 44.6194 ms. Details include row numbers (header = 1), unscored issues, time from A2 to B1 and all errors. The [plan](next-gap-plan.md) includes the secondary checks. Only the first eligible cue after the previous wearer start counts, even when the five seconds elapse unscored. A separate recount by grouping on the next wearer start and computing errors directly from the five locators agreed across the four runs.

## May opening audit

[PR #198](https://github.com/DenisSergeevitch/whales2human/pull/198)
· [Plan and follow-ups](may-opening-plan.md)
· [Report](../theories/failed/may-opening.md)
· [Code](may_opening.py)

For the May part of [#5](#next-opening), download the 27 matching
**XLS and FLAC pairs** from the [S04 folders](../SOURCES.md#s04-may-recordings)
into `$D/S04` with original names. Use the [worksheet list](#other-recordings),
excluding sw140b 19, 21 and 26. Both [worksheet](inputs.sha256) and
[audio](early-audio.sha256) hashes are checked. No other data or manual
scoring. Tested with Python 3.14.6 from the repository root.

```sh
D="$HOME/whales2human-inputs"
python3 -m venv "$D/may-env"
"$D/may-env/bin/python" -m pip install xlrd==2.0.2 numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0
"$D/may-env/bin/python" -I experiments/may_opening.py "$D" --details
```

Look for 61 original slots, one overlapping pair (sw140b 25 rows
52 and 54), two weak first marks, 59 retained slots, 33.9896 vs
41.9390 ms Context vs Update, and six passing the shape check.
`slot` prints worksheet rows for B's two prior calls, the previous
other call, current cue and return, followed by lead time, four errors
(Last, Own, Context, Update) and exclusion reasons. Numbers start at
one for worksheet rows including headers and zero for audio samples.
The final lines give the best possible gains after discarding rows
and the 16-forecast bound against Last. The optional `checks=False`
argument to [#5's report](next_gap.py) skips its extra subset tables
here. The original replay retains its default output.

Follow [#108](#early-entry) for pulse shapes. Round each mark to
the nearest 60 kHz sample. Filter 60 ms centered on it with a fourth-order
3–20 kHz Butterworth bandpass forward and backward. The largest 15-sample
mean square within ±2 ms must be positive and at least 16 times the
window median of this power. For each comparison, slide a central
1 ms waveform over the other by up to ±0.2 ms. Require absolute
normalized correlation ≥.65 within each opening and <.55 for all four
cue-to-return pairs. This checks distinct shapes only. Preserve all
forecast slots and apply all audio screens after scoring.

## Spectral entry test

[Plan](spectral-entry-plan.md) · [analysis](spectral_entry.py) · [results](../theories/current/spectral-entry.md).
Set `D` outside the checkout. Put eight [S06 v2](../SOURCES.md#s06-depth-and-posture)
sensor files under `$D/S06`. Use `sw14_106aprh10.mat` and corresponding
files for 14_114b, 14_119b, 15_061b, 15_078a, 15_085a, 15_090a and
16_103a. Download the [S19A](../SOURCES.md#s19a-retagged-deployment)
and [S58B](../SOURCES.md#s58b-spectral-labels) tables as follows.
All inputs are SHA-256 checked. Tested on Python 3.14.8.

```sh
f=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f" -o "$D/$f"
for f in codamd.csv codasp.csv; do
  curl -fLsS "https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/$f" -o "$D/$f"
done
python3 -m venv "$D/spectrum-env"
P="$D/spectrum-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -I experiments/spectral_entry.py "$D" --details
```

Expect 464 manual forecasts, development savings −.000420, transfer
unavailable. Automatic selection gives 407 plus seven, savings −.000939
and +.001589. Each trial line reports tag, recording, S19A rows
(count the header), manual and automatic categories, type, seconds
from anchor end to next start, observed switch, baseline and updated
probabilities and Brier saving.

## T-327 · Tempo and spectral change

[T-327](../theories/failed/rhythm-peak-change.md) · [Plan](rhythm-peak-change/plan.md) · [Analysis](rhythm-peak-change/spectrum.py) · [Check](rhythm-peak-change/check.py)

Set `D` to the external directory with the [S19A](../SOURCES.md#s19a-retagged-deployment) CSV, `codamd.csv` from [S58B](../SOURCES.md#s58b-spectral-labels) and `clickspec.csv` from [S182C](../SOURCES.md#s182c-click-spectra). Put the [S06](../SOURCES.md#s06-depth-and-posture) v2 `prh10.mat` files for 14_106a, 14_114b, 14_119b, 15_061b, 15_078a, 15_085a and 15_090b together in `M`. Tested with Python 3.14.7, NumPy 2.5.3 and SciPy 1.18.1.

```sh
F=experiments/rhythm-peak-change
python3 -I "$F/spectrum.py" "$D" "$M" --details
python3 -I "$F/check.py" "$D" "$M"
```

155 transitions on seven dates. Equal-date MSE .031205 → .032000 when adding mismatch. After a pulse screen .031163 → .031202. The gain appeared on only two dates with five cases between them. The training mean beat both models.

## Spectral changes between clicks

[T-215](../theories/failed/spectral-change.md) · [Plan](spectral-change-plan.md)
· [Scorer](spectral_change.py). From the repository root use
Python 3.14.7 with NumPy. The tag check also uses xlrd and
SoundFile (libsndfile 1.2.2). Read the [S19A](../SOURCES.md#s19a-retagged-deployment),
[S58B](../SOURCES.md#s58b-spectral-labels), [S182C](../SOURCES.md#s182c-click-spectra)
and [S04](../SOURCES.md#s04-may-recordings) credits and terms.
Keep originals outside the checkout. Both modes verify SHA-256.

```sh
D="$HOME/whales2human-inputs/T215"
mkdir -p "$D"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.3 soundfile==0.14.0 xlrd==2.0.2
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/dswp-2014-2016-retagged-maor-2025.csv"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/codamd.csv -o "$D/codamd.csv"
curl -fLsS https://osf.io/download/eqvt5/ -o "$D/clickspec.csv"
"$P" -I experiments/spectral_change.py "$D" --details
"$P" -I experiments/spectral_change.py "$D" --later --details
```

Expect PTD 19/295 right and 43/651 outsiders named on development,
then 1/87 and 19/135. Scores .5072 and .4243 vs PTS .5253 and
.3789. The two `force` columns use full PTD and PTS without
the rejection cutoff. `detail` gives day, tag, S19A CSV
row (header is 1), coda number, credited name, enrollment and
guesses (`-` means unknown). An empty stratum gives `nan`.

The simultaneous test runs separately. From the linked S04 folders,
place both .xls and .flac files for sw140a clips 2, 3, 15, 16 and
sw140b 19, 21, 26 directly in D, using the [14 original names](spectral-change.sha256).
Include the overlapping views that the launch study omitted.
No hand pairing or other manual decisions.

```sh
"$P" -I experiments/spectral_change.py "$D" --tags --details
```

Expect 9 + 13 links. For `roles primary D R/X` expect 3/4,
median .985702, and for `blind primary D R/X` 6/10, median .995284.
`link` gives files, rows, focal flags, length, maximum gap discrepancy
and offset residual in 60 kHz samples. `pair` gives panel, files,
two linked row pairs, near-clipping flag, window rule, feature,
true, swapped and within-tag distances, then R/X and R/C. Rows
include the header. A clipped pair cannot enter `clean` and an
empty variant has no score line.

## Sustained order

[T02 · lead runs](lead-runs/README.md) tests the next two pairs after
a switch, revisits the earlier entry forecast and audits source assignments
on two receivers and in audio. [Verdict and limitations](../theories/failed/sustained-lead.md).

## Alternating voices

[Plan](alternating-voices-plan.md) · [replay](alternating_voices.py) · [results and limits](../theories/current/alternating-voices.md) · [PR #176](https://github.com/DenisSergeevitch/whales2human/pull/176).

Use [S01](../SOURCES.md#s01-dominica-dialogues) from [Start with one file](#start-with-one-file) and the [S19A table](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) credited in [SOURCES](../SOURCES.md#s19a-retagged-deployment). Save the original files outside the checkout under `D`. Python 3.11+ standard library, tested on 3.12.16.

```sh
python3 -I experiments/alternating_voices.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --details
python3 -B -m unittest discover -s experiments -p 'test_alternating_voices.py'
```

Both file hashes and the 144 scored row tuples from [#24](https://github.com/DenisSergeevitch/whales2human/pull/24) are checked. No other branch, network or manual assignments are required. Expect 75 matched, 17 supporting the recorded grouping, 36 disagreements and 22 unresolved. Neither control grouping passes in any window. The callers remain unidentified. With `--details` each line starting with `cue` gives the S01 data row of the third call, link status, then grouping and classification for full and early medians. A dash indicates no usable measurement.

## T-355 · Returning to an earlier opening

[T-355](../theories/current/dialogue-return.md) · [Plan](dialogue-return/plan.md) · [Analysis](dialogue-return/return.py) · [Check](dialogue-return/check.py)

Set `S19` to the [S19A](../SOURCES.md#s19a-retagged-deployment) retagged `dswp-2014-2016-retagged-maor-2025.csv` and `S05` to the [S05](../SOURCES.md#s05-birth-encounter) original `Haifa_annotations.csv`, both outside the tree. Python 3.14.7 standard library.

```sh
F=experiments/dialogue-return
python3 -I "$F/return.py" "$S19" --birth "$S05"
python3 -I "$F/return.py" "$S19" --birth "$S05" --details |
  python3 -I "$F/check.py" "$S19" "$S05"
```

On ten development disagreements, relative spacing got 3 right, tempo 7 and repeating the latest opening 8. Only 21 cases on three dates qualified against a minimum of 30 on four dates. The check covers 407 cases including later dates and a single birth.

## Same or different caller

[T-158](../theories/current/partner-switch.md) · [Plan](partner-switch-plan.md) ·
[Post hoc checks](partner-switch-check.md) · [Code](partner_switch.py).
Python 3.11+ standard library, tested with 3.14.7. Use an external
`D` as in [Start with one file](#start-with-one-file). Only the two
CSV files below are needed for development. For transfer also download
the original [S05](../SOURCES.md#s05-birth-encounter) Haifa CSV as
`$D/S05/Haifa_annotations.csv`. No manual labeling. The script checks
the [S19A](../SOURCES.md#s19a-retagged-deployment),
[S58B](../SOURCES.md#s58b-spectral-labels) and S05 hashes.

```sh
mkdir -p "$D/S05"
f=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f" -o "$D/$f"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/codamd.csv -o "$D/codamd.csv"
python3 -I experiments/partner_switch.py "$D"
python3 -I experiments/partner_switch.py "$D" --transfer --details > "$D/partners.txt"
```

Expect no direct tag contrasts. Mean same vs other absolute errors
in ms are 35.283758 vs 40.355607 on 24 development comparisons.
The additional 2016 tag gives zero and the birth recording gives
57.446976 vs 55.022042 on 528. The last-answer exclusion leaves
13 and 498. Of 76 pairs passing the strict clock check, just
`sw078c001_780` rows 1478 and 1480 have two different local numbers.

- `credit` reports cross-tag links. `label_audit` gives pair counts
  per date, with absent keys zero. `split` lists each role conflict
  and a close-pair flag. `clock` gives shift (s), receiving REC, two
  receiving and two focal rows, split flag, other link count and
  absolute residuals (ms). All rows include the header as row 1.
- `flow` reports exclusions before matching. In `selection`, prior,
  neither, only_same, only_other, unassigned and scored are mutually
  exclusive. Pulse and reuse checks describe scored cases.
- Each `case` gives test, date, REC, current A and B rows, last B,
  same A and B, other A and B, target, four predictions then four
  absolute errors (same, other, closest, repeat B) in ms. A miss
  versus the other role has first error greater than second. Last
  four flags indicate no recency advantage, 20 ms match, 500 ms
  margin and pulse check (unavailable at birth). No model fitting.

## Rhythm reciprocity

[T-310](../theories/current/reciprocity.md) tests matching directions
of rhythm change. Set `D` and obtain [S01](#start-with-one-file) as above.
Add the [S19A](../SOURCES.md#s19a-retagged-deployment) file.
Use Python 3.12 with NumPy 2.3.5 and new output paths outside the checkout.

```sh
mkdir -p "$D/S19A"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/retagged.csv"
python3 -IB experiments/test_reciprocity.py
python3 -IB experiments/test_rhythm_exchange.py
python3 -IB experiments/reciprocity.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" --out "$D/turns-run"
python3 -IB experiments/rhythm_exchange.py "$D/S01/sperm-whale-dialogues.csv" > "$D/exchange.json"
```

Expect eight passing tests. The [original comparison](reciprocity-plan.md)
gave 112 rotatable turns in 21 blocks, 48.71% concordance against 45.62%
by date (upper tail 0.2626). Concordance and mirrored change were
inconclusive. Direct copying and a later [exchange test](exchange-plan.md)
failed. No manual matching. Keep all detailed outputs private.

## Paired opening test

[Plan](paired-opening-plan.md) · [analysis](paired_opening.py) · [results](../theories/current/paired-opening.md).
Use an external directory `D` with [S01](#start-with-one-file) and
the 27 [S04](#other-recordings) sheets above. Put the [S19A](../SOURCES.md#s19a-retagged-deployment)
file directly in `D`. For the second run add [S05](#other-recordings)
and copy the 33 paired [S62R](../SOURCES.md#s62r-remote-codas) original
WAV and XLS files to `$D/Remote`. Use the source files without spreadsheet
conversion or renaming. See the [additional checksums](paired-opening.sha256).
Tested with Python 3.14.8 and libsndfile 1.2.2.

```sh
f=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f" -o "$D/$f"
python3 -m venv "$D/paired-env"
P="$D/paired-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0 xlrd==2.0.2
"$P" -I experiments/paired_opening.py "$D" --details
"$P" -I experiments/paired_opening.py "$D" --anonymous --details
```

Expect 174 development and 75 transfer pairs, savings −.004097 and
+.000627. The second run gives 23 and 213 remote pairs with two and
34 waveform passes respectively, and 2,203 birth pairs. Trial rows
give day, recording, A and B rows (one-based including any header),
roles (1 wearer, 0 pooled others, −1 unknown), lag, A and B gaps
in seconds, baseline and updated quick probabilities, and Brier
saving. Audio rows give recording, row pair, minimum within-series
and maximum between-series correlations. Remote sheets have no header.
## Positive control
[Positive control](../theories/failed/positive-control.md) tests the listener-response design on sperm whales exposed to sonar and killer-whale sounds. Standard library only.
mkdir -p "$D/S23"
curl -fLsS https://zenodo.org/api/records/5014421/files/spermwhale_sonar_state_series.csv/content -o "$D/S23/spermwhale_sonar_state_series.csv"
python3 -I experiments/positive_control.py "$D/S23/spermwhale_sonar_state_series.csv" --explore
The [plan](positive-control-plan.md) was frozen before any outcome. Expect 31 exposure and 4 control period starts; **1 exposure and 1 control scored**; verdict *FAILS* for both outcomes. Lines after `EXPLORATORY` were added afterwards. They show 5 of 6 whales with a lower buzz share during exposure, and the looser design at **5 cues, O 4, E 1.93, p 0.0683**. A second implementation written only from the plan reproduced the planned counts.
## Other voice count

[T-298](../theories/failed/other-count.md) tests the other voice's last
count and a separate rhythm cue for changes. Set `D` and obtain
[S01](#start-with-one-file) as above. Add the [S19A](../SOURCES.md#s19a-retagged-deployment)
file. Use Python 3.12 with NumPy 2.3.5 and new output paths outside the checkout.

```sh
mkdir -p "$D/S19A"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/retagged.csv"
python3 -IB experiments/test_other_count.py
python3 -IB experiments/other_count.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" --out "$D/other-run"
python3 -IB experiments/other_count_audit.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" > "$D/other-audit.json"
python3 -IB experiments/other_count_frequency.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" > "$D/frequency.json"
python3 -IB experiments/test_other_shape.py
python3 -IB experiments/other_shape.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" --out "$D/shape"
```

For the original analysis, expect 12 passing tests. The [count](other-count-plan.md) and
[displacement](other-shape-plan.md) verdicts are both `failed`. Adding the
other count saved 0.003165 clicks on 264 turns but the slope was negative.
On 204 turns the change Brier score rose from 0.089779 to 0.092698.
The [constant weights](other-count-checks.md) and [frequency check](other-count-frequency.md)
followed the primary score. Keep detailed outputs private. No manual matching.

**Post-review [release check](../theories/failed/other-count.md#suspected-tag-release).**
Exclude codas ending at or after the suspected release time, then repeat
with a 30 s margin. Rebuild the sample and refit under each rule.
Both screens leave 261 count turns. The gain is −0.01578 clicks. All 204 rhythm turns remain.

```sh
python3 -IB experiments/other_count_release.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" > "$D/release298.json"
```

## Type switching

[Plan](type-switch-plan.md) · [analysis](type_switch.py) · [result](../theories/failed/type-switch.md).
Uses the [S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV and the
[S05](../SOURCES.md#s05-birth-encounter) Haifa CSV under the same external `D`.
Both are SHA-256 checked. Standard library only, Python 3.11+.

```sh
python3 -I experiments/type_switch.py "$D" --transfer
python3 -I experiments/type_switch.py "$D" --secondary
python3 -I experiments/type_switch.py "$D" --margin 0.2
python3 -I experiments/type_switch.py "$D" --alt
```

Each run first prints the post hoc cross-view screen (added after review, not
in the frozen plan): 58 role-1 links touching 109 rows. Expect 298 development
cases, a date-mean gain of −0.00383 bits and a future
placebo of +0.02810, with an MH log OR of +0.0385 and a rotation tail of .432.
S05 gives 319 cases, 33/82 vs 47/237 and a pooled gain of +0.00303. The later
S01 dates give 89 cases and +0.00586. `--secondary` gives 298 cases and
+0.00285, `--margin 0.2` 376 and −0.00158, `--alt` 265 and −0.01990. Add
`--no-screen` for the earlier version: 299 cases and −0.00379, S05 +0.00308,
later S01 93 and +0.00573, secondary +0.00291, margin 377 and −0.00156, alt
266 and −0.02007. Add `--details` for one `op` line per
case. Each line gives the date, recording, the `P_B`, `C_A` and `X_B` rows
(one-based with header), the cue, the future placebo, the outcome and the
baseline features. No manual decisions. After review, both codas of every
transition in the two history-rate features must have ended by `X_B` minus
the margin. No case changed, so all of the expected values above still hold.
Each run first prints a reconciled inventory. With `--transfer` expect
development 2,453 candidate codas = 298 retained + 2,155 excluded, S05
5,731 = 319 + 5,412 and later S01 592 = 89 + 503 (1 and 4 disputed role-1
credits; earlier version 299 + 2,154 and 93 + 499). The exclusions include
113, 200 and 11 ineligible `X_B` and 190, 96 and 69 first codas of a role.
These two counts were not reported in the first version.
## Voice marker audit
[Voice marker](../theories/current/voice-marker.md) checks the wearer label with each coda's inter-pulse interval. It reads the [Assayag et al. table](../SOURCES.md#s19a-retagged-deployment) and, for the S01 join and launch rows, the dialogue file. Standard library only. The upstream notebook is neither needed nor run.
mkdir -p "$D/S19A"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I experiments/ipi_roles.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --dialogues "$D/S01/sperm-whale-dialogues.csv" --explore
The [frozen plan](ipi-roles-plan.md) defines P1–P3. Expect delta **0.05 ms**, 19 tags with a signature, **329 links**, P2 **8/8 inconclusive**, a geometry median of **+0.0167 ms** and P3 **inconclusive** (7/8 strictly below the 10th percentile, 0.0583 ms). Lines after `EXPLORATORY` were chosen after seeing that result. E4 compares the double credits with single-credit signatures: the 37 on 29 April 2014 lie nearer sw119b, on 31 March 7 lie nearer sw090a and 1 splits, and the 6 on 1 April lie nearer sw091b. This is relative proximity, not an assignment: overlapping signatures cannot exclude an individual, and SALLY's own voice on 29 April is unknown. E3 and E5 flag W02 rows 2100 and 2152.
After the plan was frozen we found 342 click IPIs of `65535`, a missing-value code. The script drops them. `--literal` keeps them, as the plan reads. That changes three descriptive P1 counts and no verdict. One 54-click coda lists only 40 gaps; links use the gaps present. The second implementation reproduced every planned number. It counted the 9 links with a blank `Focal` (sw133b) separately, which gives 162 single-focal links instead of 171.

## Buzz peaks and pitch

[T-119](../theories/failed/buzz-peaks.md) · [Plan and correction](buzz-peaks-plan.md)
· [Clock check](buzz_clock_check.py) · [Forecast](buzz_peaks.py).
Use [S101B](../SOURCES.md#s101b-buzz-tables) Data Sheet 1 for the model.
Only the clock check needs [S148M](../SOURCES.md#s148m-norwegian-minute-records)
and the packages beyond NumPy. Both scripts check input hashes.
Tested on macOS with Python 3.14.7. Run from the repository root.

```sh
D="$(mktemp -d)"
curl -fsSL --retry 2 'https://public-pages-files-2025.frontiersin.org/articles/417124/file/Data_Sheet_1.ZIP/417124_supplementary-materials_datasheets_1_zip/1' -o "$D/buzz.zip"
curl -fsSL --retry 2 'https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd' -o "$D/Manuscript_mtab_etab.Rd"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 rdata==1.1.0 pandas==3.1.2 xarray==2026.12.0
"$P" -I experiments/buzz_clock_check.py "$D/buzz.zip" "$D/Manuscript_mtab_etab.Rd"
"$P" -I experiments/buzz_peaks.py "$D/buzz.zip" --details
"$P" -I experiments/buzz_peaks.py "$D/buzz.zip" --test --details
"$P" -I experiments/buzz_peaks.py "$D/buzz.zip" --compare-clocks --details
"$P" -I experiments/buzz_peaks.py "$D/buzz.zip" --test --details --attachment
```

The clock check recovers one origin per tag by subtracting elapsed
seconds from UTC in every minute row. Compare its `offset_s` with
`CORRECTION` in the scorer. Expect −7200, −7200, −7200, −282, 0, 0, +5
in printed tag order. Each of the last two columns sums the smaller
of the two counts of starts per minute, divided by the number of
covered buzz starts for that clock. Count only bins with known
`nBUZZ`, including their left edge and excluding their right edge.
For 186b expect 278/278 with the correction and 264/278 without it.

The first forecast command uses only 2005 (294 cases, peak slope
−.00179401). The second includes the two previously scored 2017
dates. Expect 202 test cases, context .01638285, peaks .01635811,
101 closer and 101 worse, rotation tail .316. The hindsight bounds
are 2.273664% and 0.000469%. The post hoc adjacency check has
37 cases, 23 closer and rotation tail .400.

Each `case` line gives clock shift in seconds (0 for primary), table
IDs for B, previous B and A, seconds since A ended, observed square
root of pitch variance, four forecasts and the last two squared errors.
`skip` gives the first failed check for a B row. Hours past 23 continue
from deployment midnight. For `case 0 sw17_182b_84` expect previous B
`sw17_182b_83`, A `sw17_182a_78`, 89.5 s and .07189672 vs .07190250.

`--compare-clocks` runs both selections. Each `donor` row gives the
shift, B, status, old and new A, and both ages on corrected clocks.
At shift zero expect 150 unchanged, 39 changed, 20 lost and 13 added
on test dates. The last command reproduces the [superseded run](https://github.com/ildarshidullin-png/whales2human/blob/8887e3012578096a57d7defc939191bed4618267/theories/failed/buzz-peaks.md)
(209 test cases, .01693465 vs .01694876, rotation tail .954).
Omit `--details` for summaries.

A separate Codex reconstruction used integer microseconds, SQL joins
and augmented least squares. All 496 corrected primary triples matched.
Outcomes and four forecasts agreed within 10⁻¹² at printed precision.
The attachment replay matched the original detailed output byte for
byte. These checks use the same recordings. The commands above run
the published analysis.
## Turn length

[Plan](turn-length-plan.md) · [analysis](turn_length.py) · [independent recount](turn_length_check.py) · [result](../theories/failed/turn-length.md).
Use the [S01 dialogues](#start-with-one-file) and the [S05](#other-recordings)
Haifa CSV under the same external `D`. Both are SHA-256 checked. Standard
library only. Tested with Python 3.12.3. The shuffle control and bootstraps take about 20 s.

```sh
python3 -I experiments/turn_length.py "$D" --sensitivity
python3 -I experiments/turn_length.py "$D" --details
python3 -I experiments/turn_length_check.py "$D"
python3 -I experiments/turn_length_labels.py "$D"   # post hoc label audit, also needs S19A
```

Expect 1,641 development candidates = 686 retained + 955 excluded
(audit: 0 earlier closed B runs skipped for still calling at `t0`; the same on S05),
date-mean saving −0.00077 (2/7 positive), shuffle p 0.9151, dominant
date dropped −0.00327, future placebo +0.00038 against cue −0.00082 on 641,
date-cluster bootstrap interval −0.0707 to +0.3211 and date-then-segment
−0.1031 to +0.3467 (post hoc; the earlier version's segment bootstrap,
−0.0618 to +0.1572, is still printed and labelled as the earlier version). S05 gives 3,022 = 909 + 2,113,
segment-mean −0.00246 (0/17), with 906 of 909 A runs a single coda.
The recount prints the same counts and savings. Each `trial` line gives
date, segment, B's first S01 row (one-based with header), A and B roles,
B's previous run, A's run, B's run, local mean, codas ended in the last
60 s, A's next run (placebo, `None` if absent), both predictions and the
squared-error saving. No manual decisions.

The post hoc [label audit](turn_length_labels.py) (added in review of PR #161,
not in the plan, changes no score) also reads the SHA-256-checked
[S19A](../SOURCES.md#s19a-retagged-deployment) retagged CSV under
`D/S19A/`. Expect 43 of 2,491 development codas credited to two different
wearers on simultaneous tags (35 on 2014-04-29, 8 on 2015-03-31), including
rows 2092 and 2093 (own IDN 5560, sw090b001_3840 IDN 5151), and 3 of 686
retained targets touching them (all 2015-03-31). It then applies the
[#159](https://github.com/DenisSergeevitch/whales2human/pull/159) overlap rule
to S05 and should print 5,731 of 5,731 `SegmentWhale` labels reproduced in 17
recordings (3,969 label 1), 0 mismatches.
## Identity coda reply

[T-189](../theories/failed/identity-reply.md) uses [S19A](../SOURCES.md#s19a-retagged-deployment) (`dswp-2014-2016-retagged-maor-2025.csv`) and the [S05](../SOURCES.md#s05-birth-encounter) Haifa CSV under the external directory `D`, as `$D/S19A/` and `$D/S05/`. Both scripts check SHA-256 and use only the Python standard library. Neither needs manual decisions. From the repository root run

```sh
python3 -I experiments/identity_reply.py "$D"            # about 70 s with 2 x 1,000 shuffles
python3 -I experiments/identity_reply_check.py "$D"      # separate recount, no shuffles
```

Tested with Python 3.12. The [plan](identity-reply-plan.md) fixes the tags, eligibility, features and the four failure criteria. Expected output from `identity_reply.py`:

- Development reconciliation: 2,423 coda rows = 1,153 events + 1,270 excluded. That gives 599 scored 1+1+3 and 310 other triggers. The exclusions print "recipient already calling" (plan step 3: a start strictly inside the caller's coda) as 288 / 125 and the post hoc labelled "extra screen: active at t0 or starts at t0" as 19 / 26 (1+1+3 / other). The earlier version printed them merged as 307 / 151. On later dates the split is 55 / 37 and 7 / 10 (earlier merged 62 / 47).
- Leave-one-date-out: a date-averaged gain of −0.0007 that is positive on 4/7 dates, with negative coefficients in 0/7 folds. The shuffle 95th percentile is +0.0010, and 349/1,000 shuffles did at least as well.
- Without sw061b: −0.0015, with 360/1,000. Bound with unknowns at 10 s: −0.0012. `VERDICT: fails`.
- Later dates: gains of +0.0006, +0.0026, +0.0001 and +0.0026 on sw091b, sw100b, sw133b and sw134a. The development-fit coefficient is +0.0228.
- S05, printed as an annotation-consistency check only (not recipient evidence, see [#159](https://github.com/DenisSergeevitch/whales2human/pull/159)): a ratio threshold of 1.20 (2,334/2,423), 5,731 rows = 2,932 events + 2,799 excluded, and a recording-averaged gain of +0.0002, positive on 9/17. The earlier version gave 2,931 + 2,800 with Python 3.12 `sum` (2,930 with left-to-right addition). Both scripts now use `math.fsum(start, intervals)` rounded to 1 ns, with equal rounded times as ties (an end at t0 counts as finished), so counts no longer depend on the Python version. S19A results do not change.
- Wearer split (descriptive, post hoc correction after review): the disputed-credit screen across all S19A tag views finds 58 links touching 109 role-1 rows. It removes 3 scored sw090b events. Wearer-as-recipient medians are 2.667 / 3.022 s (n 170 / 131), and other-recipient medians are 2.487 / 2.679 s (n 428 / 177). The unscreened local-role split of the earlier version is still printed: 2.671 / 3.036 s (171 / 132) and 2.487 / 2.670 s (428 / 178). The post hoc leave-one-date-out without the screened events gives −0.0007, 4/7 positive and 0/7 negative coefficients.
- Planned-rule sensitivity (post hoc, printed last): only starts strictly inside the caller's coda exclude. Development: 2,423 rows = 1,198 events + 1,225 excluded, 615 / 329 scored. Leave-one-date-out −0.0005, positive on 5/7, negative coefficients 0/7, shuffle 95th percentile +0.0010 and 343/1,000. Without sw061b −0.0014 (349/1,000). Bound −0.0010. `planned-rule criteria: fails (a False; b True; c False; d False)`. Later dates +0.0002, +0.0027, −0.0000 and +0.0012 (coefficient +0.0194). S05 3,103 events, +0.0003 on 10/17. The checker prints the same split as `already_*` and `extra_*` columns and repeats the planned-rule counts and leave-one-date-out (−0.00048, 5/7).

`--details` lists every development event with its S19A row (header = 1), roles, label and latency or `unknown`. The checker prints the same per-tag counts and mean absolute errors to five decimals.

## Time to the next buzz

[T-127 result](../theories/failed/search-time.md) · [Plan](search-time-plan.md)
· [Decision log](search-time-checks.md) · [Analysis](search_time.py)

Run from the root using a fresh external directory. Tested with
CPython 3.12.13 and NumPy 2.4.6. The script checks the
[S101B](../SOURCES.md#s101b-buzz-tables) archive digest and reads only
the buzz CSV. The [S95T](../SOURCES.md#s95t-norway-deployment-clocks)
and [S101T](../SOURCES.md#s101t-paired-tag-times) attachment labels and
UTC experiment windows are in the original plan. The default applies
[recording offsets](../theories/failed/search-time.md#recording-origins)
before selecting any pair. No manual matching required.

```sh
D="$(mktemp -d)"
curl -fLsS --retry 2 'https://public-pages-files-2025.frontiersin.org/articles/417124/file/Data_Sheet_1.ZIP/417124_supplementary-materials_datasheets_1_zip/1' -o "$D/feed1.zip"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.4.6
"$P" -I experiments/search_time.py "$D/feed1.zip" --test --details
"$P" -I experiments/search_time.py "$D/feed1.zip" --test --details --attachment
"$P" -I experiments/search_time.py "$D/feed1.zip" --compare-clocks > "$D/pairs.csv"
cmp "$D/pairs.csv" experiments/search-time-pairs.csv
```

Omit `--test` for 2005 only and `--details` for summaries. Expect
251 training cases and 50 and 84 test cases. Context and pace losses
are 1.02043887 and 1.08584651 in training, 2.04953054 and 2.16587545
on 182, 1.95648492 and 1.97220127 on 186. The superseded
`--attachment` run gives 2.55306639 and 2.75834081 on 58, then
1.94858395 and 1.96323553 on 84. Each `trial` line gives source
keys for B, A, previous B, previous A and next B, then the earlier-order
flag, uncapped observed wait, H, C, F and opposite forecasts in seconds,
and C minus F squared log error. Negative means the update hurt.
Shifts are milliseconds. Groups continue through midnight.

The [comparison CSV](search-time-pairs.csv) joins by B across both
clocks. It covers the 142 original forecasts and nine additions.
The first lead uses the original clock. The next two re-time the old
A end relative to B start and B end, even for lost forecasts. Negative
means A finished later. The final lead uses the reselected A and
corrected B start. Exclusions refer to the clock missing that B.
`no_A` means no end in range and `A_history` means the selected
sender failed the preceding-buzz or period check.

For a spot check find `sw17_182a_39` and `sw17_182b_32` in the
CSV's first column. Subtract the preceding start and duration within
each tag from the current start. The gaps are 2.8 and 471.4 seconds.
With the corrected 289.2 s lead, the context forecast of 53.777197959
seconds becomes `(1 + 53.777197959) * (472.4 / 3.8)**0.1 - 1`, or
87.726 seconds. The next start (a_40) comes after only 1.4 seconds.

To verify all seven origins directly, reuse the [T-119 reader](buzz_clock_check.py)
on the [S148M archive](../SOURCES.md#s148m-norwegian-minute-records).
Only this check requires the extra packages.

```sh
curl -fsSL --retry 2 https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/Manuscript_mtab_etab.Rd"
"$P" -m pip install rdata==1.1.0 pandas==3.1.2 xarray==2026.12.0
"$P" -I experiments/buzz_clock_check.py "$D/feed1.zip" "$D/Manuscript_mtab_etab.Rd"
```

Expect −7200 s on all three 199 tags, −282 s on 182a and +5 s on
186b, zero elsewhere. A second implementation using decimal UTC times,
SQL joins and QR least squares reproduced the corrected matches,
waits, order flags, forecasts and rotation counts. It checked the
weight bound and the old and new assignments in the comparison CSV.
These checks use the same observations. The commands run the published
implementation only.

## Listener identity

[Plan and Revision 1](listener-identity-plan.md) · [scorer](listener_identity.py) · [check](listener_identity_check.py) · [result](../theories/failed/listener-tempo.md).
[T-26](../theories/failed/listener-tempo.md) asks whether a tag wearer's reply delays on other days improve the forecast of its reply delay today. It uses both [S01](../SOURCES.md#s01-dominica-dialogues) files, standard library only. Both scripts check the SHA-256 values.

```sh
python3 -I experiments/listener_identity.py "$D/S01/sperm-whale-dialogues.csv" "$D/S01/DominicaCodas.csv" --no-reply-yet
python3 -I experiments/listener_identity_check.py "$D/S01/sperm-whale-dialogues.csv" "$D/S01/DominicaCodas.csv" --no-reply-yet --oracle
```

**Revision 1, the forecast** (requested in review, written after the original outcome was known). Replies must start strictly after the incoming end (delay > 0) and within 10 s, so the score conditions on a marked reply from the wearer. The scorer runs in about 4 s. Expect `drop_already_replied 248`, `drop_reply_disputed 8`, `abstain_horizon 5`, `eligible 351`, then 9 tag-dates with 344 turns, Fork's gains **+0.000, +0.000 and +0.056 s**, **T = +0.0188 s** against 0.0743, **p = 20/63 = 0.3175** and `REVISED PRIMARY VERDICT: IDENTITY ADDS NOTHING (fail)`. The power check gives oracle T +0.0557 with 5/63, and the sensitivity block gives T −0.0040 to +0.0289. The reused-date shuffle gives p = 6727/10000. The checker runs in about 11 s and prints `eligible 351`, `T = 0.0188 threshold 0.0743`, `>=T 20, p=0.3175`, `S = -0.0383, positive 4/7`, `p=0.6713` and oracle `5 / 63`. Its revised path was added by the agent that wrote the revision, so it checks consistency only.

**Original frozen plan, now a retrospective comparison of signed delays.** Omit `--no-reply-yet`. 244 of its 595 replies had started before the decision time. Expect **595 eligible turns** on 11 development tag-dates from 9 whales, Fork's gains **−0.019, −0.017 and −0.062 s**, **T = −0.0326 s**, **p = 81/129 = 0.6279** and `PRIMARY VERDICT: IDENTITY ADDS NOTHING (fail)`. The label shuffle gives p = 9647/10000. `--followup` adds the exploratory checks written after that verdict without changing the planned output. With `--details`, the same-cue secondary prints the median delay to Pinchy's (+2.411 s, n 24) and Fork's (+2.554 s, n 5) next codas. The checker without `--no-reply-yet` prints `eligible 595`, `T = -0.0326 threshold 0.0840`, `>=T 81, p=0.6279`, `S = -0.1623, positive 2/10`, `p=0.9675` and, with `--oracle`, `T 0.0195`, `38 / 129` and `29/129`. A checking agent wrote that path from the frozen plan before reading the scorer.

`--details` lists every turn and exclusion by CSV line number, header = line 1, in either mode. Wearer names come from the closest-row join described on the result page. Cross-tag credits use a clock offset estimated from the data. No step is manual.
## Vowel and movement

[Plan](vowel-move-plan.md) · [analysis](vowel_move.py) · [results](../theories/failed/vowel-move.md).
Requires NumPy and SciPy in an isolated environment (tested with Python 3.12).
Uses the [S19A](../SOURCES.md#s19a-retagged-deployment) table in `$D/S19A`, the
[S58B](../SOURCES.md#s58b-spectral-labels) `codamd.csv` and `codasp.csv` in `$D/S58B`,
`DominicaCodas.csv` from [S01](../SOURCES.md#s01-dominica-dialogues) in `$D/S01` (dates only), and twelve
[S06 v2](../SOURCES.md#s06-depth-and-posture) sensor files in `$D/S06`:
`sw14_119a/119b`, `sw15_078a/078b/078c`, `sw15_090a/090b`, `sw15_091a/091b`
(`prh10.mat`), `sw16_133aprh10.mat` and `sw16_133bprh13.mat` (12.5 Hz).
The script checks every SHA-256. The Mendeley web links sit behind a browser
check, but the public API returns a direct link:

```sh
api=https://data.mendeley.com/public-api/datasets/msvscjgtfp/files
curl -fsS "$api?folder_id=root&version=2" -o "$D/S06/files.json"
for f in sw14_119aprh10.mat sw14_119bprh10.mat sw15_078aprh10.mat sw15_078bprh10.mat \
         sw15_078cprh10.mat sw15_090aprh10.mat sw15_090bprh10.mat sw15_091aprh10.mat \
         sw15_091bprh10.mat sw16_133aprh10.mat sw16_133bprh13.mat; do
  id=$(python3 -I -c "import json,sys;print(next(x['id'] for x in json.load(open(sys.argv[1])) if x['filename']==sys.argv[2]))" "$D/S06/files.json" "$f")
  url=$(curl -fsS "$api/$id/file_downloaded?version=2" | python3 -I -c "import json,sys;print(json.load(sys.stdin)['url'])")
  curl -fsS "$url" -o "$D/S06/$f"
done
.venv/bin/python -I experiments/vowel_move.py "$D"            # primary, hand labels
.venv/bin/python -I experiments/vowel_move.py "$D" --auto     # automated labels
.venv/bin/python -I experiments/vowel_move.py "$D" --details  # adds every case
.venv/bin/python -I experiments/vowel_move_check.py "$D"      # independent recount
.venv/bin/python -I experiments/vowel_move.py "$D" --rounded  # earlier version (nearest sample)
.venv/bin/python -I experiments/vowel_move_check.py "$D" --rounded
```

Expect five clock offsets (119a/b −1870.161, 078a/c −2466.838, 090a/b
−1449.715, 091a/b −2000.202, 133a/b −109.238 s), 109 flagged role-1 rows,
and **832 candidates = 206 retained + 626 excluded** (304 no clock, 129
cross-view duplicate, 47 no label, 146 off-animal span, 0 sensor gap).
Sensor indexes are the last sample at or before t0 (141 retained cases
would read a later sample under nearest-sample rounding).
Primary date-mean saving −0.020231 m², positive on 2/4 dates, shuffle
p = 0.368, pooled −0.030945 with exchange bootstrap [−0.115130, +0.048415]
over 23 exchanges. Future placebo +0.004688 vs observed −0.013955 on 199
cases. Pre-t0 check −0.136968 (3/4 positive). Dropping 2015-03-31 and refitting
gives +1.836727 (3/3). Secondary +3.559293 deg² (3/4, post hoc p = 0.052).
`--auto`: 191 retained, primary −0.072024 (0/4, p = 0.950), dropping
2015-03-31 gives −3.630392, secondary −11.447506 (1/4, p = 0.978). The
independent recount prints the same per-date errors. The `sw15_078b`
file is checked but contributes no case because its pairs have no clock.

Earlier version (`--rounded`, nearest sample, could read up to one sample
after t0; superseded after review): primary −0.022552 (2/4, p = 0.404),
pooled −0.033669 [−0.117683, +0.044988], placebo +0.005946 vs −0.015173,
pre-t0 −0.150469, drop 2015-03-31 +1.911244, secondary +4.348321 (post hoc
p = 0.048); `--auto` −0.068728 (1/4), drop −4.146014, secondary −7.376923
(p = 0.932).

## Pitch on the same calls

[T-244 follow-up](../theories/failed/pitch-labels.md) · [plan](pitch-labels-plan.md)
· [scorer](pitch_labels.py). Use the same original tables and ten sensors
as the [parent scorer](vowel_move.py). The 078b annotations are needed
but no 078b sensor file is opened. Both 133 files are opened before
selection. Each input is SHA-256 checked. Skip retrieval if already
present. The commands use a shell with curl and a Python 3.12 virtual
environment (tested on 3.12.16).

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S01" "$D/S19A" "$D/S58B" "$D/S06"
raw=https://raw.githubusercontent.com
curl -fsSL "$raw/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv" -o "$D/S01/DominicaCodas.csv"
f=dswp-2014-2016-retagged-maor-2025.csv
curl -fsSL "$raw/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f" -o "$D/S19A/$f"
for f in codamd.csv codasp.csv; do
  curl -fsSL "$raw/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/$f" -o "$D/S58B/$f"
done
api=https://data.mendeley.com/public-api/datasets/msvscjgtfp/files
curl -fsSL "$api?folder_id=root&version=2" -o "$D/S06/files.json"
for f in sw14_119aprh10.mat sw14_119bprh10.mat sw15_078aprh10.mat sw15_078cprh10.mat \
         sw15_090aprh10.mat sw15_090bprh10.mat sw15_091aprh10.mat sw15_091bprh10.mat \
         sw16_133aprh10.mat sw16_133bprh13.mat; do
  id=$(python -I -c 'import json,sys; print(next(r["id"] for r in json.load(open(sys.argv[1])) if r["filename"]==sys.argv[2]))' "$D/S06/files.json" "$f")
  url=$(curl -fsSL "$api/$id/file_downloaded?version=2" | python -I -c 'import json,sys; print(json.load(sys.stdin)["url"])')
  curl -fsSL --retry 3 "$url" -o "$D/S06/$f"
done
```

```sh
python -m pip install numpy==2.2.6 scipy==1.15.3
python -I -X utf8 experiments/pitch_labels.py "$D" --details --exhaustive
```

Expect 172 common cases, baseline 170.803335 deg² and savings
−3.470199 (hand) and −10.804921 (auto). The 95 calls marked on B
give −20.752475 and −11.440277. The automatic label helps on 999/999
sampled maximum sets and 0/999 after omitting 2014 and refitting.
`--details` adds row locators, forecasts and squared errors for each
common and linked case. `--exhaustive` adds the post hoc 131,072
resolutions (five positive means, none wins three dates). The fast
refit eliminates the baseline coefficients from the ridge equations
and checks both endpoints and extrema by direct refits. No manual
classification or model files needed. The original T-244 CSV reader
needs `-X utf8` on systems with a different default encoding.

## Moved boundary

[T03](../theories/current/moved-boundary.md) rejoins neighboring rows and scores [W01](../discoveries/closing.md) again. It needs the [S01](../SOURCES.md#s01-dominica-dialogues) and [S05](../SOURCES.md#s05-birth-encounter) CSV files from [Other recordings](#other-recordings) and only the standard library. Tested with Python 3.11.9.

```sh
python3 -I experiments/moved_boundary.py "$D/S01/sperm-whale-dialogues.csv" "$D/S05/Haifa_annotations.csv"
```

The [plan](moved-boundary-plan.md) fixes the 600 ms threshold and the verdict. The script checks both files, stops unless it reproduces the launch scores, then prints each challenge and every flipped row. Expect gains of **+18.33** and **+24.00**, `Score rule alone: SURVIVES` and `Plan verdict: NO VERDICT`, because cutting at the 100 ms gap leaves W01 with 0/74 and 0/84 forecasts. Lines marked post hoc were added after scoring. Add `--details` for every forecast and its peers. The separate implementation from [#167](https://github.com/DenisSergeevitch/whales2human/pull/167) is under [Moved-boundary replay (T03)](#moved-boundary-replay-t03).

## Offbeat clicks

[T-186](../theories/failed/offbeat.md) uses the
[S19A retagged CSV](../SOURCES.md#s19a-retagged-deployment) and eight
[S06 v2](../SOURCES.md#s06-depth-and-posture) files from
[Jacobs et al.](https://data.mendeley.com/datasets/msvscjgtfp/2).
Keep the original names under `$D/S06`. Download
`sw14_106aprh10.mat`, `sw14_114bprh10.mat`, `sw14_119bprh10.mat`,
`sw15_061bprh10.mat`, `sw15_078aprh10.mat`, `sw15_085aprh10.mat`,
`sw15_090bprh10.mat` and, for transfer, [`sw16_103aprh10.mat`](https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/7afdebfe-4510-4aac-b3ce-c891c653445e/file_downloaded).
[The scorer](offbeat.py) checks SHA-256 against [inputs.sha256](inputs.sha256)
and the S19A and 103a hashes in the script. Tested with Python 3.14.6.

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S06"
curl -fLsS 'https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv' -o "$D/dswp-2014-2016-retagged-maor-2025.csv"
python3 -m venv "$D/offbeat-env"
P="$D/offbeat-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -I experiments/offbeat.py "$D" --details > "$D/development.txt"
"$P" -I experiments/offbeat.py "$D" --transfer --details > "$D/transfer.txt"
```

The [plan](offbeat-plan.md) fixes the windows and tests. Expect **209/433**
wins, mean absolute error 1336.9104 to 1336.5087 ms across dates. For
103a alone expect **20/35**, 1235.0334 to 1226.5176 ms. The two
`matched rotation` lines with 5 wins each give 3.82700 ms saved.
`select` gives prefix dispositions. `case` gives each forecast with
source row (header = 1), sample index (zero-based), times and errors
in ms, pulse screen, disputed history and prior rise flags. `match`
lists the retrospective pairs. No hand selection.

To check the biggest transfer win, use CSV row 3116. Subtract the second
gap from the first and halve it to get −184.9798 ms. In 103a,
`floor(10 * (TsTo + ICI1 + ICI2))` is 36159. The highest three-sample
mean of pitch over indices 36160–36199 is centered at 36161. The
forecast shifts from 3900 to 3715.0202 ms against a target of 200.
For the two largest wins (3116 and 3153) compare pitch at indices
36153 and 82323 respectively with five samples earlier, then repeat
at 36159 and 82329. For the influence checks average the printed
`gain` column after excluding the two rows or each REC in turn.

## Life stage from coda variety

[T-27](../theories/current/role-from-voice.md) follows the [frozen plan](role-from-voice-plan.md). It needs only `DominicaCodas.csv` from [S01](../SOURCES.md#s01-dominica-dialogues).

```sh
python3 -I experiments/role_from_voice.py --codas "$D/S01/DominicaCodas.csv"
```

Expect 5 immature and 9 adult older-era whales, **AUC 0.711**, within-unit shuffle **62/360**, unit-held-out balanced accuracy **0.789**, day-guard AUC 0.778, later-era adults **8/10** under the frozen cutoff 4.337, and **OVERALL VERDICT: INCONCLUSIVE (A inconclusive, day guard pass, B pass)**. The AUC pools all 45 young–adult pairs of the three units, 30 of them cross-unit, and the within-unit shuffle scores that same pooled AUC. It runs in well under a second with the standard library. No role table is written, and the dialogue file is hashed only if `--dialogues` is given.

Add `--followup` for the sections written after the verdict:

- a descriptive pair check added in review, after the outcome was known: pooled **32/45**, same-unit pairs **12/15 = 0.800** (F 7/8, J 1/3, U 4/4), cross-unit 20/30, and 27/360 for the same-unit share under the same within-unit shuffle;
- the exploratory same-unit, same-year comparison (6 above, 4 below, 1 tie);
- the labelled older-era adults with no 2005–2010 codas (Atwood, Lady Oracle);
- the exploratory sensitivity that drops 2014–2016 codas credited to two tag wearers (6052 R20 4.41 → 3.00, later era 9/10).

The output without `--followup` is byte-identical to the scoring run at commit `a1d243d`.

The independent check is a second, separately written implementation of the decisive counts:

```sh
python3 -I experiments/role_from_voice_check.py "$D/S01/DominicaCodas.csv"
```

It prints AUC 0.7111, `within-unit perm 62 / 360`, `pooled MW 240 / 2002`, `LOUO ... BA 0.7889`, `guard AUC 0.7778 5 vs 9`, `c* 4.337` and `B specificity 8 / 10`. Its last line, appended in review, prints the pair split `pooled 32 / 45 | same-unit 12 / 15 ... | cross-unit 20 / 30`. The age labels inside both scripts come from [S27G](../SOURCES.md#s27g-gero-thesis) and [S27K](../SOURCES.md#s27k-konrad-thesis); manual decisions are limited to those labels, fixed in the plan before scoring.

## Clan timing

[T-46](https://github.com/DenisSergeevitch/whales2human/pull/46) scores [W01](../discoveries/closing.md) separately inside each vocal clan of the [Pacific archive](../SOURCES.md#s02-pacific-codas), using the `clan_name` column of the source. The [frozen plan](clan-timing-plan.md) came first. [clan_timing.py](clan_timing.py) imports `opening` from closing.py and copies its trigger and peer search, grouping by clan and date. It needs only the standard library and checks SHA-256 before reading.

```sh
python3 -I experiments/clan_timing.py --pacific "$D/S02/pacific_coda_data.csv" \
    --dominica "$D/S01/DominicaCodas.csv" --by-date experiments/clan-timing-by-date.csv
```

Expect the implementation check to print **354 eligible, 268/285, matched 123/129 vs 105.17** and `PASS`. Then the frozen per-clan score:

| Clan | Matched | Within two | Expected | Dates up / tied / down | Frozen verdict |
| --- | ---: | ---: | ---: | --- | --- |
| PALI | 84 | 84 | 74.00 | 3 / 6 / 0 | holds |
| RI | 18 | 17 | 17.00 | 0 / 4 / 0 | fails |
| SH | 17 | 13 | 5.83 | 4 / 6 / 0 | holds |

The pattern line reads `DIALECT-SPECIFIC`, and the next line flags that the failing RI comparator is near its ceiling (expected per forecast 0.94 > 0.90), so the label is not an established difference between clans; the flag was added in review and changes no count or verdict. The rest of the output gives the dates, the field-effort split, the click counts remaining, the heterogeneity permutation (p = 0.2836 with seed 20261220), the counterexamples, W04 per clan and a labelled post hoc follow-up. [clan-timing-by-date.csv](clan-timing-by-date.csv) holds counts only, with expectations in sixths. Read the [argument](../theories/failed/clan-shared-ending.md) before quoting the verdict.

A checking agent wrote [clan_timing_check.py](clan_timing_check.py) from the frozen plan and the launch rule without reading clan_timing.py. It shares no code with it:

```sh
python3 -I experiments/clan_timing_check.py "$D/S02/pacific_coda_data.csv"
```

It prints the same implementation check, per-clan counts, verdicts, field-effort splits, exact-one counts, post hoc counts, six misses and heterogeneity statistic 4.212. Its random draws differ, so expect permutation p = 0.2835 and an SH bootstrap interval of 1.00 to 14.33 instead of 2.00 to 14.33. Neither enters the verdict. Both scripts expect the S02 table with SHA-256 `96bbf264…` at `$D/S02/`.

## Companion-date intake gate and arrival-gap separation floor

[Plan](companion-intake-plan.md) · [support audit](companion_support.py) · [synthetic power check](companion_power.py) · [arrival-gap floor](arrival_gap_floor.py) · [theory](../theories/current/companion-addressee.md).
Keep external inputs outside the checkout. Download [S01 DominicaCodas.csv](../SOURCES.md#s01-dominica-dialogues) and [S82R Results.xlsx](../SOURCES.md#s82r-recording-identifiers) into `$D/S82R`. Both scripts verify pinned SHA-256 hashes and keep real acoustic form-vs-companion distances strictly blind.

```sh
python3 -I experiments/companion_support.py --self-test
python3 -I experiments/companion_power.py --self-test
python3 -I experiments/arrival_gap_floor.py --self-test
# Full blind support & synthetic power audit (requires openpyxl and numpy):
python3 -I experiments/companion_support.py "$D/S82R"
python3 -I experiments/companion_power.py "$D/S82R"
```

Expect `4,930` historical rows (`3,291` anonymous `IDN=0` + `20` excluded ambiguous/malformed IDs [`14` `6070/6068`, `4` `59871`, `1` `5981/5978`, `1` `59871?`] → `1,619` eligible → `1,617` attributed across `23` whales after dropping `2` exact cross-ID gap duplicates), `709` calls across `26` dates with a same-`REC` co-caller, `297` calls / `4` callers (all Unit F) / `14` dates with within-year changing companion sets, and `0` dates with changed labels under synchronized whole-date blocks. Under synthetic forms (`999` shuffles, `2,000` trials, 30-day drift controlled), expect null pass rates `5.45%` (independent) and `4.55%` (30-day drift), and 1 SD detection rates `52.90%` (100% listing), `35.30%` (70% listing), and `16.45%` (35% listing). The arrival-gap separation floor check reproduces `501.669 m` (`#68` pooled A–D), `205.051 m` (16-choice & 81-choice cycle-slip minimum), `426.426 m` (`F01` Jan 2), `956.95 m/s` single-emitter speed floor, and rejects the `#43` `S06` file 005 fixture (`59.6667 ms > 58.143 ms`).

## Recounting buzz peaks

[T-119, PR #234](../theories/failed/buzz-recount.md) · [Plan](buzz-recount-plan.md)
· [Analysis](buzz_recount.py) · [Tests](test_buzz_recount.py).
Run at the checkout root. Use only [Isojunno and Miller's S101B](../SOURCES.md#s101b-buzz-tables)
Data Sheet 1. Both CSVs are in this ZIP. The scripts check its SHA-256
and use the [previously checked clocks](#buzz-peaks-and-pitch).
No R objects, extra clock files or manual alignment needed. The commands
use Python 3.12 or newer (tested on 3.14.6). For Python 3.11, substitute
`numpy==2.3.5` below. That version reproduced the scores on 3.11.18.

```sh
D="$(mktemp -d)"
curl -fLsS --retry 2 'https://public-pages-files-2025.frontiersin.org/articles/417124/file/Data_Sheet_1.ZIP/417124_supplementary-materials_datasheets_1_zip/1' -o "$D/buzz.zip"
python3 -m venv "$D/env"
P="$D/env/bin/python"
test -x "$P" || P="$D/env/Scripts/python.exe"
"$P" -m pip install numpy==2.5.5
"$P" -I experiments/test_buzz_recount.py
"$P" -I experiments/buzz_peaks.py "$D/buzz.zip" --test
"$P" -I experiments/buzz_recount.py "$D/buzz.zip" --details > "$D/recount.txt"
```

Omit `--details` for summaries or use `--audit-only` to stop before
fitting. Expect four tests, 1,100 paired-tag checks, 1,960 separate
checks and 3,060 matches to the start-of-decline rule. In `check`,
the first number is a summary row and the two after the ID are bin
rows, header counted. For `sw17_182a_59` expect 2520, 72264–72274,
two reported peaks, zero interior peaks and two falls. `omit` gives
measurement exclusions. `skip` gives the parent forecast exclusions.

The parent scores 202. Look under `counts AP maximum original cases 201`
for the primary recount. A is the other whale, P the recipient's
preceding buzz. `case` follows [#119's format](#buzz-peaks-and-pitch).
The `test` row gives cases, distinct A, repeat, history, context and
augmented errors, gain, wins and losses. Expect 201, 87, .02442202,
.01642718, .01677573, .01653491, +.00024082, 109 and 92. `cap`
caps each earlier maximum at the highest full-bin rate. `full` always
uses the highest full-bin rate.

For an independent check, Codex scanned the original CSVs separately
with integer nanoseconds, counted changes in the signs of successive
rate differences, assigned donors with a forward scan on UTC times
and solved the ridge fits by augmented least squares. All paired audit
rows and all forecast triples agreed. Across the parent and sensitivity
runs the largest discrepancy in printed predictions or squared errors
was below 10⁻¹². The separate calculation also found 266/999 rotations
as favorable. The commands above replay the published implementation.

## Next buzz opening

[T-280 result and counterexamples](../theories/failed/buzz-opening.md) ·
[Plan](buzz-opening-plan.md) · [Additional checks](buzz-opening-checks.md).
Run from the checkout with Python 3.11+ and NumPy. Tested with Python
3.13.13 and NumPy 2.4.6. Use a fresh directory outside the clone for
[Isojunno and Miller's Data Sheet 1](../SOURCES.md#s101b-buzz-tables)
and the printed case table. Both programs verify the ZIP checksum and
read only the two CSV members. The [T-119 clock correction](../theories/failed/buzz-peaks.md)
is built in. No manual labels, R objects or other downloads are needed.

```sh
D="$(mktemp -d)"
curl -fLsS --retry 2 'https://public-pages-files-2025.frontiersin.org/articles/417124/file/Data_Sheet_1.ZIP/417124_supplementary-materials_datasheets_1_zip/1' -o "$D/buzz.zip"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.4.6
"$P" -I experiments/buzz_opening.py "$D/buzz.zip"
"$P" -I experiments/buzz_opening.py "$D/buzz.zip" --test --details > "$D/cases.txt"
"$P" -I experiments/buzz_opening_check.py "$D/buzz.zip" "$D/cases.txt"
```

Expect 291 training targets. In `cases.txt`, rows `182/0` and `186/0`
give 78 and 133 targets, context → cue error 253.64766135 → 237.52028850
and 84.89635408 → 84.34270458 Hz². Row `both/0` averages dates equally.
Expect 593/999 rotations at least as good. Omit `--details` for the
summary alone. Each `case` lists the previous B buzz P, the selected A,
the next B, corresponding bin rows (header is row one), lead and wait
in seconds, target and predictions in Hz, and both squared errors.
Each `skip` gives the first failed condition for a P. The checker
rebuilds 502 triples and the three date summaries independently.
Its final sensitivity check excludes any bin ending after its mark.

## Quarter-step forecast

For [T02, PR #8](../theories/failed/quarter-step.md) use the [S01 download above](#start-with-one-file), Python 3.11+ and the standard library. The [plan and follow-ups](quarter-step-plan.md) distinguish the original forecast from the hindsight bound.

```sh
python3 -I experiments/quarter_step.py "$D/S01/sperm-whale-dialogues.csv" --cases
```

Expect 966 wearer starts, 284 candidate triples and **282 scored** after two disputed cases. Equal-date mean absolute errors in ms are **24.5725** repeating the wearer, **28.5775** with local tempo and **34.4724** after adjusting toward the incoming voice. The primary row shows pooled errors, then pooled and equal-date gains. Positive gain favors the incoming cue.

Omit `--cases` for summaries. Otherwise the final table lists S01 row numbers (header = 1) for the prior wearer, incoming and next wearer calls. For all 178 misses select disputed = 0 and gain_ms < 0. This reproduces the annotation analysis without manual edits. It cannot verify the original acoustic assignments.

## Recipient roll

[T-31](../theories/failed/recipient-roll.md) tests the [frozen forecast](roll-plan.md) and [subsequent checks](roll-checks.md). Use the S01 download in [Start with one file](#start-with-one-file). From [Jacobs et al., S06 v2](https://doi.org/10.17632/msvscjgtfp.2) place eleven `prh10.mat` files in `$D/S06` outside the clone. Use `sw14_` with 106a, 106b, 114b, 119a and 119b, and `sw15_` with 061b, 078a, 078c, 085a, 090a and 090b. The script verifies [SHA-256](inputs.sha256) for these files and the S01 CSV. There are no manual scores or downloads by the script.

Tested with Python 3.12.16 on Linux. From the checkout root with `D` set as above, run

```sh
python3.12 -m venv "$D/roll-env"
"$D/roll-env/bin/python" -m pip install numpy==2.4.6 scipy==1.15.3
"$D/roll-env/bin/python" -I experiments/roll.py "$D" --details > "$D/roll.txt"
grep -E ' Brier |^Rotations|^Linked slow' "$D/roll.txt"
awk '$1=="primary" && $2~/^20/ && ($14 || $15)' "$D/roll.txt"
```

Expect 161 events in 337 primary windows, Brier **0.26790422 → 0.27296312**, rotation tail 813/999, eight linked slow openings and zero fast. The last command prints every primary classification error. Detail fields are set, date, tag, S01 row (header = 1), slow flag, prior five-second roll change, change since click one, next five-second change (degrees), event, two probabilities, two squared errors and two miss flags at ≥0.5. Each pair lists history first. The replay also prints exclusions, per-date scores, row pairs, pre-onset changes, frequency forecasts and training cell sizes (prior change below 10° then ≥10°, fast then slow in each).

- Use local `Whale=2` and the first five arrivals from `TsTo` and cumulative intervals. Reject any other row's mark already observed within 10 ms inclusive of one of them. Count role 1 and remaining starts separately in the ten seconds preceding click one. The primary activity predictors count annotations. The clean check excludes histories with disputed wearer credits.
- Assume the [W02](#dive-forecasts) 10 Hz clock, positioning each arrival at sample `floor(10 × seconds)` from zero. Use trailing five-sample means of depth and pitch, and the argument of mean unit vectors for roll. Require absolute smoothed pitch <45° throughout the preceding five seconds including both endpoints. Apply coverage, release and spacing rules in the plan. The settled and future pitch checks subset retained forecasts. Alternate, offset and separation checks reselect.
- Fit ridge by weighted least squares with training-weighted centering and scaling. Keep the intercept free. Average squared errors within each held-out date before averaging dates. Rotate labels in order within 300 s blocks indexed by fifth arrival, including zero shifts. Use NumPy `default_rng(0)` and draw once per mixed block in date and time order for each of 999 draws.
- For a spot check on S01 row 3430 use `sw14_119aprh10.mat`. Compute circular means of roll in radians over zero-based samples 29359–29363 and 29409–29413 inclusive. The absolute wrapped difference is 14.954141°.
- A separate local calculation using rational click times, time buckets, trigonometric arc differences and augmented least squares matched all selected rows, events, probabilities and errors at printed precision for all nine ridge runs. A separate pair search using integer nanoseconds recovered all eight links and the one disputed history. Direct training counts reproduced the frequency scores. These checks use the same observations. The included replay computes the results from the original files.

## Birth listeners

[Plan](birth-listeners-plan.md) · [onset count](birth_onsets.py) · [open question](../theories/current/birth-listeners.md).
T-64 has no scorer yet. The birth audio cannot be placed on the drone clock.
Only the onset count can be repeated. Put the [S05](../SOURCES.md#s05-birth-encounter)
CSV under `$D/S05`. Python 3 standard library only. The script checks the SHA-256.

```sh
python3 -I experiments/birth_onsets.py "$D/S05/Haifa_annotations.csv"
```

Expect **5,731 codas in 17 recordings, 119 onsets, 44 in `CETI23-277` … `283`**.
The [revised rule](birth-listeners-plan.md#revision-after-review-2026-12-20-before-any-scoring)
needs a previous annotated coda in the same recording. The 44 count files that
approximately overlap the video; they are not aligned cases while the file that
starts at 15:29 (Table S1, 276 min after 10:53, versus about 261 min in Fig. 6) is unresolved. The frozen rule
also counted file-start marks and gives 121 and 45. Only `CETI23-278` and
`CETI23-288` differ. The output gives per-recording counts only.

## Opening changes

For [T-73](../theories/failed/opening-instability.md), use the unchanged
[S01 dialogue CSV](../SOURCES.md#s01-dominica-dialogues) from
[Start with one file](#start-with-one-file). Python 3.11+ standard library
only, checked with Python 3.13.14. No manual annotation steps.

```sh
python3 -I experiments/instability.py "$D/S01/sperm-whale-dialogues.csv" --cases
```

Expect 89 forecasts, 1/6 changes after a flag vs 10/83 otherwise.
Equal-date gain +0.000371 missed the [planned minimum](instability-plan.md)
of +0.005. Shifted gain was −0.000204. The post hoc overlap check left 79
forecasts with a gain of −0.001030.
Omit `--cases` for summaries only. Case rows start with REC then five CSV
line numbers including the header in the count. The two miss columns use
0.5 for the baseline and updated forecasts. A suspect match compares
openings across roles. Overlap uses the end of the triggering call.

## Entry phase

[T-105](../theories/current/entry-phase.md) uses Python 3.11+ and the unchanged
[S01](../SOURCES.md#s01-dominica-dialogues) file from [Start with one file](#start-with-one-file).
For the four transfer dates use the [S04](../SOURCES.md#s04-may-recordings)
launch worksheets listed above for sw140b and sw143a (all 23, including
the ones the script excludes), [S05](../SOURCES.md#s05-birth-encounter)
and the [S19A](../SOURCES.md#s19a-retagged-deployment) CSV.
Only sw103a (12 April 2016) enters from S19A.
Keep the inputs outside the checkout. Use the environment with xlrd 2.0.2
from [Dive forecasts](#dive-forecasts) for transfer.

```sh
python3 -I experiments/entry_phase.py "$D/S01/sperm-whale-dialogues.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/retagged.csv"
.venv/bin/python -I experiments/entry_phase.py "$D/S01/sperm-whale-dialogues.csv" --cases --transfer "$D/retagged.csv" "$D/S04" "$D/S05/Haifa_annotations.csv"
```

Expect 40 development returns (+0.034225 bits vs +0.090187 at 0.8P)
and 35 transfer returns (−0.166185 bits). Case lines show group, prior
B, A and next B source rows (header = 1), period and delay in ms, two
densities per ms, gain in bits, potential copy and third-click accuracy.
A negative gain is a miss. No manual reassignment. Tested on Python 3.13.14.

## Buzz pauses

[T-153](../theories/failed/buzz-pause.md) uses
[Isojunno and Miller](../SOURCES.md#s101b-buzz-tables), Data Sheet 1.
Use the recording starts from [S148M](../SOURCES.md#s148m-norwegian-minute-records).
The [plan](buzz-pause-plan.md#clock-correction-after-review-2026-12-21)
records the changes to [Teloni et al.](../SOURCES.md#s95t-norway-deployment-clocks)
and [Lam et al.](../SOURCES.md#s101t-paired-tag-times) attachment times.
The script includes the corrected values. To verify the seven starts,
run the [T-119 clock check](#buzz-peaks-and-pitch) through the
`buzz_clock_check.py` command. No manual matching is needed.
Use a new external directory
from the repository root. Tested with Python 3.14.7 and NumPy 2.5.5.

```sh
D="$(mktemp -d)"
curl -fLsS 'https://public-pages-files-2025.frontiersin.org/articles/417124/file/Data_Sheet_1.ZIP/417124_supplementary-materials_datasheets_1_zip/1' -o "$D/feed.zip"
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install numpy==2.5.5
"$D/env/bin/python" -I experiments/buzz_pause.py "$D/feed.zip" --details
"$D/env/bin/python" -I experiments/buzz_pause.py "$D/feed.zip" --test --details
```

[buzz_pause.py](buzz_pause.py) checks the ZIP hash and reads only
the buzz CSV. The first run fits on 199. The second repeats that fit
and scores 182 and 186. At zero clock shift expect 251, 50 and 72 cases.
Context minus updated Brier error is −.00412847, −.01125835 and
+.01819654. Rotation counts are 121/143 and 139/240. The fixed increase
gives .47356672 and .51195704 on the test dates. At .50 neither
date changes any decisions. Check that `sw17_182a_31` uses
`sw17_182b_28` and `sw17_182a_32` uses `sw17_182b_29`. H uses B history,
C adds context and F adds A's rate change. Each `case` line gives
the four source keys, change sign, short pause flag, H, C, F and the
two squared errors. Each `skip` gives the first reason for exclusion.
Omit `--details` for totals only. No raw audio check is possible from
this file.

## Contributions

When reporting a discrepancy, give the source release, command, environment, observed value and comparison. Include the failing case in your PR. Preserve the public launch result when proposing a correction and link the two records in [LOG.md](../LOG.md).

## Opening gap change

Use the unchanged S01 file from [Start with one file](#start-with-one-file).

```sh
python3 -I experiments/gap_change.py "$D/S01/sperm-whale-dialogues.csv"
```

Expect 56 and 15 triples, then 42 and 13 with a 200 ms buffer.
[Report and controls](../theories/failed/gap-change.md) | [Frozen plan](gap-change.md)

For the separate five-date check use the same file.

```sh
python3 -I experiments/gap_change.py "$D/S01/sperm-whale-dialogues.csv" --multi
```

Expect no scorable dates under the two-wearer requirement. Excluding
all cross-tag matches leaves 24 triples (20 with the buffer). Equal-date
errors for repeat and halfway are 13.745 and 18.344 ms before the buffer.

## Hawaii pace

[Plan](hawaii-pace-plan.md) and [report](../theories/current/hawaii-pace.md).
Use Python 3.11+ (tested 3.14.7), NumPy 2.4.6 and SoundFile 0.14.0
(libsndfile 1.2.2). In Bash, with these dependencies installed, download
the six [NOAA S08](../SOURCES.md#s08-hawaiian-array) files outside the clone.

```bash
D="$HOME/whales2human-inputs/S08"
mkdir -p "$D"
while read -r digest file; do
  curl -fLsS "https://storage.googleapis.com/noaa-pifsc-bioacoustic/${file%%_*}_FLAC/$file" -o "$D/$file" || exit 1
done < experiments/hawaii-pace.sha256
python3 experiments/hawaii_pace.py "$D"
```

The script checks SHA-256, prints the full-rate counterexample audit,
then every forecast and all minute summaries. Each case gives three A
times, three B times and the target in 10 microsecond ticks from file
start, direction order, delay vectors and absolute errors in ms (B mean,
toward A, last B, rotated). Expect 1,264 October cases and 356 buffered,
zero in July. No manual labeling. To check metadata separately, use the
UTC intervals and sheets listed in S08.

## Buzz and depth

[Plan](buzz-depth-plan.md) · [Report](../theories/failed/buzz-depth.md) ·
[S23](../SOURCES.md#s23-norway-sonar-states) · [S95T](../SOURCES.md#s95t-norway-deployment-clocks).
Python standard library only. No manual assignments.

```sh
D="$HOME/whales2human-inputs/S23"
mkdir -p "$D"
curl -fLsS https://zenodo.org/records/5014421/files/spermwhale_sonar_state_series.csv -o "$D/spermwhale_sonar_state_series.csv"
python3 -I experiments/buzz_depth.py "$D/spermwhale_sonar_state_series.csv"
```

Expect 211 informative minutes with mean absolute errors of 40.5349 m
(shared) and 43.3892 m (cue). Cases print all single positives, including
low contrast. CSV row numbers count the header. Positive index 0 or 1
selects the other tags in alphabetical order. Hour 24 is midnight on the Table 1 scale.
Shifts are seconds added to the other clocks. Contrast and errors are in
metres. Positive gain favors the buzz adjustment.

For the [hour check](../theories/failed/buzz-depth.md#hour-labels), append --minus-two-hours
to the buzz_depth.py command. Only hour labels should change.

## Which next start

[Target clock](../theories/failed/target-clock.md) · [plan](target-clock-plan.md).
Use Python 3.11+ and the original linked files outside the clone.
The [manifest](lead-runs/inputs.tsv) gives direct download URLs and hashes.
Use the [Sharma et al. dialogue CSV](../SOURCES.md#s01-dominica-dialogues)
and [Assayag et al. retagged CSV](../SOURCES.md#s19a-retagged-deployment)
in full. The filenames below are local aliases. For May put the
23 sw140b and sw143a XLS files from [Gubnitsky et al.](../SOURCES.md#s04-may-recordings)
listed in [inputs.sha256](inputs.sha256) directly under `$D/S04`.

```sh
python3 -I experiments/target_clock.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/sw103a.csv"
# For the May extension, in an isolated environment
python3 -m pip install xlrd==2.0.2
python3 -I experiments/target_clock.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/sw103a.csv" --may "$D/S04" --rows
```

Expect 20 starts passed at both clocks, four only at A5 and four only
at 500 ms. Development losses .196864 and .180396, May 20 .175509 and
.187621. The last section rebuilds the development views from S19A.
No hand selections after the plan. Each row line gives view, recording,
anchor, entrant, target (header is row 1), fifth span, B lag in seconds,
first B strictly after A5 within the window (0 if absent), near-mark
flag, two history indicators, forecasts, target status at A5 and
(early, history loss, updated loss) or abstention at one second.
Guarded rows follow the main analysis. The alternate check retains
incomplete starts but omits their gaps from its mark totals.

Independent check for #270: instead of searching forward from A,
take consecutive focal starts in each REC. Use only the first
intervening row. Compare the next focal start with its first and fifth
clicks. A separate local recount with integer times and rational cell
probabilities matched 182 triples, 138 after the mark guard, and all
133 unguarded probabilities. The first check at 12 decimal places
truncated a May timestamp (sw140b_Coda_12, rows 4/7/6). Preserving
22 places removed the representation discrepancy. This checks the
same tables, not a replication. The published script uses Decimal.

## Buzz duration

[T-123](../theories/failed/duration.md) requires the original
[S101B Data Sheet 1 ZIP](../SOURCES.md#s101b-buzz-tables).
Save it as "$D/feed1.zip" outside the checkout. The
[S101T](../SOURCES.md#s101t-paired-tag-times) UTC times are transcribed
in the script. No manual pairing, extraction or extra packages.

```sh
python3 -I experiments/duration.py "$D/feed1.zip"
```

Each case gives older B, last B, A, target B IDs then absolute errors
in seconds for history, actual cue and average rotation. Near summaries
should give 6 and 5 targets with cue errors 2.62708 and 12.87000 s.
Guard repeats a subset. A singleton has no rotation (nan).

### Duration transfer

Use the same ZIP. [S95T](../SOURCES.md#s95t-norway-deployment-clocks)
starts and conservative overlap are built in. The last error column
uses the mean of the other durations in the ordered pair and subset.

```sh
python3 -I experiments/duration_transfer.py "$D/feed1.zip"
python3 -I experiments/duration_transfer.py "$D/feed1.zip" --backfill
```

Expect 36 far targets and cue MAE 4.14618 s. The second command
recreates the initial overlapping-cue substitution (37, 4.06824 s).

### Duration and motion

Use the same S101B ZIP with all three duration scripts together.

```sh
python3 -I experiments/duration_motion.py "$D/feed1.zip"
```

Motion rows give older B, last B, A and target B IDs, signed update
before flooring, guard membership and absolute errors for history,
cue and rotations. Expect 14, 25 and 47 targets with cue MAE .492506,
.235175 and .358753 m/s. Subsets reuse the original rotations.

Recording offsets from [S148M](../SOURCES.md#s148m-norwegian-minute-records)
are built in. The recording lead line gives date code, n, number below
30 seconds, number below zero and minimum with cue and target IDs.
For duration.py and duration_motion.py append --attachment for the
original scores or --strict to exclude nominal equality at 30 seconds.
The lead line appears in duration.py. The transfer script is unchanged.

## Timing risk

[T-156](../theories/failed/timing-risk.md) uses the unmodified
[S01 dialogue CSV](../SOURCES.md#s01-dominica-dialogues) outside the checkout.
Run from the repository root with Python 3.11+ and the standard library.

~~~sh
python -I experiments/timing_risk.py /path/to/sperm-whale-dialogues.csv
~~~

The script checks the file hash and reuses the #88 selection. Expect 509
rows with prior, other and target CSV line numbers, indicators, forecast
probabilities, losses and the clarity check. Equal-date loss is 0.167958
at baseline, 0.168675 with the flag and 0.175879 after rotation.
No manual labeling is needed.

## Paired spectra and turns

[T-293 and the individual cases](../theories/current/paired-turns.md) · [Plan and dated Git history](paired-turns-plan.md) · [Analysis](paired_turns.py)

Use the original bytes with the names below. Run outside any optimized Python mode. Tested on Python 3.12.14, NumPy 2.3.5 and SciPy 1.17.0.

- [S01](../SOURCES.md#s01-dominica-dialogues) under `$D/S01` as in [Start with one file](#start-with-one-file).
- [S06](../SOURCES.md#s06-depth-and-posture) under `$D/S06`. Use both `sw14_119{a,b}prh10.mat`, all three `sw15_078{a,b,c}prh10.mat` and both `sw15_090{a,b}prh10.mat`. The script reads [the repository checksums](inputs.sha256).
- Save the [S19A table](../SOURCES.md#s19a-retagged-deployment) as `$D/dswp-2014-2016-retagged-maor-2025.csv`, [S58B](../SOURCES.md#s58b-spectral-labels) as `$D/codasp.csv` and [S293P](../SOURCES.md#s293p-paired-click-spectra) as `$D/clickspec.csv`. Their checksums are in the script.

```sh
python3 -IB experiments/paired_turns.py "$D" "$D/paired-results"
```

**Expected.** Find 40 and 11 unique onset pairs, 37 and 8 verified matches in date order. Of 25 local transitions at 20 ms, none changes forward-axis separation by 30°. Full relative rotation gives 0/2 reversals at ≥30° vs 2/10 at ≤10°. For all same-segment comparisons, expect 12/31 vs 11/26. The three-tag audit gives five candidate starts, zero spectra and a 56.21° turn on 078c.

**Clocks and joins.** Link by `codaNUM2018` to `codanum`. Start with 59/54 and 141/40 rows with spectral records. Of these, 7115 and 7184 have five spectra for six marks. Keep them in the onset search. Neither survives matching. Use local `TsTo`, requiring A minus B within half a second of 1,870 or 1,450 s respectively. The offsets come from earlier alignment, include travel and drift, and disagree with the March attachment fields by an hour. Repeat at each offset displaced ±1 through ±10 s. Retain one-to-one candidates before checking counts and gaps. Check S01 for any other click within 2 ms on either tag. Missing hand labels and uncertain automated labels are unscorable. Read `handv`, `autovbycoda` and `codatype` from S58B. The candidate Figure S10 subset is a manual cross-reference, 8516–8532 with 8610–8626 in sequence (8 clicks, fourteen fives, two sevens). The block has 92 clicks.

**Outputs.** `pairs.csv` records IDs, seconds, largest same-event gap error, closest competing click, labels, signs and median differences for half-open bands in kHz. `transitions.csv` includes all adjacent matches plus any additional nearest same-type neighbors within 120 s. `within.csv` compares all same-type, same-segment events up to 120 s. Filter on `local` and `same_type` for the primary series, and on `gap_ms` ≤20 for rhythm in both files. Use the larger elapsed time on the two clocks. Counts print as raw reversals / those clearing 100 Hz / those clearing 234.375 Hz / opportunities. The margin is the smaller absolute difference.

**Motion.** Assume sensor sample zero at local zero. Use the five 10 Hz samples strictly before each onset. Normalize the mean forward vector from heading and pitch in radians. `change` measures absolute change in the angle between the two forward vectors. Check each vector against the wearer-frame accelerometer and magnetometer. For `rotation`, use those sensors to build local frames, average the five matrices and take the closest proper rotation by singular value decomposition. Compare B in A's frame across starts using the rotation angle from the matrix trace. Repeat 30 s earlier and with shifts of −2 to +2 s by 0.1 s per tag, independently but fixed across the two starts (1,681 combinations). Require complete finite windows. The 21 unusable ticks on 078b are outside the scored windows.

**Three tags.** `trio.csv` revisits five previously identified S01 triples. A 10 ms window over pairwise onset differences gave the densest A/B and B/C clusters. Intersecting on B and taking median differences to C gave 2,466.8866 and 1,242.6157 s. Reuse these offsets and require ≤5 ms spread across all three adjusted starts. Check S19A for corresponding starts or internal clicks within 10 µs. The final start corresponds to click seven in 6389 and 6412. The alignment was chosen on the same recordings. Do not extrapolate it to source localization or use an absent mark to infer silence.

## T-199 Trio choice

Use a Python environment with NumPy, Pillow and pypdf (tested with
Python 3.14, NumPy 2.4.6, Pillow 13.0.0 and pypdf 6.19.0). Store the
[S23 CSV](../SOURCES.md#s23-norway-sonar-states) and
[S174G report](../SOURCES.md#s174g-gulf-trio) outside the repository.

```sh
curl -fLsS https://zenodo.org/records/5014421/files/spermwhale_sonar_state_series.csv -o ../norway.csv
curl -fLsS https://www.govinfo.gov/content/pkg/GOVPUB-I-655edc11032789b4b456bbb93b8fd9d6/pdf/GOVPUB-I-655edc11032789b4b456bbb93b8fd9d6.pdf -o ../swss.pdf
python experiments/trio_choice.py ../norway.csv ../swss.pdf --rows
```

The script checks the CSV and raw Im12 hashes. The same JPEG stream
from PDF page 128 can replace the PDF with a .jpg suffix. Use get_data()
on the Im12 XObject without re-encoding it. No manual mark selection.
Read the [plan](trio-choice-plan.md) and [result](../theories/failed/trio-choice.md).

Each row shows source and cue locator, nearer then farther tag and
starting locator, flag, projected and observed closure contrasts and
absolute error saved in metres. Locators are CSV lines including header
or plot minutes after midnight. Summary rows give label (or mark shift
in minutes and prior-motion filter), trials, marked count, mean absolute
errors for motion, update, unconditional update and rotation, then
marked wins and losses. Expect 368 trials in Norway and 378 in the Gulf,
with error rising by 0.162 and 0.857 m. The strict symbol repeat prints
its own Gulf rows.

Append `--audit` for the [rotation check](../theories/failed/trio-choice.md#why-did-actual-timing-beat-the-average-shift).
Cell rows show source, mixed and total groups, trials and marks in mixed
groups, and mean control error minus actual error. Expect 465027 and
201364 combinations at least as good as observed, then 168719 for the
strict Gulf repeat. The three differences in metres give source-only
minus observed, source-only minus grouped, and grouped minus observed.

## T-213 Next marked turn

Use a Python 3.11+ environment with xlrd 2.0.2. Place the 27 unchanged
[S04 launch sheets](#other-recordings) in an external directory D under
S04 with the original filenames. Save the [S19A CSV](../SOURCES.md#s19a-retagged-deployment)
as roles.csv directly under D. The script verifies the files.

```sh
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
python -I experiments/next_turn.py "$D" --rows
```

See [plan](next-turn-plan.md) and [counts](../theories/failed/next-turn.md).
No manual labeling. Each hit gives date, recording, A and B rows (header
counts as one), roles, delay from A end in seconds, first intervening
role or next, first B since onset, bounded window, next from end and
first B from end. Summary lines give codas, anchor-role opportunities,
bounded codas and unique hit targets before any boundary filter, then
observed / mean shifted counts. Expect 107 / 74.705 overall, 44 / 32.430
adjacent by onset and 59 / 42.035 by end. The last lines show ranges
when omitting one date or recording.

## T-308 Rhythm choice

Use the [S01 download above](#start-with-one-file) and Python 3.12.

~~~sh
python3 -I experiments/pace_choice.py "$D/S01/sperm-whale-dialogues.csv"
~~~

The hash check and eligibility come from third_click.py. Expect 509 rows
with prior, cue and target CSV lines, gaps and errors in microseconds,
then date means in milliseconds. Choice error 25.9355 vs opening 23.9113.
No manual decisions. See the [plan](pace-choice-plan.md) and
[negative result](../theories/failed/pace-choice.md).

## Vertical pace

[T-227 report](../theories/failed/vertical-pace.md) · [plan](vertical-pace-plan.md) ·
[post hoc checks](vertical-pace-checks.md) · [script](vertical_pace.py)

Use the [vertical gap](#vertical-gap) setup from the repository root.
Keep the same external directory with the [S01 CSV](#start-with-one-file),
all twelve [S06 files](#dive-forecasts) from Jacobs et al. v2 and the
[S19A table](../SOURCES.md#s19a-retagged-deployment) at
`Assayag/roles.csv`. Acquire the MAT files manually. No manual scoring.
[convergence.py](convergence.py) verifies checksums and selects links.
Tested with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0.

```sh
D="$HOME/whales2human-inputs"
"$D/gap-env/bin/python" -I experiments/vertical_pace.py "$D" --details
```

Expect 53 pairs, 15 fast. Equal-date absolute errors in metres are
0.28118601 (continue), 0.44194117 (damp) and 0.28250330 (cue).
Of 240 distinct rotations, 234 did at least as well. Details give
S01 A/B line numbers (header 1), fast and clean flags, changes u
and v, actual future depth and six forecasts in metres. Positive
changes mean deeper. Clean excludes other marked series during the
two seconds on either tag. The earlier control shifts the observation
and target windows together and keeps the original fast labels.

## T-236 Mid-buzz

Download [S101B Data Sheet 1](../SOURCES.md#s101b-buzz-tables)
outside the repository as sheet.zip. Python 3.11+ standard library.

```sh
python -I experiments/mid_buzz.py ../sheet.zip --rows
```

See [plan](mid-buzz-plan.md) and [results](../theories/failed/mid-buzz.md).
No manual decisions. Case lines give B and A buzz IDs, A endpoint,
B endpoint and B follow-up ltab IDs, lead in milliseconds, A rise,
B rise, prior slowing, past and future absolute depth changes and
error saved in metres. Date labels are deployment day, minimum lead
and A clock shift in milliseconds. Summaries give cases, unique donors,
A rises, prior slowdowns and MAE for repeat, B alone, B plus A,
unconditional extra reduction and rotated A. Expect 33, 8 and 15
primary trials with increased error on all three dates. The best
in-sample multiplier is 1, .935 and 1 respectively.

## One more mark

[T02 and endings](../theories/failed/next-click-mark.md) · [Plan](next-click-mark-plan.md) · [#242](https://github.com/DenisSergeevitch/whales2human/pull/242).

Use Python 3.11+ and an external directory D. Follow [Start with one file](#start-with-one-file) for S01/sperm-whale-dialogues.csv and [Other recordings](#other-recordings) for the 27 original S04/*.xls files. Use a directory containing just those 27 sheets for S04. The only additional file is the [S19A table](../SOURCES.md#s19a-retagged-deployment). From the repository root, with D set to an absolute path, run

```sh
mkdir -p "$D/S19A" "$D/mark-out"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/retag.csv"
python3 -m venv "$D/mark-env"
P="$D/mark-env/bin/python"
O="$D/mark-out"
"$P" -m pip install xlrd==2.0.2
"$P" -I experiments/mark_tests.py
"$P" -I experiments/mark_prefix.py
"$P" -I experiments/next_click_mark.py "$D" --cases > "$O/main.tsv" 2> "$O/summary.txt"
"$P" -I experiments/mark_recount.py "$D" > "$O/recount.tsv" 2> "$O/recount.txt"
"$P" -I experiments/mark_verify.py "$O/main.tsv" "$O/recount.tsv"
"$P" -I experiments/next_click_mark.py "$D" --pairs > "$O/pairs.txt" 2> "$O/pairs-log.txt"
```

Both calculators check input fingerprints. Expect three synthetic tests and the prefix checks to pass. Expect 360 decisions with 185 continuations, probability differences below 1e-7, and 37/37 matching endpoints. In summary.txt the two changes and gains are phase then pace. On S01 expect 296 decisions with history Brier .052710, phase .053684 and pace .050554. The log includes sheet exclusions, counts of failed positions, all dated scores, reversals, refits and controls. In pairs.txt cue1 is phase and cue2 is pace.

Join the two headerless tables by excerpt and B row. Fields are excerpt, B row, k, A row, A click index, continued (1 if yes), phase sign, pace sign, then probabilities from position, history, phase and pace, then clean prefix (1 if yes). Rows include the header and click indices start at one. For an optional historical check, append the cases TSV from the [#231 replay](https://github.com/weals-theater/whales2human/blob/111a49ee840b5cb2b0aebac48421f835f0f44fe0/experiments/README.md#one-click-inside-a-completed-gap) as a third argument to mark_verify.py. The main replay has no dependency on that branch.

## T-246 Buzz endings

Download [S101B Data Sheet 1](../SOURCES.md#s101b-buzz-tables) as
sheet.zip outside the repository. Use Python 3.11+ standard library.

```sh
python -I experiments/buzz_ends.py ../sheet.zip --rows
```

[Plan](buzz-ends-plan.md) and [interpretation](../theories/current/buzz-ends.md).
No manual labelling. Times rounded to milliseconds. Each row gives
B and A mark IDs, B age in seconds, whether A was at least five
seconds old five seconds earlier, A ending flag, B ending outcome,
prior rate decline and depth band. Discordant lines give positive
and negative B/A pairs, age and positive-case outcome. Score columns
are matched positive and negative counts, weighted fractions ending
in each and their difference. Expect 7/14, 1/3 and 4/13 with
differences .17435897, 0 and .04210526. Drop lines count estimable
and total deletions then give extrema. Clock lines show tag, number
of estimable shifts, extrema and nearest negative settings in ms.

## Movement input check

[Recipient turns](#recipient-turns) and [Pitch motion](#pitch-motion) both
use the 103a sensor on 12 April 2016. They store the same retagged table
under two names. The [three paths](motion-transfer.sha256) keep their
original SHA-256 hashes when the shared list changes. Where both lists
name a file, the hashes must agree.

We tested the original two proposed deletions in [#418](https://github.com/DenisSergeevitch/whales2human/pull/418)
against `9fd51e07`. The turn follow-up stopped at `retag.csv` and
the pitch transfer at `S06/sw16_103aprh10.mat`. The later [revision
`c549e468`](https://github.com/DenisSergeevitch/whales2human/pull/418/commits/c549e468184b74ba2d2b64e739136f2c2fe925a4)
removes seven shared rows, leaving 44. It uses the same three hashes
and both reader files as #438 at `d0fb4b43`. The four other rows
are already covered by [the vowel study](vowel_move.py).

The check below builds two temporary lists that differ by exactly
the three movement rows, even when the checkout already omits them.
Use a fresh **D** with the two tables, both local names of the retagged
table and the sensor files for both studies. Set **P** to a Python
interpreter with NumPy and SciPy. Run from the repository root.

```sh
(
  set -eu
  tmp=$(mktemp -d)
  trap 'rm -rf -- "$tmp"' EXIT
  cp experiments/recipient_turn.py experiments/three_click_pitch.py "$tmp/"
  cp experiments/motion-transfer.sha256 "$tmp/"
  awk 'NR==FNR {pin[$2]=$1; next}
       $2 in pin {if (pin[$2]!=$1) exit 1; next}
       {print}' "$tmp/motion-transfer.sha256" experiments/inputs.sha256 > "$tmp/reduced.sha256"
  cat "$tmp/reduced.sha256" "$tmp/motion-transfer.sha256" > "$tmp/shared.sha256"
  for pass in shared reduced; do
    cp "$tmp/$pass.sha256" "$tmp/inputs.sha256"
    "$P" -I "$tmp/recipient_turn.py" "$D" --followup --details > "$tmp/$pass.turn"
    "$P" -I "$tmp/three_click_pitch.py" "$D" --transfer --events > "$tmp/$pass.pitch"
  done
  cmp "$tmp/shared.turn" "$tmp/reduced.turn"
  cmp "$tmp/shared.pitch" "$tmp/reduced.pitch"
)
```

Both comparisons should be silent. The 21 turn forecasts give mean
absolute errors of 5.426264° and 6.059135°. The 26 pitch forecasts give
mean squared errors of 0.13595929 and 0.13950681. Both use the same
2016 deployment. This check adds no independent encounter.

## Pitch motion

[Result and misses](../theories/failed/three-click-pitch.md) · [Plan and decisions](three-click-pitch-plan.md) · [Scorer](three_click_pitch.py)

From the repository root with Python 3.12, curl and unzip. The two tables are [SP1](../SOURCES.md#sp1-retagged-openings) and [S01](../SOURCES.md#s01-dominica-dialogues). Use the eight [S06 v2](../SOURCES.md#s06-depth-and-posture) files listed below. Download them individually from [Mendeley](https://data.mendeley.com/datasets/msvscjgtfp/2) or use the archive commands (3.03 GB before extraction). The script checks [SHA-256](inputs.sha256) before parsing. No hand editing needed.

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S01" "$D/S06" "$D/retagged"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/retagged/dswp-2014-2016-retagged-maor-2025.csv"

# Skip the archive and loop if you already have the eight tag files.
curl -fLsS https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2 -o "$D/jacobs.zip"
for tag in 14_106a 14_114b 14_119a 15_061b 15_078a 15_085a 15_090a 16_103a; do
    unzip -jn "$D/jacobs.zip" "*/sw${tag}prh10.mat" -d "$D/S06"
done

python3.12 -m venv "$D/pitch-env"
P="$D/pitch-env/bin/python"
"$P" -m pip install numpy==2.3.5 scipy==1.17.0
"$P" -I experiments/three_click_pitch.py "$D" --events
"$P" -I experiments/three_click_pitch.py "$D" --transfer --events
```

Expect **342 forecasts** with history MSE 0.12088648 and tempo MSE 0.12162882, then **26** with 0.13595929 and 0.13950681. Tested with Python 3.12.14. Omit `--events` for summaries. Each detail row gives the SP1 line (header = 1), issue tick in tenths of a second, tempo, attribution checks, observed motion, three predictions and both squared errors. A positive `partner_row` points to the second tag. S01 is unavailable for 103a. For 103a the S01 and second-tag flags default to zero because those checks are unavailable. `NA` in the pulse check indicates insufficient history or measurements.

### What gets scored

On one recorder per date, require non-focal, IDN zero, local role >1, two gaps of 20–600 ms and a span ≤1 s. Use only reported intervals for competing clicks, from 100 ms before onset through issue inclusive. Require 31 s of prior and 10 s of subsequent finite sensor coverage, respecting the [W02 release limits](dive.py) and dropping the last minute of each file. Take the earliest eligible decision, then wait at least ten seconds. These are counts of annotations excluded in sequence. The last two columns give date-specific mean squared errors.

| Date · tag | Starts | Role | Gaps | Competing | Coverage | Spacing | Scored | History | + tempo |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 · 106a | 105 | 50 | 2 | 28 | 15 | 5 | 5 | .127503 | .126077 |
| 2014-04-24 · 114b | 50 | 28 | 0 | 10 | 0 | 6 | 6 | .102132 | .105402 |
| 2014-04-29 · 119a | 95 | 59 | 0 | 6 | 0 | 17 | 13 | .059706 | .060402 |
| 2015-03-02 · 061b | 1,270 | 407 | 15 | 435 | 0 | 220 | 193 | .189309 | .189236 |
| 2015-03-19 · 078a | 182 | 70 | 2 | 54 | 0 | 31 | 25 | .125293 | .126297 |
| 2015-03-26 · 085a | 427 | 199 | 2 | 154 | 0 | 29 | 43 | .121980 | .122675 |
| 2015-03-31 · 090a | 333 | 142 | 0 | 92 | 0 | 42 | 57 | .120283 | .121312 |
| **Development** | **2,462** | **955** | **21** | **779** | **15** | **350** | **342** | **.120886** | **.121629** |
| 2016-04-12 · 103a | 134 | 47 | 11 | 27 | 0 | 23 | 26 | .135959 | .139507 |

There are 65 and 7 distinct SP1 recording labels. Labels can be truncated and several excerpts may belong to one encounter. Keep each date intact. Hold out 078a and 085a together (same wearer). Do not use the [six spent dates](#which-recordings-count). The separate 103a date has now been scored for this prediction.

### Measurement and checks

- Issue at tick `ceil(10 × TsTo) + 10`. For the next 100 pitch samples subtract a fitted straight line. With an unnormalized Fourier transform, sum the squared magnitudes at bins 2–4, double, take the square root and divide by 100. Score `ln(1 + RMS in degrees)`. The comparison windows end at issue and 100 ticks earlier. Movement at issue can include the first second since the sound began. The placebo ends its outcome strictly before click one.
- [History features and fit](three-click-pitch-plan.md#compare-the-same-forecasts) include pressure, recent motion and counts of marked starts. Add only `−log₂(first-to-third seconds)`. All scaling and fitting use training dates. No future movement, final coda length or pair label enters the forecasts. Source assignments are retrospective. Filtering in the supplied tag files may blur exact boundaries.
- Cyclic orders are drawn independently inside stretches with at most 120 s between successive decisions, including the unshifted order. Refit on rotated training cues. On transfer also enumerate the 864 rotations of the five test stretches alone. [The log](three-click-pitch-plan.md) preserves the failed and reversed controls, including the weaker-half score, and the original and revised S01 matches.
- [Attribution checks](../SOURCES.md#sp3-attribution-methods) do not select the primary sample. On simultaneous tags 266 four-gap matches fell at the three selected clock offsets versus two in the 60 displaced bins combined. Offset selection used these recordings. Of the 342 forecasts, seven had a unique, complementary and uncontested match with both five-click prefixes inside one second. A two-gap resemblance alone flagged 62 possible copies. A direct path and actual arrival at the animal remain unverified.
- Separately compare the median spacing of pulses **within** the first three clicks with earlier wearer calls. More than 0.10 ms difference flagged 230/322 and 16/22 checkable incoming calls, including all seven pairs. It also flagged 55/885 and 4/37 wearer calls, including 20/40 on 106a. Pulse spacing and role annotation may be related. See the [audit](three-click-pitch-plan.md#after-transfer-a-challenge-to-the-source-labels) for the abstentions and limits.

A separate calculation on these same files used integer nanoseconds, sine and cosine projections, and least squares with penalty rows in original units. It recovered all 368 decisions, the seven pairings, both rotation counts and the forecast errors to eight decimal places. This checks arithmetic on the same recordings.

## T-366 Local dialect and the next speaker

[Failed forecast and dates](../theories/failed/local-turn.md) ·
[Plan and revisions](local-turn-plan.md) ·
[Scorer](local_turn.py) · [Independent arithmetic audit](local_turn_audit.py)

From the root, set `D` to an external directory. Tested with Python
3.14.6. Use the two CSVs from [S01](../SOURCES.md#s01-dominica-dialogues),
the [S19A](../SOURCES.md#s19a-retagged-deployment) CSV and the eight
[S06 v2](../SOURCES.md#s06-depth-and-posture) tag files below.
The scorers check SHA-256 before use. Skip the ZIP step (about 3 GB)
if you already have the eight MAT files in `$D/S06`.

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S01" "$D/S06"
C=https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data
for file in DominicaCodas.csv sperm-whale-dialogues.csv; do
    curl -fsSL --retry 2 "$C/$file" -o "$D/S01/$file"
done
F=dswp-2014-2016-retagged-maor-2025.csv
curl -fsSL --retry 2 "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$F" -o "$D/$F"
curl -fsSL --retry 2 https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2 -o "$D/jacobs.zip"
for tag in 14_106a 14_114b 14_119b 15_061b 15_078a 15_085a 15_090b 16_103a; do
    unzip -jo "$D/jacobs.zip" "*/sw${tag}prh10.mat" -d "$D/S06"
done
python3 -m venv "$D/local-turn-env"
P="$D/local-turn-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -I experiments/local_turn.py "$D" --details > "$D/dev-turns.txt"
"$P" -I experiments/local_turn_audit.py "$D" < "$D/dev-turns.txt"
"$P" -I experiments/local_turn.py "$D" --transfer --details > "$D/later-turns.txt"
"$P" -I experiments/local_turn_audit.py "$D" < "$D/later-turns.txt"
```

Omit `--details` and redirection for just the summaries. Expect 226/870
and 8/51 wearer starts, equal-date savings +.01150133 and −.00006001
bits. Each `turn` lists tag, cue and successor CSV rows (header is 1),
wearer outcome, seconds after click four, signed log-odds increment in
bits, history and updated probabilities, and saving. `excluded` gives
a reason for each rejected nonwearer anchor. No pretrained model or
new labels needed. The audit recalculates adjacency and the update
from the CSV, using the printed baseline. It also counts wearer starts
by sign and errors when picking the more likely role. Expect the worst
placement on 114b to save
.08184170 and the best on 090b to lose .01759580. For the original
recording boundaries pass `--as-released` to both development commands.

Optional manual provenance check, separate from scoring. In
[S28V](../SOURCES.md#s28v-caribbean-repertoires) filter `FULL` for REC starting
with `sw103a`. All 135 rows have SGUnit ZZZ, FVUnit EE and FVgrp 84.
See EE under the red branch in Figure 1, then compare Tables S2 and S3.
These labels do not independently identify either speaker.

## T-358 Caribbean dialect and depth

[Plan and decisions](clan-depth-plan.md) · [Results](../theories/failed/clan-depth.md)
· [Scorer](clan_depth.py). Run from the repository root with Python
3.11+ and curl. The example pins the versions used with Python 3.14.
Use a new directory outside the checkout.

```sh
D="$HOME/whales2human-inputs/t358"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 openpyxl==3.1.5
"$P" -I experiments/clan_depth_inputs.py "$D"
"$P" -I experiments/clan_depth.py "$D" --details > "$D/dates.txt"
"$P" -I experiments/clan_depth.py "$D" --transfer --details > "$D/transfer.txt"
"$P" -I experiments/clan_depth_check.py "$D" "$D/dates.txt" "$D/transfer.txt"
```

The [downloader](clan_depth_inputs.py) reuses the reviewed
[lead-runs reader](lead-runs/fetch.py) for public ZIP ranges and
SHA-256 checks. To supply files yourself use these exact paths.

- [S28V](../SOURCES.md#s28v-caribbean-repertoires) file 35056751 as
  `vachon.xlsx`. Use FULL. No spreadsheet recalculation.
- [S01](../SOURCES.md#s01-dominica-dialogues)
  `S01/sperm-whale-dialogues.csv` and the complete
  [S19A](../SOURCES.md#s19a-retagged-deployment) CSV as
  `S19A/sw103a.csv` (historical cache name).
- [S06](../SOURCES.md#s06-depth-and-posture) v2 in `S06/`.
  Use `sw14_106aprh10.mat`, `sw14_114bprh10.mat`, `sw14_119bprh10.mat`,
  `sw15_061bprh10.mat`, `sw15_078aprh10.mat`, `sw15_085aprh10.mat`,
  `sw15_090bprh10.mat` and for transfer `sw16_103aprh10.mat`.
  If the individual links fail use the [v2 ZIP](https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2).

The scorer verifies [launch hashes](inputs.sha256) and three further
digests in `checked`. No manual annotation. The EE interpretation
requires reading [Figure 1](../SOURCES.md#s28v-caribbean-repertoires).
It is absent from the fitted forecasts. Each `case` line gives tag,
CSV row (header 1), recording, already slowing flag, isolated flag,
cue score, measured absolute depth change, repeat, history, augmented
forecast and absolute error saved (metres). `omit` lines identify
rejected prefixes. Adding `--original` to the two `clan_depth.py` commands
restores the analysis before screening prior starts for double credit.
Keep those outputs separate from the corrected run.

Expect `actual` lines with 434 forecasts over seven dates, 199 wins,
and mean absolute errors .7227443 / .6371415 / .6406820 m in order
of repeat, history and history with cue. On transfer expect 27 forecasts,
10 wins and .9487147 / .7063806 / .7416489 m. The last decimal may vary.
Run the [independent check](clan_depth_check.py) after the two corrected
runs have verified the inputs. It rebuilds cases and both forecasts from
those inputs without importing the scorer. Expect exclusions 2383, 2550,
2554 and `matched 461` with maximum discrepancy below 10⁻⁸.

## T-372 Trio activity

[Plan](trio-effort-plan.md) · [Results](../theories/failed/trio-effort.md)

Save [S23](../SOURCES.md#s23-norway-sonar-states) outside the checkout.
Run with Python 3.11+ standard library from the repository root.

```sh
curl -fLsS https://zenodo.org/api/records/5014421/files/spermwhale_sonar_state_series.csv/content -o ../spermwhale_sonar_state_series.csv
python -I experiments/trio_effort.py ../spermwhale_sonar_state_series.csv --details
```

SHA-256 checked. No manual coding. Expect all 97 45 96 44 53 51 45
51 9, rotation counts 84 and 91 of 110 and both 0. Summary columns
are marks, correct, matched, marked and control hits, earlier marked
and control hits, distinct controls, maximum reuse and paired ranks.
Each cue and control line lists roles in A, nearer, farther order,
A source key and five keys per recipient (last completed, previous,
target and two pre-cue bins latest first), outcome, earlier outcome
and two activity ratios. Clock rows give b and c offsets, matches
and advantages over chance and control.

A separate local reconstruction selected endpoints by binary search
in the complete records and compared decimal cross products. It
recovered all 96 matched keys and ranks and both differences at each
of 121 clock settings.

## T-384 Third gap

[Plan](third-gap-plan.md) · [Results](../theories/failed/third-gap.md)

Save the pinned [S19A table](../SOURCES.md#s19a-retagged-deployment)
as roles.csv one level above the checkout. Standard Python 3.11+,
from the repository root.

```sh
python -I experiments/third_gap.py ../roles.csv --details
```

SHA-256 checked. No manual labels. Expect 293 forecasts and 212
updates over seven dates with errors 26.572, 27.148, 27.140 and
164.223 ms for baseline, update, rotated and repeat. Trial rows
give tag, B and A CSV rows (header 1), A4 lead over B3 in ms or
a dash, update flag, target collision flag, target, base, updated
forecast and mean rotated absolute error. Date lines give trials,
updates, distinct updated A, wins, losses and four errors.
Ceiling rows give sample size, distinct availability sets, weight
candidates, best saving, weight, margin and best saving and weight
at the original 20 ms margin. Expect joint bounds .786623 and
.008048 ms with and without scoring B row 3311.

A separate local reconstruction used decimal timestamps, direct
mark comparisons and explicit peer rotations. It recovered the
293 assignments and forecasts. A second enumeration generated
breakpoints separately for each margin and reproduced both bounds.

## T-387 Third gap transfer

[Plan](gap-transfer-plan.md) · [Results](../theories/current/gap-transfer.md)

Save [S19A](../SOURCES.md#s19a-retagged-deployment) as roles.csv
and the 27 [S04 worksheets](#other-recordings) in S04 one level
above the checkout. From the root in a fresh Python 3.11+ environment
run

```sh
python -m pip install xlrd==2.0.2
python -I experiments/gap_transfer.py ../roles.csv ../S04 --details
```

The script checks S19A and [S04 hashes](inputs.sha256). No manual
classification. Expect 849 training prefixes, 12, 41 and 24 primary
forecasts, and 4, 35 and 22 updates. Score rows give tag, guard,
trials, updates, distinct A, singletons, wins, losses and four errors
(base, cue, historical and rotation). Case rows give recording,
B and A rows including header, usable A4 lead or dash, clear target
flag, target, base and four absolute errors in ms. Expect equal-date
64.403, 68.937, 64.030 and 68.501 ms. Bound lines give savings in ms,
then weight and guard for the worst-date and mean objectives.

A separate local pass used the earlier #384 prefix selector with a
separate May reader and enumerated training peers and local ratios
again. It recovered all 77 primary rows and their four errors.
A numerical search on each linear interval of each guard set checked
the exact ceilings. All 24 April assignments were recounted.

## Call endings

[T03](../theories/current/endings.md) asks whether a W01 ending hides a continuing train. [endings_followup.py](endings_followup.py) loads `closing.py` for its eligibility, duplicate removal and peer matching, then measures how soon the same local `Whale` label resumes in the same file. It follows the [plan](endings-followup-plan.md) committed before scoring.

```sh
python3 -I experiments/endings_followup.py --dominica "$D/S01/sperm-whale-dialogues.csv"
```

Expect 115 eligible, 74 forecasts, 71/74 within two and 54 matched. 67 forecasts have a documented follow-up, 65 of them within two. Resumption within 0.3 s gives **0/43 versus 0.00** expected, and within 0.5 s **2/43 versus 1.50**.

[endings_floor.py](endings_floor.py) follows the [floor plan](endings-floor-plan.md). It measures the interval from each call's end to the next start in the same file, by label and for any label. Expect S01 same label **0/3,429** in [0, 0.3 s) and S05 **524/5,628**. Any label gives 138/3,614 and 603/5,616; pairs with tied starts are skipped, 98 of them in S05. S05 `SegmentWhale` is reproduced by overlap order alone ([#159](https://github.com/DenisSergeevitch/whales2human/pull/159)), so its same-label count is not a same-caller figure. [label_order.py](label_order.py) replays that rule on both tables: expect S05 5,730/5,731 as released and 5,731/5,731 with gaps rounded to 1 ns, and S01 1,470/3,840. It also counts overlapping same-label pairs against 20 seeded within-file shuffles: S01 1/3,429 against a mean of 383.0 (351 to 405), S05 0/5,628 against 975.0.

```sh
python3 -I experiments/label_order.py --dominica "$D/S01/sperm-whale-dialogues.csv" --birth "$D/S05/Haifa_annotations.csv"
```

[endings_rescore.py](endings_rescore.py) follows the [rescore plan](endings-rescore-plan.md). It replays `closing.py --birth` as annotated, with suspect calls excluded and with each suspect call merged with its single next same-layer call. Expect 79/84, **71/76** and 71/84 within two, and matched 72/76 vs 42.17, **64/68 vs 32.33** and 64/76 vs 42.17.

## T-52 · Uneven spacing

[Plan](regularity-plan.md) · [Result](../theories/failed/regularity.md) · [Code](regularity.py)
· [Hindsight bound](regularity-bound.md) · [Focal audit](regularity-audit.md)

Use the [S01 download](#start-with-one-file) and the S06 files under
`$D/S06` from [Dive forecasts](#dive-forecasts). Of the 12 S06 files,
all except `sw15_078bprh10.mat` are used. For the optional role check,
save the raw [S19A Assayag CSV](../SOURCES.md#s19a-retagged-deployment) as
`$D/Assayag/roles.csv`. Omit the `--roles` option and path to skip only
that audit. All inputs are hash checked. We used Python 3.12.16.

```sh
python3 -m venv "$D/regularity-env"
"$D/regularity-env/bin/python" -m pip install numpy==2.3.5 scipy==1.17.0
"$D/regularity-env/bin/python" -I experiments/regularity.py "$D" --details --roles "$D/Assayag/roles.csv"
```

Expect **145 issued, 78 scored**, six scored dates. Equal-date mean
absolute errors in CV points are 4.505825 for repetition, 5.410871
for history and 5.460498 with A's CV. Shift tail 670/1,000, upper
bound on improvement by a monotone adjustment 0.210979. The role
check gives 74 complete triples. Expect 76 returns at the stricter
gap limit and 60 with alternate tags. `--details` prints each source
line's disposition for A and the prior, A and return lines, predictions
and errors for each scored case. No manual labels or external model.

## Recipient pitch

[T01 result and exclusions](../theories/failed/recipient-pitch.md) ·
[frozen plan](recipient-pitch-plan.md) · [follow-up checks](recipient-pitch-checks.md).
Use the [S01 CSV](#start-with-one-file) and all 12 S06 files from
[dive forecasts](#dive-forecasts) outside the checkout, preserving original
bytes. Download them manually from the linked archive. The script verifies
the launch checksums. Tested with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0.

```sh
D="$HOME/whales2human-inputs"
python3 -m venv "$D/pitch-env"
"$D/pitch-env/bin/python" -m pip install numpy==2.3.5 scipy==1.17.0
mkdir -p "$D/Assayag"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/Assayag/roles.csv"
"$D/pitch-env/bin/python" -I experiments/recipient_pitch.py "$D" --roles "$D/Assayag/roles.csv" --details
```

Omit the curl command and `--roles` argument to skip only the
[S19A label audit](../SOURCES.md#s19a-retagged-deployment). Omit `--details`
for just the counts and scores. Expect 42 primary events on four dates,
9/13 vs 16/29 lower endpoints, mean absolute errors 5.810903° (no change),
6.385559° (history) and 6.146825° (add tempo), 1,788/3,600 shifts at
least as favorable and 42 unique non-focal matches with the optional input.
Each detail block gives the S01 line including header, flags, true rotation,
both forecasts, absolute errors, whether tempo worsened error, and endpoint
pitches in degrees. The same events can appear in multiple diagnostics.

The earlier [listener depth test](#listener-depth) asks about a 3 m depth
increase 20 seconds after click five. Here the one-second deadline starts
at the first arrival. Measure signed pitch change over the next five seconds.
On 42 cases the 0.239° gain over history falls short of 0.25° and the
unchanged-pitch forecast still has lower error. For manual checks, the
trailing medians are −6.516° → −1.232° on S01 row 1304 and
−9.049° → −16.467° on row 2218.

Keep both orders of the interleaving screen. Applying six-second spacing
first and removing interleaved openings from the 42 leaves 20 cases
(4.774° → 4.812°). Removing them before spacing leaves 27 (7.610° → 7.796°).
Only 18 cases coincide. In the second order row 926 is excluded early,
so 928 qualifies and blocks 930 just 5.9118 seconds later.

## Overlapping endings

[T-50](../theories/current/offset.md) · [forecast plan](offset-plan.md) ·
[later control](offset-check.md) · [analysis](offset.py). Use the
[S01 dialogue file](#start-with-one-file) and [S06 pressure files](#dive-forecasts)
for sw14_106a, 114b, 119a and sw15_061b, 078a, 085a, 090a. Use the
[manifest](inputs.sha256) filenames ending in `prh10.mat`. The script
checks original bytes, assigns row numbers with the CSV header as 1 and
needs no hand labels. Tested with Python 3.12.16.

```sh
D="$HOME/whales2human-inputs"
python3 -m venv .venv
.venv/bin/python -m pip install numpy==2.3.5 scipy==1.17.0
.venv/bin/python -I experiments/offset.py "$D" --details
```

Expect **179 scored on seven dates**, 112 smaller errors, 67 larger.
Equal-date absolute error is 50.75089 vs 49.59160 ms, swap tail .162,
gain with prior movement −1.39309 ms. The post hoc B lookup alone gives
43.92343 ms. The details list every pair, A1 minus B1, B3 minus A2,
predicted and actual A durations, actual time left in B, both forecasts
and reduction in error (all ms). The last columns flag an endpoint
clear of other marks within 8 ms and name the B row paired for swaps.

An independent recount used decimal timestamps and enumerated all A
partners per B row in each REC. To check the regressions, append one row
per slope to the standardized design with a single √10 in its column, a
zero intercept entry and target zero. Solve ordinary least squares. This
recovered every pair and matched all displayed primary forecasts and
gains within 0.0000005 ms. Separate calculations also recovered the
motion scores and direct B lookup. Truncating each REC at B3 preserved
all 966 eligibility decisions and the selected prefix features. These
are computation checks on the same dates.

## Third role after two starts

[T-51](../theories/failed/thirdvoice.md) · [Plan](thirdvoice-plan.md) ·
[Sharma et al., S01](../SOURCES.md#s01-dominica-dialogues).
Use the original CSV and `D` from [Start with one file](#start-with-one-file).
Python 3.11+ standard library only. No manual assignments.

```sh
python3 -I experiments/thirdvoice.py "$D/S01/sperm-whale-dialogues.csv" --details
```

Expect 201 forecasts and 188 scores on five dates, with outside roles
in 29/56 close and 48/132 farther starts. Equal-date Brier rises from
0.164423 to 0.166424 after adding the cutoff. The script prints every
refit and shift, then a separate post hoc check without earlier outside
clicks crossing the pair (150 scores, gain +0.001415).

Omit `--details` for summaries. With it, `skip` gives the reason and
source lines, counting the header as line 1. Each `case` gives the
segment, three source lines, close and outside flags, prior appearance
of C's label, clearance in ms, two probabilities, two squared errors
and an earlier outside click flag. Recount by averaging each error
column within deployment, then averaging the five means.

## Three-minute returns

[T-53](../theories/failed/resurfacing.md) uses the original
[S01 dialogues](../SOURCES.md#s01-dominica-dialogues) and all twelve
[S06 v2](../SOURCES.md#s06-depth-and-posture) files in
[inputs.sha256](inputs.sha256). Follow [Dive forecasts](#dive-forecasts)
to place them outside the checkout. Also save the
[S19A CSV from Assayag et al.](../SOURCES.md#s19a-retagged-deployment) with its original
bytes as `$D/Assayag/roles.csv`. All fourteen hashes are checked. Tested
on Python 3.12.16 with NumPy 2.3.5 and SciPy 1.17.0.

```sh
D="$HOME/whales2human-inputs"
python3 -m venv "$D/return-env"
"$D/return-env/bin/python" -m pip install numpy==2.3.5 scipy==1.17.0
"$D/return-env/bin/python" -I experiments/resurfacing.py "$D" --details
```

Expect **51** decisions, 0/9 fast and 24/42 slower returns. Equal-date
Brier **.17324050** from history and **.18569036** with tempo, 636/999
rotations at least as favorable. The [script](resurfacing.py) prints the
[planned analysis](resurfacing-plan.md) and [additional checks](resurfacing-checks.md).
With `--details` each row gives the source line including header,
tag, tempo, interleaving, rise by clicks one and five, delay in seconds
(dash for no visit in time), probabilities and mistakes at ≥.5.

**Independent recount.** A separate implementation on the same files
recovered all 51 rows, flags and outcomes, both probabilities to eight
decimals and the rotation count. To repeat the check independently, sort
decimal arrival times per tag and count all marks within 2 ms of each
prefix click, truncating each search at the fifth arrival. Inspect the first four gaps only for the
Assayag join. Compute trailing medians by sliding five-sample windows,
split the indices at ≤10 m into consecutive runs and keep their starts
if length ≥50. Search the first such start strictly after each decision,
floored to 10 Hz. Fit a SciPy cKDTree on the other dates' scaled grid
histories. Query 30 neighbors, convert the smoothed counts to odds and
apply the multipliers. For the rotation check draw 999 offsets per bin
in date then time order and rotate the ordered labels right by each offset.
No manual annotation or new field observations enter this check.

## Timing within a coda

[T-84](../theories/failed/syntax.md) tests four [planned forecasts](syntax-plan.md). Use the pinned [S01](../SOURCES.md#s01-dominica-dialogues) `S01/DominicaCodas.csv` and the S02, S03 and S05 CSVs in [Other recordings](#other-recordings). Set `D` to the external input directory. The [analysis](syntax.py) and [independent calculation](syntax_check.py) require NumPy and SciPy.

```sh
export OPENBLAS_NUM_THREADS=1
details=$(mktemp)
python3 -I experiments/syntax.py "$D" --details > "$details"
python3 -I experiments/syntax_check.py "$D" "$details"
```

Expect 4,306 scored Pacific codas in Q15, with 60.30 ms error for the correction versus 56.61 ms for the opening beat. The checker should report a gain of −3.684110155 ms. Run the analysis without `--details` for summaries only.

## Shared sound in WhAM clips

[T-83](waveforms-report.md) checks all 1,501 [S07](../SOURCES.md#s07-wham-clips) WAVs. After following the [input instructions](waveforms-report.md#reproduction-and-credit), run from the checkout.

```sh
python3 -I experiments/waveforms.py "$D" --groups > "$D/groups.csv"
python3 -I experiments/waveforms_grid.py "$D" > "$D/grid.txt"
python3 -I experiments/waveforms_copy.py "$D" "$D/groups.csv" --details > "$D/copy.txt"
```

The [prefix lookup](waveforms-report.md#can-a-lookup-copy-the-next-100-ms) recovered 434/1,501 hidden continuations by filename. It could issue no predictions after grouping. The [follow-up plan](waveforms-copy-plan.md) fixes the split and controls.

The CSV assigns files to 1,029 groups including 708 singletons. Keep each group together when splitting data. These groups cannot establish the number of independent encounters. The second search should report 599 overlapping pairs touching 793 files. For all four tests and individual pulse choices use `python3 -I experiments/waveforms.py "$D" --details`.

## Previous openings

[T-92](../theories/failed/context.md) · @weals-theater with OpenAI Codex · [#92](https://github.com/DenisSergeevitch/whales2human/pull/92) · [Plan](context-plan.md)

Use the external directory `D` above. The [forecast](context.py) checks the
[pinned inputs](inputs.sha256) before reading them.

- [S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV and all 27 [S04](../SOURCES.md#s04-may-recordings) worksheets listed under [Other recordings](#other-recordings). The script screens sheets and duplicate views.
- [S06](../SOURCES.md#s06-depth-and-posture) `prh10.mat` files under `S06/` for 106a, 114b, 119a, 061b, 078a, 085a and 090a.
- [S19A](../SOURCES.md#s19a-retagged-deployment) retagged CSV at `$D/dswp-2014-2016-retagged-maor-2025.csv`, as in [Entry and movement](#entry-and-movement). Reuse that file or move the previously downloaded table to this path. Both scripts check the same SHA-256.

From the repository root in a Python 3.12 virtual environment, keep detailed
output outside the checkout. The [independent check](context_check.py)
rebuilds the primary forecasts from the source files.

```sh
python3 -m pip install numpy==2.3.5 scipy==1.17.0 xlrd==2.0.1
python3 -I experiments/context.py "$D" --details --transfer > "$D/context-details.txt"
python3 -I experiments/context_check.py "$D" --transfer --check "$D/context-details.txt"
```

Expect **206** issued forecasts with matching IDs, dates, targets and
probabilities within 0.000001. Of these, 142 development and 42 transfer
events had a scorable next mark. Adding order increased joint log loss by
0.03645 and 0.02349 bits per event respectively, weighting dates equally.
The checker reports these increases as negative gains.

A [post hoc check](context-role-diagnostic.md) drops one scored date at a
time. The small role gain changes sign on development. The original
joint prediction still fails.

## Two tags

@gulldan · 2026-12-21 · [#81](https://github.com/DenisSergeevitch/whales2human/pull/81)

The [T02 report](../theories/current/two-tag-order.md) uses two standard-library scripts. Get [S01](../SOURCES.md#s01-dominica-dialogues) as in [the first example](#start-with-one-file). Both scripts verify input hashes. Run from the repository root with Python 3.11 or newer. No manual labels or model fitting are needed.

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/two_tag_order.py "$D/S01/sperm-whale-dialogues.csv"
```

Expect **319** matched calls, **37** close pairs, **36** abstentions and one pair inside the gap. The [original plan](https://github.com/gulldan/whales2human/blob/2b76f43/theories/current/two-tag-order.md) required at least 20 inside or just after the gap. The script checks [the derived table](two-tag-starts.csv) row by row. `--write` regenerates it. Row numbers include the header. `s_a_ms` and `s_b_ms` measure Y minus X on each tag. `d_diff_ms` is the absolute difference of those lags. Only the row with blank `abstained` enters the planned score.

The first line is a synthetic check of the [lag correction](../theories/current/two-tag-order.md#correcting-the-chance-comparison). With a 2.2 ms contrast and 100 ms opening gaps, the source screen makes a just-after entry impossible. Even 20 inside entries on two simulated dates provide no support. For the observed pair expect `inside+reversed expected 0.2317` after screening, versus 0.06 unfiltered. The original and corrected inside-versus-after comparisons both give p = 1.

### Opening wait and voice check

Keep the first script's checked table. Get the additional [Assayag et al. file](../SOURCES.md#s19a-retagged-deployment) outside the checkout. These [follow-up checks](opening-wait-plan.md) reuse known recordings. Their pulse comparison uses the spacing of pulses **within** clicks. The forecast uses gaps **between** clicks and start times of calls.

```sh
mkdir -p "$D/S19A"
T="$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$T"
python3 -I experiments/opening_wait.py "$D/S01/sperm-whale-dialogues.csv" "$T" --trace
```

- **Voice check.** Expect 21 of 37 pairs above the contrast threshold on both tags with agreeing copies. Of 73 within-call controls, 14 also cross the threshold comparing one tag to the other. Rows 2720/2721 and 2790/2791 have margins −30.317 and −34.614 ms. Moving Y to its second mark gives +50.262 and +45.978 ms.
- **Forecast.** Expect 178 forecasts, 165 observed returns and 150 with rotation controls. On those 150, 15 improve and 13 worsen. Mean absolute errors in ms, averaging dates equally, are 2036.953 with Y alone, 1757.812 with both clocks, 1757.625 with the previous opening gap and 1758.180 after rotating gaps. The decision is inconclusive.
- **Trace.** Each `forecast` line gives S01 rows for X, Y's return, the previous X and the two previous Y starts in time order, then the actual wait, Y-only, shared and gap forecasts, mean rotated **error** (all in ms), and the post-scoring pulse check. `None` means no other issued forecast in that recording. `unscored` gives X and the reason. `pair` gives X on A/B and Y on A/B, the pulse decision and the two X-minus-Y contrasts. Omit `--trace` for summaries.

The separate transfer uses only sw103a on 12 April 2016 from S19A. Run the same command with `--transfer`. Row numbers in this mode refer to **S19A**, header included. Expect 2 issued, 1 observed, 0 changes. The observed wait of 109.5 ms gives 218.1 ms absolute error for both clocks together, the gap rule and the rotated control.

```sh
python3 -I experiments/opening_wait.py "$D/S01/sperm-whale-dialogues.csv" "$T" --transfer --trace
```

### First mark audit

[Question and results](../theories/current/two-tag-order.md#can-we-check-the-first-click-on-audio) · [Search and replay decisions](two-tag-audio-plan.md) · @gulldan · [#81](https://github.com/DenisSergeevitch/whales2human/pull/81)

Keep the S01 and S19A files above. For May alone, download the seven [S04 recordings and seven sheets](../SOURCES.md#s04-may-recordings) named in [sensor-shape.sha256](sensor-shape.sha256) into `$D/S04/`. Use the original FLAC and XLS files. Run in Bash from the repo root.

```bash
D="$HOME/whales2human-inputs"
P=(uv run --python 3.12 --with numpy==2.5.5 --with scipy==1.18.1 --with soundfile==0.14.0 --with xlrd==2.0.2 --with openpyxl==3.1.5 --with pyarrow==26.0.1 python -IB)
"${P[@]}" experiments/two_tag_audio.py "$D" --may-only
```

Expect 20 linked calls (22 at 2 ms), one close pair at both settings, zero retained. The `margins` are in ms. Strongest and earliest peaks give +592.883 and +593.600. The +30 ms control also passes 6/6. The `tail` lines give A/B worksheet rows including the header, the projected first-mark error and two peak ranks (1 beats all 20 shifts). Expect 10 and 13 links, one projected start on B at 142.674083 s and no new close pair. Offsets for that candidate are in samples at 60 kHz. No manual reassignment.

For the [workbook](../SOURCES.md#s81a-april-annotations) and [spectra](../SOURCES.md#s2b-click-spectra), use the original workbook download and the two OSF CSVs. Inspect the [S06 version 2 inventory](https://doi.org/10.17632/msvscjgtfp.2) for `sw15_091` to verify the day-091 filenames. No sensor download needed.

```bash
mkdir -p "$D/S04" "$D/S2B"
curl -fLsS 'https://drive.usercontent.google.com/download?id=1inSyh4nKBb7OMDxmoIfLDGprkYoWH37f&export=download&confirm=t' -o "$D/S04/Shane_Annotations.xlsx"
curl -fLsS https://osf.io/download/8jmp7/ -o "$D/S2B/codamd.csv"
curl -fLsS https://osf.io/download/eqvt5/ -o "$D/S2B/clickspec.csv"
"${P[@]}" experiments/april_marks.py "$D"
```

Expect four timing matches, Y on A at 1.725 ms, first-offset residuals −0.01175 and −0.02875 ms, and 0/47 and 2/50 other tails at least as close. Two opposite views lack spectra. The spectrum comparison uses only the same tag's five-click calls with complete focal spectra, log values centered per click over 1 kHz to below 10 kHz.

For the [WhAM search](../SOURCES.md#s07-wham-clips), use the two public Parquet parts below and a fresh `$D/S07/wav` path. If that directory already holds the 1,501 pinned numbered WAVs, skip the downloads and omit `--unpack`. The [existing unpacker](recipient/clips.py) verifies the part hashes before writing and the search checks the combined WAV hash. If packaging changes use the original WAVs at the linked revision.

```bash
mkdir -p "$D/S07/parts"
for i in 0 1
do
  curl -fLsS "https://huggingface.co/api/datasets/orrp/DSWP/parquet/default/train/$i.parquet" -o "$D/S07/parts/$i.parquet"
done
"${P[@]}" experiments/two_tag_audio.py "$D" --unpack
```

Expect 2,634 channels, both controls within 1 ms of 0.5 s, 21,981 and 22,088 possible broad placements (22,017 and 22,189 shifted) and zero tight placements. The same command repeats May. Both audio checks use the absolute output of a forward-backward third-order Butterworth bandpass from 2 to 18 kHz. The ±1 ms local maxima for WhAM must exceed six times the channel median. May uses the local median within ±50 ms. See [the plan](two-tag-audio-plan.md) for the distinct matching and control windows.

### Roles and arrival difference

[T-395](../theories/current/role-arrival.md) asks whether calls with different `Whale` roles reach the two tags with different arrival differences. It needs only [S01](../SOURCES.md#s01-dominica-dialogues) and reuses `load()` and `copies()` from the first script above. Standard library, no manual labels, about ten seconds.

```sh
python3 -I experiments/role_arrival.py "$D/S01/sperm-whale-dialogues.csv"
```

Expect **319** calls in **41** recordings and **526** qualifying pairs, with **37** recordings showing no contrast. On the other four, different roles are separated in **29/63** pairs and the same role in **5/89**, a gap of +0.404 against shuffled labels at p = 0.0002. The decision line reads `roles track arrival difference`. Leaving out 2015-04-01 gives 4/38 and 5/69, p = 0.2870. Five same-role pairs more than 2 ms apart are listed with their rows.

- A recording is one pair of full `REC` values, one per tag. Each line shows separated over all pairs of that kind. `*` marks a recording with at least one pair above 2 ms.
- The first line is a synthetic check: two labelled sources 5 ms apart must score a gap of 1. The exact rotation count is checked on two synthetic recordings before it.
- The script checks [the counts per recording](role-arrival-recordings.csv). `--write` regenerates them. `max_contrast_ms` is the largest contrast among qualifying pairs.
- `--pairs FILE` writes every qualifying pair as tags, recordings, row on A and B of the earlier and the later call, contrast in units of 0.1 ms, and `different`, `same` or `mixed`. Keep that file outside the checkout. An independent implementation matched all 526 lines.
- The shuffle uses a fixed seed, so p values repeat exactly. With labels rotated instead of shuffled expect p = 0.0145 by draws and **2024 of 135240** alignments by exact count, p = 0.0150.
- The last three blocks were added after the planned count. The final one, added after the maintainer's review, lists the arrival difference by label where there is contrast. For `sw091a003_15145` expect 8 calls at −196.2 ms within 0.6 ms and 7 at −201.0 ms, six of them within 0.6 ms. With a 0.5 ms contrast expect 57/134 against 36/219. With the [tag motion allowance](../theories/current/role-arrival.md#the-rule-had-no-allowance-for-tag-motion) of 2 ms plus 6 ms per second expect **1/162** against 0/344, rows 2720/2790 and 2721/2791.

## Approaching the other opening

[T02 report](../theories/failed/approach-three.md) · [Frozen rules](approach-three-plan.md). Keep the inputs outside the clone. Get the [S01 CSV](#start-with-one-file) and exactly the 27 [S04 worksheets](#other-recordings) in their original formats. Save the [S19A table](../SOURCES.md#s19a-retagged-deployment) as indicated below. The programs verify the file versions. Source data and audio are not bundled. Python 3.11+ and xlrd 2.0.2 suffice. Run from the repository root, with D set to your external input directory.

```sh
mkdir -p "$D/S19A" "$D/out"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/retag.csv"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install xlrd==2.0.2
"$P" -I experiments/approach_three.py "$D" --cases > "$D/out/primary.tsv" 2> "$D/out/summary.txt"
"$P" -I experiments/approach_three.py "$D" --skips > "$D/out/skips.tsv"
"$P" -I experiments/approach_independent.py "$D" > "$D/out/independent.tsv" 2> "$D/out/recount.txt"
"$P" -I experiments/check_approach.py "$D/out/primary.tsv" "$D/out/independent.tsv"
```

Expect 827 unique matches over 17 fields. Each tab-separated row has the excerpt name, original line numbers of current A, prior A, last B and next mark (header 1), outcome, history probability, both cue signs, both candidate probabilities, clean flag, two older-B signs, swapped shape sign and two rotation signs. Pairs are span then shape. NA identifies unavailable controls. The skip list has excerpt, line and reason for 2,197 exclusions within included excerpts. Ten omitted sheets are listed separately in the summary.

Development date means for history, span and shape are .237195, .240432 and .237179. The same scores for April 2016 are .246514, .231775 and .246434 and for May 2018 are .259609, .264267 and .263013. The 2016 case listing and excerpt deletions are post hoc. No manual choice determines a forecast.

## Return deadline

[T02, #381](../theories/failed/return-deadline.md) compares role forecasts
under the [fixed plan](return-deadline-plan.md). Run at the repository
root with Python 3.11+ and the standard library (tested with 3.14.6).
Use a fresh external directory. Check the source terms for
[S01](../SOURCES.md#s01-dominica-dialogues) and
[S19A](../SOURCES.md#s19a-retagged-deployment). Both programs require
the pinned SHA-256 of each file.

```sh
D=$(mktemp -d)
mkdir -p "$D/S01" "$D/S19A"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/retag.csv"
python3 -IB experiments/return_deadline_tests.py
python3 -IB experiments/return_deadline.py "$D"
python3 -IB experiments/return_deadline.py "$D" --cases > "$D/primary.tsv"
python3 -IB experiments/return_deadline_check.py "$D" > "$D/independent.tsv"
wc -l "$D/primary.tsv"
cmp "$D/primary.tsv" "$D/independent.tsv"
```

Expect 24 synthetic boundary cases, a 37.682899% drop ratio and
1,430 rows with no difference. The independent program writes its
rational-arithmetic summaries to stderr. Tab-separated fields are
view, current A, prior A, prior B and immediate next line (header is
line one), B next, direction (+1 B first, −1 A first, 0 unchanged),
count and projected probabilities, E, W, P, Full and lag in nanoseconds.
WP is W and P. Keep the local decision tables outside the checkout.

## Return competition

[T02, #420](../theories/failed/return-competition.md) · [Plan](return-competition-plan.md).
From the repository root use Python 3.12 or 3.14, standard library.
Read the [S01](../SOURCES.md#s01-dominica-dialogues) and
[S19A](../SOURCES.md#s19a-retagged-deployment) terms. Both programs
check the pinned SHA-256 values. Keep inputs outside the repository.

```sh
D=$(mktemp -d)
mkdir -p "$D/S01" "$D/S19A"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/retag.csv"
python3 -IB experiments/return_competition_tests.py
python3 -IB experiments/return_competition.py "$D" > "$D/main.tsv"
python3 -IB experiments/return_competition_check.py "$D" > "$D/check.tsv"
wc -l "$D/main.tsv"
cmp "$D/main.tsv" "$D/check.tsv"
```

Expect 11 timing boundaries per implementation, a tied-target check
and 1,428 identical lines. On stderr S01 has 115 short leads and
D +0.009451343, S +0.004829318 and reference +0.004034187. Verdict
`retire`. S19A contributes 44 separate rows. TSV fields in order
are tag, A line, prior A line, B line, next line (header is line 1),
next A/B/C, projection sign (+1 raises B), count probability, adjusted
probability, onset lag, lead from click two, pause from A's end, prior
B's end minus click two, group S/R/W and squared-error gain. Time
differences are integer nanoseconds. Negative gain marks a worse update.

## Next role agreement

[Second-click forecast](../theories/failed/return-at-two.md) · [forecast plan](return-at-two-plan.md) · [recorder comparison](../theories/failed/next-role-agreement.md) · [audit plan](next-role-agreement-plan.md) · [post hoc checks](next-role-agreement-checks.md). Python 3.11+ standard library, tested on Python 3.14.6. Use the original [S01](../SOURCES.md#s01-dominica-dialogues) and [S19A](../SOURCES.md#s19a-retagged-deployment) files. All four programs verify SHA-256 before scoring.

```sh
D="$(mktemp -d)"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A.csv"
python3 -I experiments/return_at_two.py "$D/S01.csv" "$D/S19A.csv" --cases
python3 -I experiments/return_at_two_check.py "$D/S01.csv" "$D/S19A.csv" --cases
python3 -I experiments/next_role_agreement.py "$D/S01.csv" "$D/S19A.csv" --cases --diagnostics
python3 -I experiments/next_role_recount.py "$D/S01.csv" "$D/S19A.csv" --diagnostics
```

The first two commands after downloading score the next role. Expect history → cue Brier .230754 → .231428 over 1,384 cases, and .262224 → .264149 on 44 more. Eighty forecasts can be scored on both recorders, with 74 agreeing B targets. The primary program prints each tag, current A, prior A, latest B and successor lines, outcome, cue sign, clean flag, rotated sign, count/history/cue probabilities and gain. The independent check prints the same locators, outcome and sign followed by the pace sign, clean flag, history and cue probabilities and gain. See the report for exclusions and date deletion.

The last two commands audit recorded series. Expect 225 initial links, 186 usable pairs, RR/RS/SR/SS = 122/2/4/58. Of 64 with any switch, 37 agree on both the switch and next train. The primary program prints date, A and B anchors, A and B successors, flags and first disagreement. The independent decimal recount prints A anchor, A successor, B anchor, B successor, flags and first disagreement. Its “ok” means “match”. CSV line numbers include the header. The two audit programs use the same data, with no manual assignments. The optional post hoc check finds six of 20 gap discrepancies consistent with changing one interior click.

## Fixed starts

[T-294](../theories/failed/fixed-starts.md) holds the timing of every
start fixed while varying coda lengths. Use Python 3.12.16 with
the standard library and the [S01](../SOURCES.md#s01-dominica-dialogues)
file from [Start with one file](#start-with-one-file).

```sh
python3 -I experiments/fixed_starts.py "$D/S01/sperm-whale-dialogues.csv" --check
python3 -I experiments/fixed_starts.py "$D/S01/sperm-whale-dialogues.csv" --details
```

Expect 290,922 legal permutations in the 148 small groups. Each
`anchor` line gives REC, original line including header, observed,
expected, minimum and maximum after counts. Summary columns give
view, anchors, variable after counts, after observed and expected,
then inside observed and expected. Of 2,491 anchors, 531 can change
their after count. The equal-date result is 9.049374 vs 9.365735
per 100 (lower tail .2268). See the [plan](fixed-starts-plan.md)
and [post hoc checks](fixed-starts-checks.md).
## Size and reply

[T-403](../theories/failed/size-reply.md) · [plan](size-reply-plan.md). Inputs: [S19A](../SOURCES.md#s19a-retagged-deployment) `dswp-2014-2016-retagged-maor-2025.csv` (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) and [S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` ([checksum](inputs.sha256)), saved as `$D/S19A/` and `$D/S01/`. Both scripts verify the hashes. The scorer needs NumPy (tested with 2.2.2); the checker uses only the standard library.

```sh
python -I experiments/size_reply.py --self-test
python3 -I experiments/size_reply_check.py --self-test
python -I experiments/size_reply.py "$D"            # primary, 1000 shuffles, about 6 s
python -I experiments/size_reply.py "$D" --strict   # post hoc: float IPIs, tolerance 0
python -I experiments/size_reply.py "$D" --ipi float              # post hoc: first-scored float band
python -I experiments/size_reply.py "$D" --ipi decimal            # post hoc: unsnapped decimal strings
python -I experiments/size_reply.py "$D" --end-rule columns       # post hoc: only >40-gap codas unknown
python -I experiments/size_reply.py "$D" --coverage any           # post hoc: frozen rule, any later coda shows coverage
python -I experiments/size_reply.py "$D" --wearer-ipi all         # post hoc: first-scored rule, flagged wearer codas in the IPI
python3 -I experiments/size_reply_check.py "$D"     # independent check, same model
python3 -I experiments/size_reply_check.py "$D" --coverage-any    # checker, frozen coverage rule
python3 -I experiments/size_reply_check.py "$D" --wearer-ipi-all  # checker, flagged wearer codas in the IPI
```

Revised after review (post hoc, five fixes in both scripts; see [Revision](../theories/failed/size-reply.md#revision)). Codas with an incomplete gap vector have an unknown end. A wearer coda still running at the cue start counts as already calling. The 0.10 ms IPI band is compared exactly on each tag's 1/120 or 1/125 ms grid. A non-reply needs another annotated coda in the same tag and REC starting within 30 s after the 3 s horizon (fix 4). Duplicate-flagged wearer codas never enter the wearer IPI (fix 5).

Expected (primary, after fixes 4 and 5): fix 5 adds `excluded wearer IPI only flagged: 0`; development 75 candidates had a flagged wearer coda among the latest five (now duplicate in history 59, voice close to wearer 16; 0 retained), later 37 (29, 8; 0 retained); development voice close to wearer 126 and duplicate in history 61 (was 128 and 59), later unchanged (36, 31); every other number is the same as after fix 4. `--wearer-ipi all` (and the checker's `--wearer-ipi-all`) reproduces the fix-4 output. After fix 4: start-to-start gaps n 3700, median 3.54 s, 99th pct 13.15 s, 11 above 30 s. Development: 2 non-replies under the frozen rule are unknown (both smaller, sw061b rows 456 and 1176, 65.0 s and 760.0 s); later dates 0. 272 retained (267 known, 5 unknown); other exclusion counts as below. Larger 11/41 vs smaller 94/226; date-mean gain −0.002571357 (3/6 positive, coefficient negative in 5/6 folds); MH tag-stratified −0.146021951 (date bootstrap 95% −0.4772 to +0.0980), date-stratified −0.135934610; shuffle p = 0.8800; dominant date (179 cases) dropped −0.007997312, MH −0.276025237; bounds −0.003152390 (unknown = 1) and −0.001783854 (unknown = 0); `fails`. Later dates −0.008465980. Post hoc block: 149 distinct wearer codas, first cue per anchor 9/23 vs 68/126 (MH −0.106423213); run position −0.168960049; without sw078a +0.015. `--ipi float`/`decimal`: identical labels. `--strict`: 121 close voices (122 before fix 5), 277 retained, 12/45 vs 94/227, gain −0.002380469, MH −0.146020851, `fails`. `--end-rule columns`: 134 close voices (136 before fix 5), 280 known, 12/46 vs 99/234, gain −0.000445343, MH −0.159592911, `fails`. `--coverage any` reproduces the previous block exactly. The checker writes the same 2,510 case labels and the same scores to nine decimals.

Earlier version (after three review fixes, before fix 4): 457 duplicate-flagged rows (281 wearer rows). Development 1,876 candidates = 272 retained (269 known, 3 unknown) + 93 end unknown + 847 no recent wearer coda + 243 cue overlaps wearer coda + 232 wearer already calling + 1 no IPI + 128 voice close to wearer + 59 duplicate in history + 1 duplicate in target. Later 634 = 50 retained (44 known) + 584 excluded (157 no focal label, 5 end unknown). Larger 11/41 vs smaller 94/228 wearer starts within 3 s; date-mean Brier gain −0.002601282 (3/6 dates positive, coefficient negative in 5/6 folds); MH tag-stratified −0.144064533 (date bootstrap 95% −0.4772 to +0.1013), date-stratified −0.134018532; shuffle p = 0.8840; dominant date 2015-03-02 (181 cases) dropped and refit −0.007997312, MH −0.276025237; bounds −0.003385300 (unknown = 1) and −0.001783854 (unknown = 0); `VERDICT (development): fails`. Later dates −0.008456897. Post hoc (review) block: wearer 3/279 and non-wearer 538/892 consecutive pairs differ by > 0.10 ms; 150 distinct wearer codas, first cue per anchor 9/23 vs 68/127 (MH −0.103287185); MH by tag view and run position −0.166135314; leaving out sw078a +0.018. `--ipi float` and `--ipi decimal`: identical labels (float gain −0.002601282, dominant −0.007997327). `--strict`: 122 close voices, 277 retained, larger 12/45 vs smaller 94/229, gain −0.002411559 (coefficients negative in 6/6 folds), MH −0.143854613, verdict `fails`. `--end-rule columns`: 20 end unknown, 285 retained, 12/46 vs 99/236, gain −0.000486640, MH −0.157626872, `fails`. Both self-tests pass. The checker writes the same 2,510 case labels (`--cases`) and the same scores to nine decimals.

Earlier version (first scored, before the review fixes): 457 duplicate-flagged rows (281 wearer rows). Development 1,876 candidates = 307 retained (304 known, 3 unknown) + 863 no recent wearer coda + 267 cue overlaps wearer coda + 220 wearer already calling + 1 no IPI + 152 voice close to wearer + 65 duplicate in history + 1 duplicate in target. Later 634 = 54 retained + 580 excluded (157 no focal label). Larger 13/52 vs smaller 106/252 wearer starts within 3 s; date-mean Brier gain −0.000030194 (5/6 dates positive, coefficient negative in 6/6 folds); MH tag-stratified −0.185140559 (date bootstrap 95% −0.4772 to −0.0231), date-stratified −0.166518081; shuffle p = 0.8290; dominant date 2015-03-02 dropped and refit −0.007411251; bounds −0.001532163 (unknown = 1) and +0.000670506 (unknown = 0); `VERDICT (development): fails`. Later dates −0.016638585. `--strict`: 146 close voices, 312 retained, larger 14/56 vs smaller 106/253, gain +0.000061175 with coefficients negative in 6/6 folds, MH −0.181772739, verdict `fails`. The checker writes the same 2,510 case labels (`--cases`) and the same scores to nine decimals.
## Two-view pulses

[T-479 report](../theories/failed/two-view-pulses.md) ·
[Plan](two-view-pulses-plan.md) · [Additional checks](two-view-pulses-checks.md)

Use Python 3.11+ and the standard library (tested with 3.12.16).
Keep the [S01 dialogue table](#start-with-one-file) in
`$D/S01/sperm-whale-dialogues.csv`. Add the
[S19A table](../SOURCES.md#s19a-retagged-deployment) outside the checkout.
The script checks both hashes. No depth or audio file is required.

```sh
mkdir -p "$D/S19A"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/roles.csv"
python3 -I experiments/two_view_pulses.py "$D" --details
```

Expect 152 directed links, 140 with two medians. The three two-way
bouts give ceilings 1, 3/4 and 1/2. The equal-date rotation count is
294/7920. Each `case` prints both S01 line numbers (header is 1),
credit (+1 for A, −1 for B), the two medians in ms and the vote after
withholding that link. In the post hoc comparison 16/503880 subsets
give a change as low as the filtered estimate. See [pair distance](#pair-distance)
for how the original bouts were selected.

## Pair distance

[T-297](../theories/current/pair-range.md) uses the
[S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV and `DominicaCodas.csv`,
the [S19A](../SOURCES.md#s19a-retagged-deployment) retagged table for date
lookup and, optionally, eight [S06](../SOURCES.md#s06-depth-and-posture) v2
depth files (078a, 078c, 090a, 090b, 091a, 091b, 119a, 119b). Every input is
checked against [pair-range.sha256](pair-range.sha256), with paths relative
to `$D`. The acoustic part needs only Python 3.11+ and the standard library.
The depth rival needs SciPy. We used NumPy 2.2.2 and SciPy 1.15.2.

~~~sh
python3 -I experiments/pair_range.py --selftest
python3 -I experiments/pair_range.py "$D"
"$D/listener-env/bin/python" -I experiments/pair_range.py "$D" --depth
python3 -I experiments/pair_range.py "$D" --speed 1536
~~~

Expect 368 candidate links on five tag pairs: 152 directed, 51 with role 1 on
both tags, 111 with role 1 on neither, 21 with a competing click and 33
outside the ±1.5 s window. They form 18 bouts, 12 qualifying and 6 excluded.
The score is closing 0, opening 3 and stable 9. With 1536 m/s it is 0, 4 and
8. The frozen verdict is inconclusive with fewer than six non-stable bouts.
These classes assume the caller credits are right. If one source made the
codas, a real range change is fitted as clock drift and scored stable, so
the 0 closing does not exclude closing. `--selftest` now also checks this
case (post hoc): one caller, alternating credits, a true 6 m approach over
120 s and zero drift give a stable bout with −33.3 ppm of fitted drift. The
selftest output is unchanged (`selftest passed`), and so is the bout output
apart from the two-way label (earlier version: `two-way (drift-free) bouts`).
The two-way bouts give q = 0.37, 1.89 and 2.74 m. The exploratory day fits give
q = +0.11 m on 090a–090b (linear clock, 7.94 h) and third-voice residuals
of −4.1 to +4.2 ms. Each bout line lists its first and last S01 row (the
header is row 1), its links in each direction, change, standard error and
depth separations. No manual steps.
[T-528 onset doublets](../theories/current/doublets.md#replay) · [plan](doublets-plan.md) · [scorer](doublets.py)

## Partner call and fluke strokes
## W03 voice check
## Reply direction
## Pace following
## Reverse pace

[Partner call and strokes](../theories/current/partner-fluke.md) needs the [S19A table](../SOURCES.md#s19a-retagged-deployment) and eight [S06](../SOURCES.md#s06-depth-and-posture) tag files: `sw14_119a/b`, `sw15_078a/c`, `sw15_090a/b` and `sw15_091a/b`, each `prh10.mat`. Their SHA-256 values are in [inputs.sha256](inputs.sha256). Use NumPy and SciPy as for the [dive replay](#dive-forecasts).

```sh
.venv/bin/python -I experiments/partner_fluke.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06" --onsets
```

Expect **5 eligible partner episodes, O 3, E 1.17, P(X>=O) 0.0743**, and the verdict *INCONCLUSIVE (fewer than 15 eligible partner episodes)*. The third-whale result is 1 episode, O 1, E 0.07. A second implementation written only from the [plan](partner-fluke-plan.md) reproduced every count, onset and sensitivity value.

```sh
python3 -I experiments/w03_voices.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S01/sperm-whale-dialogues.csv"
```

The [plan](w03-voices-plan.md) was frozen before any W03 IPI was viewed. Expect 12 joined S01 opportunities, 1 not joined, 6 May abstentions. Rows 1784/1785 are **distinct** (0.3500 ms). Rows 1917/1918 are **ambiguous** (0.0917 ms). Verdict *UNRESOLVED*; no pair is echo-like. A separate recount from the raw columns gave the same click IPIs.

The May pair addendum ([plan](w03-voices-may-plan.md)) needs `sw140b_Coda_27.flac` from the [S04 audio folder](../SOURCES.md#s04-may-recordings) (SHA-256 `d3edd51e6ef61723d626b478cb50713821feb881e2262722135ead9908221ed0`), the matching worksheet, and NumPy, SciPy, `soundfile` and `xlrd==2.0.2`.

```sh
.venv/bin/python -I experiments/w03_may_ipi.py "$D/S04audio/sw140b_Coda_27.flac" "$D/S04/sw140b_Coda_27.xls"
```

Expect 3,933 detected clicks. The positive control is **32/74** (fails the 70 % rule), with **14,937** A6/b6 candidates at 6 start times. Verdict *ABSTAIN*. We kept the failed method as frozen rather than retuning it on this clip.

[Whales avoid replying within two seconds](../theories/current/reply-gap.md) uses the S19A table (download as in the [voice marker audit](#voice-marker-audit)). Standard library only; about 10 s.

```sh
python3 -I experiments/reply_direction.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
```

Expect, on 10 dates:

- **W (the wearer replies):** turns 144 against 291.8, O/E 0.493; overlaps O/E 1.706.
- **N (another whale replies):** turns 144 against 287.3, O/E 0.501.
- **Δ:** −0.016, date bootstrap −0.162 to +0.328.

Verdict *A supported*. The without-sw061b and no-voice-check runs give the same verdict. A second implementation written only from the [plan](reply-direction-plan.md) reproduced the counts. The plan's criterion for the travel-time explanation had the wrong sign; see the report.

## T-417 Quiet-wearer recruitment

[Plan](quiet-recruit-plan.md) · [Post-hoc amendment](quiet-recruit-posthoc.md) · [Results](../theories/current/quiet-recruit.md)

Set `D` as in [Start with one file](#start-with-one-file). Place
[S19A](../SOURCES.md#s19a-retagged-deployment)
`dswp-2014-2016-retagged-maor-2025.csv` in `$D/S19A` and the
[S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` and
`sperm-whale-dialogues.csv` in `$D/S01`. All scripts check SHA-256 before
reading. No manual decisions. Tested with Python 3.12.3 and NumPy 2.2.2.
The checker and the comparison need only the standard library.

**Post hoc section correction (after review).** By default the scorer, the
checker and both post-hoc scripts first split the truncated S19A label
`sw061b00` into its S01 sections (`sw061b002`/`003`/`004`, matched by tag
and exact decimal `TsTo`; see [amendment E](quiet-recruit-posthoc.md#e-section-correction-of-sw061b00-post-hoc-after-review)).
`--as-released` keeps the raw label. That reproduces the earlier version
exactly (14,951 points, G +0.010493, p 0.1538).

```sh
python3 -m venv "$D/quiet-env"
"$D/quiet-env/bin/python" -m pip install numpy==2.2.2
"$D/quiet-env/bin/python" -I experiments/quiet_recruit.py --self-test
"$D/quiet-env/bin/python" -I experiments/quiet_recruit.py "$D" --dump main.csv
"$D/quiet-env/bin/python" -I experiments/quiet_recruit_posthoc.py "$D"
"$D/quiet-env/bin/python" -m pip install scipy==1.15.2
"$D/quiet-env/bin/python" -I experiments/quiet_recruit_coverage.py --self-test
"$D/quiet-env/bin/python" -I experiments/quiet_recruit_coverage.py "$D"
python3 -I experiments/quiet_recruit_check.py --self-test
python3 -I experiments/quiet_recruit_check.py "$D" --dump check.csv
python3 -I experiments/quiet_recruit_compare.py main.csv check.csv
# earlier version (raw S19A label), as first scored
"$D/quiet-env/bin/python" -I experiments/quiet_recruit.py "$D" --as-released --dump main-raw.csv
python3 -I experiments/quiet_recruit_check.py "$D" --as-released --dump check-raw.csv
python3 -I experiments/quiet_recruit_compare.py main-raw.csv check-raw.csv
```

The scorer prints `restored section` lines for 74, 724 and 40 rows. It
then prints the tag dates from the S01 `Date` column, 457 cross-view
duplicate rows, and the reconciled grid: 6,343 retained + 5,184 excluded =
11,527 candidates. Duplicates remove 347 points through history and 0
through the target. Development fresh-cue points with a start are 28/667
against 37/5,029 on sw061b and 3/12 against 7/16 on sw078a. Expect a
date-mean Brier gain of +0.011580 (2/4 dates; the 2015-03-02 fold has
fresh coefficient −0.3151), a placebo gain of −0.004002, a tag-stratified
MH difference of +0.0290 (date bootstrap 95% −0.0971 to +0.0343),
rotation p = 0.1389, a dominant-date refit gain of +0.000550,
unknown-outcome bounds of +0.000831 and +0.005450, and
`Verdict (development): EVIDENCE GAP`. The post-hoc script reports that
the three sections of S19A label `sw061b00` hold 5,666 of the 6,343
retained points. `sw061b003` holds 5,572 of them and is the only one of
235 streams that spans more than 600 s. At the actual start times, 11/15
quiet-wearer starts follow a non-wearer coda ending within 8 s (4.35
expected) and 9/15 follow one ending 10–18 s before (3.57 expected). The
inside-date fresh gain is −0.000791 over 4 files (rotation p = 0.5165).
For 5 of 11 cue codas, the IPI is within 0.10 ms of the wearer's. The
checker prints `checker self-test passed`, then the same accounting and
per-date Brier scores to 10 decimals. The comparison prints
`disagreements 0` for all 11,527 points, and for all 14,951 points with
`--as-released`.

*Earlier version (`--as-released`, as first scored): 9,654 retained +
5,297 excluded = 14,951; fresh 29/673 against 45/8,334; G +0.010493,
placebo −0.003833, MH +0.0321 (−0.0971 to +0.0373), rotation p 0.1538,
bounds +0.001054 and +0.004383, evidence gap. Post hoc: 8,977/9,654 in
`sw061b00`, 11/17 (3.49 expected) and 9/17 (2.62), inside-date gain
−0.001268 (p 0.5934).*

The post-hoc coverage script (section D of the amendment, added after
review) also needs the [S06](../SOURCES.md#s06-depth-and-posture)
`sw15_061bprh10.mat` in `$D/S06`, checked by SHA-256. Tested with
SciPy 1.15.2. It prints `self-test passed`. It then maps the 838
`sw061b00` rows to `sw061b002` (lines 434–507), `sw061b003` (508–1231) and
`sw061b004` (1232–1271) with 0 unmatched or ambiguous rows. Restarting
the grid per label retains 94, 5,572 and 0, plus 30 other, for 5,696
points with fresh 28/667 and controls 37/5,029. 3,312 raw-label points lay
between sections (3,302 with y = 0, 10 with y = 1). D2 and D3 use the
corrected grid: 4,204/5,696 points are more than 30 s from both adjacent
starts. Requiring a start in [t − 30, t], [t − 10, t] and [t − 5, t] keeps
fresh 28/667 and controls 20/610, 15/370 and 13/196. The raw differences
are +0.92, +0.14 and −2.43 percentage points, against +3.46 on the
corrected grid. 1,471 points are deeper than 500 m, with 0 fresh points
and 0 starts. *Earlier version (`--as-released`): 7,449/9,007 far; controls
18/611, 13/365 and 11/194 (+1.36, +0.75, −1.36 against +3.77); 3,743
deep.*

## T-416 Chorus join

[Plan](chorus-join-plan.md) · [Results](../theories/current/chorus-join.md)

Set `D` as in [Start with one file](#start-with-one-file). Place
[S19A](../SOURCES.md#s19a-retagged-deployment)
`dswp-2014-2016-retagged-maor-2025.csv` in `$D/S19A` and the
[S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` in
`$D/S01`. Both scripts check SHA-256 before reading. No manual
decisions. Tested with Python 3.12.3 and NumPy 2.5.5. The checker
needs only the standard library.

```sh
python3 -m venv "$D/chorus-env"
"$D/chorus-env/bin/python" -m pip install numpy==2.5.5
"$D/chorus-env/bin/python" -I experiments/chorus_join.py --self-test
"$D/chorus-env/bin/python" -I experiments/chorus_join.py "$D" --details --cases cases.tsv
python3 -I experiments/chorus_join_check.py "$D" --cases check.tsv --shuffles 0
python3 -I experiments/chorus_join_check.py --self-test
```

Both self-tests cover the post hoc review fixes (see the
[revisions](../theories/current/chorus-join.md#post-hoc-revisions-after-review)).

Post hoc fix 7 (code only, after an automated review): with
`--shuffles 0` the shuffle p is now unknown rather than treated as 0,
so neither script can print `supported` without the shuffle null. The
scorer prints `[shuffle skipped: p unknown, so supported is not
possible]` and the checker prints `shuffle null: not run (--shuffles 0);
p unknown, so supported is not possible` (earlier version: `p treated
as 0`). Both self-tests check this. All real-data numbers, case files
and verdicts below are unchanged byte for byte.

**Current version (post hoc review fixes 1–6 applied).** Fix 6 (post
hoc, after a contributor note; the bounded rule of the sibling #403)
ends an incomplete coda at most 10 s after its start (the longest S19A
`Duration` is 3.453 s, sw061b row 293); a wearer coda also before the
next wearer start. The scorer prints `End bound for an incomplete coda:
post hoc, at most 10 s after its start` and `End bound vs the earlier
unbounded rule: 591 of 2510 dispositions differ` (all development: 11
to overlapped, 119 to single, 289 to no recent wearer coda, 79 to
wearer already calling, 58 to cue overlaps wearer coda, 30 to other
voice still calling, 3 to close voice, 2 to partner overlaps wearer
coda). Development 1,876 = 1,540 excluded (91 coda end unknown, of
which 12 blocked only by a non-wearer incomplete coda that started
30–40 s before t0; 847 no recent wearer coda; 243 cue overlaps wearer
coda; 65 other voice still calling; 13 close voice; 2 partner overlaps
wearer coda; 212 wearer already calling; 66 + 1 duplicates) + 336
retained (25 overlapped, 311 single; 320 known, 16 unknown), later
634 = 559 + 75 (5 coda end unknown; 64 known). Known development
cases: overlapped 8/24 and single 93/296. Expect a date-mean Brier gain
of −0.001345167 (1/6 dates positive, coefficient positive in 5/6
folds), a tag-stratified MH difference of +0.033623434 (date bootstrap
95% −0.0941 to +0.2414; date-stratified +0.030881321), shuffle
p = 0.7440, a dominant-date refit (2015-03-02, 201 cases) gain of
−0.006714470 with MH −0.003717472, coverage bounds −0.000593560 /
+0.026870495 (unknown = 1) and −0.001232209 / +0.038809347 (unknown =
0), the close-succession class 24/44 (MH overlapped − close
−0.193832599), the secondary later-date mean gain +0.000176356 and
`VERDICT (development): evidence gap` (one date with ≥ 5/≥ 5; 24
overlapped known). The checker writes the same 2,510 dispositions and
the same numbers to nine decimals; with `--shuffles 1000` it gives
p = 0.744 (744/1000). Adding `--unbounded-end` to either script reruns
the earlier end rule and reproduces the after-fixes-1–5 dispositions
and numbers below exactly. `--duration-end` (post hoc sensitivity, both
scripts, same dispositions) takes a zero-gap coda's end from S19A
`Duration`: 356 retained (26 + 330; 340 known), overlapped 8/25 vs
single 101/315, gain −0.001817745 (3/6), MH +0.007551868, p = 0.8440,
dominant-date gain −0.005722196, close class 28/50. Diagnostics
(`--diagnostics`): consecutive pairs 786 (unchanged); 320 known cases
on 179 anchors (24 overlaps on 16); first cue per anchor overlapped 4/9
vs single 73/170 (MH −0.028627838); position 1 single 73/170; position
≥ 2 overlapped 8/24 vs single 20/126 (MH by tag +0.150630157, by tag ×
position +0.140412621). Rerun for this revision with Python 3.12.3 and
NumPy 2.2.2; the earlier-version numbers below reproduced exactly with
that NumPy.

**Post hoc sensitivity `--positive-gaps` (after a review comment by
@vezmenov; not the primary rule).** Both scripts accept it, and both
self-tests cover it:

```sh
"$D/chorus-env/bin/python" -I experiments/chorus_join.py "$D" --details --diagnostics --positive-gaps --cases cases_pg.tsv
python3 -I experiments/chorus_join_check.py "$D" --cases check_pg.tsv --positive-gaps
sort cases_pg.tsv | diff - <(sort check_pg.tsv)   # prints nothing
```

A row whose needed gaps contain a stored 0 takes the first
nClicks − 1 positive values of `ICI1`–`ICI40` in column order. They
must exist and sum to `Duration` within 1e-7 s. The restored row is
then complete. On the pinned S19A this restores 11 of the 14
incomplete rows. The scorer prints `Incomplete gap vectors ...: 3 rows
(1 wearer)`: sw061b 396 and sw085a 1637 and 1802 keep the primary
abstention and the 10 s bound. Across the table, 3,930 of 3,933 rows
have nClicks − 1 positive values, and all 3,930 sums match
`Duration`. Expect 70 of 2,510 dispositions different from the
primary (65 development, 5 later, all leaving `coda end unknown`).
Development 1,876 = 1,521 excluded (26 coda end unknown, 860 no recent
wearer coda, 261 cue overlaps wearer coda, 66 other voice still
calling, 13 close voice, 2 partner overlaps wearer coda, 225 wearer
already calling, 67 + 1 duplicates) + 355 retained (26 overlapped, 329
single; 339 known, 16 unknown). Later is 634 = 559 + 75. Known
development cases are overlapped 8/25 and single 101/314. The
date-mean Brier gain is −0.001845971 (3/6 dates positive, coefficient
positive in 1/6 folds). The tag-stratified MH is +0.006031002 (date
bootstrap 95% −0.0923 to +0.2424; date-stratified +0.002820790), with
shuffle p = 0.8460 (checker 846/1000). The dominant-date refit
(212 cases) gives gain −0.005583723 and MH −0.001642036. The coverage
bounds are −0.000559441 / +0.000447680 (unknown = 1) and
−0.001739937 / +0.012040244 (unknown = 0). The close class is 28/50
(MH −0.223378045), and the secondary later-date mean gain is
−0.000148214. The output ends with `VERDICT (development): evidence
gap`. Diagnostics: 339 known cases on 187 anchors (25 overlaps on 17);
position ≥ 2 overlapped 8/25 vs single 23/137 (MH by tag
+0.122200448, by tag × position +0.109804596). The primary output is
byte-identical without the flag.

**Earlier version (after post hoc fixes 1–5, before fix 6; kept
visible).** Fix 5 (post
hoc) treats a stored 0 among `ICI1`–`ICI(nClicks−1)` as a missing gap
(unknown coda end). The scorer prints `Gap rule: post hoc, a stored 0
ICI is missing`, 14 incomplete gap vectors (2 wearer; sw061b row 396
now has 39 recoverable gaps), and the 30 s coverage comparison
`development 1 (0 overlapped), later 0`. Development 1,876 = 1,670
excluded (682 coda end unknown, of which 603 blocked only by a
non-wearer incomplete coda that started more than 30 s before t0; 558
no recent wearer coda; 185 cue overlaps wearer coda; 35 other voice
still calling; 10 close voice; 0 partner overlaps wearer coda; 133
wearer already calling; 66 + 1 duplicates) + 206 retained (14
overlapped, 192 single; 193 known, 13 unknown), later 634 = 559 + 75
(5 coda end unknown; 64 known). Known development cases: overlapped
3/13 and single 61/180. Expect a date-mean Brier gain of −0.005826678
(2/6 dates positive, coefficient positive in 1/6 folds), a
tag-stratified MH difference of −0.084201633 (date bootstrap 95%
−0.1895 to +0.2414; date-stratified −0.084029514), shuffle p = 0.9810,
a dominant-date refit (2015-03-02, 75 cases) gain of −0.006908855 with
MH +0.006205251, coverage bounds −0.003101100 / −0.080039787
(unknown = 1) and −0.006087466 / −0.073589979 (unknown = 0), the
close-succession class 12/17 (MH overlapped − close −0.468292683), the
secondary later-date mean gain −0.001807486 and `VERDICT (development):
evidence gap` (one date with ≥ 5/≥ 5; 13 overlapped known). The
checker writes the same 2,510 dispositions and the same numbers to
nine decimals; with `--shuffles 1000` it gives p = 0.981 (981/1000). Adding
`--zero-gaps-real` to either script reruns the earlier gap rule and
reproduces the after-fixes-1–4 dispositions and numbers below exactly.
Diagnostics (`--diagnostics`): consecutive pairs 786, IPI difference
> 0.10 ms in 419 (same `Whale` label 154/448, different 265/338); 193
known cases on 121 anchors (13 overlaps on 7); first cue per anchor
overlapped 0/4 vs single 47/117 (MH −0.453614710); position 1 single
47/117; position ≥ 2 overlapped 3/13 vs single 14/63 (MH by tag
−0.063195329, by tag × position −0.096590909).

**Earlier version (after post hoc fixes 1–4, before fix 5; kept
visible).** Fix 4 (post
hoc) requires another annotated coda on the same tag and REC within
30 s after the horizon for a known non-reply. The scorer prints
`Coverage rule: post hoc, a coda within 30 s after the horizon. Known
non-replies under the earlier rule that are unknown under the 30 s
rule: development 3 (0 overlapped), later 0`. Development 1,876 =
1,520 excluded + 356 retained (26 overlapped, 330 single; 340 known,
16 unknown), later 634 = 559 + 75 (64 known). Known development
cases: overlapped 8/25 and single 101/315. Expect a date-mean Brier
gain of −0.001903663 (3/6 dates positive, coefficient positive in 1/6
folds), a tag-stratified MH difference of +0.007551868 (date bootstrap
95% −0.0853 to +0.2424; date-stratified +0.004306310), shuffle
p = 0.8610, a dominant-date refit gain of −0.005676473 with MH
+0.003399320 (unchanged), coverage bounds −0.000637568 / +0.001995025
(unknown = 1) and −0.001821640 / +0.013239714 (unknown = 0), the
close-succession class 28/50 (MH overlapped − close −0.223378045), the
secondary later-date mean gain −0.000264369 and `VERDICT (development):
evidence gap`. The checker writes the same 2,510 dispositions and the
same numbers to nine decimals; with `--shuffles 1000` it gives
p = 0.861 (861/1000). Adding `--coverage-any` to either script reruns the
earlier coverage rule and reproduces the after-fixes-1–3 dispositions
and numbers below exactly. Diagnostics (`--diagnostics`): 340 known
cases on 187 anchors; first cue per anchor overlapped 4/10 vs single
78/177 (MH −0.092349785); position 1 single 78/177; position ≥ 2
overlapped 8/25 vs single 23/138 (MH by tag +0.125000000, by tag ×
position +0.111034352); the IPI-scatter counts are unchanged.

**Earlier version (after post hoc fixes 1–3, before fix 4; kept
visible).** The scorer prints
the tag dates from the S01 `Date` column, one incomplete gap vector
(sw061b row 396, 54 clicks, 40 stored gaps, end unknown), 457 flagged
cross-view duplicate rows (281 wearer rows), then the reconciled
exclusions: development 1,876 = 1,520 excluded (18 coda end unknown,
228 wearer already calling) + 356 retained (26 overlapped, 330 single;
343 known, 13 unknown), later 634 = 559 + 75 (0 overlapped). Known
development cases: overlapped 8/25 and single 101/318. Expect a
date-mean Brier gain of −0.001807030 (2/6 dates positive, coefficient
positive in 2/6 folds), a tag-stratified MH difference of +0.011186678
(date bootstrap 95% −0.0853 to +0.2424), shuffle p = 0.8470, a
dominant-date refit gain of −0.005676473 with MH +0.003399320,
coverage bounds −0.000635372 / +0.012488341 (unknown = 1) and
−0.001821640 / +0.013239714 (unknown = 0), the descriptive
close-succession class 28/51 (MH overlapped − close −0.212727923) and `VERDICT (development): evidence gap`. Only
2015-03-02 has five or more overlapped known cases. The checker writes
the same 2,510 dispositions (`sort cases.tsv | diff - <(sort check.tsv)`
prints nothing) and the same gains, coefficients and MH values to nine
decimals. The close-voice band is now exact (post hoc fix 3): the scorer
prints `0 of 2510 dispositions differ` from the earlier float rule and
259 overlapping pairs with both IPIs, 4 of them exactly 0.10 ms apart.
`python3 -I experiments/chorus_join_check.py "$D" --cases checkf.tsv
--shuffles 0 --float-ipi` reruns the float rule and writes the same
dispositions. With `--shuffles 1000` the checker's own shuffle gives
p = 0.847 (847/1000).

Post hoc diagnostics (reported, not scored, scorer only):
`"$D/chorus-env/bin/python" -I experiments/chorus_join.py "$D" --shuffles 0 --diagnostics`
prints consecutive non-wearer pairs < 3 s apart 789, IPI difference
> 0.10 ms in 422 (same `Whale` label 155/449, different 267/340);
343 known cases on 188 anchors (25 overlaps on 17); first cue per
anchor overlapped 4/10 vs single 78/178 (MH −0.087889663); run
position 1 single 78/178; position ≥ 2 overlapped 8/25 vs single
23/140 (MH by tag +0.127813231, by tag × position +0.116839897).

**Earlier version (first scored, before the post hoc fixes; kept
visible).** The scorer prints the tag dates from the S01 `Date` column, 457
flagged cross-view duplicate rows (281 wearer rows), then the
reconciled exclusions: development 1,876 = 1,491 excluded + 385
retained (27 overlapped, 358 single; 371 known, 14 unknown), later
634 = 544 + 90 (0 overlapped). Known development cases: overlapped
9/26 and single 111/345. Expect a date-mean Brier gain of −0.001899360
(3/6 dates positive, coefficient positive in 1/6 folds), a
tag-stratified MH difference of +0.028264982 (date bootstrap 95%
−0.0872 to +0.2279), shuffle p = 0.8620, a dominant-date refit gain
of −0.004891161 with MH −0.004888268, coverage bounds −0.000844488 /
+0.026801306 (unknown = 1) and −0.001847497 / +0.029827113 (unknown =
0), the descriptive close-succession class 31/54 (MH overlapped −
close −0.204160000) and `VERDICT (development): evidence gap`. Only
2015-03-02 has five or more overlapped known cases. The checker writes
the same 2,510 dispositions (`sort cases.tsv | diff - <(sort check.tsv)`
prints nothing) and the same gains, coefficients and MH values to nine
decimals. With `--shuffles 1000` the checker's own shuffle also gives
p = 0.862.

## Voice and reply

T-386 asks whether a non-wearer coda whose median within-click pulse interval (IPI) is within 0.05 ms of the coda the tag wearer just answered makes a wearer start within 3 s more likely than one more than 0.10 ms away. The plan calls these "same voice" and "different voice"; review diagnostics show that IPI agreement is not a reliable caller identity, so the result page names the cue by what it measures. See the [frozen plan](voice-reply-plan.md) and the [result](../theories/failed/voice-reply.md). Put the [S19A](../SOURCES.md#s19a-retagged-deployment) retagged table in `$D/S19A` and [S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` in `$D/S01`. Both scripts verify SHA-256. Tested with Python 3.12 and NumPy 2.2.2. The checker uses only the standard library.

```sh
python3 -m venv "$D/voice-env"
"$D/voice-env/bin/python" -m pip install numpy==2.2.2
"$D/voice-env/bin/python" -I experiments/voice_reply.py --self-test
"$D/voice-env/bin/python" -I experiments/voice_reply.py "$D" --details
"$D/voice-env/bin/python" -I experiments/voice_reply.py "$D" --ipi tick
"$D/voice-env/bin/python" -I experiments/voice_reply.py "$D" --ipi tolerance
"$D/voice-env/bin/python" -I experiments/voice_reply.py "$D" --strict
"$D/voice-env/bin/python" -I experiments/voice_reply.py "$D" --zero-ici gap
"$D/voice-env/bin/python" -I experiments/voice_reply.py "$D" --coverage any
"$D/voice-env/bin/python" -I experiments/voice_reply.py "$D" --zero-ici gap --coverage any
python3 -I experiments/voice_reply_check.py --self-test
python3 -I experiments/voice_reply_check.py "$D"
python3 -I experiments/voice_reply_check.py "$D" --ipi float
python3 -I experiments/voice_reply_check.py "$D" --zero-ici gap
python3 -I experiments/voice_reply_check.py "$D" --coverage any
```

Both scripts compare the IPI bands in exact arithmetic on the stored decimal strings by default. This is post hoc, added in the second review revision after @vezmenov's recount in [#388](https://github.com/DenisSergeevitch/whales2human/pull/388). `--ipi tick` first moves each stored IPI to the nearest tick of its tag's grid. `--ipi tolerance` is the earlier binary-float rule with 1e-9, and `--ipi float` (the scorer's `--strict`) uses binary floats with no tolerance. Both scripts also read a stored ICI of exactly 0 as a missing gap, so that coda's end is unknown, like row 396 (post hoc, third review revision, found by the contributor). `--zero-ici gap` restores the earlier rule as a sensitivity. Both scripts code a non-reply (y = 0) only when another annotated coda on the same tag and REC starts within 30 s after the horizon end, in (t0 + 3, t0 + 33] s; otherwise the outcome is unknown (post hoc, fourth review revision, contributor self-review). `--coverage any` restores the frozen plan's rule (any later coda in the REC) as a sensitivity. The main run prints:

- `IPI band arithmetic: exact`, then `Non-reply coverage: near (a coda within 30 s after the horizon)`, `Stored ICI of exactly 0: missing; incomplete rows (unknown end) 14`, and the IPI grid of each tag: `120:` for 20 tags, including all 13 development tags, and `125: sw115b sw133b sw134a`;
- tag dates from the S01 `Date` column, for example `sw115b 2016-04-24`;
- 457 cross-view duplicate rows, 281 of them wearer rows;
- the development exclusions, including `excluded incomplete coda: 95`, `retained 164 = 158 known outcome + 6 unknown outcome`, `reconciled: 1712 + 164 = 1876` and `non-reply coverage: 1 known-0 outcomes under the frozen plan's rule are unknown under the 30 s rule` (0 on the later dates);
- the per-date table on the result page.

It then prints the leave-one-date-out lines and `date-mean gain -0.008486175; positive on 4/6; coef > 0 in 0/6 folds`. Next come `MH risk difference same - different -0.144520180` and the shuffle line (p = 0.9390). It also prints the dominant-date refit (`-0.022954653`), the two uniform-imputation sensitivities (`-0.007102743` and `-0.007117492`; these are not bounds), the range over all 64 completions of the six unknown outcomes (`MH RD -0.162507395 to -0.108563038; refitted date-mean gain -0.010087519 to -0.003895652`) post hoc voice diagnostics (`841/2337 (36.0%)` non-wearer codas near the wearer's median, consecutive pairs `221/816` vs `138/156`, `Whale` label agreement `69/84` and `52/74`), a post hoc effective-sample block (`158 known cases share 101 answered-coda anchors`, first cue per anchor `26/49 vs 34/52, MH RD -0.117236200`, REC-within-date bootstrap `-0.2562 to +0.0851`) a post hoc run-position block (later in run `43/84` vs `26/74`; first in run `24/41 vs 32/48, MH RD -0.058406627`; later in run `8/43 vs 7/26, MH RD -0.101957410`; with a position term `date-mean gain -0.007586940`) and `VERDICT (development): fails`. The secondary block covers the spent dates (`excluded incomplete coda: 5`, still 27 retained, 24 known; `date-mean gain +0.023442279`). `--details` then lists every retained case with its IPIs. `--ipi tick` and `--ipi tolerance` print the same lines and `VERDICT (development): fails`, with the same `--cases` dispositions for all 2,510 candidates. The one exception is the descriptive near-wearer share under `--ipi tick`, `844/2337 (36.1%)`, because the wearer medians move to ticks. `--strict` (binary floats, no tolerance; a sensitivity) gives 156 known cases, a gain of `-0.006426011`, an MH difference of `-0.118256260`, p = 0.8520 and `VERDICT (development): evidence gap`. Three matched-IPI cues exactly 0.05 ms from their answered coda (rows 970, 1410, 1781) fall out to floating-point error, so 2015-03-19 drops to four same-voice cases. `--zero-ici gap` (sensitivity) gives 168 known cases, gain `-0.003092316`, MH `-0.150117301`, p = 0.7090, `fails`. `--coverage any` (sensitivity, the frozen plan's coverage rule) reproduces the previous revision below line for line, apart from its header lines (`SENSITIVITY: ...`, `Non-reply coverage: any ...` and the two `non-reply coverage: 0 ...` lines), and `--zero-ici gap --coverage any` reproduces the revision before that. The checker prints the same counts, gains, coefficients, sensitivities and completion ranges to nine decimals in every `--ipi` mode, with `--zero-ici gap` and with `--coverage any`. Both scripts accept `--cases PATH`, and their dispositions and outcomes agree for all 2,510 candidates in all four `--ipi` modes, with `--zero-ici gap` and with `--coverage any` (the checker's file has a header line and is sorted by row).

Previous revision (before the 30 s coverage rule; `--coverage any` reproduces it), as published: `retained 164 = 159 known outcome + 5 unknown outcome`. The main run printed the leave-one-date-out lines and `date-mean gain -0.009882536; positive on 4/6; coef > 0 in 0/6 folds`. Next come `MH risk difference same - different -0.149709499` and the shuffle line (p = 0.9740). It also prints the dominant-date refit (`-0.022954653`), the two uniform-imputation sensitivities (`-0.008441554` and `-0.007117492`; these are not bounds), the range over all 32 completions of the five unknown outcomes (`MH RD -0.162507395 to -0.121359479; refitted date-mean gain -0.010087519 to -0.004698794`) post hoc voice diagnostics (`841/2337 (36.0%)` non-wearer codas near the wearer's median, consecutive pairs `221/816` vs `138/156`, `Whale` label agreement `70/85` and `52/74`), a post hoc effective-sample block (`159 known cases share 102 answered-coda anchors`, first cue per anchor `26/50 vs 34/52, MH RD -0.132024245`, REC-within-date bootstrap `-0.2597 to +0.0851`) a post hoc run-position block (later in run `43/85` vs `26/74`; first in run `24/42 vs 32/48, MH RD -0.078778576`; later in run `8/43 vs 7/26, MH RD -0.101957410`; with a position term `date-mean gain -0.009062614`) and `VERDICT (development): fails`. The secondary block covers the spent dates (`excluded incomplete coda: 5`, still 27 retained). `--details` then lists every retained case with its IPIs. `--ipi tick` and `--ipi tolerance` print the same lines and `VERDICT (development): fails`, with the same `--cases` dispositions for all 2,510 candidates. The one exception is the descriptive near-wearer share under `--ipi tick`, `844/2337 (36.1%)`, because the wearer medians move to ticks. `--strict` (binary floats, no tolerance; a sensitivity) gives 157 known cases, a gain of `-0.007751638`, an MH difference of `-0.123798389` and `VERDICT (development): evidence gap`. Three matched-IPI cues exactly 0.05 ms from their answered coda (rows 970, 1410, 1781) fall out to floating-point error, so 2015-03-19 drops to four same-voice cases. `--zero-ici gap` (sensitivity, the earlier rule) reproduces the previous revision's output below line for line, apart from its two header lines (`SENSITIVITY: ...` and `Stored ICI of exactly 0: gap; ...`). The checker prints the same counts, gains, coefficients, sensitivities and completion ranges to nine decimals in every `--ipi` mode and with `--zero-ici gap`. Both scripts accept `--cases PATH`, and their dispositions agree for all 2,510 candidates in all four modes (the checker's file has a header line and is sorted by row).

Revision before that (before stored zero gaps were read as missing; `--zero-ici gap --coverage any` reproduces it): `excluded incomplete coda: 22`, `reconciled: 1702 + 174 = 1876`, gain `-0.004012745`, MH `-0.155313055`, p = 0.7970, dominant-date `-0.018097655`, imputations `-0.004814085` and `-0.002718713`, completions `MH RD -0.166387563 to -0.126019980; refitted date-mean gain -0.006392577 to -0.000472332`, voice diagnostics `221/820`, `71/87`, `53/82`, effective sample `169 known cases share 106 answered-coda anchors`, `26/51 vs 35/55, MH RD -0.116368117`, `-0.2603 to +0.0876`, run position `44/87` vs `31/82`, `24/43 vs 33/51, MH RD -0.062358368`, `8/44 vs 10/31, MH RD -0.161530287`, position term `-0.003000907`; `--strict` 167 known cases, gain `-0.003080156`, MH `-0.131026766`, evidence gap. Verdict `fails` in both.

Revision before those (before exact band edges): the default was `--ipi tolerance`, and the result page led with the `--strict` verdict, evidence gap. Every number was unchanged by that step. Only the primary arithmetic and the headline verdict (now `fails`) changed.

Earlier version (before the two post hoc review corrections for incomplete gap vectors and for a wearer coda still running at the cue): `reconciled: 1687 + 189 = 1876`, gain `-0.006757678`, MH `-0.157146278`, p = 0.9370, dominant-date `-0.020562121`, imputations `-0.006815418` and `-0.005239210`; `--strict` 182 known cases, gain `-0.005632641`, MH `-0.135548064`.

## Rare coda and turning

T-369 tests whether a coda with a rare click count from another voice predicts the tag wearer's turning over the next 20 s. See the [frozen plan](rare-turn-plan.md) and the [result](../theories/failed/rare-turn.md). Put the [S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` and `sperm-whale-dialogues.csv` in `$D/S01`, the [S19A](../SOURCES.md#s19a-retagged-deployment) retagged table in `$D/S19A`, and the [S06](../SOURCES.md#s06-depth-and-posture) v2 `prh` files for all 22 annotated tags in `$D/S06`: 106a, 106b, 114a, 114b, 119a, 119b, 061b, 078a, 078b, 078c, 085a, 090a, 090b, 091a, 091b, 097a, 100a, 100b, 115b, 133a, 133b and 134a (`sw16_133bprh13.mat` and `sw16_134aprh13.mat` are 12.5 Hz). Each input is checked against [inputs.sha256](inputs.sha256), [recipient/inputs.sha256](recipient/inputs.sha256), [paired-opening.sha256](paired-opening.sha256) or [rare-turn.sha256](rare-turn.sha256) (114a, pinned from its [S2D](../SOURCES.md#s2d-dive-eligibility) record). Tested with Python 3.12, NumPy 2.2.2 and SciPy 1.15.2.

```sh
python3 -m venv "$D/rare-env"
"$D/rare-env/bin/python" -m pip install numpy==2.2.2 scipy==1.15.2
"$D/rare-env/bin/python" -I experiments/rare_turn.py "$D" --details
"$D/rare-env/bin/python" -I experiments/rare_turn.py "$D" --grid
"$D/rare-env/bin/python" -I experiments/rare_turn.py "$D" --tags original
"$D/rare-env/bin/python" -I experiments/rare_turn.py "$D" --tags original --rarity as-scored
"$D/rare-env/bin/python" -I experiments/rare_turn.py "$D" --collision mark
"$D/rare-env/bin/python" -I experiments/rare_turn.py "$D" --s19a-dates
"$D/rare-env/bin/python" -I experiments/rare_turn.py "$D" --by-end
"$D/rare-env/bin/python" -I experiments/rare_turn.py "$D" --log-depth
"$D/rare-env/bin/python" -I experiments/rare_turn.py --selftest
"$D/rare-env/bin/python" -I experiments/rare_turn_check.py --selftest
"$D/rare-env/bin/python" -I experiments/rare_turn_check.py "$D"
"$D/rare-env/bin/python" -I experiments/rare_turn_check.py "$D" --grid
```

The defaults are the plan-faithful primary: `--tags all` (every annotated tag with a pinned file), `--rarity plan` (non-wearer codas of every training development date) and `--collision click` (any annotated click within 2 ms of a cue click and at or before t0 vetoes). The first run prints `Configuration: tags=all rarity=plan collision=click`, the tag dates taken from `DominicaCodas.csv` (133a has none) and 445 flagged duplicate rows (275 role-1). The exclusion table follows: 2,446 candidates, 0 without a sensor file, 21 without a date, 43 coverage, 509 duplicate, 204 collision, 429 steep, 954 overlap and **286 retained**, followed by `reconciled`. Next comes the per-date and per-tag table on the result page and 6 shared-cue pairs. A rarity line gives N=1897 (5 clicks 0.35, 8 clicks 4.10). There are 242 development cases on 7 dates and 44 later cases. The primary line gives **gain −0.00815168**, baseline MSE 0.45109436, cue MSE 0.45924604 and rarity beta +0.067403. Date gains are −0.01356982, +0.00956395, +0.02567262 and −0.03929637. The placebo has 95th percentile +0.01062842 (real exceeds 18.0%). The criteria line reads `gain>0 False; beta>0 True; dates positive 2/4 (need 3) False; beats placebo False`, and the verdict is `NOT SUPPORTED`. The run ends with the rival, dominant-date lines and, with `--details`, one row per later case including the 20 s turn in degrees.

`--grid` prints one CSV line per collision × rarity × tag-set reading (16 lines, the table on the result page). It takes about 20 s. `--tags original` gives 1,218 `no_sensor`, 84 collisions, 109 retained, gain +0.00056970, placebo 95th +0.01584541 (69.5%). Adding `--rarity as-scored` reproduces the first published run exactly: N=771, gain −0.00806122, date gains +0.00674464, +0.01960117 and −0.04524166, placebo 95th +0.01571344 (46.0%). `--collision mark` gives 293 retained, 45 later, gain −0.00334922 (33.0%). `--s19a-dates` (post hoc: 133a dated 2016-05-12 from its S19A `Date`) gives 463 flagged rows, 292 retained, 50 later, gain −0.00437830 (31.5%). `--by-end` gives 288 retained and −0.00827335 (21.5%). `--log-depth` gives −0.00416270 (35.5%). Every one of these ends `NOT SUPPORTED`.

`rare_turn.py --selftest` needs no data. It builds synthetic cohorts with no sensor files, with no later cases and with five later cases on one date. It prints `selftest OK` once each ends `INCONCLUSIVE` without an error. The checker verifies the SHA-256 of all three CSVs and of each MAT file against the same four manifests before parsing it. It stops on an unlisted or modified file. Its `--selftest` also confirms that refusal on tampered copies, and that a row with a click just before t0 that ends after t0 vetoes a cue under the click reading but not under `--collision=mark`. The checker takes `--tags=original`, `--rarity=as-scored`, `--collision=mark` and `--s19a-dates`. By default it prints the same exclusion counts, a gain of −0.0081516781 and one prediction pair per case. Compare those pairs with the `--details` rows. We found a maximum difference of 0.0 at nine decimals for the primary and for each flag. Its `--grid` prints n, later n, gain and beta for the same 16 readings and matches the scorer's grid.

## Reply direction on 2018 tags

```sh
.venv/bin/python -I experiments/reply_direction_2018.py "$D/S04"
```

Uses the 27 [S04](../SOURCES.md#s04-may-recordings) worksheets above, checked against [inputs.sha256](inputs.sha256), and `xlrd==2.0.2`. Expect:

- 243 sw140b rows with blank `Focal`, dropped;
- **W 0.629 [0.350–0.889]**;
- **N 0.783 [0.619–1.054]**;
- verdict *INCONCLUSIVE*;
- the no-voice-check run: *REPLICATES*.

The second implementation, written from the [plan](reply-direction-2018-plan.md), gave 0.638 and 0.810 because it uses its own random stream.

## Near-coincident codas

```sh
python3 -I experiments/near_overlap.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
```

Expect:

- 440 near codas, 38.0 % same voice;
- 1,866 far codas, 32.8 %;
- Fisher p 0.02323;
- 0 gap copies;
- verdict *INCONCLUSIVE*.

[Plan](near-overlap-plan.md).

## Third pulse energy

[T-187](../theories/current/third-pulse.md) reuses [S04](../SOURCES.md#s04-may-recordings).
Download the [27 original worksheets](#other-recordings) and the nine
original FLAC files in [this manifest](third-pulse-audio.sha256) from
the linked S04 folders. Keep the names under `$D/S04`, either together
or in `labels/` and `data/` respectively. Keep the material outside the
checkout. With FFmpeg on PATH and a Python 3.11 virtual environment
active, run from the repository root

```sh
python -m pip install xlrd==2.0.2
python -I experiments/third-pulse.py "$D/S04"
```

The script checks both SHA-256 manifests. Sheet one gives the Focal
flag in B, spacing in ms in D and arrivals in seconds from E onward.
Rows include the header as 1. Each line lists file and row, all exclusion
flags and pairs of endpoint margins in dB. Positive on both sides
counts as a hit. See the [plan](third-pulse-plan.md) for screens and
controls. For the alternate tag and date the spacing must be 2–8 ms.
No manual reassignment is needed. The old 23 are replayed by locator
only. The new selection runs from scratch.

Expect 22/23 for the old fixed windows, 39/47 before screening, 23/28
vs 11.43 under rotations after screening, and 22/28 after alignment.
Codex also recounted the main sample separately with NumPy, indexing
all seven marks at once and checking the second-nearest mark for
overlap. Both implementations found the same five misses, 80 hits in
196 shifted sequences and 19 hits after reversing every sequence.
This checks the calculation on the same sound.

The [remote transfer check](third-pulse-transfer.md#reproduction) adds
S62R, adaptive spacing and a measured-background control. The original
contrast failed to carry over to the boat recordings.
The [paired replay](third-pulse-views.md#reproduce) tests whether
an earlier pulse helps estimate a later one on a second receiver.

[T-214](../theories/failed/pace-following.md) uses the [S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV and the [S05](../SOURCES.md#s05-birth-encounter) Haifa CSV under the external directory `D`, as `$D/S01/` and `$D/S05/`. Both scripts check SHA-256 against [inputs.sha256](inputs.sha256) and use only the Python standard library. No manual decisions. From the repository root run

```sh
python3 -I experiments/pace_following.py "$D"          # about 15 s with 1,000 shuffles
python3 -I experiments/pace_following_check.py "$D"    # separate recount, no shuffles
python3 -I experiments/pace_following.py "$D" --no-screen        # earlier version
python3 -I experiments/pace_following_check.py "$D" --no-screen  # earlier version
```

Tested with Python 3.12. The [plan](pace-following-plan.md) fixes the tags, eligibility, features and criteria. By default both scripts apply a **post hoc** duplicate screen that is not in the plan. It follows the [duplicate rule](#which-recordings-count). Role-1 codas with an equal click count and every gap within 2 ms of a role-1 coda on another tag of the same day are flagged on both tags. Any event whose B history, target or caller codas touch a flagged row is blocked. Expected output from `pace_following.py`:

- Screen: 58 candidate matching pairs, 109 flagged rows (090a 8, 090b 8, 091a 8, 091b 11, 119a 37, 119b 37). These are candidate matches, not confirmed duplicates: 119 has 39 pairs for 37 rows per tag, and on 091 row 2661 matches three 091b rows at different offsets. Flagged rows are excluded conservatively.
- Reconciliation: S01 3,840 rows = 1,387 unused-tag rows + 1,593 context-only codas + 860 role-1 codas. The 860 split into 491 retained, 71 first, 17 previous period out of range, 66 no next, 0 early, 17 over 30 s, 187 no caller, 8 caller period out of range and 3 duplicate. All 3 are on 090b. S05 5,731 = 3,561 retained + 103 + 270 + 47 + 0 + 138 + 1,270 + 342 + 0.
- Leave-one-date-out: date-averaged gain −0.000388, positive on 4/7 dates, positive coefficient in 7/7 folds. Shuffle q95 +0.000572, 261/1,000 at least as good. Without 2015-03-02: −0.001403, 3/6 positive.
- Placebo on 421 events: real +0.000396 (5/7), future +0.000597 (4/7). Power check with 25% injected following: +0.016168, 6/7.
- S05: development-fit coefficient +0.020683, recording-averaged gain −0.001992, positive on 7/17.
- Post hoc split: median T/P 0.927 vs 1.031 (+0.104), shuffled median +0.090, 147/1,000 at least as large. `VERDICT: fails`. Earlier version, which took the upper central value for even-sized groups: shuffled median +0.089, 149/1,000.

Earlier version (`--no-screen`, first published): 494 retained, 0 duplicate. Gain −0.000423 (4/7, coefficient 7/7). Shuffle q95 +0.000721, with 283/1,000 at least as good. Without 2015-03-02 −0.001422 (3/6). Placebo unchanged. Power +0.015891 (6/7). S05 coefficient +0.020667, gain −0.001871 (7/17). Split shuffle median +0.087, with 123/1,000 at least as large (now +0.088 and 125/1,000 with the corrected median). `VERDICT: fails`.

`--details` lists every development event with its S01 row (header = 1), caller role, P, Q, T and the activity count. The checker prints the same counts (including the 109 disputed rows and 3 dropped events), per-date MSEs, S05 gains and the pooled observed split (0.926854 vs 1.030962, difference 0.104107; `--no-screen` 0.926950 vs 1.030556) to six decimals, with and without the screen.

## T-218 Fixed starts

Use the 27 unchanged [S04 launch worksheets](#other-recordings) in
S04 under an external directory D. Download the pinned [S01](../SOURCES.md#s01-dominica-dialogues)
and [S19A](../SOURCES.md#s19a-retagged-deployment) files there. Python
3.11+ with xlrd 2.0.2. No manual labels or repository dependencies
beyond inputs.sha256. The later sample reader follows #213.

```sh
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
python -I experiments/fixed_roles.py "$D" --rows
```

See [plan](fixed-roles-plan.md) and [result](../theories/failed/fixed-roles.md).
Pair lines give date or tag, recording, two source rows including
header, observed role change and exact change probability. Date and
total lines give recordings, codas, eligible pairs, variable pairs,
observed changes, expected changes and the add-one upper tail.
Ordered lines give recordings permitting only zero shift, variable
pairs and mean changes. Expect 107 vs 134.5814 later and 672 vs
922.9556 on development dates at zero buffer. The script repeats
with 0.2 s clearance and without two disputed sheets.

For [nearby delays](../theories/failed/fixed-roles.md#nearby-delays-with-every-role-and-time-intact)
append `--nearby` to the same command. Cell lines list date, recording,
matching rule, anchor role, intervening count, early, central and late
lists of (anchor row, target row, role change), then the exact control
fraction. Summary columns after the rule are central pairs after ties,
central and neighboring tie exclusions, supported pairs, distinct
controls, observed changes, matched mean count and difference in
fractions. Expect 96 versus 105.95522 on 264 later pairs and 609
versus 731.13930 on 1,400 earlier pairs with either side allowed.

[T-219](../theories/failed/reverse-pace.md) asks whether another voice's next coda-to-coda period follows the tag wearer's latest period. It uses only the [S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV at `$D/S01/sperm-whale-dialogues.csv`. The script checks SHA-256 against [inputs.sha256](inputs.sha256) and uses only the Python standard library. It involves no manual decisions. The [plan](reverse-pace-plan.md) fixes the tags, duplicate rule, eligibility, features and criteria. From the repository root:

```sh
python3 -I experiments/reverse_pace.py "$D"            # about 15 s with 1,000 shuffles
python3 -I experiments/reverse_pace.py "$D" --details  # adds per-REC gains on 2015-03-02 and every event row
python3 -I experiments/reverse_pace.py "$D" --as-scored  # earlier version, without the previous-coda end check
```

Tested with Python 3.12. Expected output:

- **Duplicate flags** (role 1 against role 1 on another tag of the same date): 37 each on 119a/119b and 8 each on 090a/090b. Matches against any role on the other tag: 53 on each of 119a and 119b, 23 on 090a and 22 on 090b, and 5 on each of 078a and 078c.
- **Reconciliation:** 3,840 rows = 2,453 development-tag + 577 sibling-tag (flagging only) + 810 unused. The 2,453 = 860 role 1 + 1,593 recipient codas. The 1,593 = 562 retained + 133 first + 43 previous period out of range + 113 no next + 1 early + 36 over 30 s + 693 no cue + 9 cue out of range + 2 duplicate-blocked + 1 `prev_open`. Retained by date: 23, 13, 355, 53, 104 and 14 (none on 2014-04-29).
- **Leave one date out:** gain +0.000245, positive on 2/6 dates, positive coefficient in 5/6. Shuffle q95 +0.008362, with 886/1,000 at least as good. Without 2015-03-02: −0.002426, 2/5. `Verdict: FAIL`.
- **Placebo** on 496 events: real −0.000619 (2/6) and future +0.002874 (5/6). **Third voice** on 176 events: wearer −0.006618 (1/3) and other −0.020758 (0/3).
- **Power** with 25% injected: +0.017739 (5/6). **Any-role duplicate blocking:** 541 events, +0.000213 (2/6).
- **Forward direction:** 491 retained, gain −0.000388, 4/7.
- **Median T/P by date:** listed for faster vs slower-or-equal wearer pace.

`--details` also prints the per-recording gains for 2 March 2015 (8 of 13 negative) and each event's S01 row (header = 1), date, recipient role, P, Q and T.

**End check (post hoc, after review).** The plan requires every feature coda to end by τ, with end = start + sum of gaps. The first scored version did not check this for the recipient's previous coda. It now excludes such a case as `prev_open`, after `dup_block`, in both scripts. Only one case is affected: row 3516 on sw119b001_1020, whose previous coda, row 3514, ends at 1041.468 s after τ = 1040.254 s. Row 3514's `Duration` (1.154 s) disagrees with its gap sum (8.104 s, ICI5 = 6.95 s). It is the only S01 row with a difference over 10 ms. `--as-scored` reproduces the earlier version: 563 retained, gain +0.001966 on 3/7 dates, q95 +0.010499 with 809/1,000, −0.003675 without 2015-03-02, placebo +0.005226 vs +0.000921 on 497, power +0.026253 (6/7), any-role 541 events +0.000213. Forward direction, third voice and median T/P are identical in both versions.

The plan did not cover one-click recipient codas. The primary floors their zero duration at 1 ms. A sensitivity run excludes the one such coda (row 1908) instead. The separate recount, written from the plan without reading the scorer, uses the same exclusion:

```sh
python3 -I experiments/reverse_pace.py "$D" --drop-one-click
python3 -I experiments/reverse_pace_check.py "$D/S01/sperm-whale-dialogues.csv"   # about 3 s, 200 shuffles
```

Both print 561 retained (prev_open 1, one_click 1; 103 on 2015-03-26) and a gain of −0.000161 on 2/6 dates. Without 2015-03-02 the gain is −0.003146. The placebo gives +0.002951 against −0.001353 for the real cue on 495 events. Power gives +0.017998, and the any-role sensitivity −0.000445 on 540 events. The scorer reports 915/1,000 shuffles at least as good (q95 +0.008324) and the checker 93% of 200 (seed 12345, q95 +0.008202). The checker also prints the `prev_open` row pair.

Earlier version: append `--as-scored` to both commands. Both then print 562 retained and +0.001657 on 3/7 dates, −0.005613 without 2015-03-02, placebo +0.005315 vs +0.000351 on 496, power +0.026561. The scorer reports 854/1,000 and the checker 87% of 200.

## One click inside a completed gap

[T02 results](../theories/failed/within-gap-phase.md) · [Plan](within-gap-phase-plan.md).
Use [S01](#start-with-one-file) and all 27 [S04 worksheets](#other-recordings) in their original formats. Store these outside the clone under D, with S01/sperm-whale-dialogues.csv and S04/*.xls. Add only the pinned [S19A CSV](../SOURCES.md#s19a-retagged-deployment) below. The calculators verify the original files. From the project root run the following with Python 3.11 or newer.

```sh
mkdir -p "$D/S19A" "$D/phase-out"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/retag.csv"
python3 -m venv "$D/phase-env"
P="$D/phase-env/bin/python"
"$P" -m pip install xlrd==2.0.2
O="$D/phase-out"
"$P" -I experiments/within_gap_phase.py "$D" --cases > "$O/cases.tsv" 2> "$O/summary.txt"
"$P" -I experiments/phase_recount.py "$D" > "$O/check.tsv" 2> "$O/check.txt"
"$P" -I experiments/phase_tests.py "$O/cases.tsv" "$O/check.tsv"
"$P" -I experiments/within_gap_phase.py "$D" --exclusions > "$O/skips.tsv"
```

Expect 360 matching decisions with 185 scores. Development MAE at equal date weights is 31.178 ms using the previous two gaps, 31.067 after the adjustment and 30.928 by repeating the last gap. The extra constant subtraction comparison is post hoc. The test script also constructs boundary and clock-error examples without data.

Each headerless TSV row gives excerpt, B row and click, A row and click (all one-based with header row 1), P, G, offset from the start of G to the click of A, next interval (times in ns), phase sign, synthetic sign, alternate sign, clean flag, rotated sign and first-use flag. NA denotes an unavailable value. The exclusions file lists failed positions and series without a match. Ten excluded worksheets are named separately in the summary.

## Hidden turns

[T-248 evidence](../theories/failed/hidden-turns.md) · [plan](hidden-turns-plan.md) ·
[follow-up plan](hidden-turns-checks.md) · [bounds](hidden_turns.py) ·
[selection checks](hidden_turn_checks.py)

Use only the Dominica files for [T-117](#azores-turns). Put the
[S01 dialogues](#start-with-one-file) and all 27 [S04 workbooks](#other-recordings)
under external D with the paths in [inputs.sha256](inputs.sha256).
The May files require manual retrieval. Add the [S19A](../SOURCES.md#s19a-retagged-deployment)
CSV at the root of D. The [T-117 reader](azores_turn.py) checks the
hashes. No Azores files, audio or manual labeling required.

From the repository root with Python 3.12.16 run

```sh
D="$HOME/whales2human-inputs"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/dswp-2014-2016-retagged-maor-2025.csv"
python3 -m venv "$D/turn-check"
"$D/turn-check/bin/python" -m pip install numpy==2.3.5 xlrd==2.0.1
"$D/turn-check/bin/python" -I experiments/hidden_turns.py "$D" --details
"$D/turn-check/bin/python" -I experiments/hidden_turn_checks.py "$D"
```

Expect 1,582 pairs, 739 pooled repeats and gain −0.01837664 to
+0.04870079. Best placements need 51 changes for a positive gain.
Details give unblocked marks by recording and row (header 1).
Each witness column assigns a local track, with zero reserved for
the wearer. A dash means unavailable. For scored anchors p and q
are switch probabilities and local_hidden indicates a change of
S01 number inside an A→A pair. The second command gives 894
disjoint S01 pairs, local gains +0.000877 to +0.016668, and four
number exchanges for a sign change on the full S01 set.

## T-276 Later movement

[Plan](later-motion-plan.md), [evidence](../theories/failed/later-motion.md)
and [file names and SHA-256](later-motion.sha256). Place the original
[S01 dialogues](../SOURCES.md#s01-dominica-dialogues) and all 13 listed
[S06 v2](../SOURCES.md#s06-depth-and-posture) MAT files directly in a
directory outside the checkout. Keep the file names. No manual event
choices. The seven development files come first. The last two test
tags use 12.5 Hz. The scorer checks every input before using it.

To find the MAT files, match filename in the [Mendeley v2 listing](https://data.mendeley.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2).
Use the archive download or request
`https://data.mendeley.com/public-api/datasets/msvscjgtfp/files/FILE_ID/file_downloaded?version=2`
with the top-level file id and fetch the returned URL. Retry transient
archive errors. Use the published checksums to detect partial files.

Tested with Python 3.12, NumPy 2.5.5 and SciPy 1.18.1.

```sh
python -m venv .venv
.venv/bin/python -m pip install numpy==2.5.5 scipy==1.18.1
.venv/bin/python -I experiments/later_motion.py "$D" --development
.venv/bin/python -I experiments/later_motion.py "$D" --rows
```

Expect 376 development forecasts, 64 fast and 26 improved. Later
dates give 132 forecasts, 68 fast and 39 improved. Fast errors are
.50854748 and .51849088. Tag summaries give deployment, Hz, input
rows and exclusions. Decision lines show tag, CSV line, fast flag,
no matching wearer prefix on another tag, depth over 5 m, prior
activity rise, baseline, observed log SD and squared error saved.
Date scores give total, fast, wins, history loss, adjusted loss
and mean saving for rotated flags. Fast summaries give both losses,
saving, rotated saving and the range after leaving each date out.
The final grid check repeats the two higher-rate tags at 10 Hz.

For the post-score attribution check, save the [S19A retagged CSV](../SOURCES.md#s19a-retagged-deployment)
as roles.csv in the same external directory. The script verifies its hash.

```sh
.venv/bin/python -I experiments/later_motion.py "$D" --rows --roles "$D/roles.csv"
```

Match lines list S01 line, status and S19A line where available.
Expect 65 explicit nonfocal labels with the same recording ID and
90 with the same tag and all gaps. Both give 41 blank flags. The
supported rows require a zero flag. Screened rows also exclude
possible other-tag wearer matches. Mixed summaries retain dates
with both speeds. The model stays fixed throughout.

## Heard coda

[The heard-coda test](../theories/current/heard-coda.md) uses the Dominica dialogue file from [Start with one file](#start-with-one-file). It needs no third-party package and runs in about a second. The [plan](heard-coda-plan.md) was committed before scoring. [heard-coda-targets.csv](heard-coda-targets.csv) lists the source rows of the previous, heard, target, unheard and next coda for all 169 scored wearer codas.

```sh
python3 -I experiments/heard_coda.py "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/heard_coda.py "$D/S01/sperm-whale-dialogues.csv" --challenge --details
```

Expect **131 eligible wearer codas** on the seven development dates. The mirror contrast is **Δ = +0.01402**, with a date sign-flip share of **6/128** and a rotation tail of 0.001 for the gain of +0.01494. The frozen rule prints `H1 supported`. The same-click-count subset gives G −0.00019, Δ −0.00003. The six reused dates give 38 codas, with Δ +0.01180 and 3/64. `--challenge` shows Δ = +0.00256 and 58/128 without the largest single contribution. The same option prints the coda-type counts and the absolute-error version. These checks were written after the frozen result was seen. They explain why the page calls the result inconclusive. The run then prints the review correction: wearer codas also credited to another tag's wearer that day (37 on sw119a, 8 on sw090a, 11 on sw091b) remove 2 development and 2 reused windows. The screened values are 129 codas, **Δ = +0.01472**, 6/128 and rotation 0.001; without row 3419 Δ = +0.00269 and 58/128. The reused check gives 36 codas, Δ +0.01371 and 3/64. The `disputed_wearer` column of the target table marks the four dropped windows. Reused dates follow the S19A Date field.

## Cumulative turning

[T-59](../theories/failed/cumulative-turn.md) compares two forecasts of
the tag wearer's next three seconds. See the [plan and decision log](cumulative-turn-plan.md)
and [scorer](cumulative_turn.py). Run from the repo root. Use an external
directory for the files (about 403 MB). Tested with Python 3.11.7.
The Assayag input uses the same `S19A/retag.csv` path as
[One more mark](#one-more-mark). If you downloaded the table for an
earlier revision of #59, put that same file at `$D/S19A/retag.csv`.

```sh
D="$PWD/../turn-inputs"
mkdir -p "$D/S01" "$D/S06" "$D/S19A"
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install numpy==2.3.3 scipy==1.16.2
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
F=dswp-2014-2016-retagged-maor-2025.csv
if [ ! -f "$D/S19A/retag.csv" ]; then
  curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$F" -o "$D/S19A/retag.csv"
fi
while read -r id file; do
  curl -fLsS "https://data.mendeley.com/datasets/msvscjgtfp/2/files/$id/file_downloaded" -o "$D/S06/$file" || break
done <<'FILES'
2c31b89a-60b6-49cf-8d41-097e9b534d3e sw14_106aprh10.mat
389922a9-6923-407e-8d69-f834061e4108 sw14_114bprh10.mat
db0de7b4-56c8-41eb-826a-b4d0aa7cbc72 sw14_119aprh10.mat
85d44da1-2cd0-4687-88bf-d35bede7abf4 sw15_061bprh10.mat
db5224fd-a9de-4309-a43d-734e19d1a3d3 sw15_078aprh10.mat
20d25476-9dbb-46b5-bffc-28552848707f sw15_085aprh10.mat
47108743-c5e1-4ebc-a4c4-f35ef2bf8df0 sw15_090bprh10.mat
7afdebfe-4510-4aac-b3ce-c891c653445e sw16_103aprh10.mat
FILES
"$D/env/bin/python" -I experiments/cumulative_turn.py "$D" --events --transfer
```

The two CSVs are from [Sharma et al. S01](../SOURCES.md#s01-dominica-dialogues)
and [Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment). If a direct tag
download fails, save the eight files above from [Jacobs et al. S06 v2](https://data.mendeley.com/datasets/msvscjgtfp/2)
under `$D/S06`. No manual calls to adjudicate. The script checks
[launch hashes](inputs.sha256) and [two more hashes](cumulative-turn.sha256)
before parsing. Omit `--transfer` to skip sw103a or `--events` for summaries.

- Expect 528 development forecasts. Mean absolute error in degrees is
  3.628527 without and 3.632023 with the pulse change. The rotation tail is
  448/1000. Expect 22 transfer forecasts at 4.349179 and 4.349305.
- Event lines give tag, current and previous S19A rows (header = 1), capped
  contrast in milliseconds, prior and observed turns, both predictions and
  both absolute errors in degrees. Pair lines give tag, larger and smaller
  contrast rows, turn difference and difference after subtracting the baseline.
  Each printed saving is baseline error minus extended error.
- The [F02 timing check](../theories/failed/descent-command.md#timing-check)
  uses S01 rows instead. It prints the zero-based start index, depth, pitch
  and depth changes at 20 and 30 seconds. Expect +3.09 and +4.90 m on row 1784.

For the [seven observed turns](../theories/failed/cumulative-turn.md#movement-check)
in the review, read column six of the event lines for S19A rows 412,
379, 2569, 2575, 328, 235 and 3224. Columns seven and eight are the model
predictions. The F02 rows above belong to the separate S01 table.

## Checking the measurements

The [measurement report](turn-measurement.md) and [plan](turn-source-plan.md)
challenge the [same failed forecast](../theories/failed/cumulative-turn.md).
All matches use development dates only. No manual matching or external code.

**Two-clip example, about 2 MB of audio.** Use the environment and
[S19A](../SOURCES.md#s19a-retagged-deployment) CSV from [above](#cumulative-turning).
The example needs no other annotation or sensor files.

```sh
mkdir -p "$D/S07"
W=https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be
curl -sS -fL --retry 3 --fail-early "$W/[1411-1412].wav" -o "$D/S07/#1.wav"
"$D/env/bin/python" -I experiments/turn_sources.py "$D" --example
```

Expect S19A rows 200→201, 1.475 ms in the table vs 0.08333 ms and
0.45000 ms in the two envelope searches, before capping. Peak lines
give clip, channel, mark index, delays in samples, signal to noise in dB
and peak relative to full scale in dB. The [WhAM archive](../SOURCES.md#s07-wham-clips)
does not supply the row links. Only the full run checks the other clips.

**Full check.** Use the same two CSVs and seven development sensor files
as the turn replay. The first command works without audio. For the last
two use the `W` and `S07` directory above (198 MB total). The [reader](turn_clips.py)
checks SHA-256 of concatenated binary SHA-256 digests in numeric clip order
before decoding.

```sh
"$D/env/bin/python" -I experiments/turn_sources.py "$D"
curl -sS -fL --retry 3 --fail-early "$W/[1204-1422].wav" -o "$D/S07/#1.wav"
"$D/env/bin/python" -I experiments/turn_sources.py "$D" --audio
```

- [Tag check](turn_sources.py) · Expect 266 links and 74 paired forecasts,
  six threshold disagreements, 24 strict pairs and no positive distance
  bound. Reading lines give tag, current and previous S19A rows on A then B,
  capped changes, absolute error in ms and stricter screen. Flip lines
  show uncapped differences. Agreement gives count, segment pairs,
  observed and rotated errors and a table of large flags on A then B.
- Audio · Expect 169 clip matches and 15 pairs. Clip lines give search,
  current and previous S19A rows, respective clip numbers, capped reference,
  uncapped change across both channels and each channel separately in ms,
  sample lags for each opening and shifts between and within openings.
- Forecast sensitivity · Expect 89 covered rows, five originally large,
  85 contrasts that can change. Date lines give coverage and savings with
  the replacements, best possible covered and best possible unrestricted
  test inputs, then unrestricted bounds omitting the date. With audio,
  expect refit savings of −0.002046° and −0.004107°, and an upper bound of
  0.032252° rounded up for selective refits at 256 intervals. The replay
  also prints bounds with 1 and 4,096 intervals and checks them against
  direct fits including 200 seeded mixtures per date.

## Turn reversal

[T-103 results](../theories/failed/turn-reversal.md) · [Plan before scoring](turn-reversal-plan.md) · [Replay script](turn_reversal.py)

Use Python 3.11 (tested with 3.11.9), NumPy 1.26.4 and SciPy 1.16.2. Download these eight processed files from [Jacobs et al. S06 v2](../SOURCES.md#s06-depth-and-posture) into `$D/S06` outside the checkout. This is the only manual data step. The replay checks the [seven development hashes](inputs.sha256), the separate sensor file and the [S19A CSV](../SOURCES.md#s19a-retagged-deployment). No manual relabeling is needed.

| Stage | Files |
| --- | --- |
| Development | `sw14_106aprh10.mat`, `sw14_114bprh10.mat`, `sw14_119bprh10.mat`, `sw15_061bprh10.mat`, `sw15_078aprh10.mat`, `sw15_085aprh10.mat`, `sw15_090bprh10.mat` |
| Separate day, now scored | `sw16_103aprh10.mat` |

From the clone root in a POSIX shell, set up the external directory and environment, place the sensor files as above and run the final command.

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S06"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/retag.csv"
python3 -m venv "$D/turn-env"
"$D/turn-env/bin/python" -m pip install numpy==1.26.4 scipy==1.16.2
"$D/turn-env/bin/python" -I experiments/turn_reversal.py "$D/retag.csv" "$D/S06" --details --transfer
```

Omit `--transfer` for the seven development deployments alone. Expect **44 reversals in 322 forecasts on six dates**, with 142 larger squared errors after adding the cue. Date-balanced Brier scores are 0.26803886 and 0.26600203. Whole-date flips give 11/64 and within-date rotations 286/999. Without the single-case date expect 0.15584904 and 0.15578189. The separate 12 April 2016 tag has 0/3 reversals, 0.01470841 and 0.01396973. This previously studied day is now spent for T-103 too.

`--details` prints a reason for each excluded incoming mark and both predictions for each accepted row. The S19A header counts as row one. Ticks are tenths of a second. The first two heading steps are signed in degrees. The future column has been multiplied by the direction of the prior turn, so values ≤−3 are reversals. `continuing` and `distinct` mark the two planned checks. `worse` flags higher squared error with the cue. Truncated marks overlap other counts. Rotations use NumPy's default generator with seed zero and allow zero shifts.

For a direct check on row 3228 use tick 100093 in sw14_106a. Average unit vectors from the five heading samples immediately before ticks 100053, 100073, 100093 and 100133. The three successive angular changes should be −1.41°, −2.28° and +25.73°. Also compare ticks 100083 and 100093 to see why the last second matters.

## Rapid impulses before contact

[GUDBK tests and reproduction](../theories/failed/gudbk.md) compare first contact with two earlier windows. See the [plan](gudbk-plan.md), [audit replay](gudbk.py) and [remote waveform screen](gudbk_audio.py).

## Ali and Daren

[T-130](../theories/failed/sparring.md) reads the embedded plots directly
from [S130](../SOURCES.md#s130-mauritius-sparring). From the checkout in
a Python 3.11 virtual environment, keep the original PDF outside the tree.

```sh
D="$HOME/whales2human-inputs/S130"
mkdir -p "$D"
python3 -m pip install pypdf==6.0.0 Pillow==11.3.0 numpy==1.26.4 scipy==1.16.2
curl -fLsS --retry 2 https://arxiv.org/pdf/2609.12593v1 -o "$D/paper.pdf"
python3 -I experiments/sparring.py "$D/paper.pdf" --details
python3 -I experiments/sparring.py "$D/paper.pdf" --details --review-times 34.52444 34.65073 34.76273 34.99713
```

The script checks the file hash, panel dimensions and all four track
counts. It reads the original pixel arrays without rendering a PDF page.
Tick centers and color calibration are fixed in the
[plan](sparring-plan.md). No manual point selection. Expect Ali/Daren
counts 102/95 and 82/53. Of 31 forecasts, 30 have marked targets. With
equal scene weights, both trends give 0.76875 clicks mean absolute error
and adding level gives 0.90561. Expect 138/200 rotations no worse.

Each detail row gives the boundary in recording seconds, both half-second
counts for Ali then Daren, change in Daren’s peak dB, baseline and updated
forecasts, target or `missing`, then absolute errors in header order.
Omission locators give the scene, whale and column relative to pixel
964 of the embedded image. The first run uses only the figures.

The second run substitutes the four track 4 seconds in the
[review](https://github.com/DenisSergeevitch/whales2human/pull/130#pullrequestreview-6431604142)
for their unique matches within one pixel. It keeps the plotted levels.
Expect the same 30 scores, changed histories at 35.0, 35.5 and 36.0 s
and equal-scene errors 0.75625 vs 0.87648 with 128/200 rotations no worse.
This checks the specified boundary. The full validated files were unavailable.

## Peak position

[T-150](../theories/current/peak-position.md) uses the [S101B supplement](../SOURCES.md#s101b-buzz-tables)
and [S101T experiment windows](../SOURCES.md#s101t-paired-tag-times).
The default uses [recording origins](../theories/current/peak-position.md#recording-origins)
from [S148M](../SOURCES.md#s148m-norwegian-minute-records).
Run from the checkout with Python 3.11 or newer. No third-party packages.
Keep the original ZIP outside the repository. The script verifies its
SHA-256 and reads only the two CSVs.

```sh
D="$HOME/whales2human-inputs/S101B"
mkdir -p "$D"
curl -fLsS --retry 2 'https://public-pages-files-2025.frontiersin.org/articles/417124/file/Data_Sheet_1.ZIP/417124_supplementary-materials_datasheets_1_zip/1' -o "$D/feed1.zip"
python3 -I experiments/peak_position.py "$D/feed1.zip" --details
python3 -I experiments/peak_position.py "$D/feed1.zip" --attachment-clock --details
```

With recording origins expect 48/66 on 182 and 17/52 on 186.
History → adjusted vs rotated gives 18.7866 → 17.8309 vs 17.6116
and 10.4389 → 9.7688 vs 8.9609 percentage points. Equal-pair gain
0.8129. Of 58 old scored cases, 36 keep their assignments, 14 change
donor and 8 drop out. Fifteen enter.

With attachment times expect 41/60 and 17/52 scored forecasts. Mean absolute errors in percentage
points of a buzz are 18.1938 → 17.2655 vs 17.0129 rotated on pair 182
and 10.4389 → 9.7688 vs 8.9609 rotated on 186. Equal-pair gain 0.7992.
The script also reports ties, clock shifts, depth restrictions and omissions.

Each detail line gives the window number in the [plan](peak-position-plan.md),
two prior B row IDs, A and target IDs, seconds since A ended and both
forecasts as percentages. Then come the observed percentage and five
errors or an exclusion reason. No hand edits. Table 3.7 prints 17:0035 for
the 17:00:35 attachment. Both nights have been studied previously.

To recheck the origins, run the existing [clock audit](buzz_clock_check.py)
on the same ZIP and the minute archive. We tested the following optional
step in a Python 3.11 environment.

```sh
python3 -m pip install rdata==1.1.0 numpy==1.26.4 pandas==2.2.3 xarray==2024.10.0
curl -fLsS --retry 2 https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/minute.Rd"
python3 -I experiments/buzz_clock_check.py "$D/feed1.zip" "$D/minute.Rd"
```

In tag order 182a, 182b, 186a, 186b expect offsets of −282, 0, 0,
+5 seconds and 141, 87, 182, 278 covered starts matched respectively.

## T-190 Early renewal

Download the unmodified [S101B Data Sheet 1](../SOURCES.md#s101b-buzz-tables)
outside the checkout as sheet.zip. Python 3.10+ standard library only.

```sh
python -I experiments/renew.py ../sheet.zip --rows
```

See the [plan](renew-plan.md) and [result](../theories/current/renew.md).
Expect 8, 12, 9 and 11 cases. Each detail line gives tag, target, prior,
donor, their flags in that order, baseline and adjusted probabilities,
and reduction in squared error. Recipient counts use (donor, target).
Date rows show day, donor shift in seconds, first-use restriction, count,
baseline Brier loss, gain and mean rotated gain. Both dates have zero
baseline loss and gain about -0.000451. No manual labels required.

## One pulse during overlap

[Plan](overlap-pulse-plan.md) · [T03 report](../theories/failed/overlap-pulse.md) · [#283](https://github.com/DenisSergeevitch/whales2human/pull/283).

Use an external directory D. Put the original 27 [S04 worksheets](#other-recordings) in D/S04. From the [authors' audio folder](../SOURCES.md#s04-may-recordings) add six FLAC files there with stems sw140a_Coda_15, sw140a_Coda_2, sw140b_Coda_11, sw140b_Coda_13, sw140b_Coda_25 and sw143a_Coda_4. Both implementations verify [sheet](inputs.sha256) and [audio](may-audio.sha256) hashes. The manual step is selecting the original files. No listener labels or manual waveform adjustments are needed. Tested with Python 3.14.6 from the repository root.

```sh
python3 -m venv "$D/overlap-pulse-env"
P="$D/overlap-pulse-env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0 xlrd==2.0.2
"$P" -I experiments/overlap_pulse.py "$D" > "$D/primary.tsv" 2> "$D/pulse-summary.txt"
"$P" -I experiments/pulse_recount.py "$D" > "$D/second.tsv"
"$P" -I experiments/check_overlap_pulse.py "$D/primary.tsv" "$D/second.tsv"
```

Expect all four lists to agree on 33 decisions. In pulse-summary.txt the .70 sw140 line has 15 positives with 7 B only, 1 A only, 1 both and 6 neither. The sw143 line has 1 neither. The headerless TSV columns are clip, B row, k, A row, j, delay to the next B mark, B and A centers, shifted B and A centers and clean flag. Rows include the header, clicks count from one. Center lists are comma-separated samples relative to k (shifted lists relative to k plus two seconds), at 60 samples per ms. NA is no next mark or no candidate in a complete search. X means unavailable search. As an optional cross-check pass the [#242 cases file](https://github.com/weals-theater/whales2human/blob/717942eee96888c376759d7b9f6ca59cef028a72/experiments/README.md#one-more-mark) as the third argument to check_overlap_pulse.py.

## The same cue on two tags

[Plan](phase-witness-plan.md) · [T02 results](../theories/failed/phase-witness.md) · [#303](https://github.com/DenisSergeevitch/whales2human/pull/303)

Use only the [S01 dialogue CSV](#start-with-one-file) under the external directory D. Both scripts check its hash. Use Python 3.11 or later from the repository root. No third-party packages or manual matches are required.

```sh
python3 -I experiments/phase_witness.py "$D" > "$D/witness.tsv" 2> "$D/witness.txt"
python3 -I experiments/witness_recount.py "$D" > "$D/other.tsv" 2> "$D/other.txt"
python3 -I experiments/check_phase_witness.py "$D/witness.tsv" "$D/other.tsv"
```

Expect 37 B pairs, 17 matched A prefixes and 16 full recoveries. The first log lists every failure by row, counts by recording, clock perturbations, controls and mean absolute errors in ms. Both headerless tables give left and right B rows, k, left A row and j, left sign, right local A row and j, right sign, matched A flag, full match flag and left and right next B gaps in ns. Rows count the header and click indices start at one. Positive means late. NA means the right local gate failed or the following mark was unavailable. Optionally pass the [#242 pairs.txt file](https://github.com/weals-theater/whales2human/blob/717942eee96888c376759d7b9f6ca59cef028a72/experiments/README.md#one-more-mark) as the third argument to check_phase_witness.py to check all B keys and continuation flags.

## Paired stay-down

[T-325 report](../theories/failed/paired-stay.md) · [plan](paired-stay-plan.md) ·
[script](paired_stay.py) · [independent check](paired_stay_check.py)

Keep the [S01 CSVs](#start-with-one-file) (`sperm-whale-dialogues.csv` and `DominicaCodas.csv`) in `$D/S01`. Put the [S19A table](../SOURCES.md#s19a-retagged-deployment) in `$D/S19A`. From [Jacobs et al. v2](../SOURCES.md#s06-depth-and-posture), download these 13 `prh10.mat` files manually to `$D/S06`: 106a, 106b, 119a, 119b (`sw14_`), and 078a, 078b, 078c, 090a, 090b, 091a, 091b, 100a, 100b (`sw15_`). Both scripts verify every input against [inputs.sha256](inputs.sha256). Apart from that download, there are no manual steps. Tested with Python 3.12, NumPy 2.2.2 and SciPy 1.15.2.

```sh
python3 -m venv "$D/stay-env"
"$D/stay-env/bin/python" -m pip install numpy==2.2.2 scipy==1.15.2
"$D/stay-env/bin/python" -I experiments/paired_stay.py "$D"
"$D/stay-env/bin/python" -I experiments/paired_stay_check.py "$D"
```

Expected output:

- 109 flagged duplicate rows.
- Offsets −1870.161 (119), −2466.838 (078a→c), −1449.714 (090) and −2000.202 s (091). 106, 078a→b, 078b→c and 100 have no anchor.
- 665 caller candidates, 31 caller events and 9 blocked. Of the excluded candidates, 152 are at ≤10 m at the fifth click and 71 have a conflicting click among clicks 1–5.
- 38 recipient candidates, 12 scored.
- Primary: fast 8/8 away and slower 0/4 away. Sound 12, descent 10. Within-tag p 0.1000000000, stratified p 0.2500000000.
- Later-tag caller control: 9/10 against 6.3333, p 0.1111111111. Its movement baseline is the caller's own descent (also 9/10), not a recipient's.

`EVENT` lines give caller tag, S01 row (header is row 1), date, fast, descending and away. `CASE` lines give caller tag, row, recipient tag, fast, recipient descending, caller descending and recipient away. The check also prints the 10 duplicate-blocked cases (`blocked duplicate`) and exact fractions for each p value. `--test` runs only the built-in checks: samples after the cutoff cannot change depth or the descent flag, and a collision on click 6 cannot change which opening is selected (synthetic tag).

Earlier version (post hoc correction after review): add `--full-row-eligibility` to either script to check gaps and conflicting clicks on every click of a row, as first published. It gives 150 shallow and 73 conflicting-click exclusions. Every other number is unchanged. Add `--cue-window-only` to reproduce the first duplicate block, which missed a flagged cue row starting before its excursion start. It changes nothing on these data. With both flags, the output matches the first published run.

## Sudden movement after a coda

[T-286](../theories/failed/sudden-move.md) · [Plan](sudden-move-plan.md) ·
[S01](../SOURCES.md#s01-dominica-dialogues) · [S19A](../SOURCES.md#s19a-retagged-deployment) ·
[S06](../SOURCES.md#s06-depth-and-posture) · [S18](../SOURCES.md#s18-tag-fields).
Place both S01 CSVs, the S19A table and the 13 S06 files `sw14_106a`, `106b`,
`119a`, `119b`, `sw15_078a`, `078b`, `078c`, `090a`, `090b`, `091a`, `091b`,
`100a`, `100b` (`prh10.mat`) under `$D`. Both scripts verify SHA-256 against
[inputs.sha256](inputs.sha256). No manual decisions.

```sh
python3 -m venv "$D/jerk-env"
"$D/jerk-env/bin/python" -m pip install numpy==2.2.2 scipy==1.15.2
"$D/jerk-env/bin/python" -I experiments/sudden_move.py "$D" --details
"$D/jerk-env/bin/python" -I experiments/sudden_move_check.py "$D"
```

The scorer first runs a self-test showing that no sample after the moment
can change a feature. Expect 109 flagged wearer rows; development
**1,897 candidates = 391 retained + 1,126 absent sensor files + 14
cross-view duplicates + 34 outside the span + 332 spacing**; date-mean
Brier gain **−0.001344** (1/4 positive); pooled D **−0.0128**, 95%
[−0.0754, +0.0449]; rotation p **0.710**; own-coda D +0.0579; verdict
**FAILED**. `--details` lists each retained cue with its S01 row (header is
row 1), REC, first and last click times, whether any wearer click is
*annotated* from PRE to 2 s after the coda (S01 is partial, so 1 does not
mean the wearer was silent) and the four window outcomes. The
second implementation prints the same counts and contrasts. It minimizes
the same ridge objective, `log loss + 0.5 × 1.0 × Σ slope²`, with L-BFGS-B
instead of Newton steps. Its Brier gains agree with the scorer's within
0.000003 (date mean −0.001343). An earlier version penalized twice as hard;
its gains differed by up to 0.0005 (date mean −0.001333). Its bootstrap
intervals differ slightly because it uses another seed. Tested with Python
3.12.3, NumPy 2.2.2 and SciPy 1.15.2.

## Signed turns

[T-309](../theories/failed/turn-sign.md) predicts the signed change in
heading over five seconds. Use the [vertical gap setup](#vertical-gap)
with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. Keep the S01 file
at `$D/S01/sperm-whale-dialogues.csv`, all 12 manually obtained S06
`prh10.mat` files under `$D/S06` and S19A at `$D/Assayag/roles.csv`.
The T-49 loader verifies their hashes.

```sh
"$D/gap-env/bin/python" -I experiments/turn_sign.py "$D" --details --check
```

Expect 31 cases, 29 active. The equal-date absolute circular error is
9.304583° against 9.054200° for repeating the previous change and
7.771335° for holding course. The 576 shifts include 144 ties and
no improvement. See the [plan](turn-sign-plan.md) and
[checks before and after scoring](turn-sign-checks.md).

## T-314 sequence on held-out dates

[Report](../theories/failed/sequence-heldout.md) · [plan](sequence-heldout-plan.md) ·
[primary script](sequence_heldout.py) · [post hoc checks](sequence_heldout_explore.py) ·
[independent check](sequence_heldout_check.py)

Place the [S19A retagged table](../SOURCES.md#s19a-retagged-deployment)
at `$D/Assayag/roles.csv` outside the checkout. It must have SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Run from the repository root with Python 3.11+ and NumPy (tested with
Python 3.13.13 and NumPy 2.4.6). No network call and no manual
selection.

```sh
D="$HOME/whales2human-inputs"
python -I experiments/sequence_heldout.py "$D/Assayag/roles.csv"
python -I experiments/sequence_heldout.py "$D/Assayag/roles.csv" --details
python -I experiments/sequence_heldout_check.py "$D/Assayag/roles.csv"
python -I experiments/sequence_heldout_explore.py "$D/Assayag/roles.csv"
```

The primary script checks the hash, the 14 dates, pair adjacency, the
published seven-second `past_codas` chains and published `CI`. Expect
3,933 rows, 23 tags, 14 dates, 752 forward pairs, 751 eligible forward
pairs and 411 eligible non-overlapping primary pairs; one primary pair
is excluded because its target ICI2 is zero. Date-equal MAE for the
primary ICI1 target is M0 0.14711800, M1 0.05550740, M2 0.06424549
and M2F 0.05758454 s. The M2-M1 difference is +0.00873808 s, M2 wins
on 1/14 dates, and the exact two-sided sign-flip p is 0.0144043. The
future-sequence placebo difference is +0.00207714 s with p 0.307373.
`--details` prints per-date MAE for every model and prints the
secondary targets. The fixed seven/seven date split, one-tag-per-date
sensitivity and shuffled five-fold diagnostic are also printed.

The independent check rebuilds the pairs, dates, recipient seven-second
chain and feature matrices by a separate path and uses an augmented
design matrix with `numpy.linalg.lstsq`. It prints the same 411
primary pairs and the same M1/M2 date MAE and MSE to printed precision,
plus the same sign-flip p (236 of 16,384 assignments). It reports
1,107 finite published `CI` rows with no mismatch. The result is a
failure of the added preceding sequence
[beyond the recipient's own recent codas and current focal coda on
held-out dates](../theories/failed/sequence-heldout.md). The
`sequence_heldout_explore.py` script is post hoc and does not change
the frozen primary test. It prints the penalty sweep, single-feature-
family additions and the public notebook-like all-direction sample.
Its expected primary-sample penalty sweep leaves every M2 value above
M1; the best is 0.05741822 at alpha 100. The public-like length-11
ICI1 sample has 227 rows across 10 dates; current-only LODO MAE is
0.09583711 and past-plus-current is 0.09973699.

## Age and distance to a newborn

[T-320](../theories/failed/age-distance.md) · [Plan](age-distance-plan.md) ·
[S05](../SOURCES.md#s05-birth-encounter) · [S237M](../SOURCES.md#s237m-newborn-contacts).
Run from the root in a POSIX shell, Python 3.14. Keep inputs and output
outside the checkout. The export follows [T-237](#newborn-contact).

```sh
D="$(mktemp -d)"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install pymupdf==2.3 openpyxl==3.1.5 pypdf==7.4.2
curl -fsSL --retry 2 'https://nul.repository.guildhe.ac.uk/id/eprint/2887/1/Science_Maalouf_sperm-whale-birth-nonkin-cooperation.pdf' -o "$D/birth.pdf"
curl -fsSL --retry 2 'https://pmc-oa-opendata.s3.amazonaws.com/PMC13022504.1/41598_2025_27438_MOESM1_ESM.xlsx' -o "$D/birth.xlsx"
"$P" - "$D" <<'PY'
import csv, openpyxl, sys
from pathlib import Path
d = Path(sys.argv[1])
book = openpyxl.load_workbook(d / "birth.xlsx", read_only=True, data_only=True)
with (d / "Haifa.csv").open("x", encoding="utf-8", newline="") as out:
    csv.writer(out).writerows(book.active.iter_rows(min_row=2, values_only=True))
book.close()
PY
"$P" -I experiments/age_distance.py "$D/birth.pdf" "$D/Haifa.csv" --details > "$D/results.txt"
"$P" -I experiments/check_age_distance.py "$D/birth.pdf" "$D/birth.xlsx" "$D/results.txt"
```

The [scorer](age_distance.py) reports the guarded lead first. Expect
38 times, 410 comparisons, projected error .963124 → .967379, 794/900
rotations at least as good. Short lead 37 times, 409 comparisons,
.951106 → .948982. Omit `--details` for a short report to the terminal.
The full output lists time since birth in seconds, file suffix, CSV
line (header 1), span in seconds, competing mark, pair count, saving
and caller bounds. Each `pair` line gives time, younger and older
whales, observed contrast, projected and updated contrasts, then
absolute errors for holding, projecting, updating the young, constant
reduction and updating both. Fruit and Lady abbreviate Fruit Salad
and Lady Oracle. YoY is the young of year.

`continuous probes` counts every window boundary and midpoint for a
common shift of all three origins between −60 and +60 s. Positive moves
the files later. Only intervals contribute duration. Expect 6,413 and
5,701 checks respectively. The guarded rule never saves .02 lengths.
The short lead saves .02 and beats holding over 3.66833 s in total,
entirely between −49.50592 and −37.77375 s.

The [checker](check_age_distance.py) reads PDF operators and workbook
rows independently. It checks both sets of printed cases and repeats
the hindsight fit in integer steps. Expect 4,229 individual points,
543 plotted times and 542 matches to Figure S8D. Figure 4E on PDF
page 16 uses the 0–10 ticks (6.429 points apart) and filled marker
centres. Time labels are rounded. Anchor x = 94.232 and 248.654 pt
to 1416.363 and 10473.915 s from S8D on page 30. The first stretch
spans 117.420 pt in 652.076 s, giving .18007 pt/s. The checker also
uses S8D times directly in plotted order. Only the final 4E point
lacks a corresponding time and falls outside all scored windows.
Age grouping, panel labels and approximate audio origins are fixed
in the plan. No manual marking or original drone tracks needed.

## T-322 Contact clock

[Plan](contact-clock-plan.md) · [Results](../theories/failed/contact-clock.md)

Follow [Newborn contact](#newborn-contact) above through the PDF
download and workbook export. With the same environment, run from
the repository root (tested on Python 3.14.7).

```sh
"$P" -m experiments.contact_clock "$D/birth-accepted.pdf" "$D/Haifa.csv" --rows
```

Expect 105 nominal forecasts, 86 stable with 10 fast at ±1 s and
none stable at ±60 s. The real sweep gives 17,353 probes and zero
joint passes. Continuous and integer lines give radius, always
eligible, can flip, stable, same row, fast cases that can disappear
or flip (two columns), stable fast and same fast row. Window lines
give radius in half-nanoseconds, video second, file, CSV row, fast,
can disappear, can flip and distinct valid assignments. Sweep lines
give offset in half-nanoseconds, cases and total saving in 24ths
of a contact. Margins and band edges use seconds. No new manual
clock readings or image annotations.

## Spectral outcome selection

[T-58 / T-168 audit, commands and exact checks](runs/2026-12-20-spectral-selection/RUN.md): missing outcomes, two copy rules and a cross-table provenance check. No original recordings or source rows are distributed.

## T-329 Regional rhythm and turning

[Question and result](../theories/failed/dialect-turn.md) ·
[Plan and changes](dialect-turn-plan.md) · [Scorer](dialect_turn.py)

Run from the checkout in a POSIX shell. Tested with Python 3.14.6.
Use original bytes outside the checkout. First check the regional
comparison with [S01](../SOURCES.md#s01-dominica-dialogues),
[S02 v2](../SOURCES.md#s02-pacific-codas),
[S28V v1](../SOURCES.md#s28v-caribbean-codas) and
[S03](../SOURCES.md#s03-galapagos-codas).

```sh
D="$(mktemp -d)"
mkdir -p "$D/S01" "$D/S02" "$D/S03" "$D/S06"
python3.14 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 openpyxl==3.1.5
CETI=https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data
curl -fsSL "$CETI/DominicaCodas.csv" -o "$D/S01/DominicaCodas.csv"
curl -fsSL 'https://osf.io/download/9hwmj/?version=2' -o "$D/S02/pacific_coda_data.csv"
curl -fsSL https://ndownloader.figshare.com/files/35056751 -o "$D/rsos211737_si_002.xlsx"
curl -fsSL https://osf.io/download/tgn2u/ -o "$D/S03/codasp.galapagos.20260423.csv"
"$P" -I experiments/dialect_turn.py "$D" --regional-only
```

Expect order 12 score +.4622229, 34 −.2075824 and Caribbean minus
Galápagos +.2689003 (+.3241509 for five clicks only). Keep the same
shell variables. Add the S01 dialogue, [S19A](../SOURCES.md#s19a-retagged-deployment)
and 14 [S06 v2](../SOURCES.md#s06-depth-and-posture) files. Download
the named MAT files individually (635 MB) or extract them as below
from the full archive (about 3 GB).

```sh
curl -fsSL "$CETI/sperm-whale-dialogues.csv" -o "$D/S01/sperm-whale-dialogues.csv"
F=dswp-2014-2016-retagged-maor-2025.csv
curl -fsSL "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$F" -o "$D/$F"
curl -fsSL --retry 2 https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2 -o "$D/jacobs.zip"
for tag in 14_106a 14_114b 14_119b 15_061b 15_078a 15_085a 15_090b 16_103a 15_091b 15_097a 15_100b 16_115b; do
    unzip -jn "$D/jacobs.zip" "*/sw${tag}prh10.mat" -d "$D/S06"
done
for tag in 16_133b 16_134a; do
    unzip -jn "$D/jacobs.zip" "*/sw${tag}prh13.mat" -d "$D/S06"
done
OPENBLAS_NUM_THREADS=1 "$P" -I experiments/dialect_turn.py "$D" --later --details > "$D/turn.txt"
grep -E '^(dev |transfer |spent |clock -10|103a unresolved|case (119b 3558|078a 1345) )' "$D/turn.txt"
```

No manual matching. SHA-256 checks use [launch hashes](inputs.sha256),
[motion hashes](lead-runs/motion.tsv) and three additional pins in
the scorer. Omit `--later` to use only the seven development tags
through 090b. Omit `--details` for summaries. With both flags, expect
2,441 `exclude` lines with first reason and 738 `case` rows plus a
header. Row numbers count the CSV header. The first row locator is
S01 except on 103a, where both are S19A. The second is always S19A.
After the order come observed degrees, both predicted degrees, both
squared log errors and subset flags. A larger second loss is a miss.

| Group | Improved | Context → plus order | Earlier saving |
| --- | ---: | ---: | ---: |
| dev | 261/572 | .22084395 → .22185358 | +.00870149 |
| transfer | 20/34 | .32624964 → .31382775 | −.00047340 |
| spent | 60/132 | .15382491 → .15702199 | −.00359590 |

On 103a the gain with scores zeroed should be .01223684 vs .01242189
as recorded. The two fixed-fit rotation lists include the original first.

## T-362 Deep rise

Set `D` as in [Start with one file](#start-with-one-file). Place the
[S01](../SOURCES.md#s01-dominica-dialogues) dialogue and
`DominicaCodas.csv` files in `$D/S01`, the
[S19A](../SOURCES.md#s19a-retagged-deployment) table in `$D/S19A`
and the [S06](../SOURCES.md#s06-depth-and-posture) v2 10 Hz files in
`$D/S06`: the 13 frozen tags 106a, 106b, 119a, 119b, 078a, 078b, 078c,
090a, 090b, 091a, 091b, 100a and 100b, plus the post hoc tags 061b,
085a, 114b, 097a, 114a and 115b (19 in all). Both scripts check every input against
[inputs.sha256](inputs.sha256). No manual decisions. Tested with
Python 3.12.3, NumPy 2.2.2 and SciPy 1.15.2.

```sh
python3 -m venv "$D/deep-env"
"$D/deep-env/bin/python" -m pip install numpy==2.2.2 scipy==1.15.2
"$D/deep-env/bin/python" -I experiments/deep_rise.py "$D"
"$D/deep-env/bin/python" -I experiments/deep_rise_check.py "$D"
```

`DominicaCodas.csv` is the file at Project-CETI/sw-combinatoriality
revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e` credited under
[S01](../SOURCES.md#s01-dominica-dialogues); it supplies the dates through
the plan's `codaNUM2018` join. The scorer's second line is a post hoc
cross-check against the S19A `Date` column: expect `19/19`.

[Plan](deep-rise-plan.md) and [interpretation](../theories/current/deep-rise.md).
The scorer runs its self-tests and then prints a table of grid times
by tag and exclusion reason. Expect 47,207 = 46,823 excluded + 384
retained, 109 flagged duplicate rows and 97 blocked times. The
primary table follows: 148 cue times, 0 rises, a 30 s speed range of
+0.80 to +1.73 m/s (all descending), no scorable date and
`VERDICT: evidence gap`. The descriptive tables give deep annotated
times by state (84 rising, 0 level, 384 descending), all covered
deep times on the main 10 s grid (3,987 level, 1,318 of them followed
by a rise; 11,587 rising, equal to the rising exclusion; earlier
off-grid version from sample 304: 3,989 level, 1,324 rises) and the
depth and window sensitivity grid. A post hoc audit (added after review) reads the wearer's state at each unflagged coda's own last click: 604 deep codas, 149 rising, 0 level, 455 descending (first click: 151, 0, 453; 956 shallow, 59 outside coverage). Coverage ends 30 s before each raw W02 release flag
listed in the plan (for example 10 × (30655 − 30) samples on 106a). A post hoc
sensitivity (added after review) prints the literal reading, with the listed
values taken as the cut (margin 0 s): expect coverage 6,426, retained 385,
cue 148, rises 0/148 and 0/237, 0 scorable dates and `evidence gap`; on 16 tags
694 retained, 12/306 and 0/388, 1 scorable date and `evidence gap`. The
checker prints the same counts in its two "literal coverage" blocks. The last table is the non-frozen
20 m / 300 s model cross-check, with an equal-date gain of
−0.00183963. The checker prints the same reason counts and per-date
gains for the primary and 20 m / 300 s sets.
A post hoc extension follows in both scripts. It adds 061b, 085a and 114b,
which were unavailable at first scoring, under the same rules with W02
release flags (26830, 34260 and 23390 s). Expect 11,407 = 11,098
excluded + 309 retained, 0 blocked times, 158 cue times and 12 rises.
On 061b expect 229 retained, 145 cued, 40 level (all cued) and 12 rises
(all cued, 11 from level) in three runs at 15760–15790, 15930–15960 and
17780–17810 s. The coda-time audit on the added tags gives 725 deep codas at the last click: 281 rising, 113 level (110 another voice), 331 descending. The frozen rule on all 16 tags gives 693 retained, 306
cue, 12 rises, 1 scorable date (2015-03-02) and `VERDICT: evidence gap`.
The checker prints the same counts and per-date gains for the added and
16-tag sets.
A second post hoc extension (added after the recount by @siriusfreak)
adds 097a, 114a and 115b, which had no local S06 file at first scoring.
Place `sw15_097aprh10.mat`, `sw14_114aprh10.mat` and `sw16_115bprh10.mat`
in `$D/S06` as well; their hashes are in [inputs.sha256](inputs.sha256).
Expect 7,696 = 7,634 excluded + 62 retained (097a 32, 114a 0, 115b 30),
40 cue, 0 rises, coverage ends 25,164.8, 27,779.9 and 3,304.6 s, and 89
deep codas at the last click (1 rising, 0 level, 88 descending). The
frozen rule on all 19 tags gives 66,310 grid times, 755 retained on 10
dates, 346 cue, 12/346 rises after a cue and 0/409 otherwise, 1 scorable
date and `VERDICT: evidence gap`; the literal coverage reading gives 756
retained and 0/410. The scorer ends with a `SUMMARY` line. The checker
prints the same counts for the added, 19-tag and 19-tag literal sets.
134a stays excluded: its only S06 file is 12.5 Hz.
Both scripts also apply a post hoc direction check (added after review)
before any support verdict: the equal-date mean of the rise rate after
the cue minus without it must be > 0, else `refuted (opposite direction)`.
Their self-tests include a synthetic reverse case (gain +0.24562090,
3/3 wins) that must be refuted. The checker prints `gate: evidence gap`
for the primary, added and 16-tag sets; no verdict changes.

## T-330 Buzz ending comparisons

[Plan](end-decoys-plan.md) · [Results](../theories/failed/end-decoys.md)

Save [S101B Data Sheet 1](../SOURCES.md#s101b-buzz-tables) outside
the checkout. From the root with Python 3.11+ and no extra packages, run

```sh
python -m experiments.end_decoys ../sheet.zip --rows
```

Reuse [T-246](buzz_ends.py) for the checksum, CSV reader, clocks
and nominal comparison. Only btab enters the shifted decisions.
Expect 387234724 of 1910641056 disjoint scores at least three.
Setting lines give date code, translated tag, signed seconds and
interior margin. Trio lines give the fixed tag and shift for the
alphabetically first remaining tag with its opposite for the other.
Both end with decisions, outcome ties, raw wins and losses, disjoint
wins and losses, counts also excluding positive-length window overlap,
and maximum disjoint comparisons ignoring direction. Witness lines
give B/A/age with the positive cue first. Tail lines give margin,
score type, dates, observed score, hits, total and fraction.

A separate local check parsed decimal btab times, located B decisions
from each A interval by binary search and enumerated compatible subsets
directly. It matched the counts for all 3,794 original shifts and
726 extra trio shifts, the primary total and the no-loss and opportunity
counts. No manual pairing.

## T-345 S58B vowel depth and S82R URN audit

[T-345](../theories/current/ship-noise-vowel-audit.md) (plan:
[ship-noise-vowel-depth-plan.md](ship-noise-vowel-depth-plan.md)) uses
[S82R](../SOURCES.md#s82r-recording-identifiers) (`Results.xlsx` and
`codasp_w_urn.csv` at commit `3c0fe9dc...`),
[S58B](../SOURCES.md#s58b-spectral-labels) (`codamd.csv`), and
[S06 v2](../SOURCES.md#s06-depth-and-posture) `.mat` files stored outside
the checkout. Run from the repository root with Python 3.11+, `numpy`, and
`scipy` (no third-party Excel package required).

```sh
curl -fsSL https://raw.githubusercontent.com/Project-CETI/Database-for-ship-noise/3c0fe9dc49c08c315995ae92e4de9045e07f2b82/Results.xlsx -o "$D/S82R/Results.xlsx"
curl -fsSL https://raw.githubusercontent.com/Project-CETI/Database-for-ship-noise/3c0fe9dc49c08c315995ae92e4de9045e07f2b82/codasp_w_urn.csv -o "$D/S82R/codasp_w_urn.csv"
curl -fsSL https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/codamd.csv -o "$D/S58B/codamd.csv"
python3 -I experiments/ship_noise_vowel_audit.py \
  --results-xlsx "$D/S82R/Results.xlsx" \
  --codasp-urn "$D/S82R/codasp_w_urn.csv" \
  --s06 "$D/S06" \
  --s58b "$D/S58B/codamd.csv" \
  --boot-reps 1000
```

The script checks SHA-256 digests of `Results.xlsx`, `codasp_w_urn.csv`,
and `codamd.csv` and verifies `1,375/1,375` exact parity between `S82R`
and `S58B`. Expect `a` vs `i` median depth `82.4` vs `6.8 m` (`p = 5.01e-101`;
development `< 2015-04-01`: `71.9` vs `6.9 m`, `n = 934`, LODO CV `77.7%`
pooled / `78.4%` equal-date; later already-scored `>= 2015-04-01`: `104.4` vs
`2.6 m`, `n = 180`), 12-date depth-only LODO CV accuracy `78.4%` pooled
(`83.4%` equal-date), strictly `1+1+3` shallow-to-deep transition `35.5%` to
`95.4%` (`p = 5.49e-53`; development `169/446` to `164/171`, `p = 5.52e-45`;
later dates `0/30` to `24/26`, `p = 7.46e-14`; excluding `sw061b` `166/352`
to `65/71`, `p = 3.70e-13`; `URN = 0` `35.3%` to `95.0%`; `5/5` tags), `8/8`
tags (`6` named whales), `URN = 1` median `82.7 m` / `1.077 m/s` vs `URN = 0`
`15.9 m` / `0.253 m/s` (`p = 1.75e-36`), pooled `M2` `p = 0.844` (date-boot
`p = 0.888`, bout-boot `p = 0.998`), `autovbycoda` null across `M2`/`M3`
(`p = 0.238-0.288`), manual `M3` bout-boot `p = 0.132` vs date-boot
`p = 0.012`, `<= 15 s` cross-tag `URN` split (`BOTH_1` `6/51`,
`kappa = +0.764`; distinct calls `34/50`, `kappa = -0.206`), and `1-hour`
`TagOnTime` offsets on `sw078a/c` (`-3,599.2 s`) and `sw090a/b`
(`+3,599.7 s`, shared coda `6998/7284`). Verdict: the shallow-to-deep `a`/`i`
shift holds within `1+1+3` across development dates, later dates, and without
`sw061b`, confounding unadjusted `URN` contrasts, while any residual
manual-label `URN` effect remains unresolved across clustering schemes. No
manual labeling needed.

## Fourth click and age

[T-337 report](../theories/failed/stage-lull.md) · [Plan](stage-lull-plan.md)
· [Scorer](stage_lull.py) · [Recount](stage_check.py)

Run from the repository root with CPython 3.14.6 and curl on PATH. Allow
about 370 MB for the originals plus the virtual environment. Use an
external directory. On Windows use the environment's `Scripts/python.exe`.

```sh
D="$(mktemp -d)"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -IB experiments/stage_inputs.py "$D"
"$P" -IB experiments/stage_lull.py "$D" --cases > "$D/dev.txt"
"$P" -IB experiments/stage_check.py "$D" "$D/dev.txt"
"$P" -IB experiments/stage_lull.py "$D" --cases --calf > "$D/calf.txt"
"$P" -IB experiments/stage_check.py "$D" "$D/calf.txt" --calf
```

Use UTF-8 or ASCII for the score files. In Windows PowerShell use
`& $P` to invoke the interpreter and replace each redirection with
`| Set-Content -Encoding ascii "$D/dev.txt"` or its calf equivalent.
The [fetcher](stage_inputs.py) checks SHA-256.
For manual retrieval use [these two table links and hashes](lead-runs/inputs.tsv)
for [S01](../SOURCES.md#s01-dominica-dialogues) and
[S19A](../SOURCES.md#s19a-retagged-deployment), saved as `S01.csv`
and `S19A.csv`. Place the original [S06 v2](../SOURCES.md#s06-depth-and-posture)
MAT files under `S06/`. Use [motion.tsv](lead-runs/motion.tsv) for 114b,
061b, 085a, 090a, 133b and [inputs.sha256](inputs.sha256) for 119b,
078c. Manually check the stage labels against [S-T18 Table 1](../SOURCES.md#s-t18-tag-wearers)
and the authors' identification of Calf J in the results. No manual
event scoring.

The `case` lines give tag, S01 and S19A rows (header 1), five-minute
block, shortening x, actual log movement change, History, Common,
Extra lull and squared error saved. A negative saving is a miss.
Expect 983 adult cases in both runs, counted once, then 28 juvenile
and 108 calf cases. Initial gains −.049784723 and −.102204566.
After excluding three disputed adult histories, expect MSEs
.323189889 → .372796893 and .527536569 → .629797087.

The scorer replaces future sensor samples with missing values to check
the predictors. The checker rebuilds the cases using decimal times,
scalar vector distances and an augmented least-squares fit. It checks
each printed prediction within 6×10⁻⁹. It fits nonnegative steps for
the hindsight bound and counts rotations with a separate partition of
blocks. Expect 166/285 and 475,792,223/8,001,504,000 for the primary
comparison, including ties within 10⁻¹² of the mean gain.

## Within a Caribbean rhythm

[T-338 evidence](../theories/current/within-rhythm.md) ·
[plan and decisions](within-rhythm-plan.md) · [analysis](within_rhythm.py)

From the repository root, use an external directory and Python 3.14
(tested on 3.14.6). The [optional downloader](within_rhythm_fetch.py)
uses curl and the [T-162 reader](lead-runs/fetch.py). The scorer reads
local files only. No manual labels or downloaded code are needed.

```sh
D="$HOME/whales2human-inputs/within-rhythm"
python3.14 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 xlrd==2.0.2
"$P" -I experiments/within_rhythm_fetch.py "$D"
"$P" -I experiments/within_rhythm.py "$D" --details
"$P" -I experiments/within_rhythm.py "$D" --transfer --details
```

To include prior movement on development and pulse checks on transfer,
add the following. The downloader reuses verified files. The larger
sensor downloads use byte ranges of the original Mendeley v2 ZIP. If
the archive changes order or a host restricts downloads, place the
listed originals manually and rerun.

```sh
"$P" -m pip install scipy==1.18.1 soundfile==0.14.0
"$P" -I experiments/within_rhythm_fetch.py "$D" --checks
"$P" -I experiments/within_rhythm.py "$D" --details --checks
"$P" -I experiments/within_rhythm.py "$D" --transfer --details --checks
```

| Files under D | Source and checksum |
| --- | --- |
| `S01/DominicaCodas.csv`, `S01/sperm-whale-dialogues.csv`, `S02/pacific_coda_data.csv` | [S01](../SOURCES.md#s01-dominica-dialogues) at 7228c8e and [S02](../SOURCES.md#s02-pacific-codas) v2, [launch hashes](inputs.sha256) |
| `dswp-2014-2016-retagged-maor-2025.csv` | [S19A](../SOURCES.md#s19a-retagged-deployment) at aab40e2, [hash](paired-opening.sha256). Same full table as T-162's sw103a.csv. |
| Transfer, `S04/` | [S04](../SOURCES.md#s04-may-recordings), 27 [launch XLS](inputs.sha256) and [three alternate views](sensor-shape.sha256) sw140b 19, 21 and 26 for credit checks only |
| Checks, `S06/` | [S06](../SOURCES.md#s06-depth-and-posture) v2, [prh10.mat files](inputs.sha256) for sw14_114b, sw14_119b, sw15_061b, sw15_078a, sw15_085a, sw15_090b |
| Checks, `S04/` | [May FLACs](may-audio.sha256) sw140a 2 and 15, sw140b 11, 13 and 25, sw143a 2 plus [sw140b 19](sensor-shape.sha256) |

Expect 1,756/3,390 and 73/7,005 historical split fives. The `split`
line reports 138 trials, Local 7.615660, Copy 5.558362. On transfer
expect 24, 12.768157 and 5.699384. Rotations give 1,275/10,000 and
8/900. `case` lines give recording, P/A/B row numbers including the
header, pulse screen, time from A5 to B1 in ms, three observed
positions, Local, Copy, savings against Local and Repeat, and P and A.
Positive savings favor Copy. The early `other tag` lines should list
only rows 3513–3515, with two complete links and one prefix match.
Day codes use deployment day numbers,
one per date in the [table](../theories/current/within-rhythm.md#the-forecast).
Expect context losses 7.928624, 16.836862 and 9.112893, one audio pass
(sw140a_Coda_15 rows 16/17/18) and 15 of 15 b19 windows with peaks
at zero shift. The two offset controls give five and four.

## Identified floor

[T-343](../theories/failed/identified-floor.md) · [Plan](identified-floor-plan.md) · [Counts and power before scoring](identified-floor-checks.md) · [#343](https://github.com/DenisSergeevitch/whales2human/pull/343).

Use Python 3.11+ with NumPy and an external directory D. Follow [Other recordings](#other-recordings) for the original S04 sheets in `$D/S04`. Add the [S19A table](../SOURCES.md#s19a-retagged-deployment) under its original name. From the repository root, with D set to an absolute path, run

```sh
mkdir -p "$D/S19A"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -m venv "$D/floor-env"
P="$D/floor-env/bin/python"
"$P" -m pip install numpy==2.3.5 xlrd==2.0.2
"$P" -I experiments/identified_floor.py "$D" --counts
"$P" -I experiments/identified_floor.py "$D"
"$P" -I experiments/identified_floor.py "$D" --confirm
"$P" -I experiments/identified_floor.py "$D" --sensitivity
"$P" -I experiments/identified_floor.py "$D" --cases
"$P" -I experiments/identified_floor.py "$D" --power
"$P" -I experiments/identified_floor_check.py "$D"
"$P" -I experiments/identified_floor.py "$D" --audit
"$P" -I experiments/identified_floor_check.py "$D" --audit
git show bf5bcc9:experiments/floor_holding.py > "$D/floor_holding.py"  # T-255, after: git fetch https://github.com/yesetsissenov/whales2human research/floor-holding
for mode in "" censor history; do "$P" -I experiments/identified_floor_t255_audit.py "$D/floor_holding.py" "$D/S01/sperm-whale-dialogues.csv" $mode; done
```

Both scripts check input fingerprints. Tested with Python 3.13.3, NumPy 2.3.5 and xlrd 2.0.2. Each run except `--power` takes about two seconds; `--power` takes about 80 s. The default run prints the development dates. Expect D1 equal-date gain −0.000439 on 5/7 dates, shuffle p 0.416583, coefficient 0.315401, and D2 −0.000580 on 4/7, p 0.597403, coefficient 0.090986, both `fail`. `--confirm` prints D1 +0.002698 on 6/7, p 0.000999, and D2 +0.002126 on 6/7, p 0.003996, both `pass`, followed by the two frozen lines that apply. It reports eight skipped sw140b sheets whose `Focal` column is empty. The recount prints the same counts, Brier scores and gains without shuffles. `--cases` lists 49 development cues with at least 7 recent caller codas where the wearer started within 10 s. Columns are tag, date, REC, S19A row (header is row 1), cue and seconds from cue end to the wearer's start. `--power` reproduces the table in the checks file. `--audit` is a post-scoring audit, not part of the plan; both scripts print the same five variants, matching the [report table](../theories/failed/identified-floor.md#audit-after-scoring). The T-255 loop needs S01 as in [Start with one file](#start-with-one-file) and prints development +0.00097, −0.00041 and −0.00099. No manual steps.

## Could another pairing have worked?

[Forecast limits](forecast-limits/README.md) reuses [the third-click triples](#third-click-forecast)
for [T-346](../theories/failed/forecast-limits.md). Run
`python3 -IB experiments/forecast-limits/audit.py "$D"` with S01 alone.
Expect best gains of 0.954 and 1.949 ms against context. The optional
transfer separates 106 other cases from the 644 birth rows.

## Pace stability

[T02 · #349](../theories/failed/pace-stability.md) · [Plan](pace-stability-plan.md)

Follow [One more mark](#one-more-mark) for Python 3.11+, xlrd 2.0.2,
the 29 files outside the repository and the variables D, P and O.
The two parent readers check all files. Only S01 development decisions
enter the following calculations. From the repository root run

```sh
"$P" -I experiments/pace_stability.py "$D" > "$O/stability.txt" 2> "$O/stability.log"
"$P" -I experiments/pace_stability_check.py "$D" > "$O/alternate.txt" 2> "$O/alternate.log"
"$P" -I experiments/verify_pace_stability.py "$O/stability.txt" "$O/alternate.txt"
```

Expect 51 matching scenarios and 38 deletions preserving every date,
none with nonpositive gain. Two other deletions remove a date and one
reverses the gain. Both logs identify excluded lines 3227 and 3228.
The first log gives all eight original decisions on 16 April.
The score files list counts and four losses for the parent, fixed fits,
refit, zero margin, seven screened dates and 40 refitted omissions.
No manual matching is required.

## Opening contour

[Exploratory result](../theories/failed/opening-contour.md) and
[frozen plan](opening-contour-plan.md), using [S01](../SOURCES.md#s01-dominica-dialogues)
and [S19A](../SOURCES.md#s19a-retagged-deployment). Run from the repository
root; raw tables stay outside it. Use Python 3.13.1 and NumPy 2.2.0.

```sh
D="$(mktemp -d)"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/retag.csv"
python3 -m venv "$D/venv"
"$D/venv/bin/python" -m pip install numpy==2.2.0
"$D/venv/bin/python" -I experiments/opening_contour.py "$D/dialogues.csv" --s19a "$D/retag.csv" --details --verify
"$D/venv/bin/python" -I experiments/opening_contour_recount.py "$D/dialogues.csv"
```

Expect 65 primary, 53 stricter-timing, 77 overlap-allowed, 56 alternate
and one transfer case. Primary mean errors (repeat/baseline/full):
.034541/.037825/.035491. The direct Decimal recount matches every
primary row set. No manual labels or unscored cases treated as silence.

## T-377 Rate direction

[Plan](rate-direction-plan.md) · [Results](../theories/failed/rate-direction.md)

Save [S101B Data Sheet 1](../SOURCES.md#s101b-buzz-tables) one level
above the checkout as feed1.zip. Use a fresh Python 3.14 environment
and run from the root.

```sh
python -m pip install numpy==2.5.5
python -I experiments/rate_direction.py ../feed1.zip --details
```

Reuses the local buzz_peaks.py reader, corrected clocks, screening
and features. No manual labels. The reader verifies the ZIP before
reading CSVs. Expect 294 training cases and 75 and 127 test cases.
Score lines give cases, distinct cues, MSE for baseline, positive,
reversed and repeat forecasts and fractional gain over baseline.
Expect positive-rule losses .054524 and .031905 and rotation counts
40/238 and 49/532. Direction counts are slower, equal and faster
endings. Trial lines give B, P and A keys, first and last full ltab
CSV lines (header line 1), target, D and the four predictions.

A separate local pass used integer milliseconds from decimal fields,
per-tag predecessor lists, direct interval containment and an augmented
least-squares solve. It reproduced the 202 test assignments, bin
endpoints, primary forecasts and sign rotation counts. The initial
diagnostic subtracted ltab identifiers, which are nonconsecutive.
Counting actual bins corrected the inventory without changing scores.

## Surface codas and the next dive's depth

[T-428](../theories/current/dive-depth.md) · @Takexito · [#428](https://github.com/DenisSergeevitch/whales2human/pull/428) · [Plan](dive-depth-plan.md)

Use the external directory `D` above with [S19A](../SOURCES.md#s19a-retagged-deployment) at `$D/S19A/dswp-2014-2016-retagged-maor-2025.csv`, [S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` at `$D/S01/` and the 23 [S06](../SOURCES.md#s06-depth-and-posture) `prh` files under `$D/S06/` (103a and 114a were added after the #428 review). Both scripts refuse files that do not match [dive-depth.sha256](dive-depth.sha256). Tested with Python 3.12, NumPy 2.2.2 and SciPy 1.15.2. No manual steps.

```sh
python3 -m venv "$D/dive-env"
"$D/dive-env/bin/python" -m pip install numpy==2.2.2 scipy==1.15.2
"$D/dive-env/bin/python" -I experiments/dive_depth.py "$D" --test --details
"$D/dive-env/bin/python" -I experiments/dive_depth_check.py "$D"
```

The self-tests run first. They check that a depth sample after t0 cannot change any feature, that running or later codas stay out of the cue, that unknown-end and duplicate-flagged rows block selection, every exclusion reason, and that a planted shallower effect cannot return "supported". Then expect 457 flagged rows and 165 candidate dives (10 + 0 + 6 + 11 + 1 + 15 + 4 + 10 + 4 + 104 = 165), with no tag lacking a sensor file. Earlier versions: before 114a was pinned, 10 + 0 + 6 + 10 + 1 + 14 + 4 + 10 + 4 + 100 = 159; before 103a, 10 + 0 + 5 + 9 + 1 + 14 + 4 + 10 + 4 + 95 = 152. The development held-out MSE on 67 dives should be **24,485.847574** without the cue and **24,560.067774** with it, a gain of **−74.220200** (earlier version on 63 dives: 25,809.436120, 25,912.638412, −103.202292). The cue dives give a residual of +47.68 m (n = 7; earlier +43.93 m) and 4 of 7 are deeper. G3 is +1,428.0755 m² (earlier +1,438.0275). The bootstrap interval is −1.57 to +185.58 m (earlier −2.88 to +203.07 m), and the primary block ends `PRIMARY verdict: inconclusive`. The spent later-date secondary scores 37 dives on 6 dates with 4 cue dives. Its MSE is **7,593.975336** without the cue and **7,254.134871** with it (gain **+339.8405**; earlier 7,633.304279, 7,277.080444, +356.2238). The variant without 103a, 32 dives with gain +197.4761 (earlier +226.2243), is printed beside it. A post hoc section (added after the #428 review, not a verdict gate) follows the primary run. With the first n − 1 positive gaps where their sum equals `Duration`, 11 of 14 unknown ends are filled (396, 1637 and 1802 stay unknown) and 69 development dives give G1 **+200.1275** and G3 **−168.7979** m² (earlier 65 dives, +192.2770 and −186.1283). With `TsTo + Duration` for every unknown end, 71 dives give G1 **−58.2564** and G3 **−145.3888** m² (earlier 67 dives, −81.2080 and −163.3590). Both print `verdict would stay inconclusive`. The checker prints the same reason counts, the same development and later-date MSEs to six decimals, and the same post hoc G1 and G3 values (+200.127460 / −168.797857 and −58.256424 / −145.388774). A second post hoc block (added after @siriusfreak's recount, not a verdict gate) re-admits the target-blocked paired dive on 2015-03-31. The scorer prints a clock offset of 1449.71 s between 090a and 090b (t0 difference after the offset +3.1 s), the five cue codas found on both tags, and three runs. Both views give G1 **−2,112.8135** m², 1/7 positive coefficients and −20.79 m on 9 cue dives. The 090a view alone gives −846.9253, 2/7 and +19.58 m. The 090b view alone gives −2,071.5313, 1/7 and −1.11 m. All three print `verdict: refuted`. The checker prints the same three G1 values and residuals to six decimals (−2112.813457 / −20.788417, −846.925264 / +19.583488, −2071.531268 / −1.105427) with `refutation rule: refuted`. The next post hoc block breaks down G3: 2015-03-26 contributes +1,470.23 of the pooled +1,428.0755 m² (date gain +17,936.79), the other dates −42.15, and the 085a cue dive prints `max 815.5 m, baseline 1208.1, with cue 1069.4, residual -392.6`, with a G3 mean cue-dive residual of −156.73 m (n=2). The exploratory coda-count block prints Spearman rho −0.3214 on 7 cue dives, the raw-count run (G1 +2,265.6946, 0/7 positive coefficients, G3 −1,776.0941, `inconclusive`), and the last-1/5/10-min windows (5 cue dives, −22.28 m, G1 −2,595.4105 / −2,577.7209 / −2,621.8971, each `refuted`). The exploratory time-of-day block prints `TagOnTime 090a - 090b = 2150 s`, cue dives from 13.57 to 17.50 h, non-cue residuals +49.27 m (n=29) in that window and −165.82 m (n=15) from 18 to 6 h, and cue-dive residuals of +3.29, −4.88, −0.66 (061b non-cue dive coded day), −12.20, +26.26 and +39.14 m with a night indicator from 17.5, 18, 18, 18.5, 19 and 20 h. The power block prints 72 / 229 independent cue dives for 80% power at a +47.68 m shift (non-cue SD 143.93, cue SD 257.42 m), power 0.442 / 0.172 with 30 dives and 0.287 / 0.122 as 5 whale means (84 / 269, 0.387 / 0.153 and 0.252 / 0.110 for +43.93 m). With `--cases FILE` both programs write a per-dive table for direct comparison.

## Stroke pause after a coda

[T-426](../theories/current/stroke-pause.md) · [plan](stroke-pause-plan.md). Inputs: [S19A](../SOURCES.md#s19a-retagged-deployment) `dswp-2014-2016-retagged-maor-2025.csv`, [S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` (only `Date`) and 22 [S06](../SOURCES.md#s06-depth-and-posture) v2 `prh` files (21 are read; `sw16_133bprh13.mat` is pinned but skipped because `sw133b` has no wearer label), saved as `$D/S19A/`, `$D/S01/` and `$D/S06/`. [stroke-pause.sha256](stroke-pause.sha256) lists every file. Both scripts verify the hashes. `sw16_103aprh10.mat` was added after review (it matches [inputs.sha256](inputs.sha256)). It only enters the later-date secondary. Tested with Python 3.12, NumPy 2 and SciPy 1.15+. SciPy reads the MAT files and supplies the Butterworth coefficients. The checker uses no NumPy code of its own.

```sh
python -I experiments/stroke_pause.py "$D" --test     # look-ahead, selection, floor, placebo-timing and direction self-tests, about 10 s
python -I experiments/stroke_pause.py "$D" --details  # primary, 1000 permutations, about 2 min; --details adds the post hoc case list
python -I experiments/stroke_pause_check.py "$D" --cases checker.tsv   # independent recount, pure-Python model, several minutes
python -I experiments/stroke_pause_check.py --test   # checker's synthetic self-tests (placebo timing, unknown p), under 1 s
python -I experiments/stroke_pause.py "$D" --zero-ici-unknown        # post hoc sensitivity: earlier zero-interval end rule, about 2 min
python -I experiments/stroke_pause_check.py "$D" --zero-ici-unknown  # the same sensitivity in the checker
python -I experiments/stroke_pause.py "$D" --diagnostics --perms 0   # post hoc diagnostics after review (bands, units, dives, own codas), about 1 min
python -I experiments/stroke_pause_check.py "$D" --diagnostics       # the same diagnostics in the checker (no random dive bootstrap)
```

Expected (primary, plan rule: a coda end is unknown only above 40 clicks; both scripts print `coda end rule: more than 40 clicks = unknown (plan rule)`): 457 duplicate-flagged rows. Cue candidates 2,510 = 144 retained + 2,366 excluded with reasons (the exclusion counts on the [result page](../theories/current/stroke-pause.md#counts-and-exclusions); no `cue end unknown` or `coda end unknown`). Controls 72,307 = 21,103 retained + 51,204 excluded (325 coda nearby). Duplicates remove 88 + 10 cue cases and 24 + 18 controls. Development: 15/95 cue cases (54 of them, with 12 delays, on `061b`) and 825/12,890 controls delayed. Fold gains −0.000026465, −0.000209473, +0.000003340, +0.000686612, −0.000142307 and +0.000100630. Mean +0.0000687230 (3/6 positive). Cue coefficient positive in 6/6 folds. MH by tag +0.0926 (date bootstrap 95% −0.0324 to +0.1411). Dropping 2015-03-02 and refitting gives −0.0000247789. Permutation p 0.013. `PRIMARY (development dates) verdict: inconclusive` (majority-of-dates and dominant-date gates fail). With `--perms 0` the scorer prints `permutation p: not computed (--perms 0); the support gate cannot pass` (earlier version printed `0.0` and let that gate pass). `stroke_pause_check.py "$D" --p 0.013` prints `verdict from the gates with permutation p 0.013: inconclusive`; without `--p` its p is unknown and the gate cannot pass. Later dates 4/49 cues, mean +0.0003624721 (1/7 positive), MH +0.0007. 2016-04-12 (`103a`) gives 1/16 cues vs 79/1,091 controls and gain −0.000535284. Placebo (P measured at the placebo moment): 92 scored on all dates, 15 `no placebo-local timing`; development pairs 60 (8 cue-only, 3 before-only, 0 both); under both timing rules 56 development pairs shared, 0 labels changed; all dates 86 shared, 1 label changed (`103a` line 3159). Earlier timing version (P at the cue end, still printed as a sensitivity): 92 scored, 5 `placebo window overlaps cue`, 60 pairs (8, 3). Annotated-span controls 247, mean −0.0050136, MH +0.1534. Passing `--cases` to both scripts writes the 21,247 cases; `stroke_pause_check.py "$D" --compare FILE` on the scorer's file reports 21,247 shared, 0 Y disagreements, max feature difference 5e-10, and the checker prints the same fold, dominant-date and later-date gains to nine decimals.

Expected with `--zero-ici-unknown` (post hoc sensitivity; this was the published primary until the review of #426 showed it is not the plan's rule — the numbers below are reproduced exactly, except the "without `sw103a`" values, which also need that file removed): 457 duplicate-flagged rows. Cue candidates 2,510 = 138 retained + 2,372 excluded with reasons (the exclusion counts on the [result page](../theories/current/stroke-pause.md#counts-and-exclusions)). Controls 72,307 = 21,103 retained + 51,204 excluded. Duplicates remove 88 + 10 cue cases and 24 + 18 controls. Development: 14/91 cue cases (51 of them, with 11 delays, on `061b`) and 825/12,890 controls delayed. Fold gains −0.000024657, −0.000161758, +0.000002855, +0.000435840, −0.000119946 and +0.000087982. Mean +0.0000367195 (3/6 positive). Cue coefficient positive in 6/6 folds. MH by tag +0.0888 (date bootstrap 95% −0.0319 to +0.1380). Dropping 2015-03-02 and refitting gives −0.0000247751. Permutation p 0.053. `PRIMARY (development dates) verdict: inconclusive`. With `--perms 0` the scorer prints `permutation p: not computed (--perms 0); the support gate cannot pass` (earlier version printed `0.0` and let that gate pass). `stroke_pause_check.py "$D" --p 0.053` prints `verdict from the gates with permutation p 0.053: inconclusive`; without `--p` its p is unknown and the gate cannot pass. Later dates mean +0.0003494970 (1/7 positive), MH +0.0040. 2016-04-12 (`103a`) gives 1/16 cues vs 79/1,091 controls and gain −0.000458715. Placebo (P measured at the placebo moment, corrected after review): 89 scored on all dates, 15 `no placebo-local timing`; development pairs 59 (8 cue-only, 3 before-only, 0 both); under both rules 55 development pairs shared, 0 labels changed; all dates 83 shared, 1 label changed (`103a` line 3159). Earlier version (P at the cue end, still printed as a sensitivity): 89 scored, 5 `placebo window overlaps cue`, 59 pairs (8, 3). Annotated-span controls 247, mean −0.0050933, MH +0.1469. Passing `--cases` to both scripts writes the 21,241 cases. Their labels match, and the checker prints the same fold, dominant-date and later-date gains to nine decimals. Earlier version without `sw103a`: 122 cues, 67,837 controls (20,012 retained), later mean +0.0004841990 (1/6), MH +0.0112, 20,134 cases. Development numbers are unchanged.

Expected with `--diagnostics` (**post hoc**, added after the review of #426 by @siriusfreak; plan rule; not part of the verdict; the scorer prints them under `DIAGNOSTICS`, the checker repeats every line except the random dive bootstrap). Development, MH risk difference by tag: descending (depth rate > 0.3 m/s) 4/34 cues vs 310/5,557 controls, +0.060; level 2/13 vs 196/3,024, +0.086; ascending 9/48 vs 319/4,309, +0.115. Depth 20–100 m 6/52 vs 38/583, +0.039; 100–300 m 8/40 vs 64/1,182, +0.144; ≥ 300 m 1/3 vs 723/11,125, +0.268. Matched on tag, direction and depth within 25 m: 88 cues, 14 delayed observed vs 10.79 expected (`061b` 11 vs 4.95; without `061b` 3 vs 5.84 on 38 cues); stratified by tag × direction × 25 m bin, 13 vs 9.92 on 82 cues, MH +0.0872. Units (dive = run of samples at ≥ 10 m; episode = cues on one tag ≤ 600 s apart): 95 cue cases in 9 tags, 26 episodes (31 at 120 s), 23 dives; 15 delays in 3 tags, 9 episodes, 9 dives, 6 of them in one `061b` dive. Dive bootstrap (2000 draws over 100 dives, seed 20261221): +0.0926, 95% +0.0077 to +0.1730; without `061b` +0.0166, −0.0600 to +0.1127. Own coda ends scored with the cue rules: other-whale 15/95 vs own 5/81; without `061b` 3/41 vs 1/38; without `061b`, dives holding both kinds, 0/18 vs 0/27. Controls with an annotated coda starting in (t, F + P/2]: 18 of 12,890 (2 delayed), including the only control (t 16,150 s, delayed) in the dominant `061b` dive; dropping them gives MH +0.0930, mean gain +0.0001189988 (3/6 positive), dominant-date refit −0.0000311499. Delayed cue line 741 lies inside that control's outcome window. Descending or level listeners: 6/47 vs 506/8,581 (MH +0.068); without `061b` 2/21 (+0.044). Upward crossings of the band-passed whale-frame z acceleration (`Aw`) in the outcome window: delayed cues 6/15, not delayed 70/80.

## T-379 Vertical speed

[Plan](buzz-bend-plan.md) · [Results](../theories/failed/buzz-bend.md)

Save [S101B Data Sheet 1](../SOURCES.md#s101b-buzz-tables) one level
above the checkout as feed1.zip. From the root run with Python 3.11+
standard library.

```sh
python -I experiments/buzz_bend.py ../feed1.zip --details
```

SHA-256 checked. No manual labels. Expect primary 18, 3 and 7 matched
cases, win fractions 12/18, 3/3 and 3/7, joint 4554/10404 and fixed
rank changes 11, 3 and 6. Primary lines give cases, distinct A marks,
cue rate, control rate and difference. Pair lines give A and B keys,
number of full B bins completed by s, gap from last bin end in ms,
pre and post absolute changes in m/s, win, average control win and
control keys. Timing lines give day, sample, relative shift in ms,
count and both win rates. Day codes 199, 182 and 186 identify
July 18 2005, July 1 2017 and July 5 2017.

A separate local pass used bin endpoints, decimal depths, direct
control enumeration and rational scores. It recovered all 28 nominal
matches and control lists, both rates at each of 401 alignments
per date for all and fixed pairs and the joint shift count.

## T-390 Timely assignments

[Plan](timely-plan.md) · [Results](../theories/failed/timely.md)

Follow [T-384](#t-384-third-gap) for the same hash-checked
[S19A](../SOURCES.md#s19a-retagged-deployment) input. Standard
Python 3.11+ from root. No manual choices.

```sh
python -I experiments/timely.py ../roles.csv --details
```

Expect 374 late options among 7852 at 20 ms. Score lines give
guard, tag, trial count, then absolute errors for base, actual,
rotation, unrestricted, timely and reciprocal swaps, then timely
minus actual. Overall uses the same error order (26.572, 27.148,
27.140, 27.433, 27.336, 27.196 ms). Expect savings .189 and .437
at 20 and 100 ms. Details give group size and permutation count,
late slot and donor CSV rows (header 1), excess ms and unavoidable
flag, and trial A and B rows with uses, swap choices including self,
identity probability and six errors.

A separate local check rebuilt assignments from decimal timestamps.
For each allowed edge remove its row and column, sort remaining row
sizes, subtract their zero-based ranks and multiply, returning zero
if any factor is nonpositive. Divide by the original count to get
the edge probability. This reproduced late edges, individual errors
and date scores at both margins on the same observations.

## T-393 Rhythm at re-entry

[Plan](bridge-plan.md) · [Results](../theories/failed/bridge.md)

Follow [T-384](#t-384-third-gap) for the hash-checked
[S19A](../SOURCES.md#s19a-retagged-deployment) roles.csv.
Standard Python 3.11+ from root. No manual choices.

```sh
python -I experiments/bridge.py ../roles.csv
```

Trial lines give tag, P/A/B CSV rows (header 1), count of other
eligible A in REC, pulse support, B dispute and B collision flags,
three clipped ratios and errors for repeat, cue, typical and other
A. Summary rows give trials, dates, the four mean errors and three
savings of cue over the others in order. Expect 89 trials across
seven dates, .08822, .08483, .09080 and .09152. Pulse support
retains 49 with .07944 repeat and .07999 cue.

For an independent local recount, parse decimal times and work
backwards from every focal B to its two latest strictly earlier
starts. Check tied onsets against the entire segment. Rebuild
timing screens and pulse flags directly and score as P plus one
quarter of the difference. This recovered all triples, flags,
individual errors and primary and pulse means on the same data.

## Overdue return

[T02, #394](../theories/failed/overdue-return.md) · [plan](overdue-return-plan.md).
From the repository root use Python 3.11+ (tested on 3.12.13 and 3.14.6) and
xlrd 2.0.2. Keep inputs and output outside the checkout. Follow the
source terms. Put [S01](../SOURCES.md#s01-dominica-dialogues) at
`$D/S01/sperm-whale-dialogues.csv` as in [the first example](#start-with-one-file).
Download the [S19A table](../SOURCES.md#s19a-retagged-deployment)
at aab40e2 as `$D/S19A/retag.csv`. Copy the 27 original
[S04](../SOURCES.md#s04-may-recordings) worksheets named in
[inputs.sha256](inputs.sha256) to `$D/S04/`. Both scripts check every
SHA-256 before scoring. No audio or model files are needed.

```sh
D="$HOME/whales2human-inputs"
O=$(mktemp -d)
python3 -m venv "$O/env"
P="$O/env/bin/python"
"$P" -m pip install xlrd==2.0.2
"$P" -IB experiments/overdue_tests.py
"$P" -IB experiments/overdue_return.py "$D" > "$O/main.tsv"
"$P" -IB experiments/overdue_recount.py "$D" > "$O/check.tsv"
wc -l "$O/main.tsv"
cmp "$O/main.tsv" "$O/check.tsv"
```

Expect 11 boundary checks and 827 identical rows. Both summaries go
to stderr. S01 gain +0.024423 vs matched +0.023442. Development passed
and transfer failed on 20 May. Each tab-separated row lists excerpt,
A, prior A, B and next row numbers (header is line one), B next,
projected order (1 for B, −1 for A, 0 for unchanged), time since B
and B's projected time relative to A in ns (NA if missing), revision
flag, count, projected and revised probabilities, gain and elapsed
time band (0, 1, 2). A negative gain is a loss. The final exclusion
of the largest May 20 sheet is a post hoc sensitivity check.

## T-399 Return shape

[Plan](return-shape-plan.md) · [Influence](return-shape-influence.md) · [Results](../theories/failed/return-shape.md)

Follow [T-387](#t-387-third-gap-transfer) for hash-checked
[S19A](../SOURCES.md#s19a-retagged-deployment) and all 27
[S04](../SOURCES.md#s04-may-recordings) worksheets. Python 3.11+
from root, no manual classification.

```sh
python -m pip install xlrd==2.0.2
python -I experiments/return_shape.py ../roles.csv ../S04
```

Expect 2, 16 and 16 trials. Case lines give tag, REC, P/A/B rows
(header 1), alternative count, dispute and collision flags, shapes,
then errors for repeat, cue, typical, alternative and two hindsight
projections (actual and alternative). Summary gives trials, dates,
trials and dates with alternatives, dates improved, six errors,
two projection savings, common saving and weight. Expect primary
.06419 repeat, .09995 cue and zero common saving. Influence lines
give view, deletion unit, count, deletions losing a date and ranges
for excess and slope.

A separate local pass used the #393 selector and an independent
worksheet reader. It recovered all 40 cases including the alternate
view. Clamping the target-derived blend, taking a weighted median
of unconstrained blends with weights proportional to absolute shape
contrast divided by date size, and differencing losses near zero
reproduced the projections, common optima and influence ranges.

## Reply gap audio

[T-404](../theories/failed/reply-gap-marks.md) · [Plan](reply-gap-audio-plan.md) · [Gate before scoring](reply-gap-audio-checks.md) · [#404](https://github.com/DenisSergeevitch/whales2human/pull/404).

Put the S04 worksheets from [Other recordings](#other-recordings) and the [matching FLAC files](may-audio.sha256) together under `$D/S04`, as for the [May waveform audit](#may-waveform-audit). Only the 19 recordings with `Focal` labels are read: sw140a 2, 3, 15, 16; sw140b 11, 12, 13, 14, 25, 27; sw143a 1–9. T-124's scored code is commit `8cfb5a9`, kept under the tag `archive/reply-direction-pre-takeover` in @siriusfreak's fork after #124 was rebuilt. The rebuilt branch (`968cf2b`) has byte-identical code, and both scripts check the three code files by SHA-256. From the repository root, with `D` set to an absolute path, run

```sh
mkdir -p "$D/t124"
git fetch https://github.com/siriusfreak/whales2human refs/tags/archive/reply-direction-pre-takeover
for f in reply_direction_2018.py reply_direction.py ipi_roles.py inputs.sha256; do
  git show 8cfb5a91c729ed128965186296cb033e516f24f1:experiments/$f > "$D/t124/$f"
done
python3 -m venv "$D/gap-env"
P="$D/gap-env/bin/python"
"$P" -m pip install numpy==2.3.5 scipy==1.16.3 soundfile==0.13.1 xlrd==2.0.2
"$P" -I experiments/reply_gap_audio.py "$D" --gate
"$P" -I experiments/reply_gap_audio.py "$D"
"$P" -I experiments/reply_gap_audio.py "$D" --sensitivity
"$P" -I experiments/reply_gap_audio.py "$D" --cases
"$P" -I experiments/reply_gap_audio.py "$D" --posthoc
"$P" -I experiments/reply_gap_audio.py "$D" --tags
"$P" -I experiments/reply_gap_audio.py "$D" --injection
"$P" -I experiments/reply_gap_audio.py "$D" --trains
"$P" -I experiments/reply_gap_audio_check.py "$D"
"$P" -I experiments/reply_gap_audio_check.py "$D" --posthoc
"$P" -I experiments/reply_gap_audio_check.py "$D" --tags
"$P" -I experiments/reply_gap_audio_check.py "$D" --injection
```

Tested with Python 3.13.3. Each run takes about 10 s (`--injection` about 45 s) and needs about 4.5 GB of memory, because whole recordings are filtered at once. Both scripts check SHA-256 for the worksheets, the FLACs and T-124's files. Expect the gate at 230/239 and 53/54. Expect 4 unmarked candidates, after a non-wearer coda 0 overlapping, 0 quick and 1 later, against 45, 28 and 26 annotated wearer codas. Expect Fisher p 1.0000, the rerun at 0.625 (0.348–0.882) and the decision "the 2018 shortage is not missing marks". `--sensitivity` prints the four rows of the report table. `--cases` lists no quick candidates. `--posthoc` is the click-by-click check added after scoring: 0 quick candidates, and loud unmarked clicks 1 quick against 12 later (1 against 18 at threshold 0.3). `--tags` prints the per-tag table: T-124's wearer quick replies 1 vs 5.8, 16 vs 23.6 and 11 vs 15.1 for sw140a, sw140b and sw143a. `--injection`, also added after scoring, skips 943, 322 and 19 placements and recovers quick placements 285/448 with the planned grouping and 447/448 click by click (34/139 and 138/139 after a loud coda); the power lines read 0.123 and 6.2e-22 (0.894 and 7.2e-18). The recount prints the same figures, to six decimals where it prints decimals. No manual steps beyond the downloads.

`--pair` reads only the seven 20 May worksheets checked against [sensor-shape.sha256](sensor-shape.sha256) and needs no audio. Expect two lines: sw140a_Coda_15 / sw140b_Coda_19 with 9 shared codas, 3 credited to both wearers, an offset spread of 9 ms, and 9 sw140a and 8 sw140b wearer codas in a 151.6 s overlap; sw140a_Coda_16 / sw140b_Coda_21 with 13 shared codas, 6 credited to both, a spread of 7 ms, and 10 and 15 wearer codas in 117.3 s.

`--trains` (the plan's long-train report, added after review) lists 8 long trains, none starting 0–2 s after a non-wearer coda, and places each of the 9 uncovered wearer codas inside one.

## Warning expiry

[T02, #405](../theories/current/warning-expiry.md) · [Plan](warning-expiry-plan.md).
Run from the root with Python 3.12 or 3.14, standard library only.
Check the [S19A source terms](../SOURCES.md#s19a-retagged-deployment).
Each replay verifies the original CSV checksum. Keep all local files
outside the checkout.

```sh
O=$(mktemp -d)
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$O/retag.csv"
python3 -IB experiments/warning_tests.py
python3 -IB experiments/warning_expiry.py "$O/retag.csv" > "$O/main.tsv"
python3 -IB experiments/warning_recount.py "$O/retag.csv" > "$O/check.tsv"
python3 -IB experiments/warning_clock.py "$O/retag.csv" > "$O/clock.tsv"
python3 -IB experiments/warning_clock.py "$O/retag.csv" --omit-march-2-training > "$O/drop.tsv"
wc -l "$O/main.tsv"
cmp "$O/main.tsv" "$O/check.tsv"
```

Expect 19 synthetic cases and 402 identical rows. Summaries go to stderr.
The programs reconstruct [the incoming decisions](https://github.com/yes-i-like-pina-coladas/whales2human/blob/51ba3e96236e517696ed08aed5ccad671e9d05a4/experiments/first_beat.py)
and [first scored cue per return](https://github.com/yes-i-like-pina-coladas/whales2human/blob/51ba3e96236e517696ed08aed5ccad671e9d05a4/experiments/first_beat_alarm.py)
from #398. Before click two expect 6/16 upcoming and 15/45 expired.
The six-date mean difference is +0.129630 and the screened mean +0.044872.

TSV fields are tag without sw, A line, earlier B, last B, next B
(header line one), projected and observed time relative to decision
in ns, group (U upcoming, E expired, L later), before click two,
within 250 ms, ongoing B, intervening start and competing earlier
B mark. An alert with a zero on the relevant endpoint is a false
alarm. An L with a one is a miss.

The [post hoc clock check](warning-clock-plan.md) prints 61 lines in
the original alert order. Fields are tag, A line, training triples,
then three counts for clock and three for age. Each set gives retained
waits, hits by 250 ms and hits strictly before the observed second
click. The last count is diagnostic only. Expected SHA-256 for
`clock.tsv` is `c9ed30a4642b1b332dfcbc72871f3ffe23be38e47166d4cb14ad5d1e927f0416`.
Look for `fixed omit -` on stderr. Read differences in points in order
of observed, clock, age, observed minus clock, observed minus age.
Expect +30.185185 and +0.772808 in the first two positions, with Brier
losses 0.260730 and 0.318858. The last command adds a sensitivity
check outside the plan. Only training changes (clock −3.724554 points).

## Overlap and the wearer's tempo

[T-435](../theories/failed/overlap-tempo.md) · @Takexito · [#435](https://github.com/DenisSergeevitch/whales2human/pull/435) · [Plan](overlap-tempo-plan.md)

Use the external directory `D` above with [S19A](../SOURCES.md#s19a-retagged-deployment) at `$D/S19A/dswp-2014-2016-retagged-maor-2025.csv` and [S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` at `$D/S01/`. Both scripts refuse files that do not match [overlap-tempo.sha256](overlap-tempo.sha256). Standard library only (tested with Python 3.12). No manual steps.

```sh
python3 -I experiments/overlap_tempo.py "$D" --test --cases scorer.tsv
python3 -I experiments/overlap_tempo_check.py "$D" --cases check.tsv
cmp scorer.tsv check.tsv
```

The self-tests run first. They cover the selection path: a click after t0 or a row starting at t0 cannot become a cue, an exact window edge counts, the placebo uses only rows started before t0 − 3 s, an unknown-end row leaves the cue unknown, a wearer coda still running at t0 excludes the case, a flagged row anywhere in the history or in the target excludes it, and both sides of a duplicate are flagged. They also check that a planted reverse effect cannot pass and that zero shuffles leave p unknown. Then expect 457 flagged rows and 1,423 candidates (2 + 0 + 281 + 17 + 219 + 48 + 30 + 826 = 1,423), with 271 cases removed by the duplicate rule. There are 826 retained cases, 253 of them cue cases, and 124 of those come from sw061b. A clustering report follows the by-tag table. The cue cases span 18 tags, 13 dates, 56 files and 69 tag bouts; all retained cases span 106 files and 126 bouts. sw061b's 124 cue cases fall in 11 files and 24 bouts, with 85 in `sw061b00`. Every percentage is 100 (e^x − 1) of a log quantity x (the scorer prints this convention; the by-date-and-tag table now ends with a Δ column). Δ should be **+0.008986** (+0.90%, date bootstrap −0.87% to +3.83%). Held-out MSE should be **0.01654027** for M0 and **0.01657887** for M1, with permutation p **0.1306**. G1 passes and G2–G5 fail. Power should be 90% with the reverse effect supported 0 of 20 times, and the frozen part ends `Verdict: refuted`. A post hoc seed-stability block follows. Over 200 bootstrap seeds × 2,000 resamples the 95% bounds have medians −0.88% and **+4.13%** (upper range +3.79% to +4.53%). One run of 200,000 resamples gives −0.89% to +4.15% (bootstrap SD 0.012104), and 100,000 within-tag shuffles give p **0.1309**. The frozen values above are unchanged. A post hoc detectable-effect block follows. The per-date Δ over 13 dates has SD 0.057731 and SE 0.016012, so 80% power needs +4.06% one-sided or +4.59% two-sided (+3.06% / +3.45% with the bootstrap SE). Planted +1/+2/+3/+5% slowdowns (100 replicates) pass G1–G3 and G5 in 0.11 / 0.36 / 0.70 / 0.99 and the permutation alone in 0.34 / 0.69 / 0.91 / 1.00. A post hoc diagnostics block follows. Cue/no-cue × other-voice click inside the target gives 220 / 33 / 212 / 361 cases with mean y +0.019853 / −0.008306 / −0.000120 / +0.011489. There are 190 cue cases with a click in (t0, t0 + 0.3 s], mean +0.025648. Baselines are cue-overlapped in 128 of 253 cue cases and 118 of 573 others. Δ is +0.015147 with a clean baseline (575), −0.007638 with an overlapped one (246) and +0.011974 counting unknown baselines as clean (580). Cochran Q is 17.27 on 13 df (P 0.253, 5 negative of 14, 7.2 expected) and 17.49 on 16 df (P 0.473). These post hoc blocks (seed stability, detectable effect, diagnostics, plan clarifications, clustering) come from @siriusfreak's review. The checker does not reproduce them, and the scorer now takes about 3 minutes. Next comes a post hoc plan-clarification block (literal readings of eligibility steps 4 and 6, scored with the frozen gates and seeds; added after @siriusfreak's review). Literal step 4 gives 314 "wearer already calling" exclusions, all on sw061b, and 598 retained (154 cue), Δ **+0.012987** (+1.31%, −1.29% to +4.49%), M0/M1 0.01657999 / 0.01663284, p 0.1000. Literal step 6 gives 58 "cue unknown" and 816 retained (243 cue), Δ **+0.010828**, M0/M1 0.01664302 / 0.01666571, p 0.1036. Both together give 596 (152 cue), Δ **+0.013890**, p 0.0896. Each ends `verdict refuted`. A labelled post hoc missed-click section follows (added after review, not in the plan). Same-count matching does not protect against a lost interior click. The median screen (a target gap ≥ 1.5× the baseline median) flags 60 of 253 cue cases and 73 of 573 others. Without them, 693 cases remain (193 cue), with Δ **−0.009094** (−0.91%, bootstrap −2.96% to +0.19%), M0/M1 0.00622523 / 0.00623291 and p 0.8782. The pairwise screen (a positional gap ratio ≥ 1.5 either way) flags 21 and 34. Without them, 771 cases remain (232 cue), with Δ **−0.007076** (−0.71%, −1.81% to −0.10%), M0/M1 0.00302000 / 0.00302637 and p 0.9355. Two more post hoc sections follow, both from @vezmenov's review. Recognition (the cue also needs the qualifying series' second click by t0, on the same 826 targets) gives groups of 168 / 85 / 573 with mean y +0.006722 / +0.034874 / +0.007194. Against all other targets Δ is **−0.004048** and M0/M1 0.01654027 / 0.01657547 (p 0.6464). Gap recovery (the [#388](https://github.com/DenisSergeevitch/whales2human/pull/388) rule) recovers 11 rows and keeps the 457 flags. It gives reasons 1 / 0 / 281 / 9 / 221 / 9 / 30 / 872, with 0 original cases lost or changed and 46 added (11 cue, 33 on sw061b). There are 264 cue cases, Δ **+0.009154** and M0/M1 0.01642181 / 0.01645384 (p 0.1094). The baseline is chosen by the target's eventual click count, so every comparison is conditional on that count. The checker prints the same screen counts, Δ and MSE. The checker uses its own Decimal parser and closed-form group means for the same least-squares models. It prints the same reason counts, Δ, coefficients and gains, and writes an identical case table.

## T-440 Click rate recovery

[Finding](../theories/failed/buzz-rebound.md) · [Plan](buzz-rebound-plan.md)
· [S101B](../SOURCES.md#s101b-buzz-tables). Use Python 3.11+ with
the standard library. Tested with Python 3.14.7. From the repository root
download the unchanged Data Sheet 1 ZIP outside the checkout.

```sh
D="$(mktemp -d)"
curl -fLsS 'https://public-pages-files-2025.frontiersin.org/articles/417124/file/Data_Sheet_1.ZIP/417124_supplementary-materials_datasheets_1_zip/1' -o "$D/feed.zip"
python3 -I experiments/buzz_rebound.py "$D/feed.zip" --test --details
```

The script verifies the archive hash and reads only the two CSV files.
No manual matching. Omit both flags for development alone. Expect 225
development cases. For groups 182 and 186 expect 71 and 114 forecasts.
Context to planned squared error goes from 45.757420 to 79.724483 and
13.669274 to 30.007041 Hz². The direct alternative gives 44.754604 and
14.574592. For each window the first rotation count tests the planned
rule and the second tests the direct alternative. The detailed output
lists every primary exclusion or the B, P and A keys, A lead and B bin
offset in ms, observed recovery, cue, forecasts and squared errors.
Search for `case sw17_182a_27` and `direct drop b` to check the
influential pursuit.

For the optional [arrival check](../theories/failed/buzz-rebound.md#could-the-cue-have-arrived-in-time),
keep the same ZIP and download the pinned [S299R](../SOURCES.md#s299r-regular-search-trains)
CSV. The script checks its hash. It stops if either start lacks a
unique position. It prints no coordinates.

```sh
curl -fLsS 'https://raw.githubusercontent.com/Saana-I/MaskingIndicators/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv' -o "$D/positions.csv"
python3 -I experiments/buzz_rebound.py "$D/feed.zip" --test --s299r "$D/positions.csv"
```

Expect 71 and 114 position pairs. B's eighth full bin ends 4.01–4.41 s
after onset. At 1.50 km/s, the eighth-bin check omits 0 and 2 cases.
July 5 context and planned errors are 14.572143 and 31.850780 Hz².
The whole-buzz check omits 1 and 6. The script also prints counts at
1.40 and 1.55 km/s. The original scores remain in the output.

## Feeding buzzes at similar depths

[T-442 report](../theories/failed/buzz-layer.md) · [Plan](buzz-layer/plan.md)
· [Downloads, commands and exclusions](buzz-layer/README.md).
Run [score.py](buzz-layer/score.py) and [check.py](buzz-layer/check.py)
with uv on [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) and
[S148M](../SOURCES.md#s148m-norwegian-minute-records). Expect 314/1,097
and 99/584 B starts. Both comparisons retire the rule. The two methods
agree on maximum savings of .00270539 and .00088920 for the fixed
probabilities and nonincreasing depth weights in [0,1]. The checker also
prints [post hoc review comparisons](buzz-layer/README.md#review-checks).

## Audience size and the identity coda

[T-446](../theories/current/audience-identity.md) · @Takexito · [#446](https://github.com/DenisSergeevitch/whales2human/pull/446) · [Plan](audience-identity-plan.md)

Use the external directory `D` above with [S19A](../SOURCES.md#s19a-retagged-deployment) at `$D/S19A/dswp-2014-2016-retagged-maor-2025.csv` and [S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` at `$D/S01/`. Both scripts refuse files that do not match [audience-identity.sha256](audience-identity.sha256). Standard library only (tested with Python 3.12). No manual steps. 

```sh
python3 -I experiments/audience_identity.py "$D" --test --cases scorer.tsv
python3 -I experiments/audience_identity_check.py "$D" --cases check.tsv
cmp scorer.tsv check.tsv
python3 -I experiments/audience_identity_check.py "$D" --reach 10 --cases check.reach10.tsv
cmp scorer.tsv.reach10 check.reach10.tsv
python3 -I experiments/audience_identity_check.py "$D" --recover --cases check.recover.tsv
cmp scorer.tsv.recover check.recover.tsv
python3 -I experiments/audience_identity_check.py "$D" --recover --reach 10 --cases check.recover-reach10.tsv
cmp scorer.tsv.recover-reach10 check.recover-reach10.tsv
python3 -I experiments/audience_identity_sections.py "$D"
```

The self-tests run first. They check that a coda ending after t0 cannot enter any feature, that a coda still running or with an unknown end excludes or abstains, that a flagged row anywhere in the history blocks the case, that flags mark both sides, the selection count, and that a planted reverse effect or an unknown p cannot return "supported", and that the post hoc REACH bound blocks an unknown-end wearer row only within 10 s of its first click, and that zero-gap recovery needs nClicks − 1 positive gaps summing to Duration and leaves complete rows untouched, and that the post hoc diagnostic's half-open overlap treats touching intervals as not overlapping. The checker runs its own REACH and recovery self-tests. The run then prints 457 flagged rows and the primary table: 1,423 candidates = 47 + 281 + 315 + 67 + 57 + 77 + **579 retained**, and 331 cases removed by the duplicate rule. Held-out log loss is **0.3032428915** without the cue and **0.3067064653** with it (gain −3.464e-03). The voices coefficient is +0.015920, positive in 9 of 13 folds. Rotation p = 0.6710. Without 2015-04-10 the gain is −2.097e-03. Power is 15% and the reverse effect is supported in 0 of 20 runs, giving `Verdict: inconclusive`. The sensitivity block (120 s step 3) prints 812 retained cases, gain −1.756e-03, p = 0.3787, power 10% and `Sensitivity verdict: inconclusive`. The post hoc REACH block (added after review: an unknown end is bounded at the first click + 10 s) prints 1,423 = 47 + 281 + 4 + 83 + 119 + 77 + **812 retained**, with the same numbers as the 120 s block (gain −1.756e-03, p = 0.3787, power 10%), and `REACH sensitivity verdict: inconclusive`. The post hoc section check also reads `$D/S01/sperm-whale-dialogues.csv` (SHA-256 `1856c8bf…15da2`). It prints `sw061b002 74, sw061b003 724, sw061b004 40`, gaps of 629.0 s and 2735.0 s, and `Split changes no history or window (every gap > 120 s): True`. The post hoc zero-gap recovery block prints `Recovered rows 11`, with 3 rows (396, 1637, 1802) still without a known end and 457 flagged rows. With plan step 3 as written, 1,423 = 47 + 281 + 225 + 70 + 13 + 77 + **710 retained**, gain −2.356e-03, coefficient −0.032293 (2 of 13 folds), p = 0.6745 and power 5%. With REACH added, 1,423 = 47 + 281 + 2 + 83 + 20 + 77 + **913 retained**, gain −1.708e-03, coefficient +0.082458 (12 of 13 folds), p = 0.3154, power 25%, and without 2015-03-02 the gain is −5.956e-03. Both print an `inconclusive` verdict. Every `cmp` is silent. After the primary verdict, the scorer prints a post hoc diagnostic (added after a third-party review comment by @vezmenov; descriptive, no model and no gate): 364 exact strata of tag and base predictors, `voices varies in 7 strata / 19 cases; voices and outcome both vary in 1 / 4` (sw078a lines 1439, 1441, 1444, 1445), then for `voices = 2` 74 cases with two labels overlapping on [first, last) in 25 (1+1+3 20/25) and no overlap in 49 (43/49), 11 distinct overlapping row pairs, and for `voices = 3` 9 cases with overlap in 8 (0/8), 3 pairs, and at most 2 labels calling at one instant. All other output and every case table are unchanged. After it, a post hoc wording check (review 5, @siriusfreak) lists the 12 rows with a non-zero stored ICI beyond gap n − 1 (line 3608 on sw119b is the only one whose first n − 1 gaps are all positive) and prints `Flagged rows: first n-1 gaps 457, all 40 columns 455; rows that change: 3513, 3608`, `duplicate in target 281 -> 280; duplicate in history 77 -> 78` and `Retained cases identical: True`. A second post hoc block (review 5) prints what each step of the pooled gradient measures: `corr(voices, oth_log) 0.6932`, `voices = 0 exactly when oth_log = 0: True`, held-out log loss 0.3032428915 vs 0.3033530614 with `oth_log` replaced by `voices`, 51 of 78 zero-voice cases outside the other-voice span of their section and 12 in sections without other-voice codas, 1+1+3 by voices inside the span `0: 15/27 (55.6%); 1: 260/404 (64.4%); 2: 63/71 (88.7%); 3: 0/4 (0.0%)`, Mantel–Haenszel odds ratios 2 vs 1 voices `crude: 3.34 (1.71 to 6.53)`, `within own_prev: 3.17 (1.11 to 9.10)`, `plus other voices' 1+1+3 share (0 / between / 1): 2.08 (0.71 to 6.11)`, `plus date: 1.11 (0.27 to 4.61)`, unpenalised voices coefficients +0.6313, −0.0773 and +0.0234, and `3 voices: 0/9 1+1+3; by tag and S19A Bout: sw061b bout 11: 1; sw106a bout 2: 4; sw106a bout 8: 4`. A third post hoc block (review 5) prints `voices >= 2 cases with two window labels whose median IPIs differ by < 0.05 ms: 41 of 83 (1+1+3 27/41; others 36/42)` and the median IPI by label on sw106a (`1 2.8375, 2 2.8500, 3 3.0375, 4 2.8312`) and sw106b (`1 2.8292, 2 2.8396, 3 2.8167`). A fourth post hoc block (review 5) prints `Unpenalised full M1, odds ratio per extra voice 1.024, CR1 95% CI 0.48 to 2.20 (13 date clusters)` and `... no small-sample factor 95% CI 0.49 to 2.13`. The checker prints the same coverage counts and odds ratios (3.3409, 3.1714, 2.0817, 1.1106) from its own code. Each reading also prints a post hoc 200-replicate power line (review 5; the first 20 replicates are the plan's 20, so the lines above are unchanged): `supported in 7.5%; each gate alone G1 70.0%, G2 32.5%, G3 12.5%, G4 38.0%; reverse supported in 1 of 200` (primary), `9.0%` with `G3 20.5%` and `0 of 200` (120 s and REACH), `15.0%` with `G3 24.5%` (recovery) and `19.0%` with `G3 42.0%` (recovery + REACH). The scorer takes about 30–50 minutes, almost all of it the 200 power replicates per reading (earlier version: about three minutes with 20). The checker prints the same primary counts, coefficients and log losses to 10 decimals, and its case table is byte-identical (`cmp` silent).

## Click avoidance

[T-451](../theories/current/click-avoidance.md) follows the
[frozen plan](click-avoid-plan.md). It uses the
[S19A](../SOURCES.md#s19a-retagged-deployment) retagged table and only the
`Date` column of [S01](../SOURCES.md#s01-dominica-dialogues)
`DominicaCodas.csv`, both checked against
[click-avoid.sha256](click-avoid.sha256) with paths relative to `$D`. It
needs Python 3.11+ and the standard library only.

~~~sh
python3 -I experiments/click_avoid.py "$D" --test --cases scorer.tsv
python3 -I experiments/click_avoid.py "$D" --posthoc
python3 -I experiments/click_avoid_check.py "$D" --cases check.tsv --posthoc
cmp scorer.tsv check.tsv
~~~

The first command takes about 10 s and prints `self-tests passed`.
Then it reports 5,275 candidate wearer clicks: 58 with unknown clicks,
889 duplicate in target, 126 duplicate in history, 0 echo, 36 with a
second wearer row running, 50 with unknown other-voice clicks and
**4,116 retained** (reconciled True). The duplicate rule removed 1,015
opportunities, 34 of them near collisions. Of the 123 near collisions
(77 with `x > 0`, 46 with `x < 0`), 62 come from sw061b. The output
continues with the mean clipped outcome by side, date and tag, and the
all-date `x` coefficient −0.503657, positive in 0 of 14 folds. Held-out
MSE is M0 346.3394082168 and M1 346.1100311343 (gain +2.2938e-01).
Three of four eligible dates improve. The sign-flip p is 0.9681.
Without 2015-03-02 the gain is +3.6046e-02 and the coefficient −0.473073.
The gates are G1 fail, G2 pass, G3 fail and G4 fail. Power is 5% of 20,
and the reverse case is supported in 0 of 20. Then come the four planned
sensitivity lines, ending `Verdict: inconclusive`. `--posthoc` prints
the attraction tail (p = 0.0320), the raw coefficient (−5.046 ms per
unit `x`), the shared-click screen (13 of 123; without them and
2015-03-02, gain −8.2672e-02 and coefficient −0.367392) and the 12 nearest cases.
It also prints the post hoc leverage checks added at review. Starting
from that 2,411-case set, P5 drops the three near cases of wearer coda
S19A line 2605 (`k` = 1, 5, 10). That leaves 2,408 cases and 45 near,
with MSE 349.317500 → 349.100649 and gain +0.216851. Dropping the whole
coda gives 2,398 cases and gain +0.218854. P6 drops cases whose wearer
or cue row has a stored gap ≤ 1 ms, which leaves 2,365 cases, 45 near
and gain +0.509235. The coefficient is −0.767018 in 0 of 13 positive
folds. The same screen on all retained cases leaves 4,066 cases and
gain +0.210603. The checker prints the same counts, MSEs, coefficients,
S = −194.744598 and the G4 refit. With `--posthoc` it also prints the
same five post hoc lines to six decimals. `--posthoc` also prints P7
(post hoc, added after an automated review). P7 reruns the selection
with "second wearer row running" computed only from clicks at or before
`t0`. The counts are again 58, 889, 126, 0, 36, 50 and 4,116 retained,
with 0 added, 0 removed and 4,116 identical. MSE is 346.3394082168 vs
346.1100311343 (gain +2.2938e-01), the coefficient is −0.503657 in 0 of
14 folds and p is 0.9681. Without 2015-03-02 the gain is +3.6046e-02.
G1 fails, G2 passes, G3 and G4 fail, power is 5%, reverse is 0 of 20
and the verdict is inconclusive. The four sensitivity lines are the same
as above. The checker's `--posthoc` ends with three `prefix rule 5`
lines that match: retained 4116 (frozen 4116), identical 4116,
S = −194.744597680, gain 0.2293770825 and G4 gain 0.0360459271.
`cmp` reports no difference. No manual steps.

## Turn path

[T-429 · #453](../theories/current/turn-path.md) · [plan](turn-path-plan.md)
· [S19A](../SOURCES.md#s19a-retagged-deployment) and
[S06 v2](../SOURCES.md#s06-depth-and-posture). Run from the repository
root. Python 3.14.6 with NumPy 2.5.5 and SciPy 1.18.1 was used. D is a
fresh external directory. To use existing files, skip the downloads.
The full ZIP is about 3 GB. The 12 selected members also work when
extracted individually. No manual labelling or clock fitting is needed.

```sh
set -eu
D=$(mktemp -d)
mkdir -p "$D/S19A" "$D/S06"
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/retag.csv"
curl -fsSL https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2 -o "$D/v2.zip"
for t in 14_106a 14_114a 14_119a 15_061b 15_078a 15_085a 15_090a 15_091a 15_097a 15_100a 16_103a 16_115b
do
    unzip -j "$D/v2.zip" "*/sw${t}prh10.mat" -d "$D/S06"
done
```

Both programs verify the table and [MAT hashes](translator/sensors.sha256).
The second reads the inputs independently and uses a quaternion chord
distance. The original and corrected cases should agree **between
programs** in each run. Output files go in the external directory.

```sh
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1
"$P" -IB experiments/turn_path.py "$D" --cases "$D/first.tsv"
"$P" -IB experiments/turn_path_check.py "$D" --cases "$D/check.tsv"
cmp "$D/first.tsv" "$D/check.tsv"
"$P" -IB experiments/turn_path.py "$D" --reverse-pitch --diagnostics --cases "$D/corrected.tsv"
"$P" -IB experiments/turn_path_check.py "$D" --reverse-pitch --cases "$D/repeat.tsv"
cmp "$D/corrected.tsv" "$D/repeat.tsv"
```

Expect 769 rows across 11 dates in each file. In order the fields are
CSV line (header 1), tag, sample index, five comparison lags in seconds
at the mark and five at the earlier control (each comma separated),
then observed and predicted L, observed and predicted D in degrees/s,
first at the mark and then at the control. Predictions are before the
10% reduction. The first run prints `retire` (140/2048). The corrected
run prints `candidate` (13/2048), a diagnostic on the same cases.
The extra output checks both sensor conventions on all 12 files and
rebuilds the history for the later forecasts. At +6, +12 and +18 s
all three gains are negative. A separate check at seven offsets keeps
767 common cases. No test here establishes hearing.

### Which paired arrivals were excluded?

For the [#454 follow-up](../theories/current/turn-path.md#which-paired-arrivals-were-excluded)
keep the files above. Unzip four more S06 v2 files from the same archive
for the timing and coverage checks on the second tag. Only one receiver
per date contributes to the forecasts.

```sh
for t in 14_119b 15_078c 15_090b 15_091b
do
    unzip -j "$D/v2.zip" "*/sw${t}prh10.mat" -d "$D/S06"
done
"$P" -IB experiments/turn_screen.py "$D" --cases "$D/screen.tsv"
"$P" -IB experiments/turn_screen_check.py "$D" --cases "$D/rescreen.tsv"
cmp "$D/screen.tsv" "$D/rescreen.tsv"
```

Each of the 884 rows gives the S19A line, receiver tag and group.
For each pitch convention (first, then corrected) the next four fields
are the observed and predicted path rates at the mark and then at −6 s.
The second program also checks the hashes of both original 769-row case
tables at six decimal places. Expect 37 paired additions and 78 others.
Gains with corrected pitch are +0.008507 on the original rows, +0.004914
including the paired arrivals and +0.003723 on all rows.

### Caller credit check

Use the two corrected exports from [Turn path](#turn-path), before
restoring any paired arrivals. The [plan](turn-credit-plan.md) uses
the six-decimal path rates and decimal pulse intervals. Both scripts
check the table and case hashes. The second uses decimal log differences
and optimizes the number of retained cases instead of deletions.

```sh
"$P" -IB experiments/turn_credit.py "$D/S19A/retag.csv" "$D/corrected.tsv" --rows "$D/credit.tsv"
"$P" -IB experiments/turn_credit_check.py "$D/S19A/retag.csv" "$D/repeat.tsv" --rows "$D/recredit.tsv"
cmp "$D/credit.tsv" "$D/recredit.tsv"
```

Expect 769 rows with S19A line, tag, proximity, gain and gain less
the earlier control. Excluding 258 near cases leaves +0.004003 on
511 cases, −0.003738 without 091a. Both programs print date omissions
and the [minimum deletions](../theories/current/turn-path.md#how-few-deletions-could-reverse-the-result)
with example line numbers. The first also samples without replacement
by sorted tag using Python 3.14.6 and seed 453. Of 10,000 draws, 2,117
retained gains at most as large as the observed one.

### Turn clock check

After [the corrected export](#turn-path), use the same environment,
S19A file and S06 v2 091a trace. The script verifies all three hashes.

~~~sh
"$P" -IB experiments/turn_clock.py "$D" "$D/corrected.tsv"
~~~

[Plan](turn-clock-plan.md) · [Interpretation](../theories/current/turn-path.md#does-the-april-clock-matter).
The first two and last two rows of the main sweep compare 0 and
11270 ms. Expect G on 511 cases to move from +0.004002520 to
−0.000005290 and the 769-case G to remain positive. All 27 starts
on 091a must remain available. The post hoc grid has 10 of 21 values
at or below zero. No offset is selected.

### Turn history check

Use the [corrected export and the same inputs](#turn-path). See the
[plan](turn-history-plan.md) and [results](../theories/current/turn-path.md#can-ordinary-motion-predict-the-slowdown).

~~~sh
"$P" -IB experiments/turn_history.py "$D" "$D/corrected.tsv" --details
"$P" -IB experiments/turn_history.py "$D" "$D/corrected.tsv" --floor-history
~~~

Expect 23,659 training anchors and 95 filtered cases with equal-date
G −0.000635930. The second command reproduces the first verifier's
rounding sensitivity, −0.000630972. Both fail. The details include
S19A line numbers, control lags and gains for all 124 cases.

## Own-cycle shortage

[T-465](../theories/current/own-cycle.md) follows the
[frozen plan](own-cycle-plan.md). It uses the
[S19A](../SOURCES.md#s19a-retagged-deployment) retagged table and only the
`Date` column of [S01](../SOURCES.md#s01-dominica-dialogues)
`DominicaCodas.csv`, both checked against [own-cycle.sha256](own-cycle.sha256)
with paths relative to `$D`. It needs Python 3.11+ and the standard library only.

~~~sh
python3 -I experiments/own_cycle.py --test
python3 -I experiments/own_cycle_check.py --test
python3 -I experiments/own_cycle.py "$D" --cases scorer.tsv
python3 -I experiments/own_cycle_check.py "$D" --cases check.tsv
~~~

The self-tests take about 60 s (earlier version, before the review helpers: 45 s) and end `self-tests passed`. Each data run
takes about 7 minutes, almost all of it the 499 rotations. Pass
`--rotations 0` for a 30 s run, which leaves p unknown and so ends
`VERDICT: evidence gap`. The scorer prints the tag dates (sw115b, sw133b,
sw134a in 2016) and `duplicate-flagged rows: 457`. It then reconciles 1,580
candidate wearer rows: focal unknown 157, unknown end 2, duplicate flag 372,
own overlap 0, origin blocked 6, no follow-up 47, **retained 996**. Next come
959 events with 37 censored, and the tables by date and by tag (intervals,
events, O, E_own) shown on the result page. The dominant tag sw061b holds
378 of 959 events and 82 of 135 cue events. The model lines follow:

- full fit `-0.247254, 0.180061, -0.203982`, HR cue 0.7809
- held-out gain `0.001436` nats per event, with per-date gains
- jackknife SE 0.106996, HR 95% CI 0.6332 to 0.9632
- without 2015-03-02, beta cue −0.325886
- `rotations 499: E_rot 292.8437`, median rotated beta 0.077669,
  p_lower 0.0020, p_upper 1.0000
- `O 135; E_own 157.5413; O/E_own 0.8569; O/E_rot 0.4610`
- `VERDICT: supported`

Rotation correction after review by @RenatBogdanov: duplicate-flagged non-wearer
rows now keep their observed ends in every rotation, in both scripts, because the
observed rules never let them act as a cue or as other activity. The draw order is
unchanged. The checker's `--test` ends `checker self-tests passed`. Earlier version
(flagged rows were rotated too): `E_rot 293.0220`, median rotated beta 0.077372,
checker mean 0.074323, p_lower 0.0020, p_upper 1.0000, `O/E_rot 0.4607`,
`VERDICT: supported`. Only the rotation lines change.

The sensitivity lines are: window (0.25, 2] HR 0.6788 (O 105, E_own
137.5781); without sw061b HR 0.7219 on 581 events; without the
own-activity covariate HR 0.7922. Post hoc, after review (same intervals, risk
sets limited to the same tag and the same 30 s activity cluster):
`POST HOC same-cluster risk sets: events 959, with a competitor 904, with a cue
contrast 548; O 135, E_own 160.258383; beta -0.302398, HR 0.739044; held-out
gain -0.00118969 nats/event, positive on 7 of 12 scored dates`, with 2015-03-02
at −0.013207. The checker prints the same line (`gain -0.00118969 positive
7/12`).

The checker prints the same counts, coefficients, gains, jackknife and
rotation statistics to 6 decimals (mean rotated beta 0.074740, `E_rot 292.843687`;
earlier version 0.074323). It
prints 455 flagged rows because it compares all 40 stored ICI columns.
Comparing only the first n−1 gives 457, as in the scorer, and the
retained cases are the same either way. The two case tables agree on
every interval, origin, follow-up length, event and cue value. In the
`target` column the scorer leaves censored intervals blank and the
checker gives the next wearer row. No manual steps.

Post hoc, after self-review and review: `own_cycle.py "$D" --posthoc-censor`
excludes an interval for a flagged row only if W itself is flagged or a flagged
row starting by E touches [E − 60 s, E]. A flagged row (the target included)
starting in (E, end of follow-up] censors follow-up at its start, and a flagged
next wearer row beyond follow-up is ignored. It prints duplicate flag 363, no
follow-up 50, retained 1002 (959 events, 43 censored), full fit
`-0.254016, 0.181055, -0.213348`, HR cue 0.7757, gain 0.001496, jackknife CI
0.6213 to 0.9684, without 2015-03-02 beta cue −0.340805, `rotations 499: E_rot
292.8437`, median rotated beta 0.076953, p_lower 0.0020, `O 135; E_own 158.3976;
O/E_own 0.8523; O/E_rot 0.4610` and `VERDICT: supported` (before the rotation
correction: E_rot 293.0220, O/E_rot 0.4607, p_lower 0.0020). Its same-cluster line reads HR 0.730987, gain
−0.00104934, 8 of 12 dates positive. The checker has no post hoc censor path.

Earlier version of this post hoc path (before review): it still excluded an
interval whenever the next wearer row was flagged, even if that row lay beyond
follow-up, which is a look-ahead. It printed duplicate flag 370, retained 998
(959 events, 39 censored), full fit `-0.246529, 0.180254, -0.205521`, HR cue
0.7815, gain 0.001431, CI 0.6343 to 0.9629, p_lower 0.0020, `O 135; E_own
157.4576; O/E_own 0.8574; O/E_rot 0.4607` and `VERDICT: supported`.

Post hoc diagnostics after the second review (by @siriusfreak; not in the plan,
not used for the verdict). They run on the frozen cohort and take about 8 minutes,
mostly the 100 matched removals and 5 × 200 date bootstraps (seed 465). The
checker does not print these lines.

~~~sh
python3 -I experiments/own_cycle.py "$D" --rotations 0 --posthoc-review
~~~

After the frozen and same-cluster lines, it prints
`== POST HOC review diagnostics`, followed by:

- `rotation draw order: 163 clusters with L > 0 take one draw each per rotation;
  1 clusters with L = 0 take no draw`
- `E_rot 292.8437; missing starts against rotation 157.84, of which the own clock
  (E_rot - E_own) accounts for 135.30 (0.857); log scale 0.801`
- cue age `[0, 1/4] s: O 33, E_rot 38.78, O/E_rot 0.851, E_own 22.39, O/E_own 1.474`;
  `(1/4, 1]: O 41, E_rot 112.61, O/E_rot 0.364, ... O/E_own 0.716`;
  `(1, 2]: O 61, E_rot 141.45, O/E_rot 0.431, ... O/E_own 0.783`
- (earlier version, before the rotation correction: `E_rot 293.0220`, missing 158.02,
  own clock 135.48 (0.857), log scale 0.801; cue-age E_rot 38.81, 112.69, 141.52 and
  O/E_rot 0.850, 0.364, 0.431)
- IPI-near other codas `805 of 2302 complete other codas on case tags (0.350; 4 without
  an IPI count as not near)`, then per-tag signatures and counts
- `near codas removed as cues: O 110, E_own 110.97, O/E_own 0.991, HR 0.946 (jackknife
  0.777-1.152; date bootstrap 0.614-1.104)`
- `near codas alone as cues: O 30, E_own 51.72, O/E_own 0.580, HR 0.546 (jackknife
  0.405-0.736; date bootstrap 0.363-0.767)`
- `random removal ... (100 draws, seed 465): median HR 0.824, range 0.688-0.974;
  1 of 100 draws >= 0.946 (P = 0.020)`
- baselines: tag HR 0.781 (jackknife 0.633-0.963; bootstrap 0.557-0.951); tag ×
  cluster 0.739 (0.437-1.249; 0.442-0.862); tag × cluster × previous-gap tercile
  (cuts 3.063, 4.263 s) 0.894 (0.601-1.330; 0.568-1.018)
- `running covariate ...: HR cue 0.885 (jackknife 0.705-1.111), HR running 2.372;
  running in 0.106 of cue risk pairs vs 0.173 of non-cue pairs; events while running 251`
- `own-elapsed split at 3 s: HR cue before 1.202, after 0.575`; O/E_own 1.183
  (0–3 s), 0.645 (3–10 s), 0.782 (10–60 s)
- `sw061b alone: events 378, O 82, HR 0.805`; `all but sw061b: events 581, O 53,
  HR 0.722`; `units: 20 tags with intervals on 14 dates`

Under `--posthoc-censor` (1,002 intervals) the held-out gain 0.001496 is
positive on 7 of 12 scored dates (2015-03-02 −0.000416). The 8 of 12 belongs to
the earlier 998-interval version.

## Buzz history

Use Python 3.11+ standard library from the checkout root. Save Isojunno
and Miller's [S101B Data Sheet 1](../SOURCES.md#s101b-buzz-tables)
unchanged outside the checkout. The T-246 reader checks the archive
hash and reads only the two CSVs. No manual labels or R objects.

```sh
python -m experiments.buzz_history ../whales2human-inputs/sheet.zip --rows
```

[Plan](buzz-history-plan.md) and [results](../theories/failed/buzz-history.md).
Expect 41, 12 and 20 forecasts in deployment order 199, 182, 186.
Brier gains round to −.010191, +.000537 and −.020595. Each row gives
deployment, B and A locators, age in seconds, A age flag, cue, end,
history numerator over 22 and updated probability. Omitted rows give
B, A, age, cue and end. Remove `--rows` for summary output.

## Reply sensitivity

[Plan](reply-sensitivity-plan.md) · [analysis](reply_sensitivity.py) · [result](reply-sensitivity.md).
Exploratory diagnostic. It plants a reply of known strength in rotated
[S01](../SOURCES.md#s01-dominica-dialogues) time lines and counts how often
three verdict rules find it. Use the dialogue CSV from
[Start with one file](#start-with-one-file). Needs NumPy; we ran 2.5.3 on
Python 3.13.14, about four minutes on one core.

```sh
python3 -m venv "$D/reply-env"
"$D/reply-env/bin/python" -m pip install numpy==2.5.3
"$D/reply-env/bin/python" -I experiments/reply_sensitivity.py "$D/S01/sperm-whale-dialogues.csv"
```

Expect 58 pairs on 13 dates, 39 on the 7 development dates, 1,319 A and
859 B codas. On 13 dates the rules fire at 0.000, 0.120 and 0.045 with
nothing planted and at 0.290, 0.840 and 0.945 for a planted share of 0.5.
On 7 dates they fire at 0.040, 0.065 and 0.025 and at 0.120, 0.530 and
0.545, with the line `VERDICT for the usual 7-date design: blind`. Real
S01 pooled gain +0.00191 (tail 0.005) on 13 dates, followed by the gain
for each held-out date. Two more blocks repeat the tables without date
061, which holds most rows. `--corpora N` changes the 200 corpora per row
and with them the expected numbers. Seed 140. These are the numbers of
the run corrected after review.


## Sonar rate control

[Plan](sonar-rate/plan.md) · [analysis](sonar-rate/rate.py) · [recount and post hoc checks](sonar-rate/check.py) · [result](../theories/failed/sonar-rate.md).
Exploratory positive control. Set D outside this checkout. Python 3.12 with
`rdata` 1.1.0, plus pandas and NumPy for the check. `rdata` parses the file
and no supplied R code is run. Both scripts check the hash of
[S160W](../SOURCES.md#s160w-norway-2019-paired-tags).

```sh
mkdir -p "$D/S160W"
curl -fLsS https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/S160W/Supplementary_data.Rdata"
python3 -m venv "$D/sonar-env"
"$D/sonar-env/bin/python" -m pip install rdata==1.1.0 numpy pandas
"$D/sonar-env/bin/python" -I experiments/sonar-rate/rate.py "$D/S160W/Supplementary_data.Rdata" --episodes
"$D/sonar-env/bin/python" -I experiments/sonar-rate/check.py "$D/S160W/Supplementary_data.Rdata"
```

`rate.py`: expect 15 tags, 15,711 minutes after dropping 232 without a buzz
annotation, 27 sonar and 3 no-sonar episodes and one `baseline<20`
exclusion. EXPOSURE 26 episodes, 9 clusters, O 303, E 295.3802, ratio
1.0258, p 0.83203, CI 0.6418–2.1229, leave one out 0.9155–1.3785. CONTROL
O 30, E 6.4207, ratio 4.6724. `VERDICT NOT_SENSITIVE_ENOUGH`. The variants
give 0.8446 (local), 0.7726 (state), 1.0730 (wide), p 0.77246 by tag,
0.8713 first and 1.1910 later sessions. `--episodes` lists every episode
with its first table row, minutes, stratum, reference counts, O, E and the
highest `SEL_max_incr`.

`check.py`: part 1 reproduces O, E, ratio, p and the leave-one-out range
(its bootstrap uses another generator, 0.642–2.145). Part 2, post hoc: 134
placebo windows, ratio 0.878, by stratum 5.351, 0.577 and 0.512. Part 3,
post hoc: matched expectation, sonar 0.998, no-sonar 0.593, placebo 0.911.
About 11 s each. No manual steps.

## Staying near a feeding depth

[T-481 evidence](../theories/current/layer-stay.md) · [plan and transfer decision](layer-stay-plan.md)
· [scorer](layer_stay.py) · [independent calculation](layer_stay_check.py).

Use a new directory outside the clone. From the repository root with
Python 3.11 (tested on 3.11.1), download the two credited minute tables.
Both programs verify the SHA-256 digests in
[S160W](../SOURCES.md#s160w-norway-2019-paired-tags) and
[S148M](../SOURCES.md#s148m-norwegian-minute-records). No R code or
manual event selection. Keep the detailed outputs outside Git.

```sh
D="$HOME/whales-t481"
mkdir -p "$D"
S="$D/Supplementary_data.Rdata"
E="$D/Manuscript_mtab_etab.Rd"
curl -fsSL --retry 2 https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$S"
curl -fsSL --retry 2 https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$E"
python3.11 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.2.6 pandas==2.3.3 scipy==1.15.3 rdata==1.1.0 pyreadr==0.5.3
"$P" -I experiments/layer_stay.py "$S" --details > "$D/main.txt"
"$P" -I experiments/layer_stay_check.py "$S" "$D/main.txt"
"$P" -I experiments/layer_stay.py "$S" --earlier "$E" --details > "$D/transfer.txt"
"$P" -I experiments/layer_stay_check.py "$S" "$D/transfer.txt" --earlier "$E"
```

Expect 156/359 stays in 2019, equal-group log loss .517024 → .520025.
With 2019 as training only, expect 115/166 earlier, .514122 → .527734.
Both decisions are inconclusive on coverage. The second calculation
pairs forward from A, reads measurements via pyreadr and fits by BFGS.
It uses rdata only for R row names and order checks. Warnings about
POSIX constructors there do not affect the pyreadr clock. All case
keys, marks and outcomes must match, probabilities within 1e−7.

The final CSV in each output lists every opportunity. `a_row` starts
the cue minute and `b_row` is the forecast boundary. `lag` is seconds
since the cue minute ended. `prior` and `stay` indicate two samples
inside the band before the cue and after prediction, respectively.
`p` predicts staying, `q` predicts a buzz start, `updated` uses the actual
flag. Either signed depth offset `delta1` or `delta2` outside [−75, 75] m
defeats a stay. A forecast worsens if the probability of the observed
outcome falls. The extra equal-minute and mark contributions describe
the frozen scores after the fact.

### Third tag on 12 September 2019

Use the same environment and S160W file. Each command pairs one
wearer with 255d, with experiment 8 entirely excluded from fitting.
[Plan](layer-stay-plan.md#additional-tag-on-12-september-2019) ·
[results and limits](../theories/current/layer-stay.md#two-more-pairs-on-the-same-date).

```sh
for partner in 255b 255c; do
  "$P" -I experiments/layer_stay.py "$S" --third-tag "$partner" --details > "$D/$partner.txt"
  "$P" -I experiments/layer_stay_check.py "$S" "$D/$partner.txt" --third-tag "$partner"
done
```

Expect 10/29 stays for b/d (.644151 → .634701), 4/16 for c/d
(.483814 → .500066). Removing the last 30 and 60 minutes of 255d
leaves 20 and 12 cases for b/d, 14 and 13 for c/d. The checker
reconstructs each cut and the shared recipient counts. The scorer
also reports omission of consecutive runs and shifts of 255d alone.
Keep both pair scores separate from the original averages.

The same loop reproduces the [ascent and episode comparison](../theories/current/layer-stay.md#one-ascent-three-forecasts).
In each output, look for `equal episodes`. Within a pair, consecutive
eligible minutes on the same recipient form one run, even if the buzz
flag changes. Expect the following mean log losses and gains in nats.

```text
equal episodes 12 base=0.59366590 cue=0.60391447 gain=-0.01024857
equal episodes 11 base=0.45173674 cue=0.46701316 gain=-0.01527642
```

The scorer averages losses per run, then across runs. The checker walks
the original minute grid and weights each forecast by the inverse of its
run length. It checks the run count and both losses and gain within 1e−7.
The scorer also prints the gain after dropping each run under both
weightings, first and last forecasts alone and gains by recipient.

In `255b.txt`, the UTC trace shows the approach, marks and check rows.
Rows 42006–42008 reuse checks 42008 and 42009. Their summed gain is
.259115 of .274068 net. Giving only these three a combined weight of
one leaves +.003753. All these comparisons are post hoc.

## T-483 stroke range

[Plan](stroke-range-plan.md) · [results](../theories/failed/stroke-range.md)
· [S160W terms and hash](../SOURCES.md#s160w-norway-2019-paired-tags).
From the root with uv, curl and Python 3.12.8, no manual matching.
The [T-179 reader](repeated_buzz.py) checks SHA-256 and minute spacing.
Only the 2019 file from the T-368 setup is needed. Expected POSIX class
warnings leave numeric seconds intact.

```sh
D=$(mktemp -d)
uv venv --python 3.12.8 "$D/env"
P="$D/env/bin/python"
uv pip install --python "$P" rdata==1.1.0 numpy==2.5.5 pandas==3.1.2 xarray==2026.12.0
curl -fsSL --retry 2 https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/Supplementary_data.Rdata"
"$P" -I experiments/stroke_range.py "$D" > "$D/run"
"$P" -I experiments/check_stroke_range.py "$D" "$D/run"
grep -v '^case ' "$D/run"
```

Expect 1,482 cases, 120 starts, losses 3.58438528 and 3.58858036,
340 shifts matching or beating the cue. Each case lists group, caller
and source row, recipient and source row, cue, steady flag, observed
range, both predictions and signed errors (prediction minus observation).

## Contact calls

See [the question and limits](../theories/current/contact-calls.md). Tested on Python 3.12.14 with NumPy 2.3.5, pandas 2.2.3 and SciPy 1.17.0. Use the exact files in [contact.sha256](contact.sha256). Outside the repository put [S01 DominicaCodas.csv](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv), [the S19A retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) and [S58B codamd.csv](https://osf.io/9t6qu/) in `../contact-inputs`. Place the 19 [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) MAT files directly in its `S06` subdirectory. S06 is CC BY 4.0. Keep the original data under their respective terms. Source credits and known licensing limits appear in the [ledger](../SOURCES.md).

```sh
set -e
D=../contact-inputs
H="$D/DominicaCodas.csv"
O=../contact-output
mkdir -p "$O"
python3 -IB experiments/contact_signals.py "$D" "$H" "$O" > "$O/run.log"
python3 -IB experiments/contact_duet.py "$D" "$O" > "$O/duet.log"
python3 -IB experiments/contact_checks.py "$D" "$H" "$O" > "$O/checks.log"
python3 -IB experiments/contact_longest.py "$D" "$H" "$O" > "$O/longest.log"
```

Run the scripts in order. The first checks all 22 input hashes. Expect 136 distinct historical 5R1s in the two-caller comparison, 28 active returns, 41 paired calls and 7 first-gap maxima in eight eligible sw097a wearer calls. The checks script recalculates the caller scores, timed transitions and matched pairs by a second code path against the same source files. A separate clean replay gave identical tables and logs.

In `identity.csv` filter `both=1` for the same-day pair comparison. Multiple rows can represent one call against different alternatives. In `duet.csv`, `source` and `other` are two views of a single event. Columns ending in `shape`, `second` and `duration` score correct as 1, incorrect as 0 and ties as 0.5. Empty cells mean no eligible comparison. In `longest.csv`, `name` identifies the tag wearer even when `wearer=False`. Filter `valid=True` and exclude zero (ties) for longest-gap counts. Never interpret nonwearer numbers as global IDs.

## Borrowed rhythm

[Replay the three-voice test](borrow-replay.md) with historical signatures, local roles and an audio check. [Check the disputed historical links](borrow-replay.md#check-the-historical-links) before using any fragment timings.

## April coda clock

[T-429 report](../theories/current/coda-clock.md) · [Plan](coda-clock-plan.md) · [Post hoc checks](coda-clock-check.md)

Use an external directory `D` and Python 3.11 or newer. The replay used
Python 3.14.6, NumPy 2.5.5 and SciPy 1.18.1. Place these four files
manually under `D`, preserving their names.

- [S01](../SOURCES.md#s01-dominica-dialogues) at `7228c8e` supplies
  `S01/sperm-whale-dialogues.csv`.
- [S06](../SOURCES.md#s06-depth-and-posture) v2 supplies
  `S06/sw15_091aprh10.mat` and `S06/sw15_091bprh10.mat`.
- [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  supplies `S429C/clall.txt`. Use the file link under “Related Files” in
  the [pinned supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd).
  No R code needs to run.

From the repository root with `D` set, run

```sh
python3 -m venv "$D/clock-env"
"$D/clock-env/bin/python" -m pip install numpy scipy
"$D/clock-env/bin/python" -I experiments/coda_clock.py "$D" --details
```

The [script](coda_clock.py) verifies the S429C hash and uses
[pair_range.py](pair_range.py) with [its existing hashes](pair-range.sha256)
for S01 and S06. It runs the exact and double-use fixtures automatically.
No other manual steps. Expect `controls False one-tag test abstain`.
The main counts and decoys are zero on all six tags. The unrestricted
3 ms search also gives zero on each tag. At 5 ms only 090a and 090b give
any rows (two and one). For the 15 and 33 links in the two April bouts,
each proposed shift gives 15/15 and 33/33 gaps changed by at least 1 m.
The split check gives minima of 7.4524 and 7.2852 m for the absolute
difference from the unshifted gap.

For the [geometry follow-up](coda-depth-plan.md), the same environment
and just S01 and the two S06 files suffice.

~~~sh
"$D/clock-env/bin/python" -I experiments/coda_depth.py "$D"
~~~

Expect original lower bounds of zero, split minima of 5.237 and
5.417 m, and 15/15 and 33/33 rotations above the 3 m contrast.

For the [within-tag pressure comparison](click-pressure-plan.md)
also put the S06 v2 files for `sw14_119a`, `sw14_119b`, `sw15_090a`
and `sw15_090b` in `$D/S06`, each with suffix `prh10.mat`. Use
the same S429C and 091 files above. The [script](click_pressure.py)
checks all seven inputs with the existing S06 and S429C hashes.
Use the same environment from the repository root.

~~~sh
"$D/clock-env/bin/python" -I experiments/click_pressure.py "$D" --details
~~~

Expect 328, 202, 296, 266, 274 and 273 common minutes, in order
119a/b, 090a/b and 091a/b. All six pass the long-shift comparison.
Details give the minute number, rank in the sorted unique detection
list (one-based) and signed differences p minus z. The 119b affine
comparison fails. The chosen +0.4 s gives a later median error of
0.404 m versus 0.459 m without the shift. No manual selections.

## Paired April clock

[Plan](paired-clock-plan.md) · [Result](../theories/current/coda-clock.md#do-both-april-turn-gains-survive-the-clock-choice) · [Scorer](paired_clock.py)

Use the [April environment](#april-coda-clock) and the two S06 v2
091 files only for movement. Add the Assayag et al. [S19A table](../SOURCES.md#s19a-retagged-deployment)
from aab40e2. D is an external directory. From the repository root
with Python 3.14.6, NumPy 2.5.5 and SciPy 1.18.1 run

~~~sh
mkdir -p "$D/S19A"
file=dswp-2014-2016-retagged-maor-2025.csv
curl -fsSL --retry 2 "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$file" -o "$D/S19A/$file"
"$D/clock-env/bin/python" -I experiments/paired_clock.py "$D" --details
~~~

The script verifies all three hashes by basename against
[recipient-pace.sha256](recipient-pace.sha256), where the S19A file
has the legacy S14 path. Expect 48 links, seven recent starts excluded,
41 cases and 25,131 split evaluations. Each detail line gives the
join, A and B CSV lines (header line 1), then prior, observed and
matched rates for each in degrees per second, then Δ. Expect Δ
+.006951 originally and −.024450 and +.004808 at the two endpoints.
The approximate four-date means use the published six-decimal
averages of the three earlier dates from [#454](https://github.com/DenisSergeevitch/whales2human/pull/454).
Use optional `--curve FILE` with a new path to export the split
positions, B gain, Δ and gain over repeating the previous rate.

## Receiver separation

[T-297 sensitivity](../theories/failed/receiver-bound.md) uses Python
3.11+ and the standard library. From the root, with a directory outside
the checkout, obtain the [S01](../SOURCES.md#s01-dominica-dialogues)
dialogue file. The script checks [the parent hash](pair-range.sha256).

~~~sh
D="$(mktemp -d)"
mkdir -p "$D/S01"
curl -fsSL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/receiver_bound.py "$D" --details
~~~

Expect 5, 157, 56, 74 and 9 retained links by tag code. The 090 and 119
minima are 0.14562375 and 2.156475 m. Both miss the 3 m criterion.
Details list every deletion with its limiting S01 row numbers and each
recording omission. The straight and parent-union lines are post hoc.

[Rate sensitivity after review](receiver-flex-plan.md) uses the same
source directory and the [original matching code](receiver_bound.py).

~~~sh
python3 -I experiments/receiver_flex.py "$D" --details
~~~

Expect minimum δ after one optimized deletion of 0.14837 and
36.86391 ppm. At δ = 50 ppm with the total rate capped, expect
0/157 and 72/74 deletions above 3 m. The printed `total` rows cap
the actual rate and `center` caps only the fitted central rate.
`inf` means no solution under the total rate cap. The first and
second scores use all links and the original omission. The third
minimizes over single deletions. A deletion outside the binding
constraints cannot lower a minimum. Details print every omission,
including ties. Synthetic single-source bounds are zero on both
dates and alternating emitters give 18.498 and 18.489 m.

## Stroke highs

[Question and result](../theories/current/stroke-high.md) ·
[Plan and subsequent checks](stroke-high-plan.md) ·
[S160W](../SOURCES.md#s160w-norway-2019-paired-tags) ·
[S164F](../SOURCES.md#s164f-double-deployments).

Run from the root with Python 3.12 (tested 3.12.16). Keep the input
and the per-case output outside the checkout.

```sh
D=$(mktemp -d)
f=Supplementary_data.Rdata
curl -fLsS "https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/$f" -o "$D/$f"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -I -m pip install rdata==1.1.0 numpy==2.3.5 pandas==3.1.2 xarray==2026.12.0
"$P" -I experiments/stroke_high.py "$D/$f" --cases > "$D/scores.txt"
"$P" -I experiments/stroke_high_check.py "$D/$f" "$D/scores.txt"
```

Both programs check the SHA-256. The rdata time-class warnings are
expected. Times are numeric epoch seconds, with a checked 60 s cadence.
The only manual choice of tags is recorded in the plan. Look for 25/122
vs 235/1,372 and mean C .425013 vs F .422797 in scores.txt. The case
table lists the A and B row names (ar and br), lag in seconds, start
indicator, earlier high, non-increasing last stroke count flag, target,
probabilities, cue propensity q and gain. The checker should match 1,494
rows and bound savings near .002652. Omit --cases for summaries only.

## Stroke transfer

[Failed transfer](../theories/failed/stroke-transfer.md) ·
[Frozen plan](stroke-transfer-plan.md) · [2019 direction check](../theories/current/stroke-high.md#direction-check-after-review).

Run the [stroke highs commands](#stroke-highs) above with --cases. Keep the
same shell, D, P and f. Add [S148M](../SOURCES.md#s148m-norwegian-minute-records)
from Isojunno and the 3S teams. No manual joins or sensor files are needed.

```sh
g=Manuscript_mtab_etab.Rd
curl -fLsS --retry 2 "https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/$g" -o "$D/$g"
"$P" -I -m pip install scipy==1.17.0
"$P" -I experiments/stroke_transfer.py "$D/$f" "$D/$g" --cases > "$D/transfer.txt"
"$P" -I experiments/stroke_refit.py "$D/$f" "$D/$g" "$D/scores.txt" "$D/transfer.txt"
```

[Transfer](stroke_transfer.py) checks both hashes, audits 2019, prints
the primary and reverse-cycle funnels, checks 1,375 primary links forward
from A and reports C .433585 vs F .436843. The final CSV uses the
columns above for all primary decisions. The 'pair' field denotes an
entire deployment group, including the 2005 trio. In the direction
breakdowns each nested list gives [highs, decisions] for each observed
flag in ascending order. The primary table labels both flags explicitly.
The [BFGS check](stroke_refit.py) independently rebuilds features and
refits C and q from row locators. Expect differences below 1e-6 for
both archives, mean 2019 saving +.000345 without 259a as donor, and
transfer saving −.003259. The old and new tables share no deployments.

## Speaker change on two recorders

[T-497](../theories/current/switch-flag.md) uses the same two CSVs as
[PR 479](https://github.com/DenisSergeevitch/whales2human/pull/479).
Run from the checkout with Python 3.11+ and the standard library.
The script checks both SHA-256 values. Use the existing files if present.

~~~sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S01" "$D/S19A"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/roles.csv"
python3 -I experiments/switch_flag.py "$D" --details
~~~

Expect 301 linked codas, 179 consecutive nonoverlapping pairs, two
label disputes and 12 more abstentions. The primary 93 yield 14/18
switch flags vs 1/75 repeat flags. All 165 yield 22/40 vs 1/125.
Vectors give counts for the joint flag, A, B, count change and always
repeat. J weights mixed dates equally. The two-field within-coda
control gives 0/281. No manual scoring.

Each optional `pair` line gives date, S01 lines (header = 1, A B then
A B), number of old endpoints, double-credit indicator, local changes
(S = switch, R = repeat), A and B changes in ms, maximum cross-view
gap error per coda in ms and flag. An SS with 0 or RR with 1 is an
error against the recorded roles. NA means unmeasurable. RS and SR
are unscored. See the [first plan](switch-flag-plan.md) and
[follow-ups](switch-flag-checks.md).

### Switch flag after review

[Plan](switch-flag-review-plan.md) · [Results](../theories/current/switch-flag.md#what-changes-after-the-review) ·
[Threshold table](switch-flag-grid.tsv). Reuse the two pinned inputs above.

~~~sh
OUT=$(mktemp -d)
python3 -I experiments/switch_review.py "$D" --grid "$OUT/grid.tsv"
cmp "$OUT/grid.tsv" experiments/switch-flag-grid.tsv
~~~

Each SS or RR vector gives the total, joint flags, A flags and B flags.
Expect 13/16 vs 1/71 primary and 21/30 vs 1/121 overall with all four
medians ≥2 ms. The script prints exclusions, daily counts at 0.10 ms,
group omissions, lag and precision checks. The optional new TSV contains
124 rows, one per sample, screen and cutoff. J equals the fraction of
switches flagged minus the fraction of repeats flagged. Compare pooled
rates with the mean J over dates having both classes. An independent
implementation rebuilt the links from both CSVs and matched all 372
rule comparisons to the precision shown.

## T02 · An early return during a predicted pause lost to a shifted cue

[Plan](phase-entry-plan.md) · [Method](phase_entry.py) · [Results](../theories/failed/phase-entry.md) · @AlexVolkov31 · [#500](https://github.com/DenisSergeevitch/whales2human/pull/500)

Python 3.12 with xlrd 2.0.2. Use the [27 May files](README.md#other-recordings) and S01 as pinned in [inputs.sha256](inputs.sha256). Set `D` to the input root. No manual scoring.

```sh
python3 -I experiments/phase_entry.py "$D/S01/sperm-whale-dialogues.csv" "$D/S04"
```

3/70 vs 2/70. Equal-date gain 1.25 points vs 1.28 at −5 s. May 0/15 vs 0/15. Retire this one-second warning. Seek isolated callers and shared support for the time shifts.

## Vertical backtracking

[T-508](../theories/failed/backtrack.md) · [plan](backtrack-plan.md) ·
[forecast](backtrack.py) · [recount](backtrack_check.py). Run from the root
with Python 3.14.0. Both scripts check the [S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
digest. No manual selection. POSIX warnings reflect numeric Unix times.

```sh
D=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/Supplementary_data.Rdata"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 pandas==3.1.2 rdata==1.1.0
"$P" -I experiments/backtrack.py "$D" --details > "$D/out"
head -13 "$D/out"
"$P" -I experiments/backtrack_check.py "$D" "$D/out"
```

Expect 190/821, equal-pair Brier .163106 → .168424, 657/999 shifts
at least as good. The checker reports 120 and 70 events and gain −.005318.
The CSV after the summary lists every forecast by R row name.

## Stretching the end of a repeat

[T-512](../theories/failed/repeat-emphasis.md) tests whether a change
in closing rhythm predicts the next marked role.
[Original plan](repeat-emphasis-plan.md) and
[follow-up checks](repeat-emphasis-checks.md). Use Python 3.11+
with NumPy (tested with 3.12.16 and NumPy 2.3.5). The script checks
both input hashes in [S01](../SOURCES.md#s01-dominica-dialogues)
and [S19A](../SOURCES.md#s19a-retagged-deployment). Run from the
repository root, skipping the downloads if you have these releases.

~~~sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S01" "$D/S19A"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/roles.csv"
python3 -I experiments/repeat_emphasis.py "$D" --details --later
~~~

Without `--later` only the development dates are scored. Expect
37/130 next B marks (17/66 after relative lengthening vs 20/64),
then 11/30 (5/15 vs 6/15). The directional rule has zero gain on
both. There are four `inside` starts, all before the unchanged
ending deadline. S19A has 115 and 28 shared histories, plus two
trials on the separate date. No manual decisions.

With `--details`, each `case` lists date, CSV lines B X Y Z
(header = 1), B-next indicator, log closing-ratio change, history,
directional and free probabilities, then X and Y last gaps in ms.
`earlyB` gives timing before the penultimate and last clicks.
`inside` shows the elapsed wait, expected gap and margin against
a 10% stretch in ms. The first timing column in the daily breakdown
is a subset of the second. Remaining columns partition next B starts.
`shapes` compares errors in the displayed order (history = X,
last = X plus change). Date omissions follow sorted scored dates.
Comparisons with Y alone are post hoc.

## Fifth arrival

[T-513](../theories/current/fifth-arrival.md) checks annotations on
reused dates, with all links frozen before either fifth mark is read.
Use Python 3.11+ with the standard library. From the root, put the
[S01 dialogue CSV](../SOURCES.md#s01-dominica-dialogues) at
`DATA/S01/sperm-whale-dialogues.csv` using the pinned Sharma et al.
revision there. The script verifies [its SHA-256](pair-range.sha256).

```sh
python3 -I experiments/fifth_arrival.py DATA
```

Expect 323 prefix links, digest
`aa0c29073e0c9b87f5cc99d099703eea31385df81435da2b5ee33810b6349e65`.
The unshifted score is 310/321. Compare 312 by copying A's gap and 16
by repeating B's gap across the five groups. Both shifts have zero
links. The output includes each miss, the [additional checks](fifth-arrival-plan.md)
and two single-excerpt failures on day 133. No manual matching.

## Surface calls and departure (T-514)

[T-514](../theories/current/surface-chorus.md) · [plan](surface-chorus-plan.md) · [#514](https://github.com/DenisSergeevitch/whales2human/pull/514). Standard library only, tested with Python 3.13.15 on Windows. Inputs stay outside the checkout. Fetch the 14 verified [S06](../SOURCES.md#s06-depth-and-posture) files with the repository helper, then save the [S19A table](../SOURCES.md#s19a-retagged-deployment) under its original name. Both scripts check every SHA-256 before reading.

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/lead-runs/fetch.py "$D" sensors
mkdir -p "$D/S19A"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I experiments/surface_chorus.py "$D" --details
cp "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S19A/retagged.csv"
python3 -I experiments/surface_chorus_check.py "$D"
```

The first command may need a retry if Mendeley refuses a request. Expect **193** development anchors in **13** surface intervals, **186** with the cue and **7** without, and **0** dates with ten anchors in each arm. The primary gain is **+0.004407** (0.756111 → 0.751704, 2/5 scored dates, cue coefficient negative in 6/7 folds). The circular shift gives **207/1000** (seed 20261221). The placebo gives −0.077416 and the movement screen +0.245982 on 73 anchors. The later dates give +0.017661, and the verdict is **INCONCLUSIVE**. The main script runs in about 16 s. `--details` lists every anchor with its S19A line (the header is line 1). `--dedupe-across-classes` applies the 10 ms duplicate rule across `Focal` classes as a sensitivity check: expect 192 anchors, G +0.004969 and 203/1000, still inconclusive. The independent check reproduces every development count, date score and fold coefficient to six decimals. It runs 50 shifts and does not include the post hoc start-up fix, so its later-date mean is +0.008262. The first scored version (+0.004406, 208/1000) and the two review corrections are on the [results page](../theories/current/surface-chorus.md#checks-and-corrections).

## Two-minute stroke and depth changes

[T-515](../theories/failed/effort-shift.md) · [plan](effort-shift-plan.md) ·
[forecast](effort_shift.py) · [recount](effort_shift_check.py). Run from the root
with Python 3.14.0. Both scripts check the [S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
digest. No manual selection. POSIX warnings reflect numeric Unix times.

```sh
D=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/Supplementary_data.Rdata"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 pandas==3.1.2 rdata==1.1.0
"$P" -I experiments/effort_shift.py "$D" --details > "$D/out"
head -19 "$D/out"
"$P" -I experiments/effort_shift_check.py "$D" "$D/out"
```

Expect 121/826, equal-pair Brier .123160 → .123602 and 70/999 shifts
at least as good. The checker reports 91 and 30 events and gain −.000442.
The CSV following the summary identifies every forecast by R row name.

## May own-cycle shortage

[T-516](../theories/current/may-own-cycle.md) · [plan](may-own-cycle-plan.md). Inputs: the 27 launch [S04](../SOURCES.md#s04-may-recordings) worksheets in `$D/S04` (checked against [inputs.sha256](inputs.sha256); sw140b 19, 21 and 26 are not scored but are read, hash-checked, for the duplicate screen only). The date check also needs [S01](../SOURCES.md#s01-dominica-dialogues) `$D/S01/DominicaCodas.csv` and [S19A](../SOURCES.md#s19a-retagged-deployment) `$D/S19A/dswp-2014-2016-retagged-maor-2025.csv`, both hash-checked in the scripts and used only for the day-of-year date check. Both scripts need `xlrd==2.0.2` and otherwise use only the standard library. Tested with Python 3.12.

```sh
"$D/s04-env/bin/python" -I experiments/may_own_cycle.py --test                  # synthetic self-tests, about 30 s
"$D/s04-env/bin/python" -I experiments/may_own_cycle.py "$D" --rotations 0      # everything except the rotation null, about 10 s
"$D/s04-env/bin/python" -I experiments/may_own_cycle.py "$D"                    # frozen score with 499 rotations, a few minutes
"$D/s04-env/bin/python" -I experiments/may_own_cycle_check.py "$D" --cases-tsv cases.tsv   # independent check; case table may be a bare filename (review correction 6)
```

Expected (after review correction 1: sw140b 19, 21 and 26 are read for the duplicate screen only, hashes from [sensor-shape.sha256](sensor-shape.sha256)): 27 sheets, 8 without roles (243 rows), 758 rows, 3 screen-only views (89 rows, 20 flagged), 0 unknown-end rows, 21 flagged rows in the scored sheets, 241 non-wearer rows kept (0 shared, 0 echo). Candidates: focal unknown 243, unknown end 0, duplicate flag 17, own overlap 1, origin blocked 0, no follow-up 12, retained 244; total 517 = 274 + 243. The duplicate rule excluded 17 cases and censored 1. Intervals 244, events 234, O 31, E_own 39.76979050. 20 May: 138, 129, 21, 27.24755158. 23 May: 106, 105, 10, 12.52223892. sw140a 22, 19, 0, 3.13498462. sw140b 116, 110, 21, 24.11256696. Full β (z, a, w) = −0.39101678, 0.36105192, −0.46638442 (HR 0.67636881). Held-out gain 0.00719682 (20 May 0.01108824, 23 May 0.00241593). β_cue on 20 May alone −0.43426219, on 23 May alone −0.29417530. Without sw140b −0.52675919, with post hoc gain −0.02570585. Profile HR 0.45147384–0.98484547. Approximate power 0.34729753. Rotations (after review correction 4: flagged rows held at their observed positions): E_rot 58.21442886, O/E_rot 0.53251403, mean β_r 0.07479414, p_lower 0.006, p_upper 0.996 (before correction 4, reproduced by `--rotate-flagged` in either script: E_rot 58.48096192, O/E_rot 0.53008704, mean β_r 0.07454112, same p). Verdict: supported (transferred, exploratory). The checker prints the same values. Its default rotation draw order (all 27 scored sheets, no draw for screen-only views) gives E_rot 58.17234469, p_lower 0.008, p_upper 0.994 (before correction 4: 58.46893788, 0.006, 0.996); its "role sheets only" diagnostic line reproduces the scorer exactly. `--test` (scorer) and `--self-test` (checker) include the flagged-row rotation test and the last-click wrap test. Post hoc sensitivity (review correction 5, no gate; rotations as `--sensitivity-rotations`): rotation with shifted last clicks also wrapped into the cluster, E_rot 58.23246493, O/E_rot 0.53234909, mean β_r 0.07190890, p_lower 0.006, p_upper 0.996, frozen rule would give supported. The checker prints it for both draw orders (all sheets 58.18436874, p 0.008 / 0.994; role sheets only identical to the scorer). `may_own_cycle_check.py "$D" --no-screen-views` reproduces the earlier version, and the scorer prints it as an "earlier version" sensitivity line. Post hoc review sensitivities (no gate; `--sensitivity-rotations N` sets their rotations, default as `--rotations`): without sw140b/27 and sw143a/8, intervals 198, events 191, 171 non-wearer rows, O 25, E_own 30.17472993, HR 0.70249380 (profile 0.44618764–1.06937819), gain 0.00402005 (20 May 0.00828371, 23 May −0.00118559), HR 0.64946429 on 20 May and 0.81615233 on 23 May, power 0.29912540, E_rot 45.88577154, p_lower 0.012, p_upper 0.990 (before correction 4: 46.13827655, 0.008, 0.994). IPI-near (within 0.10 ms of the median IPI of the wearer's latest five finished codas in the sheet): 89 of 241 retained non-wearer rows. Removed: O 20, E_own 28.62814434, HR 0.55088191 (profile 0.33488330–0.86867669), gain 0.00412141 (20 May 0.01418248, 23 May −0.00823934), E_rot 36.30661323, p_lower 0.006 (before correction 4: E_rot 36.36673347). Alone: O 12, E_own 11.37445725, HR 1.03183382 (0.55749881–1.76136830), gain −0.00419638, E_rot 22.75350701, p_lower 0.504 (before correction 4: 23.10621242, 0.506). Matched random removal (200 draws, seed 20261221): HR median 0.66981217, 2.5% 0.51744575, 97.5% 0.88264267; share ≥ 0.55088191: 0.9150. The checker prints the same point estimates for the uncertain-sheet and IPI-near variants (not the random draws or rotations). The full scorer run takes about 20 minutes (about 15 before the wrapped-end sensitivity was added), the checker about 15. The checker's `--cases-tsv` table (244 rows) matches the scorer's `--cases` table (same sheet, line, origin, follow-up and event; differences only in row order and the ninth decimal). No manual steps.

Earlier version (before review correction 1; omitted views not read): 2 flagged rows, duplicate flag 1, no follow-up 14, retained 258; intervals 258, events 248, O 31, E_own 42.15903626; HR 0.64025492; gain 0.00919803; profile HR 0.42869420–0.92880700; power 0.35138106; E_rot 60.87174349 (checker default 60.98997996), O/E_rot 0.50926749, p_lower 0.002, p_upper 1.000; supported (transferred, exploratory).

## Fifth spectrum

[T-517](../theories/failed/fifth-spectrum.md) uses the same seven pairs
of files as [T-202](#spectra-across-receivers). From the public
[S04 worksheet and audio folders](../SOURCES.md#s04-may-recordings),
put the seven XLS and seven FLAC files in one flat folder `S04`. See
[sensor-shape.sha256](sensor-shape.sha256) for names and checked hashes.
No manual peak selection. Use Python 3.12+ (tested on 3.14.6 with
libsndfile 1.2.2) from the repository root.

```sh
D=$(mktemp -d)
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install numpy==2.5.5 xlrd==2.0.2 soundfile==0.13.1
"$D/env/bin/python" -I experiments/fifth_spectrum.py S04
```

Expect 24 unique links before reading either fifth mark. In a15/b19
the change scores 0.544444 vs 0.588889 and 0.577778. First choices are
0, 2 and 1. In a16/b21 only three qualify. The [additional checks](fifth-spectrum-plan.md)
leave the proposed replacement below the signal threshold (2.358).
Its background share near the neighboring mark is 0.9043345.

For the [background follow-up](background-transfer-plan.md), add the
14 sw140b and nine sw143a worksheet/audio pairs listed in
[inputs.sha256](inputs.sha256) and [may-audio.sha256](may-audio.sha256)
to the same flat folder. Use the same environment.

```sh
"$D/env/bin/python" -I experiments/background_transfer.py S04
```

The output lists each clip, original misses among exposed marks and all
filter changes. Expect 3,952 marks, 34 exposed targets on May 20, seven
failures there and three changes to pass vs 329/26,520 for equal-length
deletions. May 23 has zero exposures. The original ranking stays fixed.

## Matching vertical speed

[T-518](../theories/failed/buzz-velocity.md) · [plan](buzz-velocity-plan.md)
· [analysis](buzz_velocity.py) · [check](buzz_velocity_check.py).
From the root with Python 3.14.0 and [S160W](../SOURCES.md#s160w-norway-2019-paired-tags).
Both scripts verify the digest. POSIX warnings accompany numeric Unix times.
No manual decisions.

```sh
D=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/Supplementary_data.Rdata"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 pandas==3.1.2 rdata==1.1.0
"$P" -I experiments/buzz_velocity.py "$D" --details > "$D/out"
head -19 "$D/out"
"$P" -I experiments/buzz_velocity_check.py "$D" "$D/out"
```

Expect 832 forecasts, equal-pair MSE 1495.31 → 1596.73 and 947/999
shifts at least as good. The checker reports 216, 36, 144 and 93
worse predictions. In the CSV after the summary, filter negative
`gain` for every miss. `row` and `repeat_row` are B and A R row names.

## Overdue beat

[PR #519](https://github.com/DenisSergeevitch/whales2human/pull/519) · [Report](../theories/failed/overdue-beat.md) · [Plan](overdue-beat-plan.md) ·
[Challenges](overdue-beat-audit.md). Use the [S01](../SOURCES.md#s01-dominica-dialogues)
file above and [S19A](../SOURCES.md#s19a-retagged-deployment). Tested
with Python 3.12 and NumPy 2.3.5 (only the audit and tests need NumPy).

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S01" "$D/S19A"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/retagged.csv"
python3 -IB experiments/test_overdue_beat.py
python3 -IB experiments/overdue_beat.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" > "$D/overdue.json"
python3 -IB experiments/overdue_beat_audit.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" > "$D/overdue-audit.json"
```

No manual annotations. Keep the generated case lists private. Expect
154 timed out of 232 decisions, 17.24 / 20.16 / 19.48 ms for B / always /
conditional. The 33 timed on sw103a give 13.67 / 22.77 / 14.45 ms.
The audit gives development Brier scores of 0.02699 and 0.02740.

## Steady stroke target

[T-520 result](../theories/failed/steady-target.md) · [plan](steady-target.md)
· [S160W credits and checksum](../SOURCES.md#s160w-norway-2019-paired-tags).
Use Python 3.12.8 and uv from the repository root.

```sh
D=$(mktemp -d)
uv venv --python 3.12.8 "$D/env"
uv pip install --python "$D/env/bin/python" numpy==2.5.5 pandas==3.1.2 rdata==1.1.0 xarray==2026.12.0
curl -fsSL https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/Supplementary_data.Rdata"
"$D/env/bin/python" -I experiments/steady_target.py "$D/Supplementary_data.Rdata" --cases
```

The T-179 loader verifies bytes and 60-second intervals. POSIX class
warnings are expected with numeric Unix seconds. No manual choices.
Pair lines give N, successes, buzzes, buzz successes, history and updated
errors, gain and updated misses. Each case gives pair, caller, A and B
row names, buzz, outcome and both probabilities. Expect 662 cases,
gain .001895 and 64 rotations at least as good.

## T-521 Stroke stop

[Plan](stroke-stop-plan.md) · [result and all misses](../theories/failed/stroke-stop.md)
· [S148M and checksum](../SOURCES.md#s148m-norwegian-minute-records).
From the repository root with uv and Python 3.12 run

```sh
D=$(mktemp -d)
uv venv -p 3.12 "$D/env"
uv pip install --python "$D/env/bin/python" rdata==1.1.0 pandas==2.3.3 numpy==2.3.5
curl -fsSL https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/input.Rd"
"$D/env/bin/python" -I experiments/stroke_stop.py "$D/input.Rd"
"$D/env/bin/python" -I experiments/stroke_stop_check.py "$D/input.Rd"
```

Both verify the hash. Expected POSIX warnings leave numeric UTC seconds.
The first uses [T-216](regular_time.py) for field and grid checks and
prints gates, misses and losses. The second independently joins by
availability. Expect minutes, warnings, zeros and hits of 45/1/0/0 and
89/1/2/0. No manual choices or source code from the archive required.

## Feeding minute depth direction

[T-522 result](../theories/failed/buzz-step.md) · [Plan](buzz-step/plan.md) ·
[S160W](../SOURCES.md#s160w-norway-2019-paired-tags) · [shared T-179 reader](repeated_buzz.py).
From the root with uv and Python 3.13, no manual choices.

```sh
D=$(mktemp -d)
curl -fsSL --retry 2 https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/Supplementary_data.Rdata"
uv venv --python 3.13 "$D/env"
P="$D/env/bin/python"
uv pip install --python "$P" numpy==2.3.4 pandas==2.3.3 rdata==1.1.0
"$P" -I experiments/buzz-step/score.py "$D" --rows > "$D/run"
grep support "$D/run"
"$P" -I experiments/buzz-step/check.py "$D" "$D/run"
```

Expect `support=True wins=1 verdict=retire` and
`658 transitions and cue probabilities verified`. POSIX warnings are
expected. The reader checks numeric minute spacings and the source digest.
After the summary, CSV locators are zero-based within each tag in source
order. A_start is the selected minute, t and end are B depth boundaries.
The four miss columns flag wrong directions.

## Buzz surprise

[T-523](../theories/failed/buzz-surprise.md) · [Plan](buzz-surprise.md).
Use Python 3.12 from the repository root and the original
[S101B Data Sheet 1 ZIP](../SOURCES.md#s101b-buzz-tables) outside the checkout.
The T-246 reader verifies the hash and parses both tables. Only btab
enters the model. No manual labeling or external packages.

```sh
python3 -m experiments.buzz_surprise ../sheet.zip
```

Rows give B, A, long flag, observed seconds, history prediction and
absolute errors for cue, history, own median and rotation. Summaries
give day, minimum lead, displaced donor and seconds, counts and mean
errors in the same order. Expect 10, 6 and 21 primary rows for
182, 186 and 199 with cue errors 3.630, 19.317 and 3.500 s.

## Longest gap position

[T-524](../theories/failed/gap-position.md) uses the unchanged Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues) CSV from “Start with one file”.
Tested with Python 3.12.8 and NumPy 2.0.1.

```sh
python3 -I experiments/gap_position.py "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/gap_position_check.py "$D/S01/sperm-whale-dialogues.csv"
```

Expect 75 triples. Each primary row gives REC, CSV lines, cue and observed
position, forecasts and squared losses in repeat, context, cue, shifted
order. Date means .083173, .103099, .103997, .105793 precede unscreened
and reduced refits. The second script reconstructs consecutive wearer
pairs with rational times and checks every triple and position.

For the post hoc movement audit use [Jacobs et al. S06 v2](../SOURCES.md#s06-depth-and-posture)
and SciPy (tested with 1.18.0). Reuse the ZIP from [prior motion](#prior-motion-and-click-order)
or download it as below. This analysis uses 090a. The script checks
[SHA-256](inputs.sha256) before loading any sensor file.

```sh
mkdir -p "$D/S06"
test -f "$D/S06-v2.zip" || curl -fLsS https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2 -o "$D/S06-v2.zip"
for tag in sw14_106a sw14_114b sw14_119a sw15_061b sw15_078a sw15_085a sw15_090a
do
    unzip -jn "$D/S06-v2.zip" "*/${tag}prh10.mat" -d "$D/S06"
done
python3 -I experiments/gap_position_motion.py "$D/S01/sperm-whale-dialogues.csv" "$D/S06"
```

Expect 75/75 covered, .111198 context and .112638 with A. Without
the dispute filter expect 76/76 covered, .110689 and .112360.

## Sustained roll

[T-525 evidence](../theories/current/side-roll.md) · [Plan](side-roll-plan.md) · [Scorer](side_roll.py)

Use the two CSV downloads and eight S06 v2 MAT files in [Pitch motion](#pitch-motion).
Use its ZIP command and extraction loop if individual links fail. We used
HTTP byte ranges on that ZIP for those same eight members. All matched
both the v2 metadata and [pinned hashes](inputs.sha256). No manual edits.
Tested with Python 3.12.8, NumPy 2.0.1 and SciPy 1.18.0.

```sh
curl -fsSL 'https://data.mendeley.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2' -o "$D/metadata.json"
python3 -I - "$D" <<'PY'
import hashlib, json, pathlib, sys
root = pathlib.Path(sys.argv[1])
meta = {r["filename"]: r["content_details"]["sha256_hash"] for r in json.loads((root/"metadata.json").read_text())}
for tag in "14_106a 14_114b 14_119a 15_061b 15_078a 15_085a 15_090a 16_103a".split():
    f = root/"S06"/f"sw{tag}prh10.mat"
    assert hashlib.sha256(f.read_bytes()).hexdigest() == meta[f.name]
PY
python3 -I experiments/side_roll.py "$D"
```

Expect 8/74 development banks, Brier .181269 to .188348, 791/999
rotations at least as good, then 1/2 with no updates. Each row gives
tag, retagged CSV line (header 1), decision tick, bank, shortening,
history and updated probabilities, dialogue agreement, clear match,
second-tag partner line (0 absent) and stable flag. The inherited
opening audit prints counts before the posture gate.

## Spacing change

[T-526](../theories/current/spacing-change.md) · [Plan](spacing-change-plan.md) · [Later checks](spacing-change-audit.md)

Python 3.12 standard library, repository root. Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) with the embedded hash check.

```sh
D=$(mktemp -d)
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/input.csv"
python3 -I experiments/spacing_change.py "$D/input.csv"
```

Expect 67 rows on six scored dates, equal-date errors 3.052538 vs 2.917268,
rotation tail 158/999. The printed table locates every miss by CSV line
(header is line 1). Negative gain marks worse predictions. No manual labels.

For the separate post hoc movement check, place the six
[Jacobs et al. S06 v2](../SOURCES.md#s06-depth-and-posture) files
`sw14_106aprh10.mat`, `sw14_119aprh10.mat`, `sw15_061bprh10.mat`,
`sw15_078aprh10.mat`, `sw15_085aprh10.mat` and `sw15_090aprh10.mat`
under `$D/S06`. The script verifies [hashes](inputs.sha256).

```sh
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install numpy==2.0.1 scipy==1.18.0
"$D/env/bin/python" -I experiments/spacing_change.py "$D/input.csv" "$D"
```

Expect 62 covered returns, gains 0.159132 without motion and 0.147512
with motion. The second argument selects this diagnostic alone.

## Clarity at the wearer's tag

[T02 #530](../theories/current/arrival-level.md) · [plan](arrival-level-plan.md)
· [forecast](arrival_level.py) · [independent check](arrival_level_check.py).
From [S04](../SOURCES.md#s04-may-recordings) download the 30 original
.xls files and 30 matching .flac files into one folder D. Keep the
[27 launch names](#other-recordings) plus sw140b_Coda_19, 21 and 26.
No conversions or manual selections. The two commands together verify
[worksheets](inputs.sha256), [audio](may-audio.sha256) and
[companion views](sensor-shape.sha256). From the root with Python 3.14.0
and D set to the folder path, run

```sh
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 soundfile==0.14.0 xlrd==2.0.2
"$P" -I experiments/arrival_level.py "$D" > "$D/out"
cat "$D/out"
"$P" -I experiments/arrival_level_check.py "$D" "$D/out"
```

Expect 12 and 24 trials, mean error 35.256 → 34.104 ms and 816/999
rotations at least as good. Negative gain marks a worse forecast.
B, A and target are first-sheet row numbers. The checker verifies
the selected rows, reports 22 links with zero linked positions in
scored triples and an exact rotation count of 21/25.

## Prolonging an entered coda

[T-532](../theories/current/prolong.md) follows the
[frozen plan](prolong-plan.md). It uses the
[S19A](../SOURCES.md#s19a-retagged-deployment) retagged table and only the
`Date` column of [S01](../SOURCES.md#s01-dominica-dialogues)
`DominicaCodas.csv`, both checked against [prolong.sha256](prolong.sha256)
with paths relative to `$D`. It needs Python 3.11+ and the standard library only.

```sh
python3 -I experiments/prolong.py --test
python3 -I experiments/prolong.py "$D" --rotations 199 --jobs 3
python3 -I experiments/prolong_check.py "$D" --steps /tmp/prolong-steps.csv
```

Expect 1,423 wearer codas (281 flagged targets, 82 flagged histories, 1 with
missing gaps, 24 with a shared onset click, 1,035 retained), 5,022 steps (129
abstain), 4,893 retained steps with 983 stops and 908 cue steps in 260 codas.
β_z −0.06799921 (odds ratio 0.934, date jackknife 0.711–1.228), held-out gain
−0.00010450 nats per step, rotation p_pred 0.410 and p_rev 0.595, verdict
**inconclusive**. The scorer prints the per-date and per-tag table on the result
page, and the checker reproduces every number above. No manual steps.

Post hoc review diagnostics (exploratory, after the recount by @siriusfreak;
they reuse the scorer's step table and the frozen rotation draws and do not
change the verdict). Each part takes 1–3 minutes; run them in parallel if you like:

```sh
python3 -I experiments/prolong_review.py "$D" --rotations 199 --part two
python3 -I experiments/prolong_review.py "$D" --rotations 199 --part delay
python3 -I experiments/prolong_review.py "$D" --rotations 199 --part split
python3 -I experiments/prolong_review.py "$D" --rotations 0 --part ladder,power
```

Expect: 2-click cue 549 cue steps, OR 1.400 (jackknife 1.054–1.859), rotation
mean β +0.041, p_pred 0.890, p_rev 0.115. First entries: 260 codas, median
delay 0.317 s, 81/260 < 0.2 s, 187/260 < 0.5 s, 700 early cue steps
(rotation mean 332.7), 115/259 same voice by the #71 rule (δ 0.05 ms). Split:
early OR 1.386 (1.056–1.820), late 0.425 (0.248–0.728), rotation p 0.190
(early, two-sided) and p_pred 0.005 (late); without `lg`, `lr` 1.611 / 0.803;
pre-entry gap percentile 0.31 / 0.81; type × click 1.280 / 0.553; within
1+1+3 0.951 / 0.962. Ladder: 1.391, 1.142, 0.911, 0.934, without `lg` 1.319,
without `lg`, `lr` 1.277, tag fixed effects 0.961, click × previous length
0.934. Power: SE 0.1393, detectable OR 0.677 / 1.477, refutation rule fires
with probability 0.50 under OR 1.

## Overlapping codas and the next start

[T-533 result](../theories/failed/overhang.md) · [Plan](overhang-plan.md)
· [Checks and exclusions](overhang-checks.md) · [Scorer](overhang.py)
· [Audit](overhang_audit.py)

Tested on CPython 3.14.6. Keep all inputs outside the clone. Example
shell commands from the root for the [S19A](../SOURCES.md#s19a-retagged-deployment)
table and environment.

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S04" "$D/S06"
curl -fsSL --retry 3 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/retag.csv"
python3 -m venv "$D/overlap-env"
P="$D/overlap-env/bin/python"
"$P" -m pip install numpy==2.5.3 scipy==1.18.1 xlrd==2.0.2 soundfile==0.14.0
"$P" -I experiments/overhang.py
```

The last command runs synthetic checks without data. Expect
`selftest passed`. CPython 3.12.16 with NumPy 2.2.6, SciPy 1.15.3,
xlrd 2.0.2 and soundfile 0.13.1 produced identical output for both
programs. Download the originals manually from these archives.

- [S06 v2](../SOURCES.md#s06-depth-and-posture) to `$D/S06`. Use
  `sw14_106aprh10.mat`, 14_114b, 14_119a, 15_061b, 15_078a, 15_085a
  and 15_090a with the same prefix and suffix. The [pitch motion
  loop](#pitch-motion) also extracts these from the full archive.
- [S04](../SOURCES.md#s04-may-recordings) to `$D/S04`. Download the
  [27 launch workbooks](#other-recordings) plus sw140b 19, 21 and 26.
  For the audit download matching FLACs for sw140a 2, 3, 15, 16,
  sw140b 11, 12, 13, 25, 27 and sw143a 2, 3, 7, 8 only.
  The programs check [inputs](inputs.sha256), [three extra workbooks](sensor-shape.sha256)
  and [audio](may-audio.sha256) before reading. No hand matching.

```sh
"$P" -I experiments/overhang.py "$D" --later --cases > "$D/overhang.txt"
grep -E 'total|shifts' "$D/overhang.txt"
"$P" -I experiments/overhang_audit.py "$D" "$D/overhang.txt"
```

Without `--later` only the earlier data and motion check run.
The full command prints the following mean squared errors (s²).
`screened` drops two disputed May sheets without refitting.

| Group | n | B alone | Context | Reset | Shifts at least as good |
| --- | ---: | ---: | ---: | ---: | ---: |
| dev | 307 | 2.52154825 | 2.78091388 | 2.83864343 | 358/999 |
| motion | 301 | 1.67773692 | 1.79422394 | 1.87044339 | |
| later | 94 | 3.69399498 | 3.82429328 | 3.83502620 | 434/999 |
| screened | 77 | 3.13139955 | 3.25367633 | 3.24836160 | |

Each `case` lists group, REC or sheet, B anchor, A and next B row
(header = 1), observed extension and wait in seconds, the three
forecasts in table order and context minus reset squared error.
Negative means a worse forecast. Expect `verified 401 audio files 13
same pattern 0` from the audit. It checks the timings and repeats
the [sensitivity calculations](overhang-checks.md#post-hoc-checks).

## Switch transfer

[T-534](../theories/current/switch-transfer.md) · [Plan](switch-transfer-plan.md)
· [Later checks](switch-transfer-coverage.md). Run from the checkout with
Python 3.14. Put all 30 first-sheet XLS files from
[S04](../SOURCES.md#s04-may-recordings) in `$D/S04` with the seven FLACs
from [sensor-shape.sha256](sensor-shape.sha256). Take the union of those
names and the 27 May sheets in [inputs.sha256](inputs.sha256). Keep the
original bytes. Use the [S19A](../SOURCES.md#s19a-retagged-deployment) path
and version in [pair-range.sha256](pair-range.sha256).

~~~sh
D="$HOME/whales2human-inputs"
python3 -m venv .venv
.venv/bin/python -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0 xlrd==2.0.2
.venv/bin/python -I experiments/switch_transfer.py "$D"
~~~

The script checks the input hashes. Expect 19 unique timing links,
six RR and no SS on May 20, plus 121 and 70 single-view comparisons.
Each decision line lists A rows then B rows, start separations (s),
credit changes, pulse differences (ms), decision bits in the printed
order and the 0.05 ms result against the labels. Headers count as row
1. Summary vectors start with the class size. The audio check uses
absolute peak within ±2 ms, background from −12 to −4 ms, and
uncorrected autocorrelation of the demeaned window from −4 to +12 ms.
Use inclusive peak limits and half-open windows. Three samples equal
0.05 ms. No manual scoring.

For optional historical context, use the [#497 replay](https://github.com/weals-theater/whales2human/blob/2c952ac4199fb21373bd65ec67a0afbce7a99161/experiments/README.md#speaker-change-on-two-recorders)
at that exact revision in a separate checkout. Save its `--details`
stdout to `$D/old.log`, keeping its S01 file in `$D/S01`. Add
`--old "$D/old.log"` to the command above. Expect 92 old pairs after
excluding March 31. For the optional annotation check, filter
[S81A](../SOURCES.md#s81a-april-annotations) AllCodas and S19A on Tag
sw103a and compare codaNUM2018. Only 8045 is absent from S19A.

## Two return times after a short ending

[T-537](../theories/failed/short-return.md) predicts both waits on
B → A switches with both roles marked again within 8 s.
[Plan](short-return-plan.md) and [checks](short-return-checks.md).
Run from the repository root. Tested with Python 3.12.16, NumPy
2.3.5, xlrd 2.0.1 for May and openpyxl 3.1.5 for the workbook.
The script checks input hashes. Reuse these versions of
[S01](../SOURCES.md#s01-dominica-dialogues) and
[S19A](../SOURCES.md#s19a-retagged-deployment) if already available.

~~~sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S01" "$D/S19A"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/roles.csv"
python3 -I experiments/short_return.py "$D" --details
~~~

Expect 330 and 321 development trials, B gains +.00115034 and
−.00425740, 316 shared trials, five changed cues and four double
gap discrepancies in 2,373 eligible development matches.

For `--transfer`, manually place the 17 original
[S04 worksheets](../SOURCES.md#s04-may-recordings) in `$D/S04/`,
keeping names like `sw140a_Coda_2.xls`. Use 140a numbers 2, 3, 15,
16, 140b 11, 12, 13, 14, 25 and 143a 1–7, 9. For `--workbook`
also get [S81A](../SOURCES.md#s81a-april-annotations). Either
optional flag works independently.

~~~sh
mkdir -p "$D/S81A"
curl -fLsS 'https://drive.usercontent.google.com/download?id=1inSyh4nKBb7OMDxmoIfLDGprkYoWH37f&export=download' -o "$D/S81A/Shane_Annotations.xlsx"
python3 -I experiments/short_return.py "$D" --details --workbook --transfer
~~~

Expect four AllCodas rows with matching counts and gaps, 113 and
112 later pairs, 11 on sw103a, 40 and 8 in May (33 and 8 with
140a omitted). S01 later order hits stay 75/113.

Each `case` lists date, excerpt, B, A, first subsequent B and A
row numbers (header = 1), ln q, then three triples for observations,
history and history plus ln q. Each triple is log seconds to B,
log seconds to A and A minus B. Gains use the same order. A positive
gain means lower error. The order breakdown uses observed leads of
at least 100 ms. Omission ranges in that breakdown keep fits fixed.
The separate `omit` lines refit. No manual exclusions after loading.

## Paired tempo correction

[T02 #538](../theories/current/paired-pull.md) · [plan](paired-pull-plan.md)
· [forecast](paired_pull.py) · [recount](paired_pull_check.py).
From [S04](../SOURCES.md#s04-may-recordings) put all 21 May 20 worksheets
(sw140a and sw140b) and the seven FLACs in [this manifest](sensor-shape.sha256)
directly in D. Use original files. Additional worksheet digests come
from [inputs.sha256](inputs.sha256). No manual timing adjustments.
From the root with D set to that folder and Python 3.14.0 run

```sh
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0 xlrd==2.0.2
"$P" -I experiments/paired_pull.py "$D"
"$P" -I experiments/paired_pull_check.py "$D"
```

Expect 22 primary links, 19 with expanded competition, 0/11 spectral
credits, two scored trials with 8.5775 ms mean saving. The checker
prints 53.2167, 44.6392 and 52.9442 ms for repetition, actual cue and
swapped cue. The post hoc B-only comparison gives 44.5167 ms.

## T-540 Next opening order

[Question and results](../theories/current/coda-order.md) · [Replay plan](coda-order-plan.md) · [Python code](coda_order.py)

Place the linked [S82R workbook](../SOURCES.md#s82r-recording-identifiers) and
[S01 dialogue CSV](../SOURCES.md#s01-dominica-dialogues) outside the checkout.
Run from the repository root with Python 3.13, standard library only.

```sh
python3.13 -I experiments/coda_order.py ../Results.xlsx ../sperm-whale-dialogues.csv
```

The script verifies both SHA-256 values. Expect 161 runs, 1,169 calls,
1,008 links, 140 bouts, 12 callers, 11 dates and 487 repeats. The recorded
gain is 0.358712 bits per transition versus 0.189973 shuffled. Each
control prints its mean and 2.5th and 97.5th percentiles. No files are written.

For preceding order x and next order y, count training transitions on
all other dates. The baseline is q(y) = (count(y) + 0.5)/(N + 12).
The update is p(y|x) = (count(x,y) + 24 q(y))/(count(x) + 24).
Score log2(p(y|x)/q(y)). Credit all of that to the decision on repeats.
For changes, credit log2((1 − p(x|x))/(1 − q(x))) to the decision and
the remainder to which different order followed. Average both over all
links using the same weights. The two terms sum to the overall gain.

## Companion links

[T-541](../theories/current/companion-links.md) checks the paired
comparison in [#539 at f298f395](https://github.com/AnvarBakiyev/whales2human/tree/f298f3959ff75671011f234d63d9197052c7bce9).
See the [plan and later checks](companion-links-plan.md). Use the
[S01](../SOURCES.md#s01-dominica-dialogues) files from Project CETI
revision 7228c8e and [S06 v2](../SOURCES.md#s06-depth-and-posture)
from Jacobs et al. Place the 20 original 10 Hz MAT files from this
[input list](https://github.com/AnvarBakiyev/whales2human/blob/f298f3959ff75671011f234d63d9197052c7bce9/experiments/w02-companions.sha256)
in `$D/S06` under a data directory outside the checkout. The script verifies the hashes. The optional calendar
and prefix replay also uses [S19A](../SOURCES.md#s19a-retagged-deployment).
Run from the repository root with Python 3.12+ (tested on 3.14.6).

~~~sh
D="${D:?Set D to the directory containing S06}"
V=$(mktemp -d)
python3 -m venv "$V/env"
"$V/env/bin/python" -m pip install numpy==2.5.5 scipy==1.18.1
mkdir -p "$D/S01" "$D/S19A"
base=https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data
curl -fLsS "$base/sperm-whale-dialogues.csv" -o "$D/S01/sperm-whale-dialogues.csv"
"$V/env/bin/python" -I experiments/companion_links.py "$D"
curl -fLsS "$base/DominicaCodas.csv" -o "$D/S01/DominicaCodas.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/roles.csv"
"$V/env/bin/python" -I experiments/companion_links.py "$D" --extra
~~~

Skip downloads for files already present. Expect
H8 142/338 vs 70/653 (+.411457), D2 0/7 same date and 66 linked
rows with no level B. The extra check confirms eight row dates and
abstains on six. A post hoc suffix check recovers the six dates.
The shorter match gives 68 links, one with both level. The table cells
are regular count and total. No manual scoring.

Both commands also repeat H8 with the reviewer’s REC-scoped time key.
Expect 988 of 991 unchanged nearest calls. Row 2006 reverses order.
The paired sets are unchanged. Six eligible dates give an equal-date
mean of +.409806, two-sided sign reference 2/64.

## Received level and coda duration

[T-542 result](../theories/failed/level-duration.md) · [Fixed plan](level-duration-plan.md)
· [Script](level_duration.py). Obtain the first-sheet workbooks and
matching mono 60 kHz FLACs from [Gubnitsky et al., S04](../SOURCES.md#s04-may-recordings).
Use the published names in one directory `$D/S04`. Combine the 27
[launch tables](inputs.sha256) and [audio files](may-audio.sha256)
with sw140b 19, 21 and 26 from [these pins](sensor-shape.sha256).
The program checks all 60 file hashes. Eleven of the 27 primary
recordings have eligible windows. Screen disputed wearer credits
across all 30 sheets. Expect nine pairs involving alternate views
and one affected median outside the primary set. No separate dataset license identified.
Use the original folders under their terms. No data supplied here.

From the repository root in a clean environment, tested with Python 3.14.6,
run once with an unused output filename or omit the optional details.

```sh
python3 -m pip install numpy==2.5.5 xlrd==2.0.2 soundfile==0.14.0
python3 -I experiments/level_duration.py "$D/S04" --details level-rows.tsv
```

Expect 37 and 13 primary forecasts, equal-date absolute log₂ errors
.148484117 for repeat and .193974875 for signed, and 393204/702000
rotations at least as good. The optional local table includes nine
alternate views. Rows use original sheet numbers, header 1. Columns
`x` and `wave` give bounded log₂ ratios before scaling. Subtract
`y` from a forecast column and take its absolute value for that
row's error. Blank audio fields mark alternate views. No manual scoring.

## Onset timing in 100 ms steps

[T02 · #543 results](../theories/failed/onset.md) · [Plan and revisions](onset-plan.md)
· [S01](../SOURCES.md#s01-dominica-dialogues) ·
[S19A](../SOURCES.md#s19a-retagged-deployment) · [S04](../SOURCES.md#s04-may-recordings).
From the repository root with Python 3.13.13 and curl, run

```sh
D=$(mktemp -d)
python3.13 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 scipy==1.18.1 xlrd==2.0.2
"$P" -I experiments/onset_download.py "$D"
"$P" -I experiments/onset.py "$D" --transfer --details > "$D/scores.txt"
"$P" -I experiments/onset_check.py "$D" "$D/scores.txt"
grep -E '^(delay|immediate total)' "$D/scores.txt"
```

The [downloader](onset_download.py) checks 29 original files against
[SHA-256, relative path and source URL](onset-sources.tsv). No manual
labels are needed. If Drive links change, put the 27 [original
worksheets](#other-recordings) in `$D/S04` with their listed names
and rerun. Use `dialogues.csv` for the S01 dialogue file and `roles.csv`
for S19A. Leave all inputs and outputs outside the checkout.

The [scorer](onset.py) reports earlier and later date means. Expect
−.004932 and +.054551 bits saved per return at zero delay, with
101 and 1 of 999 rotations matching or beating the observed gain.
The separate 200 ms test has 51/274 and 5/96 hits. The
[second implementation](onset_check.py) expects all 851 intervals and
370 triggers. It rebuilds the two fitted models from the reported
interval locators and checks each gain within .00001 bits. It also
prints the additional recording, duration and pulse checks.

Each `case` line gives date code, recording, wearer anchor and target
rows (header = 1), number of scored bins, event by 9.9 s, history loss,
timing loss and saving in bits. Each `trigger` line gives date code,
recording, anchor, other and target rows, delay in microseconds, hit
and both probabilities. The scorer prints selection counts twice
because both tests use the same intervals.

### Onset challenge on additional dates

[Results](../theories/failed/onset.md#six-additional-recording-dates)
· [Follow-up plan](onset-plan.md#pr-543-follow-up--additional-recordings).
Use the same environment as above. This command can use an empty D.
It requires only the [S01](../SOURCES.md#s01-dominica-dialogues) and
[S19A](../SOURCES.md#s19a-retagged-deployment) CSVs plus the separate
[S05](../SOURCES.md#s05-birth-encounter) control as `birth.csv`.

```sh
"$P" -I experiments/onset_download.py "$D" --challenge
"$P" -I experiments/onset.py "$D" --challenge --details > "$D/challenge.txt"
"$P" -I experiments/onset_check.py "$D" "$D/challenge.txt" --challenge
grep -E '^(delay|timing-only|known ID|133b no)' "$D/challenge.txt"
```

Expect 83 primary returns on five scorable days and +.194786 bits
saved per return. The group lines, in order, show the primary views,
alternate views, known wearers absent from training and the separate
birth control. Empty dates have no score. The checker verifies 2,883
additional intervals (83 primary, 81 alternate-only, 2,719 control)
plus the original 635 training intervals. The 107 alternate returns
include 26 also used in the primary views. Do not pool the groups.

To repeat the optional archive inventory, verify the [S81A workbook](../SOURCES.md#s81a-april-annotations)
hash and take the distinct first six characters of nonempty REC
values on AllCodas. Compare to S01 REC prefixes plus sw103a. This
inventory supplies no model inputs.

## Which gap came last?

[T-545](../theories/failed/pause-direction.md) · [Plan](pause-direction-plan.md)
· [Diagnostics](pause-direction-checks.md). Run from the repository
root. Tested with Python 3.12.16, NumPy 2.3.5, xlrd 2.0.1 for May
and FFmpeg 7.1.6 for the optional waveform check. Inputs stay outside
the repository. The scripts verify hashes before use.

~~~sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S19A" "$D/S04"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/roles.csv"
python3 -I experiments/pause_direction.py "$D" --details
~~~

[S19A](../SOURCES.md#s19a-retagged-deployment) development uses
seven dates. Expect 260 returns, 52 longer endings, gain −.00506922.
For transfer, manually place all 27 original [S04](../SOURCES.md#s04-may-recordings)
XLS files in [inputs.sha256](inputs.sha256) and sw140b_Coda_19.xls,
sw140b_Coda_21.xls and sw140b_Coda_26.xls in
[sensor-shape.sha256](sensor-shape.sha256) under `$D/S04/`.
Use original filenames from the
[worksheet folder](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K).
For the last command obtain the [original FLAC](https://drive.google.com/file/d/100uy-rz8kU4stwzJn_4RIP_8gvtn1qgp/view)
or use the download below.

~~~sh
python3 -I experiments/pause_direction.py "$D" --details --transfer
curl -fLsS 'https://drive.usercontent.google.com/download?id=100uy-rz8kU4stwzJn_4RIP_8gvtn1qgp&export=download' -o "$D/S04/sw140b_Coda_27.flac"
python3 -I experiments/pause_audio.py "$D"
~~~

Expect 59 later, 72 May and 56 filtered May returns. Maximum
separated pairs are 1, 0, 1 and 0 starting with development.
Recentered gap differences are +5.717 and −17.967 ms. Row 75
has near-limit samples in clicks 1 and 4.

`case` gives day of year, excerpt, W N R rows (header = 1), sign,
log wait, then predicted log waits for unordered, ordered, reversed
and clock models. The error summaries put clock first. Gain is
unordered minus ordered error. `pair` lists positive and negative
N rows and waits in seconds. `certificate` lists negative-positive
pairs and an equally sized vertex cover by excerpt and N row.
`separated` shows both intervening row lists. The May exclusion
reuses the original cross-tag screen. No manual row decisions.

## Variety in four calls

[T-546](../theories/current/variety-next.md) · [Plan](variety-next-plan.md) ·
[Scorer](variety_next.py). Use Python 3.12 (tested on 3.12.16). Set
`D` to an external folder. Get [Sharma et al., S01](../SOURCES.md#s01-dominica-dialogues)
and [Assayag et al., S19A](../SOURCES.md#s19a-retagged-deployment) at the
pinned revisions. Download the 15 processed tag files listed below
from [Jacobs et al., S06 version 2](https://doi.org/10.17632/msvscjgtfp.2)
into `$D/S06`, preserving the filenames. The script checks every SHA-256
using [inputs.sha256](inputs.sha256) (S19A entry `retag.csv`) and
[recipient-pace.sha256](recipient-pace.sha256). No manual alignments.

```sh
mkdir -p "$D/S01" "$D/S06"
s01=https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data
for f in DominicaCodas.csv sperm-whale-dialogues.csv; do
  curl -fLsS "$s01/$f" -o "$D/S01/$f"
done
f=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f" -o "$D/$f"
```

```text
sw14_106aprh10.mat  sw14_114bprh10.mat  sw14_119bprh10.mat
sw15_061bprh10.mat  sw15_078aprh10.mat  sw15_078cprh10.mat
sw15_085aprh10.mat  sw15_090aprh10.mat  sw15_091bprh10.mat
sw15_097aprh10.mat  sw15_100bprh10.mat  sw16_103aprh10.mat
sw16_115bprh10.mat  sw16_133aprh10.mat  sw16_134aprh13.mat
```

```sh
python3 -m venv "$D/variety-env"
"$D/variety-env/bin/python" -m pip install numpy==2.4.6 scipy==1.17.1
"$D/variety-env/bin/python" -I experiments/variety_next.py "$D" --details
```

Expect 51 development turns on six dates with four switches, Brier
.02012383 → .01826741. All 14 later calls repeated. The first detail
table uses S01 types, the second click counts. Line numbers refer to
S19A with header 1. Omit `--details` for summaries. Diagnostics at the
end were added after scoring. A separate implementation using decimal
time parsing and a trust-region fit reproduced all 65 cue/target pairs
and both sets of switch outcomes. Printed probabilities agreed within
2 × 10⁻⁹. This checks computation on the same recordings.

## Within-dive buzz timing

[T-547](../theories/current/buzz-within.md) · [plan](buzz-within/plan.md)
· [decisions](buzz-within/decisions.md) · [score](buzz-within/score.py)
· [recount](buzz-within/check.py). Run from the repository root in a
POSIX shell with Python 3.12 (tested with 3.12.16) and curl. Keep both
inputs and the detailed output outside the repository. The scripts
use T-368's two readers, check both SHA-256 values and execute no R
code. No manual matching.

```sh
D=$(mktemp -d)
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.5.5 pandas==3.1.2 rdata==1.1.0 xarray==2026.12.0
curl -fsSL --retry 2 https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd -o "$D/Manuscript_mtab_etab.Rd"
curl -fsSL --retry 2 https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/Supplementary_data.Rdata"
"$P" -I experiments/buzz-within/score.py "$D" --details > "$D/run.txt"
"$P" -I experiments/buzz-within/check.py "$D" "$D/run.txt"
grep -E '^(split 241|forecast 241 |equal groups|INCONCLUSIVE)' "$D/run.txt"
awk '$1 == "fields" || ($1 == "row" && $3 == 30 && $14 < 0)' "$D/run.txt" > "$D/misses.txt"
```

Expect +.092113 total and +.047300 within on 241. Four-pair mean
loss .474051 B alone, .480553 context, .478967 with cue. Verdict
`INCONCLUSIVE on controls`. The independent check verifies 6,582
forecasts at the 30 s guard and 6,571 at 90 s, including development.
Every `row` gives group, guard in seconds, A tag and R row name, B tag
and R row name, cue, outcome, B, context and updated probabilities,
predicted cue probability and context loss minus updated loss.
The last command selects every worse forecast at the main guard.
Use `--dev` on the scorer alone to read only S148M.

### Where forecasts were excluded

One candidate per ordered pair and B minute. Columns exclude rows in
order at the 30 s guard. History requires complete baseline records.
A history includes missing or out-of-range cue slots. No remaining
target had an unknown mark. In 199, 2,875 forecasts share 1,607 B
minutes, weighted once each for training and development loss.
The four later groups have distinct targets within each group.

| Tags | Candidates | B history | B <20 m | A history | B outside baseline | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 199a/b/c | 6,220 | 996 | 1,756 | 593 | 0 | 2,875 |
| 182a/b | 1,951 | 1,241 | 300 | 2 | 0 | 408 |
| 186a/b | 1,834 | 762 | 203 | 443 | 1 | 425 |
| 241a/b | 2,660 | 621 | 673 | 69 | 6 | 1,291 |
| 244a/245a | 2,848 | 528 | 693 | 1,151 | 5 | 471 |
| 255b/c | 1,551 | 245 | 358 | 220 | 1 | 727 |
| 259a/b | 1,715 | 379 | 313 | 637 | 1 | 385 |

[Isojunno and field teams, S148M](../SOURCES.md#s148m-norwegian-minute-records)
supply `Start_UTC`, `Tag_ID`, `depth_first`, `fl_rate`, `nBUZZ` and
`Session == "Baseline"`. [Wensveen et al., S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
supply `datetime`, `ind`, `depth_first`, `fluken`, `BUZZ_pres` and
`fitBool_baseline`. Use reported clocks with no alignment by behavior.
Both generations measure strokes per minute. Use only known buzz
start counts or flags. The historical audit has a different denominator
and includes shallow targets, following [T-368](#feeding-buzzes-after-a-gap).

## Search time and pitch

[T-549](../theories/current/search-pitch.md) uses [S148M](../SOURCES.md#s148m-norwegian-minute-records)
and the T-216 reader in this checkout. From the repository root with
Python 3.12, keep the input and per-case output outside the checkout.

```sh
D=$(mktemp -d)
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -I -m pip install rdata==1.1.0 numpy==2.3.5 pandas==3.1.2 xarray==2026.12.0
f=Manuscript_mtab_etab.Rd
curl -fLsS "https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/$f" -o "$D/$f"
"$P" -IB experiments/search_pitch.py "$D/$f" --cases > "$D/pitch.txt"
"$P" -IB experiments/search_pitch_check.py "$D/$f" "$D/pitch.txt"
```

Both scripts verify the archive digest. The fallback warnings about
POSIXct and POSIXt leave numeric seconds. The reader checks spacing.
Expect 369 + 141 + 181 rows, H .066294, C .071015, F .070968, 604
rotations at least as good, hindsight minimum .070241. The CSV section
of pitch.txt gives original R row names ar and br and every forecast.
A negative gain is a larger squared miss after the adjustment.
The check reconstructs eligibility, refits and tests the scores without
importing the main scorer. No manual matching.

## T-550 Contact by sex

[Plan and follow-ups](contact-split-plan.md) · [Result](../theories/current/contact-split.md)
· [Aluma et al., S05](../SOURCES.md#s05-birth-encounter)
· [Maalouf, DelPreto et al., S237M](../SOURCES.md#s237m-newborn-contacts).
One birth, reused from [T-237](#newborn-contact). Run from the root
with Python 3.14 (tested on 3.14.6), curl and a POSIX shell or Git Bash.
The source files and line-by-line output stay in the temporary directory.

```sh
D="$(mktemp -d)"
python -m venv "$D/env"
P="$D/env/bin/python"
if [ -f "$D/env/Scripts/python.exe" ]; then P="$D/env/Scripts/python.exe"; fi
"$P" -m pip install pymupdf==2.3 openpyxl==3.1.5 pypdf==7.4.2
curl -fsSL --retry 2 'https://nul.repository.guildhe.ac.uk/id/eprint/2887/1/Science_Maalouf_sperm-whale-birth-nonkin-cooperation.pdf' -o "$D/birth-accepted.pdf"
curl -fsSL --retry 2 'https://pmc-oa-opendata.s3.amazonaws.com/PMC13022504.1/41598_2025_27438_MOESM1_ESM.xlsx' -o "$D/birth.xlsx"
"$P" -I - "$D" <<'PY'
import csv, hashlib, openpyxl, sys
from pathlib import Path
root = Path(sys.argv[1])
path = root / "birth.xlsx"
if hashlib.sha256(path.read_bytes()).hexdigest() != "b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625":
    raise ValueError("Unexpected workbook")
book = openpyxl.load_workbook(path, read_only=True, data_only=True)
with (root / "Haifa.csv").open("x", encoding="utf-8", newline="") as out:
    csv.writer(out).writerows(book.active.iter_rows(min_row=2, values_only=True))
book.close()
PY
"$P" -I experiments/contact_split.py "$D/birth-accepted.pdf" "$D/Haifa.csv" --details > "$D/results.txt"
"$P" -I experiments/check_contact_split.py "$D/birth-accepted.pdf" "$D/birth.xlsx" "$D/results.txt"
```

Expect 49 times, 15 split openings, 296 whale predictions. Mean squared
error .109297679 from history, .107240665 with the sex rule and
.092562175 with firmer persistence. The independent check uses workbook
rows and PDF path coordinates, exact rational scores and a separate
sweep of clock intervals. Expect 33/390 rotations at least as good,
514 and 836 file patterns, and .008354 to .027691 excess error over
firmer persistence. Short lead gives 52 times and .115252 → .113307.

The `case` lines in `$D/results.txt` give issue seconds, recording,
CSV line (header = 1), lead, split and competing-mark flags, three
frame times, gain and bounds after omitting a possible caller.
The `whale` lines give time, name, earlier and latest contact, target,
group fraction, two probabilities and squared errors. Fruit and Lady
abbreviate Fruit Salad and Lady Oracle. No manual tracing. The
[roster and assumed audio origins](contact-split-plan.md#before-joining-sound-and-behavior)
are fixed readings. The checker also locates the same 3,451 plotted
observations in Fig. 4E. That plot scales distance by apparent newborn
length, so its values need not separate at a fixed pixel threshold.

## Turn timing

[T-551 result](../theories/failed/turn-timing.md) ·
[Original plan](turn-timing-plan.md) · [Later checks](turn-timing-checks.md) ·
[PR #551](https://github.com/DenisSergeevitch/whales2human/pull/551).

Use [Start with one file](#start-with-one-file) for `$D/S01/sperm-whale-dialogues.csv`
from [Sharma et al.](../SOURCES.md#s01-dominica-dialogues). From
[Jacobs et al. v2](../SOURCES.md#s06-depth-and-posture) place the seven
`prh10.mat` files for sw14_106a, sw14_114b, sw14_119a, sw15_061b,
sw15_078a, sw15_085a and sw15_090a directly in `$D/S06` using their
original names, e.g. `sw14_106aprh10.mat`. Both programs check
[SHA-256](inputs.sha256). The [Assayag et al. table](../SOURCES.md#s19a-retagged-deployment)
is the existing `retag.csv`. Use a directory outside the checkout.
No manual event selection. Tested with Python 3.12.11.

```sh
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/retag.csv"
python3.12 -m venv "$D/timing-env"
P="$D/timing-env/bin/python"
"$P" -m pip install numpy==2.4.6 scipy==1.15.3
"$P" -I experiments/turn_timing.py "$D" --details > "$D/timing.txt"
"$P" -I experiments/turn_timing_check.py "$D" "$D/timing.txt"
"$P" -I experiments/turn_timing.py "$D" --tag-join --details > "$D/timing-tag.txt"
"$P" -I experiments/turn_timing_check.py "$D" "$D/timing-tag.txt"
grep -E '^(timing |date means|multi-pair|post-hoc|flagged |grid |paired without)' "$D/timing.txt"
awk '$1=="pair" && $9==0 || $1=="trial" && $2!="date" && $5>0 && $10>$9' "$D/timing.txt"
```

The [scorer](turn_timing.py) uses [T-13](recipient_turn.py) for the
primary prefix screen, release limits and ridge solver, and
[T-39](bend.py) for reading the two annotation tables. Lines labelled
`pair` give date, S01 wearer and incoming rows (header = 1), delay in
seconds, rates in °/s after each anchor and before the incoming start,
then the score. `trial` gives date, wearer row, decision lag in seconds,
incoming row (0 for no qualifying mark), actual rate, both predictions
and absolute errors. The last command lists paired misses and flagged
forecasts made worse by the cue.

- Start from 2,491 codas with 13,973 marked clicks. [T-13](#recipient-turns)
  removes 966 wearer and 268 short incoming rows, 8 with sub-15 ms
  intervals, 604 with competing marks, 16 with insufficient follow-up
  and 319 inside the ten-second lockout. Of 310 openings, 200 lacked
  an immediately preceding wearer coda, 20 crossed REC, one had an
  earlier coda still running, 44 gaps were under two seconds and six
  exceeded eight seconds. Of 39 candidates, five had competing marks,
  three lacked exact REC agreement and none failed sensor coverage.
- The forecast starts separately from the 966 wearer codas. Remove 95
  with competing marks, 206 lacking unique agreement and 43 disputed
  across tags. Of 622 × 7 decisions, 168 lacked coverage. The remaining
  4,186 came from 598 endings. The 38 flagged rows include the 31 pairs
  plus seven others because the forecast uses its own coverage rule
  and no ten-second lockout. Censoring competing earlier codas at the
  decision changed zero flags. The other 4,148 rows remain in training
  on their respective folds. Their annotation coverage is unknown.
- Expect 12/31, date mean 0.271368, date flip tail 62/64 and rotation
  tail 1,566/1,950. Flagged error is 1.927617 vs 1.926051°/s.
  The later deployment join gives 12/34 and 5,467 decisions.
  The [second implementation](turn_timing_check.py) reconstructs both
  samples with integer nanoseconds, matrix traces and augmented least
  squares. It checks the pairs, date counts, rates and all main fold
  predictions and errors to printed precision, and recounts the tails.
  These calculations reuse the same data.

The [review checks](turn-timing-checks.md#review-revision)
give a whole-date bootstrap interval of 0.061111–0.510256 from the 2.5th
and 97.5th percentiles of all six-date draws. The two rotation rows show
the real value, the mean with every date shifted, the mean when at least
one date shifts and the mean including the original combination. For long
gaps these are 0.555556, 0.472222, 0.524155 and 0.525463. Both tails
include the original. The ratio summaries and hypothetical independent-pair
calculation have no part in selection or scoring.

## Pulse spacing before joining

[T-552](../theories/failed/before-joining.md) · [First plan](before-joining-plan.md)
· [Voice comparison](join-voice-plan.md) · [Stereo](join-stereo-plan.md)
· [Phase](join-phase-plan.md).

From the repository root, use Python 3.14 (tested on 3.14.6).
Manually obtain the original files under `$D`, outside this tree.
Keep original line endings. Both scripts verify SHA-256.

- [S01](../SOURCES.md#s01-dominica-dialogues) at 7228c8e,
  `S01/DominicaCodas.csv` for dates.
- [S19A](../SOURCES.md#s19a-retagged-deployment) at aab40e2,
  `S19A/dswp-2014-2016-retagged-maor-2025.csv` (or `S19A/roles.csv`).
- For stereo only, [S07](../SOURCES.md#s07-wham-clips) at
  [WhAM a2e5d6d](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be).
  Place the 47 files in `S07/` under the names in
  [recipient/wham.csv](recipient/wham.csv) with tag 061b.
  [Checksums](lead-runs/clips.sha256). Print the exact list with
  `awk -F, '$3=="061b"{print $2}' experiments/recipient/wham.csv`.

~~~sh
python3 -I experiments/before_joining.py "$D"
python3 -m venv "$D/venv552"
"$D/venv552/bin/python" -m pip install numpy==2.5.5 scipy==1.18.1
"$D/venv552/bin/python" -I experiments/join_stereo.py "$D" --phase
~~~

The first script uses only the standard library. Add `--cases`
to print all 1,774 intervals by S19A line (header = 1), prior end,
follow-up in seconds, return line and cue indicator. Compare with
`--cases` from [#548 at 36fade3c](https://github.com/Takexito/whales2human/blob/36fade3cb71c2c0f436b6e0739323cee3e2998b8/experiments/join_cycle.py)
by origin line. Neither that program nor its output is required.

The S01 Date field mixes day/month/year and day-month-year.
For 2 March 2015, 902 rows use slashes and 303 use hyphens.
The existing reader normalizes both before assigning dates.

Expect 1,617 returns, 275 cued. N/F/? mean near, far or unknown.
The review section at the end of the first script prints the four
transition counts NN, NF, FN and FF before the wait filter, with
and without prior overlap. With overlap retained expect 94, 26,
31, 119 versus 335, 107, 106, 748. Applying uncued transition
rates to cued prior counts gives 109.56849 expected near returns.
The conditional paired reference uses the nine discordant pairs.
No stereo files are needed for this added comparison.
The 38 matched pairs give −.045238 across nine dates and 320/512
sign flips. Expect 319 cross-tag links, none for the 275 cue-return
pairs. Expect 156.3488 cued at equal elapsed time on the tag,
183.5428 for local voice, 195.8610 for voice and prior. Excluding
intersecting spans leaves 247 vs 149.392 on 1,429 and 55 vs 43.359
on the 892 separate-prior returns with controls. Stereo gives
32 groups, three covered pairs, two abstentions and no integer
delay difference for 79/80. Phase gives rank 2/126 (.153870 vs
.157914 best). Keep the original source labels.

## One forecast per ascent

[T-553](../theories/failed/surface-budget.md) · [Plan](surface-budget-plan.md)
· [Additional checks](surface-budget-checks.md) · [Code](surface_budget.py).
Use the original data links in [S148M](../SOURCES.md#s148m-norwegian-minute-records)
and [S160W](../SOURCES.md#s160w-norway-2019-paired-tags). The program
checks both SHA-256 hashes before use. Under `$D` place
`S148M/Manuscript_mtab_etab.Rd` and `S160W/Supplementary_data.Rdata`
(the latter at 0a36e4c). S148M is CC BY 4.0. No separate data license
was identified for S160W. Obtain originals from their stewards.
No raw tracks or reports included.

From the repository root, tested in an isolated Python 3.14.6
environment, with a fresh optional local output filename, run

```sh
python3 -m pip install numpy==2.5.5 pandas==3.1.2 rdata==1.1.0
python3 -I experiments/surface_budget.py "$D" --details ascents.tsv
```

The POSIXct constructor warnings in rdata 1.1.0 leave numeric UTC
seconds including fractions. The program checks the 60 s steps.
It uses the [S101T cutoffs](../SOURCES.md#s101t-paired-tag-times)
already tabulated in [T-179](repeated-buzz-plan.md), with a check
on the end of each minute. No manual assignments. Expect 71 training
and 67 test cases. On 241 expect 10.865236 joint versus 11.047310
adjusted error, rotation tail 47/304 and decision `retire`.
The TSV uses R row names, `row` for B and `last` for A's last minute.
`x` counts marked A minutes, `y` counts subsequent shallow B readings.
Group 244 includes 245a. Keep the local details outside version control.

## Two depth records on one whale

[T-554 report](../theories/failed/two-depth.md) · [Plan](two-depth-plan.md)
· [Clock sensitivity](two-depth-clock.md) · [Script](two_depth.py).
Obtain [Wensveen et al., S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
at 0a36e4c. Put `Supplementary_data.Rdata` under `$D/S160W`.
The script checks SHA-256 before reading. The article is CC BY 4.0.
No separate data license was identified. No source rows or field
reports are distributed. Use [S164F](../SOURCES.md#s164f-double-deployments)
for the same-whale assignments in experiments 4 and 5.

From the repository root in an isolated environment, tested on
Python 3.14.6, use a new local filename or omit the details option.

```sh
python3 -m pip install numpy==2.5.5 pandas==3.1.2 rdata==1.1.0
python3 -I experiments/two_depth.py "$D" --details crossings.tsv
```

The POSIXct warnings leave numeric UTC seconds. Check integer tenths
and 60 s steps before comparing `mtab` minute starts. The code reads
`ind`, `datetime`, `depth_first` and reports both mask sizes. No manual
assignments. Expect 8/8 and 22/22 compatible entries at 10 m, 7/8 and
22/22 compatible exits. The 90 local detail rows use original R row
names in a and b, signed seconds b minus a, and own-grid counts.
A blank exit test would mean that entry failed or a return intervened.
The clock ranges are open intervals of shifts applied to b.

## Stroke pause after a coda

[T-426](../theories/current/stroke-pause.md) · [plan](stroke-pause-plan.md). Inputs: [S19A](../SOURCES.md#s19a-retagged-deployment) `dswp-2014-2016-retagged-maor-2025.csv`, [S01](../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` (only `Date`) and 22 [S06](../SOURCES.md#s06-depth-and-posture) v2 `prh` files (21 are read; `sw16_133bprh13.mat` is pinned but skipped because `sw133b` has no wearer label), saved as `$D/S19A/`, `$D/S01/` and `$D/S06/`. [stroke-pause.sha256](stroke-pause.sha256) lists every file. Both scripts verify the hashes. `sw16_103aprh10.mat` was added after review (it matches [inputs.sha256](inputs.sha256)). It only enters the later-date secondary. Tested with Python 3.12, NumPy 2 and SciPy 1.15+. SciPy reads the MAT files and supplies the Butterworth coefficients. The checker uses no NumPy code of its own.

```sh
python -I experiments/stroke_pause.py "$D" --test     # look-ahead, selection, floor, placebo-timing and direction self-tests, about 10 s
python -I experiments/stroke_pause.py "$D" --details  # primary, 1000 permutations, about 2 min; --details adds the post hoc case list
python -I experiments/stroke_pause_check.py "$D" --cases checker.tsv   # independent recount, pure-Python model, several minutes
python -I experiments/stroke_pause_check.py --test   # checker's synthetic self-tests (placebo timing, unknown p), under 1 s
python -I experiments/stroke_pause.py "$D" --zero-ici-unknown        # post hoc sensitivity: earlier zero-interval end rule, about 2 min
python -I experiments/stroke_pause_check.py "$D" --zero-ici-unknown  # the same sensitivity in the checker
python -I experiments/stroke_pause.py "$D" --diagnostics --perms 0   # post hoc diagnostics after review (bands, units, dives, own codas), about 1 min
python -I experiments/stroke_pause_check.py "$D" --diagnostics       # the same diagnostics in the checker (no random dive bootstrap)
```

Expected (primary, plan rule: a coda end is unknown only above 40 clicks; both scripts print `coda end rule: more than 40 clicks = unknown (plan rule)`): 457 duplicate-flagged rows. Cue candidates 2,510 = 144 retained + 2,366 excluded with reasons (the exclusion counts on the [result page](../theories/current/stroke-pause.md#counts-and-exclusions); no `cue end unknown` or `coda end unknown`). Controls 72,307 = 21,103 retained + 51,204 excluded (325 coda nearby). Duplicates remove 88 + 10 cue cases and 24 + 18 controls. Development: 15/95 cue cases (54 of them, with 12 delays, on `061b`) and 825/12,890 controls delayed. Fold gains −0.000026465, −0.000209473, +0.000003340, +0.000686612, −0.000142307 and +0.000100630. Mean +0.0000687230 (3/6 positive). Cue coefficient positive in 6/6 folds. MH by tag +0.0926 (date bootstrap 95% −0.0324 to +0.1411). Dropping 2015-03-02 and refitting gives −0.0000247789. Permutation p 0.013. `PRIMARY (development dates) verdict: inconclusive` (majority-of-dates and dominant-date gates fail). With `--perms 0` the scorer prints `permutation p: not computed (--perms 0); the support gate cannot pass` (earlier version printed `0.0` and let that gate pass). `stroke_pause_check.py "$D" --p 0.013` prints `verdict from the gates with permutation p 0.013: inconclusive`; without `--p` its p is unknown and the gate cannot pass. Later dates 4/49 cues, mean +0.0003624721 (1/7 positive), MH +0.0007. 2016-04-12 (`103a`) gives 1/16 cues vs 79/1,091 controls and gain −0.000535284. Placebo (P measured at the placebo moment): 92 scored on all dates, 15 `no placebo-local timing`; development pairs 60 (8 cue-only, 3 before-only, 0 both); under both timing rules 56 development pairs shared, 0 labels changed; all dates 86 shared, 1 label changed (`103a` line 3159). Earlier timing version (P at the cue end, still printed as a sensitivity): 92 scored, 5 `placebo window overlaps cue`, 60 pairs (8, 3). Annotated-span controls 247, mean −0.0050136, MH +0.1534. Passing `--cases` to both scripts writes the 21,247 cases; `stroke_pause_check.py "$D" --compare FILE` on the scorer's file reports 21,247 shared, 0 Y disagreements, max feature difference 5e-10, and the checker prints the same fold, dominant-date and later-date gains to nine decimals.

Expected with `--zero-ici-unknown` (post hoc sensitivity; this was the published primary until the review of #426 showed it is not the plan's rule — the numbers below are reproduced exactly, except the "without `sw103a`" values, which also need that file removed): 457 duplicate-flagged rows. Cue candidates 2,510 = 138 retained + 2,372 excluded with reasons (the exclusion counts on the [result page](../theories/current/stroke-pause.md#counts-and-exclusions)). Controls 72,307 = 21,103 retained + 51,204 excluded. Duplicates remove 88 + 10 cue cases and 24 + 18 controls. Development: 14/91 cue cases (51 of them, with 11 delays, on `061b`) and 825/12,890 controls delayed. Fold gains −0.000024657, −0.000161758, +0.000002855, +0.000435840, −0.000119946 and +0.000087982. Mean +0.0000367195 (3/6 positive). Cue coefficient positive in 6/6 folds. MH by tag +0.0888 (date bootstrap 95% −0.0319 to +0.1380). Dropping 2015-03-02 and refitting gives −0.0000247751. Permutation p 0.053. `PRIMARY (development dates) verdict: inconclusive`. With `--perms 0` the scorer prints `permutation p: not computed (--perms 0); the support gate cannot pass` (earlier version printed `0.0` and let that gate pass). `stroke_pause_check.py "$D" --p 0.053` prints `verdict from the gates with permutation p 0.053: inconclusive`; without `--p` its p is unknown and the gate cannot pass. Later dates mean +0.0003494970 (1/7 positive), MH +0.0040. 2016-04-12 (`103a`) gives 1/16 cues vs 79/1,091 controls and gain −0.000458715. Placebo (P measured at the placebo moment, corrected after review): 89 scored on all dates, 15 `no placebo-local timing`; development pairs 59 (8 cue-only, 3 before-only, 0 both); under both rules 55 development pairs shared, 0 labels changed; all dates 83 shared, 1 label changed (`103a` line 3159). Earlier version (P at the cue end, still printed as a sensitivity): 89 scored, 5 `placebo window overlaps cue`, 59 pairs (8, 3). Annotated-span controls 247, mean −0.0050933, MH +0.1469. Passing `--cases` to both scripts writes the 21,241 cases. Their labels match, and the checker prints the same fold, dominant-date and later-date gains to nine decimals. Earlier version without `sw103a`: 122 cues, 67,837 controls (20,012 retained), later mean +0.0004841990 (1/6), MH +0.0112, 20,134 cases. Development numbers are unchanged.

Expected with `--diagnostics` (**post hoc**, added after the review of #426 by @siriusfreak; plan rule; not part of the verdict; the scorer prints them under `DIAGNOSTICS`, the checker repeats every line except the random dive bootstrap). Development, MH risk difference by tag: descending (depth rate > 0.3 m/s) 4/34 cues vs 310/5,557 controls, +0.060; level 2/13 vs 196/3,024, +0.086; ascending 9/48 vs 319/4,309, +0.115. Depth 20–100 m 6/52 vs 38/583, +0.039; 100–300 m 8/40 vs 64/1,182, +0.144; ≥ 300 m 1/3 vs 723/11,125, +0.268. Matched on tag, direction and depth within 25 m: 88 cues, 14 delayed observed vs 10.79 expected (`061b` 11 vs 4.95; without `061b` 3 vs 5.84 on 38 cues); stratified by tag × direction × 25 m bin, 13 vs 9.92 on 82 cues, MH +0.0872. Units (dive = run of samples at ≥ 10 m; episode = cues on one tag ≤ 600 s apart): 95 cue cases in 9 tags, 26 episodes (31 at 120 s), 23 dives; 15 delays in 3 tags, 9 episodes, 9 dives, 6 of them in one `061b` dive. Dive bootstrap (2000 draws over 100 dives, seed 20261221): +0.0926, 95% +0.0077 to +0.1730; without `061b` +0.0166, −0.0600 to +0.1127. Own coda ends scored with the cue rules: other-whale 15/95 vs own 5/81; without `061b` 3/41 vs 1/38; without `061b`, dives holding both kinds, 0/18 vs 0/27. Controls with an annotated coda starting in (t, F + P/2]: 18 of 12,890 (2 delayed), including the only control (t 16,150 s, delayed) in the dominant `061b` dive; dropping them gives MH +0.0930, mean gain +0.0001189988 (3/6 positive), dominant-date refit −0.0000311499. Delayed cue line 741 lies inside that control's outcome window. Descending or level listeners: 6/47 vs 506/8,581 (MH +0.068); without `061b` 2/21 (+0.044). Upward crossings of the band-passed whale-frame z acceleration (`Aw`) in the outcome window: delayed cues 6/15, not delayed 70/80.
