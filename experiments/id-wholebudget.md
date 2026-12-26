# A gap gate gained matches while losing two-row coverage

Local replay. [Plan f02223185](id-wholebudget-plan.md) · [Code](id_wholebudget.py) · [Per second](id-wholebudget-seconds.csv) · [By file, stratum, day and omitted day](id-wholebudget-summary.csv)

**Removing k failed the planned test.** At one pick per complete
second on average in each file, retaining the gate recovered 26
more marks on Remote and 43 more on S04. Removing it recovered
two or more marks on each of two rows in 7 and 9 more seconds.
Both directions survived every date-group omission.

## Budget and coverage

Uniform selects rank 1 every second. Gated pools ranks 1..k by
absolute height within each file, with k at the first largest log
drop in peak height. Raw pools all 13 by height. The slots column
for each rule gives the length of the selected prefix in that
second. No use of annotations in selection. Coverage requires
all supplied marks within the second to be matched. Exact coverage
also excludes any surplus. Count nearest worksheet matches within
±2 ms, dividing one credit equally over tied nearest marks.

| Panel, rule | Hits / budget | Unmatched | Picks on unmarked seconds | Full / exact | Both rows ≥1 | Both rows ≥2 |
|---|---:|---:|---:|---:|---:|---:|
| Remote uniform |1236 / 3702|2466|2179|219 / 219|0|0|
| Remote gated |2602 / 3702|1100|495|559 / 411|95|56|
| Remote raw |2576 / 3702|1126|473|532 / 380|104|63|
| S04 uniform |1075 / 3712|2637|2549|222 / 222|0|0|
| S04 gated |2750 / 3712|962|578|666 / 582|85|35|
| S04 raw |2707 / 3712|1005|368|632 / 474|105|44|

Among 1523 / 1163 marked Remote / S04 seconds, 325 / 260 contained
two distinct worksheet rows and 228 / 155 had at least two marks
on each. These include seconds with over twelve entries. Both-row
columns require the stated credit on each row. Over day omissions
raw lost 11–39 / 4–39 hits against gated while gaining 4–8 / 3–6
seconds with both rows ≥2. Remote includes filename proxies, S04
only two dates. Unmarked intervals may contain real clicks.

## Retention on paired windows, percent quiet / loud

Use #2283 within-second order and #2285 outside-second order on
their distinct subsets. Mean percentages weight each paired second
equally. Pooled percentages weight individual marks equally within
each role.

| Panel, order | Seconds | Uniform mean | Gated mean | Raw mean | Uniform pooled | Gated pooled | Raw pooled |
|---|---:|---:|---:|---:|---:|---:|---:|
| Remote internal |316|3.96 / 35.21|28.59 / 62.67|31.34 / 62.62|2.88 / 25.92|26.42 / 62.30|30.79 / 62.76|
| Remote external |107|7.09 / 50.50|33.02 / 70.56|33.02 / 67.45|6.76 / 41.31|32.43 / 69.95|32.88 / 66.20|
| S04 internal |257|3.32 / 39.31|29.18 / 84.82|34.53 / 84.82|2.15 / 28.29|26.47 / 85.79|31.90 / 85.79|
| S04 external |131|6.55 / 44.58|38.56 / 82.40|41.81 / 82.40|5.73 / 34.80|37.28 / 85.14|39.78 / 85.14|

Quiet rows suffered under every rule. The raw internal quiet gain
survived each omitted group, while Remote external mean quiet
retention tied overall and changed direction across omissions.
Repeated recordings, common filtering context and few dates limit
generalization. Rows do not label individuals. No measure of actual
human review time or attribution success.

## Replay

As in #2290 use the #2266 Remote and S04 recordings and worksheets
with Python 3.11+, NumPy 2.3.5, SciPy 1.17.1, SoundFile 0.13.1 and
xlrd 2.0.2. The script checks source hashes and full-grid log gaps.
Separate checks verified quotas per file and the three match counts
on all 2657 shared #2262 seconds using the archived peak positions.
The external order uses the [cleaned #3441 table](https://github.com/alitsvin/whales2human/blob/75182865ba03176d8fad46f9fb122f50725b463b/experiments/id-heldlevel.md)
for #2285. Only minimum and reverse are needed after joining by key.
Worksheet times are reconstructed locally from the original files.

```bash
set -eo pipefail
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/cbdc0af41655b8b630cd8851dcf17b6ff61c961c/experiments/id-gapempty-decisions.csv" -o "$tmp/count.csv"
curl -fsSL "$base/592823efbd0a49ccf719e7bc27412c70dbfa12cd/experiments/id-gridbalance-seconds.csv" -o "$tmp/inside.csv"
curl -fsSL "$base/75182865ba03176d8fad46f9fb122f50725b463b/experiments/id-heldlevel-seconds.csv" -o "$tmp/outside.csv"
python3 -IB experiments/id_wholebudget.py ../inputs "$tmp/count.csv" "$tmp/inside.csv" "$tmp/outside.csv"
git diff --exit-code -- experiments/id-wholebudget-*.csv
```

## What can be grouped after selection?

The [quartet audit](id-fourrecover.md) tested whether the four highest
selected peaks could even support an exact two-plus-two partition.
Only 13/419 Remote and 4/444 S04 ungated proposals met the strict
criterion. Even choosing the best four with annotation access gave
62 and 44. This excludes nearest ties, unlike the fractional count
in the main table.

On [one stereo tag](id-tagfour.md), the 139 picks on channel one
all matched worksheet times. None of the 52 eligible seconds retained
two marks of each role. The tag uses selected seconds with 1–12
entries and a shared deployment budget across crops. It cannot
establish full-recording performance. Both audits were planned
after the main comparison and before their respective scoring runs.
