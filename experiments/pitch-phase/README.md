# T-408 · Reproduce the pitch forecast

[Result and limits](../../theories/failed/pitch-phase.md) · [Plan](plan.md) ·
[Checks](checks.md) · [Development and freeze](development.md)

From the repository root, use a fresh directory outside the checkout.
Tested with Python 3.13.13, NumPy 2.4.6 and SciPy 1.17.1. The optional
download uses curl and the existing [ZIP reader](../lead-runs/fetch.py).
No manual alignment or annotation. The independent recount is slower.

```sh
D="$(mktemp -d)"
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install numpy==2.4.6 scipy==1.17.1
A=experiments/pitch-phase
"$P" -I "$A/test_method.py"
"$P" -I "$A/fetch.py" "$D"
"$P" -I "$A/phase.py" "$D" --details > "$D/dev.txt"
"$P" -I "$A/verify.py" "$D" "$D/dev.txt"
"$P" -I "$A/phase.py" "$D" --replay --details > "$D/replay.txt"
"$P" -I "$A/verify.py" "$D" "$D/replay.txt" --replay
"$P" -I "$A/bound.py" "$D/replay.txt"
```

On Windows PowerShell, use an external folder and write UTF-8 logs.
The simulations in `test_method.py` and the arithmetic in `bound.py`
also run without the recordings. The latter needs only standard Python.

```powershell
$D = Join-Path $env:TEMP ('pitch-' + [guid]::NewGuid())
$A = 'experiments/pitch-phase'
python -m venv "$D/env"
$P = "$D/env/Scripts/python.exe"
& $P -m pip install numpy==2.4.6 scipy==1.17.1
& $P -I "$A/test_method.py"
& $P -I "$A/bound.py"
& $P -I "$A/fetch.py" $D
& $P -I "$A/phase.py" $D --details | Set-Content -Encoding utf8 "$D/dev.txt"
& $P -I "$A/verify.py" $D "$D/dev.txt"
& $P -I "$A/phase.py" $D --replay --details | Set-Content -Encoding utf8 "$D/replay.txt"
& $P -I "$A/verify.py" $D "$D/replay.txt" --replay
& $P -I "$A/bound.py" "$D/replay.txt"
```

## Inputs

[fetch.py](fetch.py) checks files already present. To supply them yourself,
keep the original bytes and names. The scorers also verify SHA-256 against
[inputs.sha256](../inputs.sha256) and [recipient-pace.sha256](../recipient-pace.sha256)
(the CSV is listed under its older label S14).

* In `D` put [Assayag, Gero, Paradise and Diamant's table at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv),
  `dswp-2014-2016-retagged-maor-2025.csv`. Dominica Sperm Whale Project
  recordings, [S19A](../../SOURCES.md#s19a-retagged-deployment). Separate
  data terms unclear. No source rows bundled.
* In `D/S06` put 14 MAT files (627 MB total) from [Jacobs et al. v2](https://doi.org/10.17632/msvscjgtfp.2),
  [S06](../../SOURCES.md#s06-depth-and-posture), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Use `swYY_TAGprh10.mat`, substituting year and tag from the
  [date table](../../theories/failed/pitch-phase.md#date-by-date).
  The exception is `sw16_134aprh13.mat` (12.5 Hz). If the range requests
  fail, these files are also in the [full ZIP](https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2).
  We convert pitch to degrees, use pressure as depth and derive estimates
  of timing. No traces included.
* Use S19A `TsTo` directly as seconds on B, including 133a. The
  [clock correction](../recipient_pace.py) applies to S01 times. No S01
  rows enter this analysis. Sample zero is file time zero. We use
  [T-132](../pitch-delay-plan.md) release cutoffs minus 30 s on the
  development dates. Elsewhere we can check file coverage but lack
  independent release times.

## Accounting

Read exclusions in table order. Clicks count reconstructed marks including
incomplete prefixes. The two stages use one tag per date. Other views
are used only for the [source audit](checks.md#source-challenge-after-selection).

| Item | Development | Historical test |
| --- | ---: | ---: |
| REC labels (with scored arrivals) | 99 (52) | 52 (22) |
| Clicks | 13,854 | 3,435 |
| Coda rows (truncated) | 2,423 (12) | 609 (1) |
| Remove wearer rows | 848 | 228 |
| **Incoming opportunities** | **1,575** | **381** |
| Competing click within 2 ms | 13 | 8 |
| Prior start within 1 s | 415 | 76 |
| Prior coverage | 24 | 0 |
| Weak prior rhythm | 623 | 135 |
| Spacing <8 s | 200 | 64 |
| No match | 132 | 63 |
| Missing outcome | 0 | 0 |
| **Scored pairs** | **168** | **35** |
| Arrival wins / losses | 75 / 93 | 18 / 17 |
| Paired wins / losses | 77 / 91 | 20 / 15 |

Removing the largest development REC (`sw061b00`, a label shared by 41
scored arrivals) and refitting gave −.0033 arrival gain. Omitting a whole
development date gave −.0210 to +.0018. REC labels need not identify
independent encounters.

## Reading the output

[phase.py](phase.py) selects pairs. [score.py](score.py) trains and tests
the two forecasts. Omit `--details` for summaries. Expect gains of
−.009589124 / −.007760506 in development and −.048654964 / +.024963863
in the historical test (arrival / paired). The replay reads both groups
but scores only later pairs.

* `inventory` counts rows and exclusions. `skip` gives tag, CSV row
  (header 1) and first reason. `offset` lists the two tags, partner row
  count, densest span count and median difference in file seconds.
  `link` gives tag, row, partner tag and row, offset shift (−30, 0, 30)
  and reciprocal uniqueness. `roles` counts focal rows with focal links.
* `case` gives tag, row, REC, seconds back, five losses (continuation,
  history, cue, paired history, paired cue), three gains (arrival,
  paired, +shift at the earlier time), flags and the three gains eight
  seconds earlier if available. A negative gain identifies a miss.
  `vectors` gives both histories in [plan order](plan.md#score-and-ways-to-lose),
  targets, history forecasts and the learned adjustment, arrival first.
* [verify.py](verify.py) independently parses rational times, enumerates
  candidate references, fits each frequency jointly with a line at the
  exact decision time, solves an augmented least-squares system, reverses
  whole dates and refits for each assignment. It agreed on all pairings
  and skipped rows (2,255 development, 2,829 including later), all
  primary losses, forecast vectors and swap counts (44/128 and 20/128).
  Maximum difference from printed vectors and scores was 5 × 10⁻¹⁰.
  This checks arithmetic on the same recordings. It cannot verify
  the original role labels.

## Stress tests

Each cell gives pairs (dates), then arrival / paired gain. Keep the
original forecasts on subsets. See [check definitions](checks.md) and
the two [later decisions](development.md). Subsets overlap.

| Check | Development | Historical test |
| --- | ---: | ---: |
| Phase within 30°, frequency within .02 Hz | 97 (6), −.0372 / −.0098 | 20 (6), −.0467 / −.0071 |
| Both frequencies off the limits | 82 (7), +.0094 / +.0053 | 25 (6), −.0655 / +.0225 |
| Similar recent activity, added in development | 57 (7), −.0222 / −.0301 | 18 (5), −.0318 / +.0257 |
| Complete, no competing mark, copy or nearby wearer start | 77 (7), −.0064 / −.0181 | 20 (6), −.0040 / +.0265 |
| Pulse separation >.10 ms | 97 (7), −.0167 / −.0065 | 20 (5), −.0259 / +.0377 |
| Both preceding checks | 43 (6), −.0386 / −.0302 | 12 (4), +.0242 / +.0403 |
| Unique partner-tag credit | 12 (3), −.0680 / −.1017 | 2 (1), −.1074 / +.0160 |
| Lacking that credit | 156 (7), −.0117 / −.0068 | 33 (7), −.0415 / +.0226 |
| No further start marked in either window | 22 (6), −.0139 / −.0168 | 5 (4), +.0532 / +.0159 |
| Pairs with two eligible earlier windows | 61 (7), −.0231 / −.0201 | 13 (7), −.0963 / +.0045 |
| Same pairs, 8 s early | 61 (7), −.0610 / −.0436 | 13 (7), −.1231 / −.0321 |
| Refit excluding dates with disputed credits | 114 (5), +.0118 / +.0249 | 30 (6), −.1054 / +.0303 |
| Planted .4 pull, refit | 168 (7), +.0181 / +.0240 | 35 (7), +.0225 / +.0455 |

The strong planted signal beat all but 6/128 and 4/128 assignments
including ties. This manipulation changes the **target vectors**.
It does not establish sensitivity to a small physical response.
[test_method.py](test_method.py) also checks pure waves, an imposed
phase jump, weak targets, sample boundaries and date weighting.

The median time back was 58 s and 28 s. Median absolute differences were
10.84° and 12.65° in cycle phase, .01 Hz in both stages, and 6.25 and
25.59 m in depth. In development 66 arrival fits and 64 earlier fits
hit a grid limit, versus 6 and 9 later. Future amplitudes below 1°
stayed in (31 and 39 in development, 7 and 9 later). Additional starts
were marked before the end of 136 arrival and 53 earlier windows in
development, 27 and 13 later. The checks using later clicks are
retrospective. Blank roles on 133b cannot corroborate a caller.

## Individual checks

In the S19A CSV, compare `ICI1` through `ICI4` for rows 1335 and
1476, then 2486 and 2199, then 2490 and 2203. The maximum absolute
gap differences in milliseconds are .0520, .0594 and .0671. Rows 2686
and 2756 give 1.9653 ms, close to the 2 ms limit. Rows 2690 and 2760
give .5518 ms. The two later wearer starts follow from subtracting
`TsTo` on 2686 from 2687 and 2690 from 2691. These locators describe
individual examples chosen after inspection.

For the 078a example, use the last native sample strictly before row
1335 (zero-based k = 31930). On the verified file the two consecutive
one-second differences in pitch are −5.0875° and −5.7314°. The second
interval includes the fractional tick just before the click.

```sh
"$P" -I -c 'import sys, numpy as np
from scipy.io import loadmat
y = loadmat(sys.argv[1], variable_names=["pitch"])["pitch"].ravel()
print(np.degrees(np.diff(y[[31920,31930,31940]])))' "$D/S06/sw15_078aprh10.mat"
```

## Why a different shift cannot pass

**Post-replay identity.** Hold the seven later dates, matches and history
predictions H fixed. Write r for the date-balanced mean of observed minus
H at arrivals and s for the same quantity at comparison times. With any
two-component shift v, the forecasts are H + v and H − v. Expanding the
squared errors gives arrival gain A and mean paired gain P.

```text
A(v) = 2r · v − |v|²
P(v) = (r − s) · v − |v|²
A(v) + P(v) = |3r − s|² / 8 − 2 |v − (3r − s)/4|²
```

From the seven date means, r ≈ (−.080764, −.222665) and
s ≈ (−.068387, −.701703). The learned v was (.056251, .070566).
The first term on the right in the last line is about .003922435.
The second can only reduce the sum. A ≥ .01 and P > 0 would require
a sum above .01. The bound varies from .00142 to .05323 after dropping
a date. It is specific to these data.

Even without the .01 threshold, take A on all seven dates, A without
091a, and P without 091a (same training). Their linear coefficients
average to zero with positive weights .168362, .310027 and .521611,
respectively, shown rounded. Their weighted gain therefore equals
−|v|². No shift can improve all three. [bound.py](bound.py) uses the
exact cross products of the printed coefficients to obtain the weights.
Rounding the input means by at most 5 × 10⁻¹⁰ per component changes the
bound by less than 10⁻⁸ and leaves all three cross products positive.

This strengthens the [planned check](checks.md#falsification). In the
historical test, even separately, no common vector improves arrivals on
all of 097a, 103a and 115b, or pairs on all of 100b, 133a and 134a.
The `conflict` lines print the corresponding coefficients and weights.
These are descriptions of this prediction family with H held fixed.

```sh
# With only the seven rounded mean residuals included in the script
python3 -I experiments/pitch-phase/bound.py
# Also verify them against every pair in the historical log
"$P" -I "$A/bound.py" "$D/replay.txt"
```
