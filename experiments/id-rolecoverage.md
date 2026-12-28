# Unequal recovery of the two worksheet roles in mixed tag seconds

[Plan](id-rolecoverage-plan.md). The frozen count search
missed 98 of 188 Focal 0 marks versus five of 226 Focal 1 marks
on channel one. Giving it the worksheet count reduced the first
loss to 42 and left the second at five. This is a coverage problem
when reconstructing marked exchanges from peaks. **Whether role
adds information beyond recorded level remains unresolved.**

## Matched seconds

Keep all 66 seconds with both flags from the 139 eligible seconds in
[#3442](https://github.com/DenisSergeevitch/whales2human/pull/3442).
Each contains two worksheet rows. Each retained peak credits its
nearest mark within 2 ms. Compare fractions recovered within each
role and then average differences equally across seconds. Totals
below separately weight every mark equally. Signs count seconds
favoring Focal 1, equal, favoring Focal 0.

|Channel and count|Focal 1 /226|Focal 0 /188|Difference in percentage points|Signs|Unmatched picks|
|---|---:|---:|---:|---|---:|
|1 estimated|221|90|52.0|41 / 24 / 1|33 / 344|
|1 supplied|221|146|19.9|23 / 41 / 2|47 / 414|
|2 estimated|221|85|53.9|42 / 23 / 1|33 / 339|
|2 supplied|221|145|21.6|24 / 39 / 3|48 / 414|

The supplied count is a privileged diagnostic. It changes the prefix
length in both directions. Unmatched peaks could include real clicks.
Six peaks per channel and method had multiple nearby marks, none
equidistant. One second contained tied marks.

|Estimated count subset|Seconds|Channel 1 difference, pp|Channel 2 difference, pp|
|---|---:|---:|---:|
|All marks >10 ms apart within second|53|51.3|52.2|
|Excluding partial annotations|63|51.3|53.3|
|Fewer Focal 1 marks|22|42.2|46.7|
|Same number|11|48.8|48.8|
|More Focal 1 marks|33|59.6|60.4|
|Cluster 0|18|52.8|52.8|
|Cluster 1|9|68.9|68.9|
|Cluster 2|20|62.9|62.9|
|Cluster 3|1|100|100|
|Cluster 5|18|27.9|34.9|

The directional criterion passed. Omitting one cluster at a time
gave 47.2–61.0 and 50.0–61.0 points respectively. Both channels are
dependent measurements from the same March 2, 2015 sw061b deployment.

## Level confounding

Focal 1 had the higher median recorded RMS in 62 and 60 seconds
respectively. Reordering by louder median gave differences of 49.0
and 49.3 points with predicted counts and 16.8 and 17.1 with supplied
counts. Short RMS windows can include energy from other impulses.
Only nine and eight seconds had an isolated pair within 3 dB.
Every selected pair had both marks recovered under both rules.
Seven and six pairs respectively came from cluster 5. There are no
discordant comparable pairs from which to estimate a residual effect.

Focal 1 coincides with Whale code 1 here. Focal 0 pools other codes.
Level could have influenced the annotations themselves. Neither the
flags nor the number of rows establish physical sources. The
[#2270 plan](https://github.com/SeiOkami/whales2human/blob/846659d6b99da319bd62f0c46a0d0e63c4c41eea/experiments/quorum-overlap-witness/plan.md)
raises a separate delayed-copy question. We do not adjudicate copies.
Crop placement follows the inferred [#914 join](stereo_caller_label.py).

## Replay

After review, all scripts use the cleaned #3442 inputs. The support
helper verifies S19A and reconstructs the #914 clip origins, mark
positions and Focal flags in memory. It sorts marks by sample then
worksheet line within each second. Measured RMS and recovery credits
follow that order. The scalar check independently accumulates intervals
and checks both channels and count rules. All retained fields matched
the original 264 decisions in each of the two analyses.

Supply Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment)
and Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips) as in
[the manifest](stereo-caller-label.sha256) under INPUT. Place
[id-taggrid-support.csv](https://github.com/alitsvin/whales2human/blob/f00c3743b0765293e10a420016862ed5ecda1f53/experiments/id-taggrid-support.csv)
and [id-taggrid-decisions.csv](https://github.com/alitsvin/whales2human/blob/f00c3743b0765293e10a420016862ed5ecda1f53/experiments/id-taggrid-decisions.csv)
in PRIOR. Python 3.11.6, NumPy 2.3.5, SoundFile 0.13.1.

```sh
s=PRIOR/id-taggrid-support.csv
d=PRIOR/id-taggrid-decisions.csv
python -IB experiments/id_rolecoverage_support.py INPUT "$s" | cmp - experiments/id-rolecoverage-support.txt
python -IB experiments/id_rolecoverage.py INPUT "$s" "$d" | cmp - experiments/id-rolecoverage-results.txt
python -IB experiments/id_rolecoverage_check.py INPUT "$d"
git diff --exit-code -- 'experiments/id-rolecoverage-*.csv'
```

[Credits and levels](id-rolecoverage-decisions.csv) and [all subsets](id-rolecoverage-summary.csv).

## Post hoc follow-up

[Second-channel rescue at equal proposal budgets](id-stereorescue.md)
checks how many missed marks can be added from the other channel
or from subsequent first-channel peaks after the primary analysis.
