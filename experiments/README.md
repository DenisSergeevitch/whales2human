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

## Missing entry

[T-48 result](../theories/failed/overdue-reply.md) · [Plan](overdue-reply-plan.md) · [Later decisions](overdue-reply-check.md) · [Replay](overdue_reply.py)

Use Python 3.12.3 from the repository root. Follow **Start with one file**
for the [S01](../SOURCES.md#s01-dominica-dialogues) CSV. Download the 27
original Excel files listed in **Other recordings** to `$D/S04` from the
[S04 worksheets](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K).
Use the same directory for [S04 audio](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE).
Keep original names, e.g. `sw140b_Coda_25.flac`. Only 17 clips are needed.

- sw140a numbers 2, 3, 15, 16 (alternate view)
- sw140b numbers 11, 12, 13, 14, 25
- sw143a numbers 1 through 7 and 9

```sh
D="$HOME/whales2human-inputs"
python3 -m venv "$D/reply-env"
PY="$D/reply-env/bin/python"
"$PY" -m pip install numpy==1.26.4 scipy==1.11.4 soundfile==0.13.1 xlrd==2.0.2
"$PY" -I experiments/overdue_reply.py "$D" --details > "$D/overdue.txt"
grep -E '^(Horizon|development|May n=|movable|repeats with|below 1/2)' "$D/overdue.txt"
```

The script checks [table hashes](inputs.sha256) and [audio hashes](overdue-audio.sha256)
before reading. No manual relabeling. Expect 235 development and 68 May
forecasts (Brier 0.0601621 → 0.0601931 on May dates), then 227 and 65
for capped waits (May absolute error 1.4072402 → 1.4492028 s). The
`alternate` block replaces the May 20 instrument and reports only that day.

### Reading the tables

Header is row one. Starts are sorted by time within S01 REC or S04
worksheet. Each line names the cue, preceding A and B, B entries in
[0,1] (`-` for none), first A repeat up to the horizon after one second
(0 if unmarked), prior prompt entry, B and A activity in [0.8,1], outcome
and two predictions. With `--details`, development rows and rejected cues
are also printed. Use the plan for the exact model inputs. Each date has
equal weight at scoring. Scaling uses population SD in training only.
The second model adds the standardized flag and refits all coefficients.
Rotate the flags in time order within each test clip, without refitting.

The May columns continue with the median absolute peak of the last B
(±2 ms per click), A prefix level divided by that reference, any shared
A/B marks within 2 ms, three peak-search flags, available B clicks and
supported repeat clicks. For the search take absolute local maxima on
the 60 kHz recording in second one, mask within 3 ms of A marks, then
seek any triple with both gaps 25–400 ms at each fraction of the reference.
For a repeat count marked clicks with a ±2 ms peak at least one quarter
of A's prefix level and more than 3 ms from B marks. Three such clicks
pass this diagnostic. These sound checks never enter the models.

### Denominators and checks

- **S01.** Seven development tags in date order, 106a, 114b, 119a,
  061b, 078a, 085a, 090a. Other views only screen competing wearer
  credits. The six spent dates are excluded. 103 excerpts, 2,491 calls,
  13,973 clicks, 1,033 role-2 starts. Exclude in order 554 for history,
  one short prefix, 91 third roles, two early repeats, three disputed
  histories or entries and 139 B overlaps. Eight of 243 opportunities
  lack a later mark at or beyond two seconds, 16 at eight seconds.
  This edge check cannot establish coverage. We inherit role uncertainty
  ([#21](https://github.com/DenisSergeevitch/whales2human/pull/21)).
- **S04.** The [source team](../SOURCES.md#s04-may-recordings) supplies
  focal labels. Sort the first worksheet by column five. A is Focal 0
  and B is Focal 1. The 23 primary clips contain 670 calls and 3,952
  clicks. Drop eight unlabeled clips (243 calls) and 140b/27 and 143a/8
  (116 calls) for source uncertainty, following [#3](https://github.com/DenisSergeevitch/whales2human/pull/3).
  Of 122 remaining A starts, exclude 31 for history, four early repeats,
  17 B overlaps and one A overlap. No double wearer credits survived
  to this panel. Of 69 windows, 140b/12 row 23 spans at least 10 ms
  of digital zeros. Three more exceed the file at eight seconds. The
  alternate 140a has 88 calls, 469 clicks, 49 A starts, 26 lacking history,
  seven B overlaps, one extra file edge at eight seconds.
- **Independent check.** Codex rebuilt trials by traversing sorted
  A-to-A intervals with decimal timestamps, solved logistic fits by BFGS
  and ridge by augmented least squares, and decoded FLAC separately with
  FFmpeg. The second calculation matched all selected rows, targets and
  three peak flags and agreed on predictions within 0.00000002. The first
  check used zero-based worksheet rows by mistake. Correcting its locators
  required no change to the replay. This checks the same recordings.

### Connecting the two studies

For the post hoc overlap count only, save the original output of the
[PR #40 replay](https://github.com/flowghost/whales2human/blob/4924a9135fd1bce3b61755b546886b481471de50/experiments/README.md#return-time)
as `$D/returns.txt` and use the detailed output above. Join only the primary
unscored source rows to the first development table. Expect 34 old cues,
13 eligible here, repeat pair (1025, 1026).

```sh
"$PY" -I - "$D" <<'PY'
import sys
from pathlib import Path
d = Path(sys.argv[1])
old = (d/"returns.txt").read_text().split("primary n=")[0]
ids = {int(s.split()[1]) for s in old.splitlines() if s.startswith("unscored ")}
new = (d/"overdue.txt").read_text().split("May n=")[0]
rows = [s.split() for s in new.splitlines() if s.startswith("sw")]
pairs = [(int(r[1]), int(r[5])) for r in rows if int(r[1]) in ids]
print(len(ids), len(pairs), [p for p in pairs if p[1]])
PY
```

## Contributions

When reporting a discrepancy, give the source release, command, environment, observed value and comparison. Include the failing case in your PR. Preserve the public launch result when proposing a correction and link the two records in [LOG.md](../LOG.md).
