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

## Rhythm and roll

[T-32 result](../theories/failed/rhythm-roll.md) · [Original plan and attempts](rhythm-roll-plan.md) · [Replay](rhythm_roll.py). Run from the checkout with Python 3.12.13. Get the [S01 dialogue CSV](#start-with-one-file) and download seven [S06 v2](../SOURCES.md#s06-depth-and-posture) files manually under `$D/S06`. Their names end in `prh10.mat` and start with sw14_106a, sw14_114b, sw14_119a, sw15_061b, sw15_078a, sw15_085a and sw15_090a. The script checks [launch hashes](inputs.sha256). No raw files belong in the checkout.

```sh
D="$HOME/whales2human-inputs"
python3.12 -m venv "$D/roll-env"
PY="$D/roll-env/bin/python"
"$PY" -m pip install numpy==2.4.6 scipy==1.17.1
"$PY" -I experiments/rhythm_roll.py "$D" --details
"$PY" -I experiments/rhythm_roll.py "$D" --transfer --details
```

Expect date-mean absolute error **20.477159° → 20.684352°** for development and **9.330212° → 9.275084°** for transfer. The first `case` block lists every primary forecast, including worse errors. Header row is one. Subtract `err_aug` from `err_base` to measure improvement. Later blocks repeat the calculation for the three restrictions in the [plan](rhythm-roll-plan.md). All dates have been used for this test.

### Count the cases

| Step | Development | Transfer |
| --- | ---: | ---: |
| Selected tags / codas / reconstructed marks | 4 / 1,536 / 8,611 | 3 / 955 / 5,362 |
| Non-1 starts | 986 | 539 |
| No preceding start of that role in that REC within 16 s | 125 | 83 |
| Missing or out-of-range opening gaps | 57 | 20 |
| Competing marks / wearer active | 95 / 264 | 60 / 172 |
| Missing or post-release history / steep pitch | 16 / 79 | 0 / 34 |
| Within 6 s of an accepted decision | 173 | 79 |
| Issued / missing future coverage | 177 / 0 | 91 / 0 |
| Scored / distinct REC labels | 177 / 11 | 91 / 29 |

For either four-click opening, check other rows on the tag in file order. Stop at the first conflict. Within a row check ±2 ms collisions first, then wearer activity and possible copies. Only marks through the decision count. No extra pairs failed solely for an unfinished prior opening or a possible wearer copy. The two 0.1 µs gaps in S01 row 1671 round to ties and fail the opening rule. Eight otherwise eligible 24 April decisions all exceeded 60° of absolute pitch. REC labels can pool bouts. A prior opening can itself have been a cue. Weight whole recording dates equally. No other tag from the same date enters the score. The [six spent dates](#which-recordings-count) are excluded.

Take the fourth arrival as the deadline. Use the last 10 Hz sample at or before it as index i (zero-based). The target compares mean roll over samples i+1 through i+5 and i+51 through i+55. Compute shortest arcs between circular means. The code checks roll radians against `atan2(Aw[:,1], Aw[:,2])` on each sensor interval and applies the [W02](dive.py) release limits. It checks that changing held-out labels preserves predictions. A separate calculation with decimal timestamps and augmented least squares recovered all 268 pairs and both predictions to 1e−8 degrees. A second calculation shifting only the cue contribution before clipping reproduced the transfer rotation tail.

For the optional post-score attribution check, fetch [S14](../SOURCES.md#s14-retagged-dialogues). No authors' code or precomputed pairings are needed.

```sh
mkdir -p "$D/S14"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S14/dswp-2014-2016-retagged-maor-2025.csv"
"$PY" -I experiments/rhythm_roll.py "$D" --transfer --audit
```

The audit checks both openings once per distinct S01 row. It matches tag and onset rounded to 0.1 ms, requiring each of three gaps within 2 µs. Expect 502/511 unique matches with Focal 0. S01 rows 272, 558, 561, 893 and 2272 have a same-start candidate with different intervals. Rows 903, 1026, 3134 and 1363 lack a candidate. Earlier scores stay fixed.

## Contributions

When reporting a discrepancy, give the source release, command, environment, observed value and comparison. Include the failing case in your PR. Preserve the public launch result when proposing a correction and link the two records in [LOG.md](../LOG.md).
