# A second pause check recovered 47 more Remote rows and 33 more May rows

[Plan](id-centre-strictregap-plan.md) · [Code](id-centre-strictregap.py) · [Counts, expectations and omissions](id-centre-strictregap.csv)

After the strict RMS split, a new gap above 0.55 s can appear because
intervening detections went to the other child. Cutting there once recovered
more listed rows than expected from the same number of randomly placed cuts
on both collections. **The precision requirement failed.** Remote proposal
precision fell from 13.63% to 12.50%. On S04 it rose from 11.19% to 11.39%
overall and fell on May 23.

| Panel | Original exact rows | Gained / lost | Final exact rows | Random cut mean | Original hits / proposals | Final hits / proposals |
|---|---:|---:|---:|---:|---:|---:|
| Remote |132/925|47 / 0|179/925|136.79|118/866|154/1232|
| Remote excluding March 13 groups |56/217|25 / 0|81/217|58.80|52/252|67/297|
| S04 |137/758|34 / 1|170/758|138.21|137/1224|170/1492|
| May 20 |83/586|25 / 0|108/586|84.39|83/849|108/1053|
| May 23 |54/172|9 / 1|62/172|53.82|54/375|62/439|
| S04 clipping veto |79/758|12 / 1|90/758|78.91|79/1030|90/1147|
| May 20 veto |65/586|12 / 0|77/586|65.91|65/748|77/838|
| May 23 veto |14/172|0 / 1|13/172|13.00|14/282|13/309|

## How many extra pieces?

Remote added 501 pieces across 194 changed children. There were 135 more
singletons and 366 more proposals of two or more detections. Of the latter
net increase, 36 were exact hits and 330 had no listed match. Duplicate
worksheet rows explain why 36 hits contribute 47 listed rows. S04 added
394 pieces across 183 children, including 126 more singletons and a net
increase of 33 exact and 235 unmatched proposals. Unmatched proposals
can reflect incomplete annotation. These are differences between final
output counts and the original outputs they replace.

| Remote group | Cuts | Original rows | Final rows | Random mean | Final hits / proposals |
|---|---:|---:|---:|---:|---:|
|037+038|51|25|48|27.46|34/155|
|086|0|2|2|2|2/10|
|104|0|2|2|2|2/10|
|116|3|2|2|2|2/17|
|157|11|3|3|3|3/35|
|181+184|3|6|7|6.10|7/28|
|203+203b+203c+205|32|40|42|40.40|42/241|
|221+222+223+224+225|395|36|56|37.59|45/694|
|239|6|16|17|16.25|17/42|

Two groups supplied 43 of 47 extra Remote rows. Dropping each group in turn
left 24–47 more rows than baseline and 21.66–42.21 above expectation.
Precision changes ranged from −1.90 to +0.69 percentage points. Neither
this sensitivity nor the random control creates independent encounters.

## Control and checks

Keep the strict [#3306](https://github.com/DenisSergeevitch/whales2human/pull/3306)
24× detector with 10 ms suppression, the original one-to-one alignment
and one log RMS Ward split. Cut only consecutive detections within a child
more than 52,800 samples apart at 96 kHz. No new Ward decisions are made.
For n detections and k actual cuts, the random control chooses k of the
n−1 internal gaps uniformly. An exact m-mark row must lie consecutively
in one child, avoid all m−1 internal cuts and receive its b bordering cuts
where a neighbor exists. Its probability is C(n−m−b,k−b)/C(n−1,k).
Impossible choices contribute zero. Sum over rows, including unchanged
ones. This controls the number of cuts per child, leaving piece lengths
free. The expectation alone gives no confidence interval.

The program exhaustively checks that probability on lengths 1–9 and
recounts matches by detection ownership. The original proposal counts,
hits and listed credits agree with all 17 matching [strict agreement
panels](id-centre-strictagree.csv). The data were reused and outcomes are
worksheet matches. No animal identity or listener response was measured.

Run `python3 -IB experiments/id-centre-strictregap.py "$D"` at the repository
root with the unchanged [strict evaluator](id-centre-strictagree.py), NumPy,
SciPy, SoundFile, xlrd and the same [Remote](../SOURCES.md#s62r-remote-codas)
and [S04](../SOURCES.md#s04-may-recordings) files. The script verifies the
evaluator digest before loading its definitions and checks source manifests.
