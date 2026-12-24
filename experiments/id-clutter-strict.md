# Does an event filter benefit from stricter detection?

T-1480 · @alitsvin with Codex · [Post-review plan 9cf3c105f](id-clutter-strict-plan.md) · [Code](id_clutter_strict.py)

**Reject the strict refit.** It recovered 98 of 592 interleavings
and issued 378 alerts. Precision (25.93%) and recall (16.55%) both
missed the planned minima of 50% and 20%. Exact F1 fell from 0.2574
to 0.2021. The refit trailed the original after every group deletion
and every known-date deletion.

## What changed

Thanks to @yesetsissenov for testing stronger detection in
[#1477](https://github.com/DenisSergeevitch/whales2human/pull/1477).
We already knew the results of that review, the fixed detector audit,
[the original filtering study](id-clutter.md) and the forward pass in
[#1508](https://github.com/DenisSergeevitch/whales2human/pull/1508).
The new question is whether refitting the event filter on strict
detections improves the final four-click search. The same recordings
informed the settings, so this is an exploratory check.

Use all 61.74 minutes of first-channel [S62R](../SOURCES.md#s62r-remote-codas)
Remote recordings shared by Gubnitsky et al. with annotations from
Project CETI, DSWP and the University of Haifa. Original uses an 8×
noise threshold and ±6 ms amplitude-ordered suppression followed by
the learned filter. Strict alone uses the #1477 review function
unchanged (24× and ±10 ms). Refit recomputes the original features
including neighbors on these strict detections, then learns the filter
again. Forward takes original learned survivors in time order and
ignores peaks through 10 ms after the last survivor.

Hold out each entire recording group. In both learned pipelines use
only the other 13 groups for scaling, logistic fitting and the cutoff
retaining at least 80% of matched training peaks. These are offline
searches with access to future audio. Use one fixed timing, level and
shape classifier trained on 2,062 [S04](../SOURCES.md#s04-may-recordings)
windows. Emit ABAB or ABBA at winning probability ≥0.80. Rematch
one-to-one within ±2 ms. Each hit needs the exact four consecutive
eligible worksheet marks and the correct partition.

## Peak selection and exact recovery

Event recall uses all 5,820 marks. Missing and interrupted count
positive windows by first failure. No additional positives failed
the span, edge, feature or duplicate checks. Of the intact windows,
the classifier withheld 117, 146, 122 and 122 respectively and
never emitted the wrong partition on an intact positive.

| Search | Peaks | Matched | Event precision | Event recall | Windows | Missing | Interrupted | Intact |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original |7922|4109|51.87%|70.60%|4084|287|57|248|
| Strict alone |19749|5279|26.73%|90.70%|15791|124|162|306|
| Refit |7146|3962|55.44%|68.08%|3419|344|28|220|
| Forward |7677|4084|53.20%|70.17%|3834|298|37|257|

| Search | Hits / alerts | Gained / lost vs original | Precision | Recall | F1 | Nonmatches/min |
|---|---:|---:|---:|---:|---:|---:|
| Original |131/426|0/0|30.75%|22.13%|0.2574|4.78|
| Strict alone |160/1601|62/33|9.99%|27.03%|0.1459|23.34|
| Refit |98/378|19/52|25.93%|16.55%|0.2021|4.54|
| Forward |135/428|4/0|31.54%|22.80%|0.2647|4.75|

Compared with original, the refit lost 147 matched peaks. Missing
marks cost 57 more windows, while interruptions cost 29 fewer.
This left 28 fewer intact windows, and abstentions increased by five.
The improvement in event precision did not carry over to exact
four-click precision. The strict detector alone reproduced the
#1477 sensitivity result. The forward control reproduced #1508.
Neither control met both precision and recall minima.

## Robustness with held-group predictions fixed

The first five numeric columns describe the omitted group. The last
three show pooled F1 differences on the remaining files. O denotes
original, S strict alone, R refit and F forward. Group names use
the first filename suffix. Omitting group 203, which supplied 305
positives, reversed the apparent F1 advantage of refit over strict
alone. Its absence did not reverse the primary comparison.

| Omitted | Positives | O hits / alerts | S | R | F | R − O | R − S | R − F |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|027|92|27/27|48/48|19/20|27/27|-0.047219|+0.075041|-0.055584|
|037|33|2/37|4/87|3/31|2/35|-0.062439|+0.059207|-0.069699|
|070|0|0/1|0/1|0/0|0/1|-0.055559|+0.056076|-0.062904|
|086|7|5/5|0/1|0/0|5/5|-0.046966|+0.057078|-0.054406|
|093|0|0/3|0/21|0/3|0/3|-0.055439|+0.055359|-0.062798|
|104|13|1/13|3/45|3/26|3/28|-0.058015|+0.057009|-0.065581|
|131|7|0/1|1/5|1/4|0/1|-0.057112|+0.056489|-0.064504|
|157|12|0/2|0/3|0/1|0/2|-0.056149|+0.057883|-0.063583|
|163|27|3/11|5/36|5/14|3/11|-0.061009|+0.054675|-0.068624|
|181|39|4/12|8/54|3/12|4/12|-0.055922|+0.061985|-0.063635|
|203|305|79/297|78/1240|59/261|81/291|-0.056931|-0.060017|-0.061648|
|213|40|0/3|0/37|0/0|0/1|-0.057965|+0.059524|-0.065039|
|232|1|0/0|0/2|0/0|0/0|-0.055350|+0.056152|-0.062695|
|239|16|10/14|13/21|5/6|10/11|-0.048737|+0.059839|-0.055560|

### Date sensitivity

Additional descriptive check using the [existing file/date crosswalk](reply-profile-plan.md#scope-and-prior-information).
Thirteen files map to nine dates. Twenty remain unresolved.
Each row removes only the named files from evaluation and leaves
the fitted models unchanged. Unknown dates may overlap known ones.
The columns follow the same convention as the group table.

| Omitted | Positives | O | S | R | F | R − O | R − S | R − F |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|2022-07-09|92|27/27|48/48|19/20|27/27|-0.047219|+0.075041|-0.055584|
|2023-03-01|0|0/1|0/1|0/0|0/1|-0.055559|+0.056076|-0.062904|
|2023-03-02|7|5/5|0/1|0/0|5/5|-0.046966|+0.057078|-0.054406|
|2023-03-03|0|0/0|0/0|0/0|0/0|-0.055306|+0.056143|-0.062644|
|2023-03-04|13|1/13|3/45|3/26|3/28|-0.058015|+0.057009|-0.065581|
|2023-03-07|12|0/2|0/3|0/1|0/2|-0.056149|+0.057883|-0.063583|
|2023-03-10|24|0/0|2/35|0/0|0/0|-0.056393|+0.059109|-0.063896|
|2023-03-13|31|5/20|0/78|3/15|6/21|-0.054972|+0.052077|-0.060901|
|2023-03-15|1|0/0|0/2|0/0|0/0|-0.055350|+0.056152|-0.062695|
|dated|180|38/68|53/213|25/62|41/84|-0.041009|+0.081661|-0.048128|
|undated|412|93/358|107/1388|73/316|94/344|-0.099840|-0.063109|-0.103994|

### Refit losses by file

Each positive contributes to exactly one of missing, interrupted,
ineligible, withheld, wrong or hit. Gain and loss count changed exact
hits relative to original by reference window. Prefix CETI23 except
CETI22-027. The script prints the same breakdown for all four searches,
including peak counts and matched marks.

| File | Positives | Missing | Interrupted | Ineligible | Withheld | Wrong | Hits / alerts | Gain / loss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|027|92|58|0|0|15|0|19/20|6/14|
|037|27|16|6|0|4|0|1/21|1/0|
|038|6|4|0|0|0|0|2/10|0/0|
|070|0|0|0|0|0|0|0/0|0/0|
|086|7|7|0|0|0|0|0/0|0/5|
|093|0|0|0|0|0|0|0/3|0/0|
|093b|0|0|0|0|0|0|0/0|0/0|
|104|0|0|0|0|0|0|0/0|0/0|
|109|10|8|0|0|2|0|0/17|0/0|
|116|3|0|0|0|0|0|3/9|2/0|
|131|7|4|0|0|2|0|1/4|1/0|
|157|12|0|2|0|10|0|0/1|0/0|
|163|17|1|1|0|10|0|5/8|2/0|
|163b|9|0|1|0|8|0|0/2|0/0|
|163c|0|0|0|0|0|0|0/4|0/0|
|164|1|1|0|0|0|0|0/0|0/0|
|181|6|3|0|0|0|0|3/4|0/1|
|184|24|24|0|0|0|0|0/0|0/0|
|190|9|3|0|0|6|0|0/8|0/0|
|192|0|0|0|0|0|0|0/0|0/0|
|203|68|47|4|0|7|0|10/43|0/7|
|203b|36|13|1|0|10|0|12/21|0/6|
|203c|2|2|0|0|0|0|0/5|0/1|
|205|5|5|0|0|0|0|0/0|0/0|
|213|33|12|0|0|21|0|0/0|0/0|
|213b|7|7|0|0|0|0|0/0|0/0|
|221|0|0|0|0|0|0|0/3|0/0|
|222|61|49|1|0|5|0|6/63|2/8|
|223|77|35|8|0|8|0|26/108|5/0|
|224|30|24|1|0|3|0|2/6|0/3|
|225|26|10|2|0|11|0|3/12|0/2|
|232|1|0|1|0|0|0|0/0|0/0|
|239|16|11|0|0|0|0|5/6|0/5|

Overlapping windows reuse peaks. The recording groups approximate
encounters. Unmarked detections can be genuine calls. Lower worksheet
agreement cannot tell us whether the missing signals belong to any
particular source or how well a detector works on continuous audio.
A fresh, independently adjudicated recording set would be needed for
that evaluation.

## Replay

Use the [original environment, manifests and pinned scripts](id-clutter.md#replay).
The new script verifies all three dependency hashes. The printed
file columns are arm, file, group, positives, missing, interrupted,
span, coverage, withheld, wrong, intact, hits, alerts, gained, lost,
peaks and matched peaks. The four final checks returned false, zero
group wins, false and false.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_clutter_strict.py ../inputs \
  ../research-id-bootstrap/experiments/id_bootstrap.py \
  ../research-id-detector/experiments/id_detector.py
```
