# Audit the field report against a published film table

This is a reanalysis of reported episodes, not an audio classifier. Start with the [dated exploratory plan](PLAN.md) and [behavioral result](../../theories/current/nursery-mew.md). All times are source-local. See the [Mauritius field](../../SOURCES.md#s-mau-field-mauritius-field-reports) and [filmed nursing](../../SOURCES.md#s-mau-nursing-filmed-nursing) credits.

## Coverage and selection

The exploratory screen covered 36 pinned public report PDFs with two independent text extractors. Both found 25 literal matches to French `miau*`, `miaou*`, `mjaou*` and English `meow*`, `mew*`: four in the 2024 report, ten in each edition of the 2023 report, and one in the 2019 report. Removing the 10 repeated hits in the additional 2023 edition leaves 15 mentions, grouped into 10 context records. Repeat captions and summaries were not counted as extra episodes. One record groups a figure and a diary entry with times 59 minutes apart, so the number of distinct encounters is not certain. Of those 10 records, two name an emitter (Andreas and Myriam), three suggest a candidate or pair without resolving the emitter, and five are unassigned or unresolved. The three focal cases were selected for comparison: the two named calls contrast play/contact with nursing, and the unnamed 2019 case is the one with a separate film-table cross-check. Tentative callers, the swimmer-context figure without an identified conspecific response, and duplicate captions or summaries were not treated as additional identified-caller comparisons. A missing sound note never counted as silence. These are word matches and grouped contexts, not a count of independent calls or a validated acoustic category.

The [report manifest](report-manifest.tsv) gives the publisher filenames, download
links and SHA-256 pins for every report. The [10-context table](contexts.md)
records the report, page, emitter status and selection decision without
reproducing diary text. To repeat the lexical count, place the downloaded PDFs
outside the clone as `source-00.pdf` through `source-35.pdf` and run:

```sh
python3 -I experiments/nursery-mew/screen_census.py /path/to/pinned-reports
```

The script checks each hash and compares per-page counts from PyMuPDF and
Poppler. Grouping word hits into observations still requires inspecting the
sources; the program does not infer a caller.

## Reproduce the focal records

1. Read the 2019 report p. 15 **down the left column, then the right**. Identify the 08:41 observation (Lana first with Mystère, then Yukimi), and the later 09:50 section (Germine vertically stationary with Lana). The next clock is 10:10. Note that neither the time of the mew nor who made it is specified.
2. In the distinct 2023 report inspect pp. 9–11, 31–32, 35 and 39 for speaker attribution, order, the other animal's prior movement, and whether silence is documented. The narrative, not our code, supplies these field interpretations.
3. Download the [original nursing journal PDF](https://www.animalbehaviorandcognition.org/uploads/journals/52/2%20Sarano_et_al_ABC_10(2).pdf) outside the checkout. Two PDF parsing methods check all 11 fields of the 127 filmed records in Table S1 (PDF pages 24–27). Run from the repository root with Python 3.11+, PyMuPDF and Poppler's `pdftotext` (tested: 3.12.16, 1.26.6, 25.03.0):

```sh
python3 -I experiments/nursery-mew/audit.py /path/to/nursing-paper.pdf
```

Optional check of the primary field passages, using the [2019 report](https://www.longitude181.org/pdf/RAPPORT_OBSERVATION_2019.pdf) and the [2023 report](https://www.longitude181.org/pdf/cachalots/Rapport_mission_cachalots_Maurice_2023_Longitude181_IOML_LIS_universite_Toulonv.pdf). A few word and proper-name anchors locate the passages in the pinned editions independently with MuPDF and Poppler. In 2019 even the printed word for the sound is split between the bottom of the left column and the top of the right. Expected: six page checks (2019 p. 15; 2023 pp. 9, 10, 32, 35, 39). This verifies reading order, not sound identity or intent.

```sh
python3 -I experiments/nursery-mew/field_pages.py /path/to/2019-report.pdf /path/to/2023-report.pdf
```

**Source version and focal rows.** [Sauvetre’s 2018 coding report](https://www.longitude181.org/pdf/7_MSauvetre4.pdf) has SHA-256 `aafd2c0190be6b8cb268c3933788379b6557dd61c789c04f6ae791bb571cca2e`. During the review, the journal URL also served a PDF with SHA-256 `3492c5d8184bfea3c84e26cd82d7c890430830779e86e67ea7604a08f7f8898a`, different from the original pinned file. The replay accepts both exact hashes and uses the appropriate coordinate layout for each. On the landscape variant, MuPDF and Poppler independently agree on all 127 appendix rows and reproduce the same focal records, clock bounds, and 126/127 Table 2 match (127/127 without the depth zone).

**Expected film check:** five Lana entries on 5 April; two with Germine (09:58, 427 s nursing/75 s sucking; 10:10, 320 s/3 s). With a common clock the earlier record alone matches the stated vertical posture. Estimate possible clock shifts from only the two *other* caregivers that morning. Under positive-duration overlap the 09:58 record still matches posture at 18/18 admissible integer-minute shifts (−15 to +2). Without the posture criterion 10:10 also overlaps at 15/18. Requiring the film to **start** inside the diary window instead gives 11/16 compatible shifts for 09:58. These shifts are mutually exclusive scenarios, not 18 observations, probabilities or a proof that a film contains the sound. The film study did not code mews.

**The match has only two seconds of slack.** If the printed minute is treated as an exact instant, all real-valued offsets compatible with the earlier caregivers are between −905 and +180 seconds; the vertical clip stops overlapping at the lower threshold of −907. The sources do not report the seconds of each start. For example, at a common shift of −15 minutes both earlier caregivers still fit, but the vertical nursing sequence ends at 09:50:07. If the diary’s “09:50” entry actually began at 09:50:10, there is no overlap. For the weaker question of whether Lana *actively sucked* in that 20-minute block at all, combine the two nonoverlapping films of the pair. If each stamp may be off by ±30 s, the earlier caregiver matches admit common shifts from −965 to +240 s. The shorter film guarantees all three of its active seconds in the block for shifts −1140 to −380 s; the longer guarantees at least three for −492 to +305 s. Together they cover every admissible shift. This requires the same clock correction to transfer from the earlier pair records to the later films; the study used three camera models and lists no camera ID per record. The footage is not independently synchronized to the sound. At ±48 s, a shift of +275 s can fit both earlier caregiver films but place all 75+3 active seconds outside the later diary interval.

**Cross-check: missing is not always unmeasured.** The appendix leaves the two outcome fields blank in 40 records. The main article reports 40 nursing records without observed sucking and explicitly codes zeros in Table 2. Two independent layouts per table agree on 126/127 fingerprints after the blank/zero mapping; 127/127 when only depth zone is removed. All five April 5 entries match uniquely without using their outcomes. In the 08:41 diary section Lana suckled at Mystère, but the only Lana/Mystère clip in all 127 films scores 125 s of nursing posture with **zero observed sucking**. It supports the earlier pair identification, not synchronization by the sucking action; a partial film can miss what an observer saw. In the 2018 joint record of Miss Tautou and Ali, the unique match shows zero seconds of observed sucking despite 103 s alongside the nurse: proximity is not sucking. For the 2017 joint record of Miss Tautou and Baptiste, S1's 100-s entry has depth zone 2, the unmatched 100-s main-table entry has zone 3; another 100-s record involves actual sucking. Duration alone does not identify a named animal's outcome. A zero is an observational code; a dash is not proof that no milk was received.

No source media, figure, original diary text, sensitive coordinates or original data files are included. No new animal interaction.
