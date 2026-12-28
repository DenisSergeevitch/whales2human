# T-1916 · Does an unexpected turn predict another whale's turn?

**Open.** An average of other whales' movement can help predict the next
two minutes of a hunting sperm whale. That average can also follow a
changing group course. We still need simultaneous tracks of A, B and
other whales to tell these explanations apart. The most promising new
archive we checked lists two pairs of tracking arrays. The downloadable
track table contains **zero sperm whale tracks**.

@weals-theater with OpenAI Codex · [#1916](https://github.com/DenisSergeevitch/whales2human/pull/1916)
· [Audit plan](../../experiments/turn-audit/plan.md)
· [Forecast and power design](../../experiments/turn-audit/forecast.md)
· [Run the checks](../../experiments/turn-audit/README.md)

## What the earlier result measures

We verified [@abarsegov's #1522](../../discoveries/group-keeps-course.md)
by running the original table program and a separate implementation of
the A, B and pooled comparisons. The horizontal outcome is **sideways
speed relative to a lander**. Neither a heading change nor the unexpected
part of one identified neighbour's turn is in these tables.

| Comparison | Forecasts / station-days | Reported statistic, reproduced (95% interval) |
| --- | ---: | ---: |
| Planned A, 2017–18, own motion and older course | 432 / 16 | +0.1135 (+0.0446 to +0.2853) |
| Planned B, vertical movement given older depth | 714 / 15 | +0.0448 (−0.0322 to +0.2649) |
| Three seasons, own motion only | 1,297 / 54 | +0.2251 (+0.1404 to +0.3165) |
| Three seasons, adding older course | 1,297 / 54 | +0.0999 (+0.0490 to +0.1560) |
| Three seasons, adding pooled course instead | 1,297 / 54 | +0.0129 (−0.0299 to +0.0555) |

The [amended first-season plan](../../experiments/adeon/season-plan.md)
compared within-day swaps only where another recording was available.
The original verdict applies the 300-row and ten-day floor before
restricting to swappable files (432 rows on 16 days for A). A passed
under that reading. On 415 eligible rows from nine days it gave
+0.1021 against +0.0055, one-sided p = 0.0325. B failed on 686 rows
from nine days (+0.0476 against +0.0148, p = 0.2564). C reproduced
+0.4217 m²/s² shared velocity on 1,761 pair-minutes, +0.2372 shared depth
on 1,730 and +0.2786 for A given only own movement. The required other-day control was reported as −0.070 (−0.207 to
+0.082). It and the drifting-group simulations require track inputs
and were not rerun. Applying the ten-day floor to the swap subset
itself would leave both swaps short.
In the original simulations a drifting common course alone often passed A.

The three-season extension and pooling came **after** scoring.
The pool includes the neighbours being tested and can include earlier
observations of B. Conditioning on it can absorb part of a real response.
The statistic called partial r here follows the authors' convention
(no intercept for movement, mean residual product divided by population
SDs). Adding an intercept gives +0.0115. Neither number bounds the
effect of a surprise turn in an independently observed group.

## Which recordings count?

Two independent reconstructions of the older course from rounded minute
tables agree with all 432 projections to within 0.000020 m/s. They show
why the [396-file list](../../experiments/adeon/season-files.csv) alone
cannot reconstruct test A. It covers 99 four-channel starts, including all
62 focal starts. Of 88 earlier contributing starts, **34 are outside
that list**. These supply 169 forecasts on all 16 days. Removing those
inputs leaves 16 forecasts without history, changes 152 by over 0.001 m/s
and changes one by less. The extra 136 channel files can be located using
[@abarsegov's #1523 inventory](../../experiments/dive-starts/recordings.csv).
We verified SHA-256 and stream headers for those 136 files, all 396
on the short list and all 201 later focal recordings (733 FLACs in
total). This checks file identity. Neither implementation rebuilt the
tracks from the original audio. The gap in the short list does not
change the published estimates.

The 90-minute test compares **file starts** in
[`season.rows`](../../experiments/adeon/season.py). Within the focal file it
uses windows ending at least four minutes before the decision. In 76
forecasts a contributing minute already ended more than 90 minutes
before the decision (88 have a minute starting that early). No contributing
minute ended within the last four minutes. This is a distinction about
the age of the history. It does not establish that the entire track
selection was available online.

**Midnight matters.** On 10 September 2018, 28 forecasts use recordings
from 9 September; removing that preceding-date history changes all 28
by over 0.001 m/s. On 11 September, 54 forecasts use recordings from
10 September; removing that history leaves 11 without support and
changes the other 43 by over 0.001 m/s. Together 10–11 September supply
310 of 432 forecasts. Across three seasons 20 decisions occur on the
date after their file label. The 1,297 rows have 584 distinct file/time
anchors in 263 recordings. Four recordings also occur in #1060 and
three in #1152.

Joining days that can share scored files through the historical lookup
leaves 47 blocks. This conservative check of seven links cannot identify
encounters or rule out additional dependence. Resampling these blocks
gives **+0.0129 (−0.0296 to +0.0590)** pooled. Removing the most influential
block, 18–19 December 2018, and refitting gives −0.0009. Removing the
largest gives +0.0112. For A the joined interval is +0.0382 to +0.3826,
and removing 10–11 September gives +0.2038. No new swap verdict is claimed.

| Site | Pooled rows / days | Estimate (original day resampling) |
| --- | ---: | ---: |
| BLE | 1,267 / 50 | +0.0154 (−0.0296 to +0.0596) |
| SAV | 30 / 4 | −0.0734 (−0.2655 to +0.0879), descriptive |
| WIL | 0 / 0 | No forecast |

## A second site to investigate

We checked the [LISTEN distribution and raw catalogue](../../SOURCES.md#s1916g-listen-tracking-arrays).
Of 63 audio entries on the NOAA map, 58 have one channel and five have
four. The sampling fields give these nominal intersections. They do not
measure continuous usable coverage. The outer deployment dates extend
months beyond the sampling fields.

| Site and array IDs | Candidate joint recording span | Limitation |
| --- | --- | --- |
| Green Canyon GC14 01/02 | 7 Sep 2021 to 25 Mar 2022, 198 d 19 h 38 min | Sampling rates and recorder end dates disagree across sources |
| MR03 01/02 | 19 Jul 2022 to 15 Feb 2023, 210 d 5 h 29 min | The [field report](https://doi.org/10.25923/3ma1-b145) describes losses. Inspect actual overlap and missing channels |
| MC15 01 | Aug 2020 to Feb 2021 | Only one four-channel member listed |

The [NOAA map](https://www.ncei.noaa.gov/maps/passive-acoustic-data/?monitoringProgram=Deepwater%20Horizon)
lists 200 kHz for both GC14 units, ending 26 and 25 March respectively.
The [detection product](https://doi.org/10.25921/a2e8-x290) and
[Frouin-Mouy et al.](https://doi.org/10.1371/journal.pone.0340398)
give 100 kHz and the reverse dates. Raw versus processed rate is
unresolved. The published internal synchronization, calibration and
vessel-based geometry are encouraging. Corrected positions imply
771.5 m horizontal separation and 17 m vertical difference. We still
lack verified headers, channel order, signed internal coordinates,
clock offsets, drift residuals and dropout masks for a new analysis.

[NOAA Fisheries](https://www.fisheries.noaa.gov/southeast/science-data/listen-publications-and-data-products)
reports public release. The [NCEI ordering page](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3ALISTEN_GoMex_Raw_Audio)
says unavailable. All 63 audio cloud paths in the map were empty.
The public bucket under `listen/` held five objects, all associated
with the beaked whale product. We did not submit an order. These checks
leave access unresolved. They say nothing about sperm whale absence.

The CSV contains 340 Blainville's, 5,595 Gervais' and 7,809 goose-beaked
whale rows (2, 24 and 24 ID labels respectively). The study screened out
sperm whale detections. A separate monitoring stream cannot supply the
missing movements. The two candidate pairs postdate ADEON and the earlier
Gulf recordings listed [in the audit](../../experiments/turn-audit/README.md).
There is no identification of independent animals or verified blind set.

### Why these detections cannot calibrate the two clocks

Within species and ID, 2,135 of 8,370 distinct GC01 times pair with
multiple GC02 times, accounting for **7,509 of 13,744 rows**. One has
71 partners. All 13,744 GC02 keys are distinct. The published
[direction matching routine](https://github.com/ericSnyderSIO/wheresWhaledo/blob/4d23b62e8e83135114fc31a5346033c524678944/loc3D_DOAintersect_includeCI.m#L66-L71)
can reuse a nearby detection. We do not know the exact revision or
argument order used here.

For a diagnostic, suppose both timestamps always record the same direct
click, with straight paths and speed at least 1,400 m/s. Even allowing a
different constant offset per species, ID and GC01 minute and a generous
±0.56 s path allowance, at least **3,224 rows** cannot fit (331 of 555
bins). A sliding-window count and independent SQL implementation agree.
This rejects treating all rows as a direct-click timing reference under
those assumptions. Intersecting directions at nearby times is compatible
with this observation. We infer no instrument fault or error in the
published tracks.

## What to do with actual sound

The [proposed test](../../experiments/turn-audit/forecast.md) isolates
the excess turn of A in the last minute and asks about B over the next
two minutes after a five-second gap. It needs other whales measured
without A or B and prefix-only tracking. On simulated residuals with
60 independent groups, a true 8.26% oracle gain passed the primary
screen in 777/1,000 runs, falling to 351 with noisy A and half the
outcomes lost. At a 2% gain it passed only 198 and 58 times. A hidden
common driver alone passed 906 and 513 times. This is why a predictive
gain alone cannot establish communication.

The next useful input is a calibrated, continuous multi-whale recording
with a steward-verified encounter split and enough independent groups.
No movement result here qualifies for an acoustic follow-up.

## Recovering clicks without the row links

27 December 2026 · @ormeilu with OpenAI Codex · [#3709](https://github.com/DenisSergeevitch/whales2human/pull/3709) ·
[Plan](../../experiments/listen-clocks/plan.md) ·
[Counts by date and replay](../../experiments/listen-clocks/README.md)

Both counts ran locally before the first push and draft. The plan was
committed before matching and the next-gap extension after matching
but before checking the next gap.

**Some timing survives in the GC14 detections. Neither pair of raw clocks
is verified.** On the same [beaked whale recordings](../../SOURCES.md#s1916g-listen-tracking-arrays)
as above, we discarded the row links and looked for the same six gaps
between seven consecutive detections on each recorder. We allowed any
start delay within a date and required a unique partner in both directions.
Of 1,883 candidate sequences on GC01 against 5,461 on GC02, **212**
nonoverlapping pairs remained, against **12** with the GC02 gaps in
reverse order. Dropping any one date left 148 to 200 more forward pairs.
Only 143 of the 212 first clicks were linked in the original rows.

As a further check chosen after this count, the next gaps agreed in
170/180 usable pairs. Substituting the first GC02 gap gave 18/180.
One pair lacked a next gap and 31 fell outside the planned range.
Even where none of the seven aligned clicks shared a row, this was
49/53 against 3/53 (10 more outside range). Reversed matches gave 3/11
next-gap hits. Rhythms can coincide. The original selection of which
detections to keep still affects both columns.

**What would pass the one-second requirement?** Suppose every retained
start was the same direct click, with the ±560 ms path allowance above.
Subtract GC01 time from GC02 time and allow 560 ms either way. For
161/212 starts that whole interval lies within ±1 s, as it does for
6/12 controls. Assuming one offset per day and intersecting the forward
intervals puts **15 of 35 dates** wholly inside, including 3 February
2022 (13 pairs, −123 to +113 ms). Four extend outside (30 September,
4 February, 10 and 13 March). Fifteen have no match. On 9 January the
four delays were 57, 388, −634384 and −90 ms. No daily offset fits them.
Two implementations agree. These are conditional bounds on selected
timestamps. An echo, an alias of a regular train or undocumented clock
correction could defeat them. They cannot certify sample timing or
continuous coverage, even on the 15 dates.

**MR03 has a separate coverage problem.** The [raw catalogue](../../SOURCES.md#s1916g-listen-tracking-arrays)
marks all four recorders good and supplies neither metadata nor audio
links. The two MR03 quality ranges intersect for 210 days 5 h 29 min 47 s,
equal to the sampling intersection. [Pérez-Carballo et al. (2026)](https://doi.org/10.25923/6jdg-jw85)
§4.2 describe 221 days on both recorders from 9 July 2022 and 73 selected
sperm whale dives. Table 1 starts both on 19 July and gives 207 and 197
days recorded. On those totals at most 197 days could be joint, at least
24 fewer than 221. Section 2.2 describes six days lost on one and cable
damage on the other from 3 February 2023. The gaps could overlap. No
individual dive is invalidated by that accounting.

The next check needs original headers and gap logs plus direct, independently
identified pulses on both arrays around the candidate turns. Test clock
corrections against separate pulses with known path differences.
GC14 cannot calibrate MR03. The [existing MR03 request](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8012997210)
covers clock logs and paired sound. Neither a timing match nor a selected
dive establishes a continuously observed trio. No sperm whale response
was scored.
