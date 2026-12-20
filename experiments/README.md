# Reproduce the findings

Run from the root of a clone with **Python 3.11 or newer**. We used Python 3.12.4. Keep source material outside the checkout. The commands below use the original researchers' files or small summaries of our own decisions. The [source ledger](../SOURCES.md) identifies which is which.

## Start with one file

This reproduces the Dominica part of [W01](../discoveries/closing.md) and [F03](../theories/failed/one-click-left.md) from [Sharma et al.](../SOURCES.md#s01-dominica-dialogues). It needs no model, account or third-party Python package.

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S01"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/closing.py --dominica "$D/S01/sperm-whale-dialogues.csv"
```

Expect **115 eligible**, 41 without a forecast, **71/74** correct within two clicks. With close same-date comparisons, the result is 52/54 versus 32.67 expected. The exact one-click forecast gives 34/54 versus 7.83. Compare the [Pacific reversal](../theories/failed/one-click-left.md).

## Other recordings

Keep `D` set as above. Make a folder for each archive you choose. Pass one or more options to [closing.py](closing.py). For the CSV files it checks SHA-256 before reading. Preserve the original bytes and line endings.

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

We omit `sw140b` numbers 19, 21 and 26 as overlapping views. The [input checksums](inputs.sha256) are relative to `$D` and cover all 27 spreadsheets, the five source CSVs and the 12 W02 tag files. They identify the launch inputs. The scripts do not fetch or execute source code.

To compare checksums for the files you have, run this from the checkout on macOS or Linux. Change the source prefix to the collection you are checking.

```sh
grep '  S04/' experiments/inputs.sha256 | (cd "$D" && shasum -a 256 -c -)
```

## Which recordings count

The [Dominica dialogue file](../SOURCES.md#s01-dominica-dialogues) has 13 dates. Its development dates are 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26 and 2015-03-31. The six remaining dates from 2015-04-01 onward have already been scored. [F04](../theories/failed/dive-state.md) preserves the result. They cannot provide another unseen test. Do not select settings on them.

One event can appear on multiple tags. W01 keeps the first view of equal-length Dominica or May sequences whose gaps differ by less than 2 ms on different recorders that day. A study assigning calls to wearers must instead exclude disputed credits. Never count multiple views as independent evidence. The dialogue table is a partial annotation. An empty interval cannot establish silence.

## Dive forecasts

[W02](../discoveries/dive.md) has two levels of reproduction.

```sh
python3 -I experiments/dive.py
```

The [45 derived events](dive-events.csv) have source row locators and three binary decisions. `fast` means the fifth click arrived under half a second from the first. `descending` means prior downward speed reached 0.9 m/s. `away` means at least 20 minutes to the next sustained visit to the top 10 m. This script recomputes **42 sound hits, 43 movement hits and 26.24 expected**. It counts every possible reassignment of fast labels within a tag and compares whole dates separately.

For the original sensor replay, download the 12 processed `prh10.mat` files listed under S06 in [inputs.sha256](inputs.sha256) from [Jacobs et al.](../SOURCES.md#s06-depth-and-posture). Put them in `$D/S06`. Together they occupy about 577 MB. Install NumPy and SciPy in an isolated environment. The example also installs the optional May reader.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install numpy scipy xlrd==2.0.2
.venv/bin/python -I experiments/dive.py --dialogues "$D/S01/sperm-whale-dialogues.csv" --tags "$D/S06"
.venv/bin/python -I experiments/closing.py --may "$D/S04"
```

We ran the pressure replay with NumPy 2.4.6 and SciPy 1.15.3. It reconstructs the three decisions on all 45 original rows. It replaces the first pressure sample, stops before possible tag release, and requires complete coverage. This run keeps the sample fixed. It cannot test the original caller assignments or independently reselect the excursions. The medians in the report come from the original continuous-time analysis.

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

## Paired starts

```sh
python3 -I experiments/paired_starts.py
```

[W03](../discoveries/paired-starts.md) uses [19 derived opportunities](paired-starts.csv). The `earlier` and `later` columns refer to source row numbers or local reconstructed May tracks. `lag_ms` is the delay from the earlier to the later start. `margin_ms` subtracts the earlier voice's first gap from that delay. `both_split` records whether both new calls met the split-five definition.

The script rotates outcomes cyclically within each recording, preserving their order. Expect **3/4 versus 0/15**, a mean of 0.98 among the four under rotation, and **3/8** at 300 ms. The rotation replay takes the acoustic analysis as input. A new interpretation of the tracks should preserve the original scoring alongside the proposed change.

## Fourth click

[W04](../discoveries/fourth-click.md) comes with [counts by source and day](fourth-by-day.csv). Each row records the number of sharp and mild openings, the number in each group reaching seven, the matched subset and its reference. The reference is stored in sixths because a case can have one, two or three comparison calls. Divide the sum of `expected_sixths` by six.

```sh
python3 -I experiments/fourth.py
```

The four Caribbean groups give **51/107 versus 34/1,293**, with **48/99 versus 12 expected** after matching. The summary replay does not regenerate the original pairings or the reassignment of clicks hidden by overlap. Use [the selection rules](../discoveries/fourth-click.md) and [sources](../SOURCES.md) to challenge those steps.

## Lead and lag

[T-79](../theories/failed/coda-lead-lag.md) asks whether another whale's coda comes before or after the tag wearer's next quick turn. It needs NumPy and SciPy, the S01 dialogue table, the S14 retagged table and 21 processed S06 tag files. The [script](lead_lag.py) checks every SHA-256 before use. The [plan](lead-lag-plan.md) fixes all settings.

| Stage | Files ending in `prh10.mat` (one `prh13.mat`) |
| --- | --- |
| Development | `sw14_106a`, `sw14_106b`, `sw14_114b`, `sw14_119a`, `sw14_119b`, `sw15_061b`, `sw15_078a`, `sw15_078b`, `sw15_078c`, `sw15_085a`, `sw15_090a`, `sw15_090b` |
| Later | `sw15_091a`, `sw15_091b`, `sw15_097a`, `sw15_100a`, `sw15_100b`, `sw16_103a`, `sw16_115b`, `sw16_133a`, `sw16_134aprh13.mat` |
| Follow-up only | `sw16_133bprh13.mat` |

Mendeley refused scripted downloads of single files in December 2026. [s06_extract.py](s06_extract.py) reads only the named files from the dataset's public zip and checks each against Mendeley's listed SHA-256. We used Python 3.13.5, NumPy 2.4.6 and SciPy 1.15.3.

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S01" "$D/S06" "$D/S14"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01/sperm-whale-dialogues.csv"
file=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$file" -o "$D/S14/$file"
python3 -I experiments/s06_extract.py "$D/S06" sw14_106aprh10.mat sw14_106bprh10.mat  # and the other 20 files above
python3 -m venv "$D/lag-env" && "$D/lag-env/bin/python" -m pip install numpy==2.4.6 scipy==1.15.3
"$D/lag-env/bin/python" -I experiments/lead_lag_synthetic.py --reps 4
"$D/lag-env/bin/python" -I experiments/lead_lag.py "$D" --stage dev --details
"$D/lag-env/bin/python" -I experiments/lead_lag.py "$D" --stage later --details
```

Expect **1,699** development anchors with 305 moves before against 272.36 expected and 260 after against 265.37. The lead-lag index is −0.0182, with p = 0.1328 for a negative value. The forward gain is −0.762 mbit/s and the reverse gain −3.372 mbit/s. Later dates give 416 anchors, 125 against 138.58 before and 123 against 131.33 after, with gains of +11.593 and +2.886 mbit/s. Both stages end with "neither supported". The synthetic run prints "as expected" for every world except reaction replicate 3, which the plan reports. Each command finishes in seconds. Sensitivity runs add one flag from `--help`. [lead_lag_explore.py](lead_lag_explore.py) prints the checks made after scoring. sw16_133a appears in the later tag table with 0 anchors. It was added after scoring and changes no number.

The [follow-up](../theories/failed/coda-lead-lag.md#follow-up--the-second-before-a-heard-coda) asks whether the listener turns in the second before a heard coda. [pre_coda_second.py](pre_coda_second.py) follows its own [plan](pre-coda-second-plan.md) and reuses the T-79 move detector. The untouched date needs `sw16_133bprh13.mat`, and `--sw133a-s14` needs the S14 table.

```sh
"$D/lag-env/bin/python" -I experiments/pre_coda_second.py "$D" --calibrate
"$D/lag-env/bin/python" -I experiments/pre_coda_second.py "$D" --stage untouched
"$D/lag-env/bin/python" -I experiments/pre_coda_second.py "$D" --stage dev
"$D/lag-env/bin/python" -I experiments/pre_coda_second.py "$D" --stage later
"$D/lag-env/bin/python" -I experiments/pre_coda_second.py "$D" --stage dev --fresh 5   # exploratory
```

Expect 7,909 onsets in the calibration, with a median head start of 0.3 s. The untouched date gives "heard onset [-1,0) observed 5 expected 4.67 p 0.5042" and ends "does not replicate". Development dates give 56 against 27.42 by onset and 56 against 27.56 by turn time. Later dates give 23 against 14.11 and 20 against 13.98. With `--fresh 5`, development heard codas give 6 against 5.25 before by turn time, and 11 against 5.15 in the second after. `--sw133a-s14` takes sw133a's coda times from S14, whose clock matches its REC names. It gives 7 against 5.73 on the untouched date. With `lead_lag.py --stage later --sw133a-s14`, the later lead-lag index is −0.0088. The fixed seed reproduces every p-value.

## Contributions

When reporting a discrepancy, give the source release, command, environment, observed value and comparison. Include the failing case in your PR. Preserve the public launch result when proposing a correction and link the two records in [LOG.md](../LOG.md).
