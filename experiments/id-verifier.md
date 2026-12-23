# Pair verification names 20 of 190 missing IDs

@alitsvin with Codex · T-1538 · [Frozen plan](id-verifier-plan.md) at 97c174f05

**Retire the 0.80 rule.** The full model exceeded the 10% limit by one
false acceptance. Known-only precision was high, but the model correctly
named only 5 of 133 known trials for 5560. The single peak model abstained
on every missing ID and missed the 25% correct coverage target.

| Model | Missing named | Known right | Wrong | Withheld | Known precision | Correct coverage |
|---|---:|---:|---:|---:|---:|---:|
| Full |20/190 (10.53%)|143|2|248|98.62%|36.39%|
| Peak |0/190|22|0|371|100%|5.60%|

These rates describe different denominators. Precision uses only issued
names on known trials (target 90%). In this artificial mixture only
143/165 full-model names were right including missing trials. The 393
known controls repeat clips, with 234 from Jan 23 alone. The comparison
to [#1407](id-unknown.md) (39 false, 124 known hits) is descriptive.
Features, fitting and gate all changed. The single peak control here
learns from pairs, unlike the nearest median rule reviewed in #1410.

## Held dates and IDs

Known counts are right / wrong / withheld. Peak had zero false accepts
in every row. The omitted-ID rows group known trials by the absent name,
the actual-ID rows by the clip's catalogue label. Both groupings count
the same missing trials for a given ID.

| Group | Full missing named | Full known | Peak known |
|---|---:|---:|---:|
| Jan 23 |8/78|92/0/142|20/0/214|
| Jan 26 |2/9|3/0/6|0/0/9|
| Feb 3 |7/47|15/0/79|0/0/94|
| Feb 7 |0/12|3/0/9|0/0/12|
| Feb 17 |3/16|3/2/11|2/0/14|
| Feb 18 |0/28|27/0/1|0/0/28|
| Omitted 5560 |7/66|50/0/37|21/0/66|
| Omitted 5561 |9/45|39/2/55|1/0/95|
| Omitted 5703 |2/49|5/0/61|0/0/66|
| Omitted 5727 |2/30|49/0/95|0/0/144|
| Actual 5560 |7/66|5/2/126|0/0/133|
| Actual 5561 |9/45|18/0/87|2/0/103|
| Actual 5703 |2/49|81/0/10|15/0/76|
| Actual 5727 |2/30|39/0/25|5/0/59|

Dropping each date's scores without refitting reverses the full verdict
three times. Peak retains zero false accepts and 100% known precision
throughout, failing on coverage every time. All rates below are percentages.

| Drop | Full false | Precision | Coverage | Full passes | Peak coverage |
|---|---:|---:|---:|---|---:|
| Jan 23 |10.71|96.23|32.08|No|1.26|
| Jan 26 |9.94|98.59|36.46|Yes|5.73|
| Feb 3 |9.09|98.46|42.81|Yes|7.36|
| Feb 7 |11.24|98.59|36.75|No|5.77|
| Feb 17 |9.77|100|37.14|Yes|5.31|
| Feb 18 |12.35|98.31|31.78|No|6.03|

## Fold audit

Reuse [#1399](id-pulse.md) and #1407. Of 362 mono clips, 257 matched
and 231 had IDs on nine dates. Original eligibility leaves 190 clips
on six dates in 2005, each tested once as missing. Remove the entire
held date and omitted ID before fitting. Every gallery supplies four
same-ID and six distinct-ID cells. Use only different-date pairs,
weight each class equally, then each cell equally within class, then
each pair equally within cell. Fit weighted scaling and L2 logistic
regression to absolute differences of nine padded normalized audio
gaps, 30 profile bins and the strongest integer lag, or just that lag.
At clip end average pair probabilities within each candidate date then
equally across its dates. Issue the unique top name at or above 0.80.
This balanced score has no calibration guarantee.

Training pairs are same / different. Known columns again give right /
wrong / withheld. Peak never named a missing ID.

| Held | Hidden | Gallery clips | Training pairs | Full missing named | Full known | Peak known |
|---|---:|---:|---:|---:|---:|---:|
| Jan 23 |5560|91|404/2871|5/22|35/0/21|19/0/37|
| Jan 23 |5561|120|1534/4348|1/19|35/0/24|1/0/58|
| Jan 23 |5703|125|1777/4217|2/21|2/0/55|0/0/57|
| Jan 23 |5727|139|1745/5888|0/16|20/0/42|0/0/62|
| Jan 26 |5703|174|3816/7911|0/1|3/0/5|0/0/8|
| Jan 26 |5727|200|4276/11775|2/8|0/0/1|0/0/1|
| Feb 3 |5560|123|1127/4292|1/23|10/0/14|0/0/24|
| Feb 3 |5561|154|2251/6861|6/22|3/0/22|0/0/25|
| Feb 3 |5727|156|2261/6970|0/2|2/0/43|0/0/45|
| Feb 7 |5560|144|1762/6177|0/9|3/0/0|0/0/3|
| Feb 7 |5727|192|3649/10874|0/3|0/0/9|0/0/9|
| Feb 17 |5560|143|1651/6148|1/12|2/0/2|2/0/2|
| Feb 17 |5561|167|2846/8112|2/4|1/2/9|0/0/12|
| Feb 18 |5703|181|3963/8975|0/27|0/0/1|0/0/1|
| Feb 18 |5727|174|3730/7823|0/1|27/0/0|0/0/27|

S01 timing guided anchor selection and pulse spacing influenced catalogue
labels. Shared channels and body size may affect similarity. These dates
have been examined before. No caller or recipient was independently
verified. The next useful evidence would be new dates with independently
identified enrolled and unenrolled callers.

## Replay

Follow [#1399](id-pulse.md) for Sharma et al. S01 and Paradise et al.
S07 inputs, DSWP CC BY 4.0. Use the scripts from this branch with
the parent files at b75edfeab. Tested with Python 3.8.1, NumPy 1.18.4,
SciPy 1.4.1 and scikit-learn 0.22.2.post1.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_verifier.py ../inputs
```

The script first replays the pinned parents including 142 forced hits,
then checks support and training weights and prints both models' counts.

## Post-score check

[Earlier-only training and transfer to the 2007 outsiders](id-verifier-transfer.md) yielded 8/12 and 3/13 false acceptances respectively.
