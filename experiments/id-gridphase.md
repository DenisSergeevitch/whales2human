# A half-second shift changed recovery of 530 Remote and 152 S04 marks

[Plan](id-gridphase-plan.md) · [Coverage](id-gridphase-coverage.csv) ·
[Windows](id-gridphase-windows.csv) · [Paired marks](id-gridphase-decisions.csv) ·
[Files, dates and omissions](id-gridphase-summary.csv).

**The date-omission criterion failed on Remote.** Moving the boundaries
of the [#2262](https://github.com/DenisSergeevitch/whales2human/pull/2262)
one-second count rule by 0.5 s retained 94.81% of original Remote hits
and 97.95% of S04 hits. Both panels cleared 90% retention and at most
10% changes overall. Removing July 9, 2022 raised Remote changes to
527/5,088 (10.36%). The other 22 group omissions and both S04 omissions
passed. There is no selection of a preferred grid.

## Same marks, different neighboring audio

| Panel | Paired entries | Hit twice | Lost | Gained | Missed twice | Changed |
|---|---:|---:|---:|---:|---:|---:|
| Remote |5,541|4,417|242|288|594|9.57%|
| S04 |3,917|3,294|69|83|471|3.88%|

Among entries hit twice, 4,415 Remote and all 3,294 S04 hits used the
identical native peak sample. This agreement is conditional on a known
worksheet mark within 2 ms. It cannot show how often an arbitrary peak
chosen twice matches the worksheet. Adjacent seconds can assign separate
picks to nearby marks. Matching is one to one within each second, with
tied target samples resolved by worksheet order.

A second question asks whether **every** mark in the surrounding second
was recovered with the exact count. Among the same 5,541 Remote entries,
1,454 had full recovery on both grids, 438 only on the original and
492 only after shifting. On S04 the counts are 1,806, 400 and 298.
These are entry-weighted context outcomes. A surrounding second can
change membership, and several entries share one decision.

## Coverage and concentration

Start from original whole seconds with 1–12 entries. Of 5,625 Remote
marks, seven lack a complete shifted second, 56 move into a second
with over 12 marks and 21 lack real filtering context on at least
one side. This removes 84/5,625 (1.49%). On S04 the corresponding
losses are 6, 111 and 8, removing 125/4,042 (3.09%). All 33 Remote
and 27 S04 files contribute. The check independently reconstructs
these pairs from worksheet rows and confirms every shifted pick.

* On Remote, 12/23 date or filename groups and 19/33 files pass both
  limits individually. CETI22-027 alone supplies 453 marks with three
  changes. Only its omission breaches the limit among file omissions.
  Equal file means give 94.55% retention and 9.16% changes.
* On S04, changes are 123/3,087 on May 20 and 29/830 on May 23, 2018.
  Both dates, 25/27 files and all file omissions pass. Equal file means
  give 98.01% retention and 3.51% changes.
* Among marks within 10 ms of another entry, Remote changes 14/120
  and S04 changes 0/34. The latter includes 18 missed on both grids.
  Stability alone cannot establish recovery.

The source files recur in previous work. No new recordings were
tested. Remote proxies may combine or split real encounters. Both
grids use the same raw samples with different neighbors. No
independent measurement, identity, listener or behavioral inference.

## What stays local

Following the [source review](https://github.com/DenisSergeevitch/whales2human/pull/2268#pullrequestreview-6488580335),
both scripts reconstruct the times from the original worksheets. They
round numeric times to the nearest native sample and keep the first
copy of each identical rounded row. The file, one-based worksheet row
and one-based numeric position identify each entry even when two marks
coincide. The decisions table records binary hits before and after the
shift. The `same` flag requires two hits at the identical peak sample.
The windows table identifies fixed grid boundaries by zero-based
half-second number. No table exports mark times, detected positions
or peak offsets.

All 9,458 paired decisions and 5,271 windows agreed after projecting
the previous output to these fields. The coverage, summary and text
results were byte-identical. The checker independently selects peaks
on both grids by repeated maxima. It checks the ordered selected peaks
against one aggregate digest, enumerates the eligible worksheet entries
and verifies both assignments, the same-peak flag and full recovery.

## Replay

Credit Project CETI, DSWP and University of Haifa
[S62R](../SOURCES.md#s62r-remote-codas) and Gubnitsky et al.
[S04](../SOURCES.md#s04-may-recordings). Supply the pinned recordings
and worksheets under ../inputs. Use Python 3.11, NumPy 2.3.5,
SciPy 1.17.1, SoundFile 0.13.1 and xlrd 2.0.2. The script checks
the cleaned [#2262 decisions](id-gapcount-decisions.csv) SHA-256
`abbb160399c14906fe60c82d6bcd2fc6fc23a709527e87fde03051799bd38f57`
and compares the original grid's counts, top 13 picks, estimated
counts and complete recoveries against that table.

```bash
set -eo pipefail
python3 -IB experiments/id_gridphase.py ../inputs experiments/id-gapcount-decisions.csv | cmp - experiments/id-gridphase-results.txt
python3 -IB experiments/id_gridphase_check.py ../inputs
git diff --exit-code -- 'experiments/id-gridphase-*.csv'
```
