# Nine correct assignments in 77 interleavings

@alitsvin with Codex · exploratory · [Frozen plan](id-joint-plan.md)
at 0af7cd33e · [Replay](id_joint.py)

**Retire the joint rule.** With four supplied times and the original
mono recording, the timing, level and shape model (TLS) got all 15
partitions it issued right. Only ten received names, across four dates.
Nine assignments got both catalogue names on the correct tracks. They
came from six distinct row pairs. Precision reached 90%, but recall
was 9/77 (11.69%), below the 20% requirement. Even perfect naming on
the 15 partitions would have recovered only 19.48%.

A [post hoc comparison of levels and cutoffs](id-joint-levels.md)
improved coverage. A Remote-trained timing and level model got 24/26
assignments right, but issued 9/70 false assignments after grouping
when one true name was hidden. All twelve variants exceeded 10%
conditional false acceptance. The original plan used all attempts.

## Where the other windows went

The comparison model TL uses timing and level. The oracle supplies the
correct partition for every positive window, with the same two anchors
per track. The table counts overlapping windows. A correct assignment
requires both the exact partition and the correct ordered names.

| Rule | Windows | Partitions correct / issued | No partition | Naming withheld after partition | Correct / named | Wrong names | Exact recall | Row pairs recovered |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| TL |142|8/8|134|2|5/6|1|5/77|5|
| TLS |142|15/15|127|5|9/10|1|9/77|6|
| Oracle |77|77/77|0|25|41/52|11|41/77|15|

No TL or TLS assignments used an incorrect partition or an Other
window. Grouping precision was 100% in both cases, with recall of
10.39% and 19.48%. Joint precision was 83.33% for TL and 78.85% with
oracle partitions. The oracle includes harder examples the classifiers
skipped. On February 17 the only positive was grouped correctly, but
all three rules assigned incorrect names.

## What happens when a name is missing

Remove each true ID from every reference date in turn, holding the
partition fixed. Any assignment then gives a false name. TLS issued
7/154 (4.55%) under the frozen 10% limit. Of those 154 opportunities,
124 never reached the naming step. Among the 30 that did, 7 received
false names (23.33%). TL issued 3/154 overall and 3/16 after grouping.
The oracle issued 32/154 (20.78%). A low end-to-end rate conceals
frequent errors when the naming rule is actually used.

| Date in 2005 | Windows | Positives | TL groups | TL exact / issued | TLS groups | TLS exact / issued | Oracle exact / issued | Masked alerts TL / TLS / oracle |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Jan 23 |56|25|3|2/2|7|6/6|18/20|0 / 4 / 4|
| Feb 1 |37|15|2|1/1|4|1/1|8/12|1 / 1 / 12|
| Feb 3 |29|23|2|2/2|3|2/2|11/12|0 / 0 / 1|
| Feb 7 |13|13|0|0/0|0|0/0|4/7|0 / 0 / 13|
| Feb 17 |7|1|1|0/1|1|0/1|0/1|2 / 2 / 2|

Zero issued means precision is undefined. Removing one date's decisions
at a time without retraining gives these ranges.

| Rule | Grouping recall | Joint precision | Joint recall | Masked rate over all attempts |
|---|---:|---:|---:|---:|
| TL |9.21–12.50%|75–100%|5.56–7.81%|0.66–2.88%|
| TLS |15.38–23.44%|75–100%|5.77–14.06%|2.88–6.48%|
| Oracle |100%|71.88–82.50%|44.23–57.81%|14.84–28.70%|

Excluding whole pairs with opposite anchors within 10 ms left 135
windows including 72 positives. TL grouped 8/8, TLS 14/14 and the
oracle supplied 72. Correct / named stayed 5/6, 9/10 and 41/52,
giving recall of 6.94%, 12.50% and 56.94%. The same 5, 6 and 15 row
pairs were recovered. False assignments stayed 3, 7 and 32 over 144
masked attempts each (16, 28 and 144 reaching the naming step).

## What was measured

Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) catalogue
data collected and annotated by Gero and DSWP, and Paradise et al.
[S07](../SOURCES.md#s07-wham-clips) mono clips from DSWP. Rebuild #1399
on clips 1–362. Of 231 labelled clips, 79 contributed to 40 overlapping
pairs with different names in #1511's exact audio check. All declared
clicks matched on these pairs. Remove 16 pairs with opposite anchors
within 6 ms, then one further pair with a possible third track. This
leaves 23 pairs with 62 ABAB, 15 ABBA and 65 Other windows. Of these
pairs 22 contain a positive window. All windows passed the feature
checks. Merge each retained pair by exact samples rather than summing
the two views.

The [#1472 classifier](https://github.com/alitsvin/whales2human/blob/cb5466deb0b5217f1fb488a4be9c5afc86b308c1/experiments/id_bootstrap.py)
uses only Gubnitsky et al. [S04](../SOURCES.md#s04-may-recordings)
training data from May 20 and 23, 2018. It fits 2,062 windows after
excluding two with zero features. Apply its 0.80 cutoff on #1484's
native grid. For each proposed track take the strongest mean absolute
normalized autocorrelation lag in 2–5 ms over its two clicks. Match to
the distinct pair of IDs minimizing summed distances from the medians
of all other dates. Reject ties and distances above 0.10 ms on either
track. A separate local fit and direct lag dot products reproduced the
15 TLS partitions, nine correct assignments, one error and seven
masked assignments.

The #1399 join used full-row timing to choose the anchors. Their
catalogue groupings therefore inherit timing information. Pulse
spacing also informed ID annotation. The screen selects cases with
two different catalogue names, and unknown sounds can remain in the
waveform. Every date has been studied before. This offline calculation
cannot establish which whale called, heard a signal or responded.
A transfer test needs independently localized sources on new days,
unregistered individuals and continuous audio.

## Changing the training source after scoring

Keep all decisions and thresholds fixed except the grouping fit.
Replace the S04 training set with 2,564 annotated windows from 33
[S62R](../SOURCES.md#s62r-remote-codas) Remote files shared by
Gubnitsky et al., Project CETI, DSWP and Haifa. Also concatenate the
training sets without reweighting. The 2005 test set is unchanged.
These results cannot validate a choice between training sources.

| Training | Correct / grouped | Correct / named | Row pairs | Recall | Masked all | Masked after grouping |
|---|---:|---:|---:|---:|---:|---:|
| S04 |15/15|9/10|6|11.69%|7/154|7/30|
| Remote |23/24|14/15|8|18.18%|8/154|8/46|
| Both |20/21|12/13|7|15.58%|7/154|7/40|

With Remote alone, dropping each date's decisions left 14.81–21.88%
recall. No fit reached 20% overall. The conditional false acceptance
rate exceeded 10% for all three fits. The primary comparison and
its failure stand. A separate FFT-based implementation verified
the original joint counts and the prototype reproduced the same 15
grouping decisions.

As an additional control, take all complete labelled clips having no
exact PCM link to any other crop. Pool the same eligible windows
within each single row. Among 220 windows from 73 clips on eight
dates, S04 proposed a split once and gave it two names. Neither
alternative proposed a split. One annotated row cannot exclude
additional unmarked callers. This control does not measure continuous
false alarms.

## Replay

Follow #1399 for S01 and S07 inputs and #1472 for the 27 S04 launch
workbook and FLAC pairs. Use the repository's id_pulse.py and
id_waveform.py. The replay verifies their hashes, the exported
anchor digest and the #1472 script. Keep the export outside Git.
Use Python 3.8.1 with NumPy 1.18.4, SciPy 1.4.1 and scikit-learn
0.22.2.post1 for export. Use Python 3.11.6 with NumPy 2.3.5, SciPy
1.17.1, SoundFile 0.13.1 and xlrd 2.0.2 for scoring. With the pinned
Git object available locally, place its script next to the manifests.

```sh
bootstrap=$(mktemp experiments/bootstrap.XXXXXX)
git show cb5466deb0b5217f1fb488a4be9c5afc86b308c1:experiments/id_bootstrap.py > "$bootstrap"
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_joint.py export ../inputs |
  ../inputs/env/bin/python -IB experiments/id_joint.py score ../inputs "$bootstrap"
# Optional post hoc comparison with the #1472 Remote files present.
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_joint.py export ../inputs |
  ../inputs/env/bin/python -IB experiments/id_joint.py transport ../inputs "$bootstrap"
rm "$bootstrap"
```

Each output vector gives windows, positives, partitions issued, correct
partitions, partitions issued on positives, names issued, exact joint
hits, named wrong partitions, wrong names on correct partitions and
masked assignments. The two masked rates use all positive attempts
and the subset with a partition respectively.
