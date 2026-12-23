# A lower grouping cutoff recovers more names but still assigns missing ones

Post hoc review of [T-1519](id-joint.md) after @yesetsissenov's
level-only comparison on #1472. @alitsvin with Codex ·
[Replay](id_joint_levels.py). Preliminary local scores on positive
windows had already been seen. The same recordings and labels are
reused throughout. This check provides no independent validation.

**None of 12 settings cleared all three review checks.** We asked for
at least 80% joint precision, at least 20% recall over all 77 true
interleavings and at most 10% false naming attempts **among positives
that reached the naming step** when one true ID is removed. This last
denominator is stricter than the [frozen test](id-joint-plan.md).
The original S04 TLS rule issued 7/154 masked attempts overall but
7/30 (23.33%) after grouping. Only 15 positive windows reached naming,
each tested twice. The original recall failure stands.

## How the cutoff changes the result

On the Remote-trained timing and level model (TL), selecting the
grouping cutoff on the training data gave 24/26 exact assignments
(92.31%) and 24/77 recall (31.17%). It issued 9/70 masked attempts
after grouping (12.86%). With the same cutoff it also split 11 single
row windows and assigned two names to one of them. At the original
0.80 cutoff, Remote-trained L and TL both made 17/18 correct assignments
and issued 5/44 masked attempts (11.36%), the lowest conditional rate.

Each model sees 142 windows, including 65 Other. A correct group means
the exact ABAB or ABBA partition. A correct assignment also requires
both names on the correct tracks. The pairs column counts distinct worksheet
row pairs with any correct assignment. The last two columns count
false proposals on a **separate** set of 220 windows from 73 isolated
single-row crops. Splits are proposed partitions. Named splits are
the subset also given two names.

| Training | Model | Cutoff | Correct / grouped | Exact / named | Recall | Pairs | Masked / grouped attempts | Single splits | Named splits |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S04 | L |.80|4/5|1/2|1.30%|1|3/8|0|0|
| S04 | TL |.80|8/8|5/6|6.49%|5|3/16|0|0|
| S04 | TLS |.80|15/15|9/10|11.69%|6|7/30|1|1|
| Remote | L |.80|22/23|17/18|22.08%|7|5/44|1|1|
| Remote | TL |.80|22/23|17/18|22.08%|7|5/44|1|1|
| Remote | TLS |.80|23/24|14/15|18.18%|8|8/46|0|0|
| S04 | L |.120267|35/42|23/27|29.87%|8|10/72|9|2|
| S04 | TL |.177588|35/40|23/26|29.87%|8|11/76|3|2|
| S04 | TLS |.137991|46/50|25/34|32.47%|12|23/96|2|1|
| Remote | L |.203977|36/43|25/29|32.47%|10|12/74|10|1|
| Remote | TL |.246783|35/39|24/26|31.17%|9|9/70|11|1|
| Remote | TLS |.241486|48/50|25/32|32.47%|12|17/96|6|1|

The conditional denominator includes proposed splits of positive
windows even when the proposed grouping is wrong. Divide the same
numerators by 154 for the all-attempt rate. A low rate under that
definition can result from frequent abstention upstream.

## Restricting the identity catalogue to earlier dates

A second post hoc check changes only the references for naming.
The grouping fit still uses later recordings from a different corpus,
so this cannot simulate fully prospective training. Use each 2005
date only after it has passed. The first-decision column counts
the earliest issued assignment in each merged crop.

| Grouping model | Proposals | Named | Correct | First correct / issued |
|---|---:|---:|---:|---:|
| S04 TLS at .80 |15|3|2|2/3|
| Remote TL at .80 |23|7|6|3/4|
| Remote TL at .24678294 |39|10|9|3/4|

Seven original S04 TLS proposals had an empty catalogue on January 23.
All four proposals on February 1 lacked 5130. No names were issued
in those cases. The fitted Remote TL cutoff produced nine correct
assignments on only three crops, all on February 3 with names 5560
and 5561. Its one error came on February 17. Repeated overlapping
windows exaggerate the amount of evidence for naming both tracks.
The program prints every setting and the individual decisions.

## What was changed

Use [S04](../SOURCES.md#s04-may-recordings) or
[S62R](../SOURCES.md#s62r-remote-codas) separately to fit #1472
on 2,062 and 2,564 supplied-time windows respectively. L uses six
pairwise absolute log level differences, TL adds three log time gaps
and TLS adds six waveform similarities. Use the same three-class
softmax fit and train-only scaling. In addition to 0.80, take the
highest observed training threshold maximizing exact grouping F1 on
the fitted training rows. Use the larger of the ABAB and ABBA
probabilities even when Other scores higher. Keep scores at or above
the threshold. No held naming outcomes enter this optimization.
The selection uses in-sample probabilities and may be optimistic.

Hold fixed the original [S07](../SOURCES.md#s07-wham-clips) test
windows, [S01](../SOURCES.md#s01-dominica-dialogues) catalogue
references from other dates and two-anchor naming rule. The script
checks the fixed TL and TLS decisions against the original classifier
for both training sources. It also reports single-date deletions.
The repeated windows share audio. One annotated row need not exclude
other sources. These results concern agreement with catalogue rows,
without independent evidence of who called or heard a signal.

Follow the [original setup](id-joint.md#replay) with Remote available
and the original id_joint.py at ee37fc2e7. Keep the #1472 script next
to its manifests. The first Python is the export environment and the
second is the scoring environment.

```sh
bootstrap=$(mktemp experiments/bootstrap.XXXXXX)
git show cb5466deb0b5217f1fb488a4be9c5afc86b308c1:experiments/id_bootstrap.py > "$bootstrap"
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_joint.py export ../inputs |
  ../inputs/env/bin/python -IB experiments/id_joint_levels.py ../inputs "$bootstrap"
rm "$bootstrap"
```
