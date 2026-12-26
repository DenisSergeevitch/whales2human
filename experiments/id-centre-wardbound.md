# A perfect single cut could recover 860 of 925 Remote rows and 704 of 758 S04 rows

[Plan](id-centre-wardbound-plan.md) · [Code](id-centre-wardbound.py) · [Structural losses](id-centre-wardbound-bounds.csv) · [Methods](id-centre-wardbound-methods.csv)

A perfect assignment of the same pooled marks leaves 65 Remote and 54 S04
rows unreachable. Log RMS falls a further 169 and 101 rows short. The
hypothesis that structural limits dominate the remaining RMS misses fails
on both collections. A gain of this size would require knowing the correct
partition and when to abstain. These are upper bounds on worksheet matches.

## Which constraints cost rows?

| Panel | Rows | Cross gap | Conflicting marks | Size | One cut limit | Ceiling | Gap alone |
|---|---:|---:|---:|---:|---:|---:|---:|
| Remote |925|0|12|2|51|860|444|
| Remote distinct |847|0|12|2|47|786|412|
| Remote excluding March 13 groups |217|0|1|0|6|210|116|
| Same exclusion, distinct |179|0|1|0|5|173|98|
| S04, also distinct |758|5|1|0|48|704|350|
| May 20 |586|2|1|0|46|537|252|
| May 23 |172|3|0|0|2|167|98|

Charge each loss once in column order. First exclude rows crossing a gap
above 0.55 s. For each group enumerate disjoint subsets of the contained
reference sets. Remaining marks can form one extra part. The best total
weight gives the unconstrained partition score. Then require an unsplit
group below eight marks and at least three marks in every child. Finally
restrict the output to one or two sets. The one-cut cost compares against
arbitrary numbers of children under that same size rule. Changing the
order could reassign costs.

For the direct check, let G be the group and w the count of each pooled
row within the file, or one per distinct set. Keep w(G) or, for each listed
subset R with both parts large enough, take w(R) + w(G minus R). Missing
sets have weight zero. Any cut matching at least one row appears in this
search. The maximum agrees group by group with subset enumeration. A
separate integer bit-mask recount from the sheets also gave 860/786 and
704/704 for listed/distinct rows.

Remote had 58 groups with repeated identical rows, containing 171 listed
rows (93 distinct) with ceilings 154 and 80. Twelve groups contained marks
shared by different sets, with ceilings 20/43 listed and 15/35 distinct.
These flags can overlap. S04 had no duplicate sets and one group with a
shared mark, allowing one of its two rows. All counts use pooled marks,
without inferring how many separate sounds produced them.

## Which decisions lose the remaining matches?

| Collection | Method | Cuts | Exact | Abstained | Forced cut | Partition choice |
|---|---|---:|---:|---:|---:|---:|
| Remote | Spectrum |90|614|230|0|16|
| Remote | Log RMS |179|691|56|3|110|
| Remote | Agreement |52|558|302|0|0|
| S04 | Spectrum |117|519|138|1|46|
| S04 | Log RMS |179|603|41|12|48|
| S04 | Agreement |71|483|219|0|2|
| S04 | Spectrum with clipping veto |36|415|283|0|6|
| S04 | Log RMS with clipping veto |58|423|248|4|29|
| S04 | Agreement with clipping veto |21|389|313|0|2|

The last three columns count lost row credits. On unchanged groups,
charge the ceiling minus the unsplit score to abstention. Where a cut
was accepted, charge the ceiling minus the best mandatory cut to forcing
a split, then the best mandatory cut minus the observed score to partition
choice. Each line sums to the ceiling when added to exact recovery.
The ceiling ignores signal quality. Losses assigned to a clipping veto
do not imply that clipped audio can support reliable decisions.

Spectrum loses most through abstentions. Remote RMS loses most in choosing
the partition. Removing both groups containing March 13 leaves RMS at
182/210 attainable rows (12 abstention, 0 forced, 16 partition), spectrum
at 144/210 (65, 0, 1). Agreement means both methods propose the same
unordered partition. Matching the maximum on all accepted Remote groups
does not guarantee both children match rows. A group can have zero
attainable hits.

## Replay

Run `python3 -IB experiments/id-centre-wardbound.py "$D"` from the repository
root with NumPy, SciPy, SoundFile and xlrd. Use the same Remote and S04
directories and manifest revision as [#3292](https://github.com/DenisSergeevitch/whales2human/pull/3292).
The readers and Ward decisions are adapted from the [Remote](id-centre-wardlevel.py)
and [May](id-masterpeak-wardagree.py) analyses. Credits and terms for
[S62R](../SOURCES.md#s62r-remote-codas) and [S04](../SOURCES.md#s04-may-recordings)
remain unchanged. All recordings were previously used. This audit scores
annotated times and does not demonstrate detection, identity or a response.
