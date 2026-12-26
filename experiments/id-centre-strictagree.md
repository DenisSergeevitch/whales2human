# Agreement improves precision among children but loses most exact proposals

[Plan](id-centre-strictagree-plan.md) · [Code](id-centre-strictagree.py) · [All recording groups and dates](id-centre-strictagree.csv)

The planned consistency check **failed**. Requiring the spectral output
to include exactly the same detections as an RMS proposal raised overall
worksheet precision on Remote from 13.6% to 19.4%. On S04 it fell from
11.2% to 6.6%, with declines on both dates (83/849 to 12/164 on May 20,
54/375 to 6/110 on May 23). Disagreements are withheld. The filter never
issues a fallback parent. Both algorithms use the same peaks, signal
windows and Ward procedure.

## Unchanged parents dominate

| Collection | All RMS hits / proposals | Retained hits / proposals | Of these, unchanged parents | Parents too small to split |
|---|---:|---:|---:|---:|
| Remote |118/866|67/345|33/275|33/240|
| Remote excluding March 13 groups |52/252|30/106|16/80|16/68|
| S04 |137/1224|18/274|5/234|5/192|
| S04 with clipping veto |79/1030|13/454|5/428|5/192|

Only unchanged parents can also match the gap rule. All their exact hits
come from groups below eight detections where neither acoustic method can
attempt a cut. Agreement on those proposals is automatic.

## Children produced by an identical cut

| Collection | RMS children | Retained children | Coverage | Exact children lost | Both children exact / retained cuts |
|---|---:|---:|---:|---:|---:|
| Remote |85/582|34/70|12.0%|51|7/35|
| Remote excluding March 13 groups |36/168|14/26|15.5%|22|4/13|
| S04 |132/984|13/40|4.1%|119|0/20|
| May 20 |78/704|7/24|3.4%|71|0/12|
| May 23 |54/280|6/16|5.7%|48|0/8|
| S04 with clipping veto |74/596|8/26|4.4%|66|0/13|

Among children alone, precision rose from 14.6% to 48.6% on Remote and
from 13.4% to 32.5% on S04. This retained 40.0% and 9.8% of correct RMS
children respectively. All seven Remote cuts with two exact children
survived. None of the original 492 S04 RMS cuts had two exact children.
Remote groups 104 and 181+184 retained no children. Group 157 retained
two and neither matched. The seven complete cuts came from just four
recording groups. Dates and groups reuse known recordings.

## Counting and replay

Use the [Remote](id-bandnull-strictrows.py) and [S04](id-masterpeak-strictmay.py)
strict settings from #3306 (24 times local scale, 10 ms suppression).
A proposal needs at least two detections. Within each recording we require
the identical set of detection IDs in both outputs. A second calculation
reconstructs both partitions by mark ownership within every gap parent.
Those filters agree exactly. Greedy one-to-one matching within 2 ms must
recover a complete listed row without extra detections. A repeated row
gives one hit per proposal. Counting repeated worksheet credits separately,
Remote retained 75 of 132 exact rows. Unmatched proposals could reflect
missing annotations. These counts cannot establish a second caller.

Run `python3 -IB experiments/id-centre-strictagree.py "$D"` at the repository
root with NumPy, SciPy, SoundFile and xlrd. Use the same verified
[S62R](../SOURCES.md#s62r-remote-codas) Remote and
[S04](../SOURCES.md#s04-may-recordings) directories as #3306. The code
checks published gap, spectrum and RMS totals. A separate comparison with
the parent CSVs matched RMS proposal counts, hits and listed row credits
on all 17 panels. Blank rates in the CSV indicate zero denominator.

The local plan revisions 757000fdc and 3be40f961 correspond to [Remote](id-bandnull-strictrows.py) and [May](id-masterpeak-strictmay.py) here. Both scripts are byte-identical to the planned versions.
