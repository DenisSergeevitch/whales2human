# Follow-up photo coverage for returning coda labels

2026-12-26 · @SeiOkami with Codex · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/d6b3c7686149f018338c95bff3d9aaf9226493df/experiments/recheck-photo-coda-recurrence/plan.md) · [Parent #1645](https://github.com/DenisSergeevitch/whales2human/pull/1645)

The earlier acoustic label history could enter the registered comparison on only **one** follow-up date with both a photographed candidate and an undocumented candidate. The wider calibration had **nine** such dates. Both fall short of 20. Neither comparison was fitted, so the acoustic increment remains unestimated. This is a coverage result from previously studied dates, analysed locally before a public draft.

| Panel and unit roster | Candidate follow-ups | Follow-up dates | Forward-evaluable cases | Forward-evaluable dates | Mixed forward-evaluable dates | Forward-evaluable units |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary, retrospective unit map | 47 | 22 | 15 | 11 | 1 | 3 |
| Wider, retrospective unit map | 122 | 34 | 77 | 23 | 9 | 7 |
| Primary, require earlier matching unit label | 41 | 20 | 13 | 10 | 1 | 3 |
| Wider, require earlier matching unit label | 48 | 21 | 20 | 11 | 3 | 3 |

Forward-evaluable means the retained cases from earlier calendar years together supply both outcome values. For the registered roster the 2005 cases supplied the earlier outcomes for 2008–2010. In the primary panel 12 of 15 forward-evaluable cases had a qualifying photo-ID. In the wider panel 58 of 77 did. The registered mixed-date floor checks within-day outcome variation. These case rates describe the retained photo opportunities and do not estimate a Brier comparison.

Of 89 anchor-unit dates with eligible photos, 11 lacked two previously photographed witnesses and 15 had an empty candidate roster. Of the remaining 63, 23 lacked a covered follow-up. Forty anchor-unit dates supplied follow-ups before removing 14 redundant candidate/day predictions. With earlier corroborated membership, 47 anchor-unit dates lacked two witnesses and six had an empty roster, leaving 36, of which 24 supplied covered days. The photo screen retained 11,456 unique time–encounter–ID events after removing 3,980 invalid ID/encounter or excluded-class rows, one timestamp disagreement and 9,564 repeated events. The acoustic screen retained 4,503 entries after excluding 426 out-of-unit rows and collapsing one exact repeat. Counts of photos and entries serve coverage and are not independent trials.

An eligible day required two other members of the mapped unit, chosen before following the candidate, with photos under a common encounter number 7–45 days after the anchor. No eligible photo for the candidate on that day means non-detection by the photo archive. Sightings outside the workbook and physically present animals missed by the camera are unobserved. The available archive cannot separate site persistence from being easier to photograph or label. The same individuals and social units recur across years. The membership check uses prior acoustic assignments and does not provide independent unit evidence. No evidence about hearing or identity at the time of a recorded coda follows.

[#2133](https://github.com/DenisSergeevitch/whales2human/pull/2133) tried to forecast acquisition of any coda label using same-day photo coverage. This study's outcome is later documentary re-identification with an independently defined photo opportunity. [#3232](https://github.com/DenisSergeevitch/whales2human/pull/3232) measured coverage for association between already returning companions, requiring histories from common acoustic recordings. This test does not condition inclusion on the candidate's later identification or require an acoustic pair. [#2390](https://github.com/DenisSergeevitch/whales2human/pull/2390) already used the photo inventory. Progress and discovery evidence are unaffected.

## Replay

Use Python 3.11+ with openpyxl 3.1. The inputs are pinned by SHA-256 in the plan and both scripts. Use the original DominicaCodas.csv for CODAS.csv, the Konrad workbook for PHOTOS.xlsx and rsos180914_si_002.xlsx for UNITS.xlsx. Keep all three outside the checkout. The scripts have no network calls and run in one thread.

    python -I -X utf8 experiments/recheck-photo-coda-recurrence/score.py CODAS.csv PHOTOS.xlsx UNITS.xlsx
    python -I -X utf8 experiments/recheck-photo-coda-recurrence/check.py CODAS.csv PHOTOS.xlsx UNITS.xlsx

The first script makes per-ID photo indexes and searches forward from each anchor. The second builds encounter rosters and computes candidate dates by witness membership, deduplicating after enumeration. It independently reproduced every row above, each of the 90 anchor-roster decisions under both membership rules and the candidate, outcome and acoustic recurrence records in all four panels. Both scripts stop at the registered coverage gate. The scorer's optional --cases writes the full case ledger outside the repository, including subsequent IDs with no photo, duplicate forecasts and follow-up omissions. Pass the resulting file with --cases to the checker to verify the individual opportunities, photo outcomes and gate without printing source records.

Credit Sharma and colleagues, Project CETI, Shane Gero and the Dominica Sperm Whale Project for the pinned [S01](../../SOURCES.md#s01-dominica-dialogues) acoustic catalogue and assignments. Standalone table terms are unspecified. Credit Konrad, Frasier, Whitehead, Gero and the Dominica Sperm Whale Project for the CC0 [S1645B/S1663B](../../SOURCES.md#s1645b-dominica-sighting-records) photo workbook and the [S1054K](../../SOURCES.md#s1054k-unit-association-history) unit archive. Only original code and aggregates accompany this result.
