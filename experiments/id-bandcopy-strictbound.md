# Even perfect choices of one cut leave most Remote rows unrecovered

Holding **all** strict detections fixed, at most **362/925 Remote** and **364/758 S04** listed rows can be recovered together. Allowing ideal removal of arbitrary peaks before grouping raises these bounds to **736** and **608**. Even then 189 and 150 rows respectively must go unrecovered in any one solution. Only 164 and 139 are individually impossible, all because of missing matches. The remaining losses depend on which incompatible rows receive priority.

Exploratory T-1477 audit by Codex for @alitsvin. Thanks to @yesetsissenov for the stricter detector comparison. [Plan](id-bandcopy-strictbound-plan.md) · [Code](id-bandcopy-strictbound.py) · [Counts per recording block, date and distinct set](id-bandcopy-strictbound.csv).

## Losses with all detected peaks retained

| Stage | Remote | S04 |
|---|---:|---:|
| Listed rows |925|758|
| Missing at least one match |164|139|
| Complete but crossing a gap boundary |0|0|
| Extra peaks, parent below eight |29|4|
| Target below three in otherwise eligible parent |0|0|
| Complement below three |1|2|
| Individually possible |731|613|
| Additional losses from competing choices |369|249|
| Simultaneous maximum |362|364|
| Published inclusive log RMS |132|137|

[Remote](id-bandnull-strictrows.md) and [May](id-masterpeak-strictmay.md) use the same 24× noise, 10 ms suppression, 2 ms one-to-one pairing and 0.55 s gaps. Detections are frozen before consulting annotations. The 16,340 Remote peaks include 4,075 matched to pooled marks. S04 has 4,141 matched among 24,629. An extra peak can be a genuine sound. The bounds relax all acoustic, silhouette and clipping checks. Consequently the 230 and 227 rows between inclusive RMS and the fixed maximum are only headroom.

For each group take the greater of whole-group credit and the best eligible child plus its complement. At least one child must be listed to score anything. Enumerating all listed children therefore suffices even in very large groups. The whole parent scores 35 Remote and six S04 listed rows across groups before cuts. Counting each distinct pooled set once gives a separately optimized fixed ceiling of 325/847 on Remote. S04 has no repeat credits.

## What ideal removal could change

| Panel | Rows | Covered | Fixed | Keep all matched only | Optimal removal |
|---|---:|---:|---:|---:|---:|
| Remote |925|761|362|692|736|
| Remote distinct |847|697|325|634|672|
| Remote excluding both March 13 blocks |217|171|119|158|169|
| S04 |758|619|364|575|608|
| May 20 |586|471|261|436|461|
| May 23 |172|148|103|139|147|

Keeping only peaks matched to some annotation leaves 19 size failures and 50 competing losses on Remote. S04 loses three rows across rebuilt boundaries on May 23, twelve to size and 29 to competing choices. Even perfect removal of unmatched peaks can break a useful bridge.

Optimal removal permits discarding matched peaks and retaining unmatched ones. It never moves peaks or reassigns matches. After deletion, successive retained groups must be separated by more than 52,800 samples. A group scoring one row can be reduced to the target if internally connected. Otherwise keep all original peaks between its endpoints to bridge gaps and extend just enough on either side to allow a legal split. Any longer feasible group can be shortened this way without crowding its neighbours. Four covered S04 rows require such a bridge when considered alone. For two distinct credited children the retained group must equal their disjoint, connected union. These options exhaust all positive scores. Sorting their spans by end time and maximizing the sum over compatible intervals gives the joint bound. Deleting all unselected peaks realizes a feasible solution. In the optimal-mode table, whole and child count individual possibilities before competition.

## Replay and limits

Run `python -IB experiments/id-bandcopy-strictbound.py ../inputs` with NumPy, SciPy, xlrd and soundfile. The script checks the [strictagree](id-centre-strictagree.py) dependency by SHA256 locally or at df756b024, verifies the input manifests and reproduces coverage and gap counts. It cross-checks the solver against exhaustive retention subsets and cuts in 20 synthetic ten-peak cases including threshold equality.

[S62R](../SOURCES.md#s62r-remote-codas) recordings by Project CETI and the Dominica Sperm Whale Project, University of Haifa annotations. [S04](../SOURCES.md#s04-may-recordings) by Gubnitsky, Mevorach, Gero, Gruber and Diamant. The collections were previously examined. These are worksheet-dependent limits on exact reconstruction. They do not predict field precision or identify callers. The next test is whether observable cues can remove peaks without sacrificing matched events.
