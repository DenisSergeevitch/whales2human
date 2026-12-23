# Joining local assignments recovers 123 of 449 six-mark partitions

T-1561 · @alitsvin with Codex · [Plan](id-stitch-plan.md) at 15343365f

With six supplied times the full model got 123/132 proposals right
(93.18% precision, 27.39% recall). F1 exceeded timing plus level by
15.07 percentage points. The fixed-cutoff comparison passed. At equal
global proposal counts level alone tied the hit count. Restricting to
disjoint marks put precision below 90%. These are worksheet partitions,
not verified animals or detections in unmarked audio.

## What the rule can link

Follow [#1472](https://github.com/DenisSergeevitch/whales2human/pull/1472)
for the 2,062 May windows used for fitting and 2,564 Remote windows
used for evaluation. This reuses both collections. A six-mark case
requires two retained windows starting two marks apart in the same file.
Both have spans at most 600 ms and gaps above 6 ms. For ABBA on marks
1–4 and ABAB on marks 3–6 the common marks are B,A. The result is
ABBABA. The mapping uses no worksheet labels. It does use annotated
marks, the original offline deduplication and 3 ms after mark six.

Among 1,327 cases, 303 used a single worksheet row. Exactly 449 used
three marks each from two rows. Only 311 of those can be represented.
For example AAABBB is positive and necessarily missed. A wrong order
on a positive counts as both a false proposal and a miss. Distinct pairs
are unordered worksheet row IDs within file among hits. Splits are wrong
proposals on a single row.

| Features | Hits | Wrong | Splits | Withheld | Distinct pairs | F1 (%) |
|---|---:|---:|---:|---:|---:|---:|
| Timing |0|2|0|1325|0|0|
| Timing and level |72|7|2|1248|34|27.27|
| Add shape |123|9|2|1195|65|42.34|
| Add shape 30 ms earlier instead |70|7|2|1250|34|26.62|

## Where the result comes from

The group key is the first file of a recording group, a proxy for
shared conditions. The last column drops that group without refitting
and reports the full minus timing-and-level F1 in points.

| Group | Cases | Positive | Full issued | Hits | Omit gain |
|---|---:|---:|---:|---:|---:|
|CETI22-027|109|67|20|20|13.44|
|CETI23-037|67|25|7|7|14.66|
|CETI23-070|3|0|0|0|15.07|
|CETI23-086|13|5|3|3|15.01|
|CETI23-093|3|0|0|0|15.07|
|CETI23-104|43|11|2|1|15.10|
|CETI23-131|5|5|0|0|15.17|
|CETI23-157|21|8|0|0|16.24|
|CETI23-163|82|22|2|2|14.99|
|CETI23-181|56|29|5|5|19.13|
|CETI23-203|815|231|88|80|4.70|
|CETI23-213|58|28|0|0|17.41|
|CETI23-232|15|4|0|0|15.15|
|CETI23-239|37|14|5|5|14.31|

CETI23-203 contributed 80 of 123 hits and eight of nine errors. Excluding
this group reduced the gain to 4.70 points. The two single-row splits
were CETI23-109 row 14 and CETI23-205 row 5. The script prints all misses
among proposals with one-based start indices.

Taking the earliest nonoverlapping cases left 420 windows and 74
positives. The full model got 18/22 (81.82% precision) versus 13/17
without shape. F1 was 37.50% versus 28.57%. Keeping all negatives but
only representable positives in the original sample gave 1,189 cases
and F1 of 55.53% versus 36.92%. A separate recount using the same parent
predictions reproduced the main and sensitivity scores. Windows and even
disjoint selections can share a recording or a source.

## Matched counts after scoring

Rank by the weaker of the two best local partition probabilities even
when Other scores higher. Use exactly 132 proposals globally or match
the full model count within each group. This uses retrospective budgets.

| Model | Global hits / pairs / splits | Group-matched hits / pairs / splits |
|---|---:|---:|
| Level |123 / 51 / 2|115 / 52 / 2|
| Timing and level |120 / 54 / 3|117 / 57 / 3|
| Full |123 / 65 / 2|123 / 65 / 2|

The fixed cutoff and the ranking comparison answer different questions.
The latter gives no global hit advantage over level alone. Shared channel
effects and how annotators separated rows may explain stable levels.

## Replay

Use Python 3.11, NumPy, SciPy, SoundFile and xlrd. Follow the
[pinned parent](https://github.com/alitsvin/whales2human/blob/9690e2b8d58692898cbb695aa7936fc8b52da82f/experiments/id-bootstrap.md)
for S04 and S62R. Supply that checkout with sibling scripts and manifests.
The [script](id_stitch.py) checks both code hashes and the input files.
Gubnitsky et al., Project CETI, DSWP and the University of Haifa team
provided the underlying material. No recordings are distributed here.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_stitch.py ../inputs ../research-id-bootstrap/experiments/id_bootstrap.py
```

## Automatic times after scoring

Without supplied timestamps the best of these four arms recovered only
44/449 positives (9.80% recall). Its 44/130 precision was 33.85%.
Of 86 unmatched proposals, 84 lacked six consecutive aligned reference
marks with both outer windows eligible. The remaining two had eligible
times but the proposed partition did not match. These comparisons concern
worksheet agreement. Unmatched peaks need not be noise.

| Detector | Six-mark cases | Issued | No alignment | Positive intact | Representable intact | Hits | Distinct pairs | Groups with hits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Raw |40137|864|852|38|30|12|7|3|
| Learned |2753|130|84|134|110|44|26|6|
| Amplitude |3533|167|130|136|103|36|23|5|
| Peak to noise |3162|157|118|128|100|37|22|5|

Follow #1477 for greedy one-to-one matching within 2 ms and #1480
for filtering with each recording group held out. The simple rankings
use the learned filter's file counts. Match only after assigning the
detected marks. The two retained windows must align to eligible original
windows starting two marks apart. The six-mark association rule never
sees reference marks. This is post hoc on the same recordings.

In addition to the parent above, use
[detector 797dab7da](https://github.com/alitsvin/whales2human/blob/797dab7da90b3709b89bd627d4c9ff4d1470a339/experiments/id_detector.py)
and [filter e66bc83da](https://github.com/alitsvin/whales2human/blob/e66bc83da04b74573f01e04f21d197ee2414f05b/experiments/id_clutter.py).

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_stitch_auto.py ../inputs ../research-id-bootstrap/experiments/id_bootstrap.py ../research-id-detector/experiments/id_detector.py ../research-id-clutter/experiments/id_clutter.py
```

## All ten partitions after scoring

The original rule excludes 138 true partitions. Instead of joining two
predictions, [score every possible pair of triples](id_stitch_direct.py).
The addendum at 35a46ce7b specifies the feature pools. Fit on 1,224
six-mark May examples, 245 positives, with one binary example per
partition. Test all 1,327 Remote examples. Rank the best logit per
sequence. The probabilities are not calibrated for deployment.

Each column uses 132 proposals. Gained and lost compare exact hits
with the 123 originally correct. New pattern counts hits the previous
rule could never express. T is timing, L level and S shape.

| Budget | Model | Hits | Distinct pairs | Gained | Lost | New pattern | Single splits |
|---|---|---:|---:|---:|---:|---:|---:|
| Global |T|46|43|22|99|5|25|
| Global |L|122|55|68|69|32|2|
| Global |TL|126|65|65|62|34|1|
| Global |TLS|128|74|44|39|39|2|
| Group |T|48|46|23|98|5|26|
| Group |L|118|61|55|60|37|3|
| Group |TL|123|70|53|53|32|3|
| Group |TLS|127|73|42|38|37|3|

An independent recount reproduced all four arms. The four additional
group-budget hits disappeared on omitting CETI23-203. Every other
single omission retained four. The planned robustness check failed.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_stitch_direct.py ../inputs ../research-id-bootstrap/experiments/id_bootstrap.py
```

## Automatic search with all partitions

Apply the same direct scores to 2,753 six-mark sequences from the learned
filter. Compare to the original 44 hits (26 distinct pairs) at 130
proposals. Only 134 positives retained all six aligned marks before
scoring. Use the same definition of an exact hit.

| Model | Global hits / pairs | Gained / lost | Group hits / pairs | Gained / lost | Omit group gain range |
|---|---:|---:|---:|---:|---:|
| T |14 / 14|8 / 38|11 / 11|8 / 41|−33 to −10|
| L |36 / 21|16 / 24|29 / 18|12 / 27|−16 to −2|
| TL |42 / 26|20 / 22|35 / 23|15 / 24|−10 to −1|
| TLS |44 / 28|14 / 14|43 / 26|12 / 13|−3 to +1|

The annotated advantage disappeared on detected peaks. Overlapping
windows, shared training and the original selection of recording groups
make these paired sensitivities. No improvement on new audio is inferred.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_stitch_search.py ../inputs ../research-id-bootstrap/experiments/id_bootstrap.py ../research-id-detector/experiments/id_detector.py ../research-id-clutter/experiments/id_clutter.py
```

## Exact filename dates after review of #1480

Use the [S120 date crosswalk](reply-profile-plan.md#scope-and-prior-information)
from Mevorach et al. via [#1480](id_clutter_strict.py), exact names only.
Thirteen of 33 files have dates. The original grouping rule's F1 gain
over TL was only 3.20 points on these files versus 20.62 points on the
other 20. The pooled 15.07 point gain therefore needs a new, dated
replication. Dated and unresolved recordings may differ systematically.

| Date | Cases | Positive | TLS issued | TLS hits | Pooled gain after omission (points) |
|---|---:|---:|---:|---:|---:|
| 2022-07-09 |109|67|20|20|13.44|
| 2023-03-01 |3|0|0|0|15.07|
| 2023-03-02 |13|5|3|3|15.01|
| 2023-03-03 |14|2|0|0|15.11|
| 2023-03-04 |29|9|2|1|15.06|
| 2023-03-07 |21|8|0|0|16.24|
| 2023-03-10 |22|16|2|2|19.24|
| 2023-03-13 |82|31|8|6|15.07|
| 2023-03-15 |15|4|0|0|15.15|
| Dated |308|142|35|32|20.62|
| Unresolved |1019|307|97|91|3.20|

Omitting a known date retains all unresolved files. This is a
descriptive sensitivity only. Unknown dates may overlap known ones.
