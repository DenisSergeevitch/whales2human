# The historical rhythm rule suggested a wrong name on 81 of 146 pooled calls

[Plan 6ec32dfb7](id-calffull-plan.md) · [Dates](id-calffull-days.csv) · [Matched cells](id-calffull-cells.csv) · [Replay](id_calffull.py) · [Independent check](id_calffull_check.py)

All 160 pooled labels in Gero, Whitehead & Rendell's S24G workbook
have exactly one [S01](../SOURCES.md#s01-dominica-dialogues) match
using the corrected [#1950](caller-truth-screen.md) key. The 14 visible
pooled 3R calls still produce no suggestions. The **146 additional
links** are the primary sample. On S01, 26 are noise and 39 more
lack two eligible names. Both chronological [#1275](caller-by-type/plan.md)
rules issue 81 unique suggestions and abstain 65 times. This is
81/146 (55.5%) on new links, 81/160 (50.6%) on all pooled rows.

Neither 6070 nor 6068 has an individual template. For either ID,
or any allocation across calls, **81–81 wrong names, 0–0 correct**.
No assignment is needed to score those errors. This tests the risk
of forcing a choice from a historical gallery. It cannot verify
the individual behind a pooled label. The first pooled date already
has six wrong names among seven additional and two visible calls.

| Additional links by day | Calls | Suggestions | Wrong adult label, rhythm | Wrong adult label, frequency |
|---|---:|---:|---:|---:|
|2008-05-05|7|6|6|6|
|2009-02-11|7|6|3|6|
|2010-02-12|13|4|2|2|
|2010-03-03|10|3|3|3|
|2010-03-04|109|62|49|56|
|Total|146|81|63|73|

Rhythm shifts ten errors away from [adult-labelled names](gero2016-paper-check-output.txt)
with no improvement in total errors. The difference ranges from −10
to −3 leaving out each date with references fixed. Only two dates
contribute to the difference. One date supplies 62 of 81 predictions.

On 10 shared day/type/click-count cells, 72 pooled calls and 109
eligible named controls receive suggestions. Weighting each cell by
its pooled count gives 57/72 wrong adult suggestions by rhythm versus
59.15/72 for named controls, and 64/72 versus 61/72 by frequency.
Correct labels can be available for controls. The other nine pooled
suggestions have no matched control. These descriptive comparisons
cannot distinguish developmental differences, social context or
source-assignment error. The workbook uses photo presence and pulse
intervals. It reuses the same recordings as S01.

## Which earlier bounds apply?

In local calfset (99f8518fe), the unit F bounds allowed 0–123
issued, 0–101 rhythm adult errors, 0–112 frequency adult errors
and a difference of −13 to +2. All apply and contain the observed
counts. The tighter 17–123 issued bound assumed identical noise
status. That assumption fails. Among the 146, 118 are typed in both,
16 noise in both, 10 typed only in S24G and two typed only in S01.
The observed value happens to fall inside that interval. The replay
keeps the original S01 types throughout.

Next test an explicit unknown option calibrated on disjoint known
and withheld names, with both rejection and retained correct choices
measured on independent encounters. These five dates are spent.

## Replay

Supply the two files in [#1950](caller-truth-screen.md) under
../inputs. Python 3.11 and openpyxl. The second program uses direct
raw comparisons within 1e-12 seconds, reconstructs historical profiles
and counts non-adult labels by complement. Both runs are local.

```sh
python3 -IB experiments/id_calffull.py ../inputs
python3 -IB experiments/id_calffull_check.py ../inputs
git diff --exit-code -- 'experiments/id-calffull-*.csv'
```
