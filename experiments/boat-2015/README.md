# Boat click times matched five dives on three days in 2015

T-2648 · [#4620](https://github.com/DenisSergeevitch/whales2human/pull/4620) · @ivanbaluta · 29 December 2026 · exploratory

**The timing rule used for May 2016 passed its [planned transfer check](plan.md).** Before seeing dates, six boat files beat both the next dive and the best reversed sequence. All six picked the right day. Five also fit the camera clock, on three of the five days with tag data. We required at least two such days and no wrong-day pass anywhere in the main search.

On 31 March the two possible dives have the **same estimated start time**. The order and spacing of clicks favour one of the two lists. Neither the clock nor a match tells us which animal made the sound.

## How much could we compare?

We searched all 46 first-click names in the 2015 [boat workbook](../../SOURCES.md#s120-dominica-pulse-intervals), including 24 on days outside the tag panel. Files are numbered by timestamp then name across the whole year. Each side needed at least 20 retained marks spanning at least 20 s. We excluded systematic recordings because [the categories overlap](../../theories/current/ipiclock.md).

| Boat date | Files | Eligible | During known wear | Near an opening | Timing passes | Full links |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 19 March | 2 | 2 | 2 | 2 | 0 | 0 |
| 26 March | 4 | 3 | 3 | 1 | 1 | 0 |
| 31 March | 8 | 7 | 5 | 1 | 1 | 1 |
| 7 April | 2 | 2 | 1 | 1 | 1 | 1 |
| 10 April | 6 | 6 | 6 | 5 | 3 | 3 |
| Five days | 22 | 20 | 17 | 10 | 6 | 5 |
| Other twelve days | 24 | 21 | 0 | 0 | 0 | 0 |

Wear and proximity count eligible files by first mark. Proximity allows 120 s on either side of an opening, before fitting any shift. The search used **all 41 eligible files**, including the 21 controls. It never used proximity to select a dive. Five of the ten files within reach linked to five distinct dives. Three came from 10 April. Dropping any one boat day while keeping all tag candidates leaves two or three linked dates. This gives no population error rate.

- The five exclusions were files 1 (16 marks over 18.296 s), 2 (18 over 14.559), 17 (32 over 19.435), 24 (12 over 8.963) and 32 (10 over 10.279). File 17 was near an opening. No filename and workbook dates disagreed, no window crossed midnight and no eligible pair shared 19 consecutive identical gaps in ms. Imperfect copies can escape that check.
- Eligible / total on the other days, all with zero main passes, were 26 February 0/1, 8 March 0/1, 21 March 3/3, 22 March 2/2, 23 March 2/2, 24 March 1/1, 25 March 4/4, 30 March 2/2, 2 April 1/2, 6 April 3/3, 8 April 2/2 and 11 April 1/1. Ten control days contributed scores.
- Of 65 dive starts reaching 200 m, 58 had usable openings across ten tags. We stopped 078c at 16346.25 s before a skip, losing six later openings. Its three earlier openings could compete but had no camera origin. The 090c opening at 28812 s had no usable marks. A missing list cannot establish silence.

## The six timing passes

We used the [same search](../five-dives/match.py) as [#4616](https://github.com/DenisSergeevitch/whales2human/pull/4616) and its [other-day check](https://github.com/DenisSergeevitch/whales2human/pull/4619). For every boat file, compare up to 180 s with up to 600 s from **each** dive opening. Keep marks at least 150 ms apart. Fit a shift on a 5 ms grid and a scale of 1 + k/4000 for integer k from -16 to 16. At 30 ms tolerance require at least 60% hits and a lead of at least 20 percentage points over both the next dive and the best fit with boat gaps reversed. Then require the same date and a clock difference within 120 s. A rejected winner ends the search for that file.

| File | Date | Tag and start (s) | Hits | Next | Reversed | k | Difference (s) | Longest run, kept / original | Photo |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 18 | 26 Mar | 085a 28923 | 191/191 | 73 | 64 | -3 | +166.808 | 87 / 87 | 5151 |
| 29 | 31 Mar | 090b 28325 | 30/31 | 22 | 21 | 0 | +40.330 | 12 / 12 | ambiguous |
| 37 | 7 Apr | 097a 10717 | 153/162 | 51 | 67 | -4 | +51.724 | 45 / 16 | 5759 |
| 40 | 10 Apr | 100a 10151 | 46/53 | 30 | 27 | 5 | +52.551 | 26 / 16 | ambiguous |
| 43 | 10 Apr | 100b 22152 | 307/308 | 94 | 97 | -3 | +51.103 | 55 / 55 | 5979 |
| 45 | 10 Apr | 100b 28890 | 139/139 | 63 | 60 | -3 | +50.958 | 44 / 44 | 5979 |

Difference is the fitted first mark on the tag's estimated camera clock minus the first boat mark. **File 18 failed the clock check** despite 191 hits, an 87-mark run and a photo consistent with the proposed wearer. We kept the [published camera origins](../tag-names/after.txt). Moving all origins 150 s earlier admits file 18, moving them 150 s later loses every link. These shifts test sensitivity. They do not estimate the actual clock error.

Of the five accepted files, three [photo assignments](../../theories/failed/photo-names.md) agree with the likely wearer and two abstain. Two agreements are with the same tag. The photo archive also helped set the clocks. The boat and tag could record the same neighbour. Echoes and shared or copied lists are further alternatives.

## Can the boat distinguish the March dives?

Both 090a at 29774 s and 090b at 28325 s start at 17:10:25 by the [estimated clocks](../../theories/current/tag-names.md). Their [relative timing is uncertain](../../theories/failed/photo-offsets.md). Only file 29 was near either opening. The other six eligible files on this date still competed. Below we repeat the main search against just the 19 openings on 090a, 090b and 090c. The other-tag column gives the best score on any different tag that day. Ties fail.

| File | Tags worn | Possible openings | Best hits | Other tag | Reversed | Photo |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 23 | 0 | 0 | 26/41 | 26 | 22 | 5722 |
| 24 | 0 | 0 | short | - | - | ambiguous |
| 25 | 0 | 0 | 44/113 | 43 | 47 | 5722 |
| 26 | 3 | 0 | 49/145 | 48 | 47 | ambiguous |
| 27 | 3 | 0 | 35/101 | 35 | 36 | ambiguous |
| 28 | 3 | 0 | 26/57 | 26 | 29 | 5722 |
| 29 | 3 | 2 | 30/31 | 19 | 21 | ambiguous |
| 30 | 3 | 0 | 16/25 | 15 | 16 | no photo |

File 29 picked 090b even at fixed scale. In the full search its nearest rival rose to 22. With only the March 31 openings, just this file passed timing (1/7 on that date and 0/34 on other dates). The three photos naming 5722 are outside the proposed wearers and none belongs to the linked file. This leaves the caller open.

## What broke when we changed the search?

| Rule | Timing on five dates | Timing on other dates | Wrong day | Full links | Days | Links at -150 / +150 s |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| 30 ms | 6/20 | 0/21 | 0 | 29, 37, 40, 43, 45 | 3 | 6 / 0 |
| 15 ms | 5/20 | 1/21 | 1 | 29, 37, 43, 45 | 3 | 5 / 0 |
| 30 ms, fixed scale | 3/20 | 0/21 | 0 | 29, 45 | 2 | 3 / 0 |

**A perfect count picked the wrong date.** File 46 on 11 April fit 090b at 23296 s on 31 March with 40/40 hits in all three searches. At 30 ms the next and reversed scores were 37 and 36. At 15 ms they fell to 32 and 31, giving exactly the required eight-hit lead. The date check caught it. The tighter rule fails the transfer criterion even though it retains links on three dates. At fixed scale the scores were 32 and 34, too close to pass. File 40 lost its tight comparison by one hit (34/53 against 24 and 20).

**One accepted run passed 48 marks at 30 ms.** Runs require adjacent hits on both lists with unscaled gaps of 0.25 to 1.5 s. The original column also disallows an intervening original mark. File 43 reached 55 by both counts, compared with at most 31 in May 2016. At 15 ms the run fell to 39 despite 296 hits. At fixed scale it fell to 38 and the file failed with 148/308. The length is relevant to the [48-mark comparison](../../discoveries/click-imprint.md), but 100b belonged to the [training set](https://github.com/ivanbaluta/whales2human/blob/e687c56bdfbdd0a53b6b17712c6b5ced4b529ec3/experiments/rhythm-transfer/plan.md). Any future test would need to keep this encounter out of training and establish the source independently. Several dates and possibly the same animals recur across studies. This is an offline timing check. It gives no listener prediction or caller label.

## A match 23 minutes into a dive

**File 27 fits 090c on 31 March, 1411.985 s into the dive that began at tag second 12980.** The [review by @YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/4620#pullrequestreview-6545239519) found this while looking for accidental matches. We reproduced it after seeing the scores. The [plan](plan.md) covered the first 600 s of each dive. File 27 scored at most 37/101 in that search. The five planned links stand. This sixth candidate shares a day with file 29.

We repeated the search at four later offsets from **each dive start**, using the same inputs, thinning and thresholds. At 600, 1200, 1800 and 2400 s, respectively, 57, 57, 57 and 31 windows qualified. Each includes its left edge and stops before the earliest of 600 s later, dive end or tag removal. The cutoff on 078c still applies. These windows cover at most the first 3000 s. We also let all 260 windows compete at once, including the 58 openings. Any other window can be the runner-up, even within the same dive. We used the window start for the clock check.

| Search for file 27 | 090c hits / 101 | Next window | Best reversal |
| --- | ---: | ---: | ---: |
| 30 ms, windows starting at +1200 s | 77 | 38 | 37 |
| 15 ms, same windows | 71 | 28 | 26 |
| Fixed scale, same windows | 76 | 35 | 36 |
| 30 ms, all windows | 77 | 40 | 39 |
| 15 ms, all windows | 71 | 28 | 28 |
| Fixed scale, all windows | 76 | 37 | 36 |

At 30 ms the four later searches per file gave 28/80 fits reaching 60% on tag days and 22/84 on other days. Of these, only file 27 at +1200 s beat both rivals by the required margin. It also passed the date and clock checks. It was the only later pass at 15 ms and at fixed scale too. These are repeated searches of 20 and 21 files, respectively. They cannot give an independent error rate. With all windows competing at 30 ms, the five original links survive alongside file 27. File 18 still misses the clock limit.

With k = -1 and a shift of 211.985 s in that window, the nominal clocks differ by +43.512 s, close to +40.330 s for file 29. The longest run is **nine consecutive marks** on both counts. The photo rule abstains. A file labelled "first clicks" can match a tag well into a dive. Timing alone cannot tell us whether the wearer made those clicks.

**The tighter result depends on rounding.** For file 27 only, we kept the same retained indices and compared the original seconds without rounding either series. Holding the fitted scale and shift from each rounded search gave 74/101 at 30 ms and 57/101 at 15 ms. Refitting the same scales and 5 ms shifts across all 260 windows still picked 090c. At 30 ms it scored 76 against 37 and 37. At 15 ms it scored 61 against 27 and 27, exactly the minimum count for 60%.

**Another year.** We also repeated the reviewer's control with the 2016 first-click files from the same workbook against just the 58 openings in 2015. As in [#4619](https://github.com/DenisSergeevitch/whales2human/pull/4619), we used the 2016 filename times directly. Two of 59 files missed the mark count or span. Of 57 files on 12 days, 23 reached 60% hits at 30 ms, six at 15 ms and 15 at fixed scale. None passed the full timing rule in any mode, even before checking dates. In the opposite direction #4619 found one wrong-year pass in 41 files at 30 ms. Keep the date check.

## Replay

Use Python 3.12.10 and NumPy 2.2.6 from the repository root. Set `D` to a directory outside the checkout with these files.

- `S120/IPI_dataset.xlsx` from [Mevorach et al., Project CETI and DSWP](https://github.com/Project-CETI/Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/blob/547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/IPI_dataset.xlsx)
- `S429C/clall.txt` only from the [Marques supplement instructions](../click-imprint/README.md#inputs-and-commands)
- `S1645B/Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx` from [Konrad et al., Dryad via Zenodo](https://zenodo.org/records/4937636)

The [matcher](../five-dives/match.py) checks SHA-256 for those three inputs and the [dive table](../labels-use/dives.csv) and [wear limits](../behaviour-labels/deployments.csv), using LF for the two tables. Its contents and path are identical in #4616, #4619 and this PR. No earlier PR needs to be installed. See the [plan](plan.md) for source credits, cutoffs and clock choices.

```sh
python3 -I experiments/boat-2015/test_check.py
python3 -I experiments/boat-2015/check.py "$D"
python3 -I experiments/boat-2015/followup.py "$D"
```

Expect ten tests, 58 openings, 41 eligible boat files and `Decision: transfer on this panel`. Each score row gives mode, file, number of marks, tag, opening second, hits, next dive, reversal, best other tag, k, shift in 5 ms ticks, timing pass, same day, signed clock difference in seconds, full decisions at -150/0/+150 s and the two run lengths. Mode `090` restricts only the tag panel. The program prints the first top-scoring row even on ties.

The [follow-up](followup.py) prints the year, file, delay in seconds (or `all`), mode, tag, window start, retained count, hits, runner-up, reversal, k, shift in ticks, clock difference, both runs and full decision for each timing pass and file 27. In the summaries `enough` counts scores at or above 60% before testing the margins. Expect one later pass in 80 searches on tag days, zero in 84 on other days and zero in 57 files from 2016. The last three rows give the unrounded winner, hits, k, shift in ticks and both rivals.

For the original opening search, a separate implementation parsed the inputs, searched shifts by FFT and checked the leading counts directly. With the shared matcher's binary64 conversion and ties-to-even rounding to ms, all 46 file checks and all 164 result rows agreed, including scores, shifts, clock decisions and runs. An initial cross-check rounded the decimal text directly. A few rejected fits then differed, including a tie for file 13 in the 090 search. All eligibility, timing and link decisions were unchanged under that reading. No threshold or clock was adjusted after scoring.
