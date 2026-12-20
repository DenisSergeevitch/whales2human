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

## Next opening

[T02 result and misses](../theories/failed/next-opening.md) · [Plan and decision log](next-opening-plan.md) · [Replay](next_opening.py). Tested with Python 3.12.13. To reproduce the primary seven-date forecast from one [Assayag et al. CSV](../SOURCES.md#s14-retagged-dialogues), start at the repo root.

```sh
D="$HOME/whales2human-inputs"
mkdir -p "$D/S14" "$D/S04" "$D/S06"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S14/dswp-2014-2016-retagged-maor-2025.csv"
python3.12 -m venv "$D/opening-env"
PY="$D/opening-env/bin/python"
"$PY" -m pip install numpy==2.4.6
"$PY" -I experiments/next_opening.py "$D" --acoustic-only
```

Expect 97 returns, Brier **0.075934 → 0.076887** and rotation tail 0.9830. For full reproduction download the following manually. Keep original names. The script checks [launch hashes](inputs.sha256) and [additional hashes](next-opening.sha256) before parsing.

- [S04](../SOURCES.md#s04-may-recordings) under `$D/S04`. Use 21 `.xls` files from the [launch inventory](#other-recordings), sw140b and sw143a only, excluding disputed 140b/27 and 143a/8. The audio check reads `.flac` files for sw140b numbers 11, 12, 13, 25 and sw143a numbers 3, 4, 5, 7.
- [S06 v2](../SOURCES.md#s06-depth-and-posture) under `$D/S06`. Use the `prh10.mat` files prefixed sw14_106a, sw14_114b, sw14_119a, sw15_061b, sw15_078a, sw15_085a, sw15_090a and sw16_103a.

```sh
"$PY" -m pip install scipy==1.17.1 xlrd==2.0.2 soundfile==0.13.1
"$PY" -I experiments/next_opening.py "$D" --checks --details
"$PY" -I experiments/next_opening.py "$D" --transfer --checks --details
```

Transfer gives 35 returns and Brier **0.054259 → 0.056009**. For just that forecast use `--transfer --acoustic-only` with S14 and the worksheets. Each `issue` line identifies the recording, previous wearer row, other row, next wearer row or dash, cue class and disposition. The first `prediction` block is primary. Read its header for classes, lead from decision, probabilities and errors. Later blocks are checks. Rows count headers as one.

With `--checks`, the replay erases every later click before repeating the eligibility and feature calculation for each incoming start. Inverting a date's outcome labels after selection must also leave that date's predictions unchanged. Neither check can establish that the original annotators could identify the sources in real time.

### Which turns entered the score

Within each REC or worksheet, sort by onset then row. Use one tag per date for forecasts. Reconstruct S14 times from TsTo and cumulative intervals, May times from column five onward on sheet one. We round to integer nanoseconds before applying thresholds. Actual timing precision is limited by the annotations. Use Focal 1 as wearer and 0 as other. Eight sw140b sheets (243 rows) have entirely blank roles and are excluded.

| Step, in order | Development | Transfer |
| --- | ---: | ---: |
| Recordings / assigned codas / reconstructed click positions | 101 / 2,462 / 14,007 | 27 / 445 / 2,433 |
| Other starts | 1,507 | 209 |
| First gap outside 15–500 ms | 25 | 18 |
| Wearer active from 100 ms before onset through 500 ms after | 404 | 61 |
| Another start in that window / competing click within 2 ms | 115 / 12 | 1 / 0 |
| No usable wearer opening in prior 16 s / forecast pending | 559 / 105 | 46 / 13 |
| **Issued** | **287** | **70** |
| No marked return within 8 s / disputed credit / malformed | 75 / 2 / 2 | 13 / 0 / 0 |
| Overlap at returning opening, including collisions within 2 ms | 111 (16 collisions) | 22 (0 collisions) |
| **Scored** | **97** | **35** |

An issued forecast expires at the first wearer start or after eight seconds, even if the outcome cannot be scored. Check for any prior wearer call or return also claimed as focal on a different tag that day with equal length, at least four clicks and all corresponding gaps within 2 ms. Exclude disputed credits. Only the selected tags contribute counts. Other S14 views serve only to flag possible double claims. S14 row 396 declares 54 clicks but supplies only 40 intervals. Rows 182 and 396 invalidate two forecasts. An absent first gap or one below 15 ms is unusable. The full-row audit of the previous and returning calls also rejects nonpositive gaps, truncation and duration discrepancies over 1 ms. Overlap means another annotation intersects the first two returning clicks or the time between them, padded by 2 ms.

### Comparison and checks

The baseline uses the wearer's previous first gap and class, elapsed time, last onset interval and change from the preceding interval, plus counts and long fractions for both roles and the last other class. Use starts in the 16 s before the cue. Only first gaps of at least 15 ms completed before the cue enter class summaries. Missing history features default to zero. Add only the cue class. Standardize within training rows, fit ridge least squares with slope penalty 10 and clip to [0, 1]. The movement check adds five-sample median depth and pitch ending one second before onset and depth change per second over five seconds, using [W02](dive.py) release flags. The two May dates have no motion in this replay.

The seven [development dates](#which-recordings-count) supply training. The six spent S01 dialogue dates are excluded. The three transfer dates have now been used. April 12, 2016 appears in S14 and the longer [S01](../SOURCES.md#s01-dominica-dialogues) collection but is absent from its dialogue table. May contributed to earlier launch work. Multiple calls, recordings and tag views on one day stay together.

For a separate source check, match the 258 distinct S14 rows in the scored development triples to [S01 dialogues](#start-with-one-file) on tag, TsTo and local role. All first gaps agree. Comparing the four launch sw140a worksheets to the assigned sw140b set gives no additional double focal match. A second implementation joined click times in SQLite and solved augmented least squares by SVD. It recovered all 132 primary row triples and both probabilities within 0.000000001. A separate PCM decode agreed on all 32 May level decisions. These checks reuse recordings. The public replay starts from the original annotations and regenerates the measurements and forecasts without manual relabeling.

## Contributions

When reporting a discrepancy, give the source release, command, environment, observed value and comparison. Include the failing case in your PR. Preserve the public launch result when proposing a correction and link the two records in [LOG.md](../LOG.md).
