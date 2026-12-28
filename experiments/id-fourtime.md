# Timing did not consistently improve screening of two-level quartets

[Plan](id-fourtime-plan.md) · [Code](id_fourtime.py) · [Decisions](id-fourtime-seconds.csv) · [Files, dates and omissions](id-fourtime-summary.csv)

**The planned two-way transfer failed.** Timing slightly reduced
Brier error on Remote while losing one exact proposal. On S04 it
retained three more exact proposals while worsening Brier error.
A simple level-gap ranking on Remote retained ten more exact cases
than the timed model at the same inspection budget.

## Probability error on every eligible second

| Test corpus | Exact / all | Source prevalence Brier | Levels Brier | With timing Brier |
|---|---:|---:|---:|---:|
| Remote |37 / 419|0.08139|0.08064|0.08009|
| S04 |26 / 444|0.05601|0.15041|0.15687|

As a descriptive check, mean predicted success on S04 reached
21.45% for levels and 22.13% with timing against 5.86% observed.
On Remote those means were 5.15% and 4.79% against 8.83% observed.
The model trained on the other corpus did not preserve the frequency
of successful proposals. No test-side adjustment was made.

## Issuing half the proposals per file, rounding up

| Test | Ranking | Issued | Refused | Exact | Incorrect or unsupported | Exact withheld |
|---|---|---:|---:|---:|---:|---:|
| Remote |Middle gap|218|201|34|184|3|
| Remote |Levels|218|201|25|193|12|
| Remote |With timing|218|201|24|194|13|
| S04 |Middle gap|228|216|23|205|3|
| S04 |Levels|228|216|22|206|4|
| S04 |With timing|228|216|25|203|1|

On Remote, dropping July 9, 2022 reversed the Brier gain against
levels to a loss of 0.00038. Over all Remote group omissions, timing
changed exact counts by −2 to +1 against levels and −10 to −6
against the gap. On S04 timing worsened Brier on both dates and
gained one or two exact cases over levels. Against the gap it lost
one on May 23 and gained three on May 20. Every omission retained
at least seven positives. Groups include filename proxies on Remote.
These repeatedly used recordings and adjacent windows do not give
independent validation on new encounters.

## What was predicted

Use the [#2291 file budget](https://github.com/alitsvin/whales2human/blob/a8c184edf17cb7416ec09c8a62aafd1c36eccf96/experiments/id-wholebudget.md)
pooling raw peaks by height. For seconds receiving at least four
picks, group the strongest two and the weakest two issued.
Exact requires two worksheet rows in the second, each pair matching
one different row at distinct unique nearest times within ±2 ms.
Repeated same-row proposals and missing matches remain failures.
No caller or individual attribution follows from a worksheet row.

Train on S04 to test Remote and reverse. Levels use three consecutive
differences of descending log heights. Timing adds two log pair
durations and overlap divided by the span. No ranking changes the
proposed groups. The known gap result came from a local exploratory
screen on these same cases. Its quartet positions, labels and gap
decisions matched the full replay.

## Replay

Use #2266 Remote and S04 audio and worksheets in the repository
manifests, Python 3.11+, SciPy 1.17.1, NumPy 2.3.5, SoundFile 0.13.1
and xlrd 2.0.2. The script checks source hashes. A separate Newton
solver reproduced all model predictions within 5e-9. A second run
reproduced both CSVs byte for byte.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/a8c184edf17cb7416ec09c8a62aafd1c36eccf96/experiments/id-wholebudget-seconds.csv" -o "$tmp/slots.csv"
python3 -IB experiments/id_fourtime.py ../inputs "$tmp/slots.csv"
git diff --exit-code -- experiments/id-fourtime-*.csv
```
