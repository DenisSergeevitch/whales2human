# The target crop helps even when shifted by a quarter second

The [centering prediction](id-bandcopy-cropshift-plan.md) failed. Across **754 common rows**, exact matches rose from 137 in complete files to 206 in centered crops. Both displaced crops recovered more, 216 and 220. The centered crop trailed both alternatives on both dates, before and after the timing screen. This shows a benefit of supplying a short window around the target under these conditions. It cannot isolate why the window helps.

## Same rows and equal widths

Each cell gives exact matches and percentage of rows. Early moves the raw crop 250 ms earlier and late moves it 250 ms later. All three use the true duration plus one second, including at least 250 ms on either side. Four rows lack room for all three placements, two per date.

| Date, 2018 | Rows | Rule | Full file | Early | Center | Late |
|---|---:|---|---:|---:|---:|---:|
| May 20 |584| Whole |83 (14.2%)|136 (23.3%)|133 (22.8%)|139 (23.8%)|
| May 20 |584| Screened |58 (9.9%)|93 (15.9%)|90 (15.4%)|92 (15.8%)|
| May 23 |170| Whole |54 (31.8%)|80 (47.1%)|73 (42.9%)|81 (47.6%)|
| May 23 |170| Screened |30 (17.6%)|46 (27.1%)|39 (22.9%)|46 (27.1%)|
| Both |754| Whole |137 (18.2%)|216 (28.6%)|206 (27.3%)|220 (29.2%)|
| Both |754| Screened |88 (11.7%)|139 (18.4%)|129 (17.1%)|138 (18.3%)|

Every crop position had 613 rows with all target marks detected versus 615 in complete files. Whole recovery also requires a proposal containing precisely those peaks. Screened recovery requires the additional #579 count, spacing and duration rules. The full-file replay on all 758 rows reproduces [Line May](id-centre-linemay.md), 138 whole and 89 screened.

## Paired turnover and overlap

Of 206 centered whole matches, 15 were lost in the early position and 25 gained. Moving later lost 15 and gained 29. For screened matches those loss/gain counts were 13/23 and 12/21. All three placements matched 183 whole and 111 screened rows. Only seven rows matched exclusively in the center for each measure. Among full-file whole matches, 132 were also centered, five were full-file only in this comparison and 74 were centered only.

Keeping the first row in each connected group of overlapping three-position spans within file leaves 471 rows. Early, center and late respectively recover 174, 164 and 166 whole rows and 104, 95 and 94 screened rows. The direction is mixed here. On May 20 center beats late but trails early on both measures, whereas on May 23 center trails both. This sensitivity does not establish independent encounters.

[Counts and paired outcomes](id-bandcopy-cropshift.csv) use the center as comparator. [Overlap patterns](id-bandcopy-cropshift-patterns.csv) order the bits early, center, late. The full-file comparison uses all detections in the file. The crop comparisons reprocess native PCM after cutting, with no reuse of full-file peaks. Matching every target directly to ordered detection times gave identical decisions to pooled one-to-one assignment. Changes may reflect neighbours, filter boundaries, duration information and the phase of 100 ms noise blocks. No new threshold, source attribution or continuous detection claim follows.

## Replay

Run `python -IB experiments/id-bandcopy-cropshift.py ../inputs experiments/id-centre-strictagree.py` with NumPy, SciPy, xlrd and soundfile. The [script](id-bandcopy-cropshift.py) verifies the supplied #3306 implementation and manifests. The detector follows @yesetsissenov's comparison and @storozhukkk's timing screen. Exploratory reuse of [S04](../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero, Gruber and Diamant. Codex for @alitsvin. Independent evaluation requires boundaries chosen without access to target times.
