# Two gains sit near the upper end of shifted training results

[Plan](shift-plan.md) · [Aggregates](shift.csv) · [#3311 assignments and ADEON credits](../ble-joint-assignment/README.md)

The intact replay matches the [policy result](result.txt). The gain over fallback is two recoveries on 143 labelled minutes, +1.04 percentage points with dates equally weighted, and at least one recovery after omitting any scored date. The five-recovery requirement fails.

Only 90 minutes on six of nine dates permit a choice. All six dates have shifts that change training votes. There are 4,864,860 distinct joint sequences of paired labels under rotation and 163,215 distinct combinations of daily vote vectors. Votes need not have equal multiplicity.

In 10,000 draws the mean pooled gain was −0.91, with median zero and central 95% range −5 to +2. The observed pooled gain was reached or exceeded 268 times (2.68%), the equal-date gain 281 times (2.81%) and the minimum omission gain 268 times (2.68%). No draw passed all criteria. Each held date uses its intact outcomes and only other dates' rotated votes. Dates without a choice contribute zero gain.

The comparison suggests that alignment with the features matters on these exports. Rotation preserves per-date paired totals but can move outcomes between panel types or incompatible proposal patterns. Minute spacing is irregular, folds share training data and the policy was motivated by the same archive. These fractions do not establish significance or performance on new recordings.

Run from repository root with Python 3.11. The script prints support and joint pass counts to standard error. CSV gains are in recoveries except for the equal-date fraction.

```sh
python3 -IB experiments/id-blepolicy/shift.py > experiments/id-blepolicy/shift.csv
```
