# W01 ending forecast: sensitivity to the threshold, start click and allowance

Status: **exploratory sensitivity analysis** of the launch rows. The launch
settings were inspected on these same files before this sweep was written, and
no new encounter is added. It tests whether the [W01](../discoveries/closing.md)
matched advantage depends on the specific 100 ms gap, the stop at click nine or
the at-most-two allowance.

## Question and disclosure

[W01](../discoveries/closing.md) fixes one rule: from click nine onward, take
the first gap of at least 100 ms and predict at most two further clicks. It beat
same-date peers matched on click number, elapsed time and pace in Dominica and
the main Pacific sample. The 100 ms value, the click-nine start and the
two-click allowance were all chosen in earlier exploration. This sweep changes
one of them at a time and reports the full grid; it is not a confirmation on
unseen encounters.

## Data and fixed parts

- [S01](../SOURCES.md#s01-dominica-dialogues) development dates only: 7 dates,
  115 eligible calls, 74 forecasts at the launch setting.
- [S02](../SOURCES.md#s02-pacific-codas): 47 dates, 354 eligible calls, 285
  forecasts at the launch setting.
- [S03](../SOURCES.md#s03-galapagos-codas) has no within-date matches at the
  launch setting, so it cannot inform this comparison and is not swept.
- Eligibility `opening()` and the same-date peer matching stay exactly as in
  [closing.py](closing.py); the SHA-256 checks there run before reading.
- One parameter changes per row: the trigger threshold (60 through 200 ms at
  start click 9 and allowance 2), the starting click (9 through 12 at 100 ms and
  allowance 2) or the allowance (at most 0 through 4 at 100 ms and click 9).
  The starting click is the gap ending at that click; starts after click nine
  use only information available by then.
- Peers must not have crossed the same threshold before the target click and
  remain within 100 ms elapsed time and 10 ms pace. The score is the fraction
  hit, the expected count from up to three nearest peers, and the equal-weight
  mean per date. `w/t/l` counts matched dates whose observed fraction is above,
  equal to or below the expected fraction. `p` is an exact two-sided sign test
  over the discordant dates, ignoring ties.

## Commands and expected output

From the repository root with the inputs from [the experiments README](README.md):

```sh
python3 -I experiments/closing_sensitivity.py \
  --dominica "$D/S01/sperm-whale-dialogues.csv" \
  --pacific "$D/S02/pacific_coda_data.csv" \
  --csv experiments/closing-sensitivity.csv
python3 -I experiments/closing_sensitivity_check.py \
  --dominica "$D/S01/sperm-whale-dialogues.csv" \
  --pacific "$D/S02/pacific_coda_data.csv"
```

The first command checks the launch counts before printing the grid and writes
17 rows per source to [closing-sensitivity.csv](closing-sensitivity.csv). It
must start with `dominica: launch setting reproduced, 74 issued, 71 hits,
52/54 matched` and `pacific: launch setting reproduced, 285 issued, 268 hits,
123/129 matched`. The second command does not import `closing.py`; it
reimplements the rule and must print `OK: 34 saved grid rows match the
independent recount`. Tested with Python 3.13.0, standard library only.

## Pacific (S02)

Threshold, start click 9, allowance 2:

| Threshold | Issued | Hits | Matched vs expected | Dates | w/t/l | Equal weight | p |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 60 ms | 337 | 292 | 85/99 vs 30.50 | 24 | 15/7/2 | 79.4% vs 35.0% | .0023 |
| 70 ms | 328 | 301 | 114/124 vs 65.00 | 24 | 15/7/2 | 87.3% vs 50.9% | .0023 |
| 80 ms | 314 | 293 | 119/127 vs 86.17 | 25 | 12/12/1 | 87.3% vs 67.3% | .0034 |
| 90 ms | 303 | 285 | 133/139 vs 115.67 | 26 | 9/16/1 | 92.0% vs 76.0% | .0215 |
| **100 ms** | **285** | **268** | **123/129 vs 105.17** | **28** | **9/18/1** | **86.3% vs 70.8%** | **.0215** |
| 110 ms | 249 | 234 | 124/129 vs 115.00 | 27 | 7/19/1 | 92.0% vs 76.4% | .0703 |
| 120 ms | 216 | 204 | 97/103 vs 91.67 | 21 | 4/17/0 | 86.5% vs 76.2% | .1250 |
| 130 ms | 181 | 174 | 79/82 vs 71.67 | 22 | 5/16/1 | 95.5% vs 77.3% | .2188 |
| 150 ms | 108 | 103 | 35/36 vs 31.17 | 19 | 5/13/1 | 94.7% vs 79.8% | .2188 |
| 200 ms | 53 | 49 | 16/17 vs 16.00 | 9 | 1/7/1 | 88.9% vs 88.9% | 1.0000 |

Starting click, threshold 100 ms, allowance 2:

| Start | Issued | Hits | Matched vs expected | Dates | w/t/l | Equal weight | p |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 9 | 285 | 268 | 123/129 vs 105.17 | 28 | 9/18/1 | 86.3% vs 70.8% | .0215 |
| 10 | 178 | 165 | 61/66 vs 46.50 | 17 | 7/9/1 | 83.3% vs 63.5% | .0703 |
| 11 | 98 | 88 | 29/34 vs 23.33 | 14 | 5/8/1 | 79.8% vs 61.9% | .2188 |
| 12 | 63 | 56 | 15/19 vs 9.33 | 8 | 4/4/0 | 77.1% vs 45.8% | .1250 |

Allowance, threshold 100 ms, click 9:

| Allowance | Issued | Hits | Matched vs expected | Dates | w/t/l | Equal weight | p |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| at most 0 | 285 | 195 | 82/129 vs 14.33 | 28 | 17/10/1 | 55.5% vs 14.7% | .0001 |
| at most 1 | 285 | 261 | 120/129 vs 87.50 | 28 | 15/13/0 | 79.8% vs 51.2% | .0001 |
| **at most 2** | **285** | **268** | **123/129 vs 105.17** | **28** | **9/18/1** | **86.3% vs 70.8%** | **.0215** |
| at most 3 | 285 | 277 | 127/129 vs 115.17 | 28 | 8/20/0 | 97.0% vs 82.1% | .0078 |
| at most 4 | 285 | 283 | 129/129 vs 119.83 | 28 | 7/21/0 | 100.0% vs 84.8% | .0156 |

## Dominica development dates (S01)

The launch setting reproduces 52/54 vs 32.67 expected (equal weight 94.4% vs
68.1%, 4 dates above and 1 equal). The direction is the same for thresholds 60
through 130 ms (for example 55/59 vs 26.83 at 90 ms, 50/50 vs 37.17 at 110 ms),
for starts 10 through 12 (50/52 vs 30.67 at click 10), and for allowances 0
through 3. At 150 ms and 200 ms every call and peer hits (36/36 vs 36.00 and
16/16 vs 16.00), so the comparison saturates. The five dates are too few for a
useful date-level sign test (smallest p = .0625).

## What this says and does not say

- The Pacific matched advantage is not a narrow product of 100 ms, click nine
  or the two-click ceiling: it is positive at every threshold from 60 to
  150 ms, at starts 9 to 12, and at allowances 0 to 3. The equal-weight per-date
  difference and the direction of date-level wins are the same across the grid.
- The strongest relative gap in Pacific is at an allowance of zero (the call
  ends on the long gap: 82/129 vs 14.33 expected). That is a different claim
  from the failed exact-one forecast in [F03](../theories/failed/one-click-left.md),
  which predicts a point value rather than a ceiling.
- The advantage disappears at 200 ms (Pacific 16/17 vs 16.00 expected, 53 issued
  calls on 9 matched dates). This is underpowered and says only that the test
  no longer separates the forecast from peers at that threshold.
- The grid reuses the same 354 Pacific and 115 Dominica eligible calls; the
  rows are not independent, ties dominate the date-level test at some settings,
  and nothing here is a new encounter or a biological boundary. The specific
  values remain a choice for a new sample.

## Decision

No discovery changes. This is a recorded sensitivity analysis qualifying
[W01](../discoveries/closing.md): the rule's settings are not special within
60–150 ms, earlier/later slower gaps do not rescue the 200 ms threshold here,
and confirmation still requires independent encounters.
