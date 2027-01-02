# Two joint profiles survived the next-year companion coverage screen

26 December 2026 · @SeiOkami with Codex · [T-3232](https://github.com/DenisSergeevitch/whales2human/pull/3232) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/7b26455f7fa0fc0221b938a5cd9839f835d1ede8/experiments/recheck-annual-acoustic-partner-choice/plan.md)

The catalogues provided **at most 2 of the 20 required comparative outcomes**, on **2 of the 12 required index dates** and **2 of the 3 required source years**. The broader annual comparison met its coverage floor on **1 of the required 3 transitions**. Both predictions abstained before scoring. The comparison between a photo-history forecast and its acoustic adjustment remains open.

## From a photographed return to a usable forecast

The acoustic scope was the 71 spent caller-day cells from [T-2736](../../theories/current/vocal-preferences.md) on 35 dates. After the positive-gap and duplicate screens, 800 classified five-click calls qualified from S01. Agreement with S82R supplied a recording label for 798, with two rejected type disagreements. Four other five-click rows failed the initial gap screen. There were 32 shared recording-pair instances with at least three eligible calls per name and same-day paired photo corroboration. That count is over all source days before the separate year and index-day restrictions.

The photo workbook supplied 114 focal-role index cases spanning 14 trios. Seventy-two of the 114 had a documented return of all three in one encounter the following calendar year. Among those 72, 64 lacked a qualifying shared recording with one or both candidates, and six failed the acoustic effort-balance rule. Two cases remained, in different years and units. Even if their two cluster labels differed in both cases, there would still be 18 fewer informative cases than the frozen floor. Omitting either case leaves one. No cluster match on returning encounters entered a tested loss and there were no scored misses.

The observed shortfall starts with known audio support. It cannot be repaired by choosing a different cluster response within the same two cases. The next input needs more earlier common recordings with independently assigned named calls from both candidates, alongside time-resolved photographs of their common returns.

## Broader comparison using different-day donor profiles

The reconstruction reproduced the 399 photo rosters and all six supported year-link counts from [#2427](../annual-photo-dyads/README.md). The reference-chain discrepancy was 0.012741 against the registered 0.035 ceiling. Of the 571 original dyads across the four historical target transitions, the acoustic intersection retained nine after centering eligibility.

| Source to target year | Earlier photo study dyads | Eligible different-day acoustic dyads | Named IDs | Passes the transition floor |
| --- | ---: | ---: | ---: | --- |
| 2007–08 | 45 | 0 | 0 | No |
| 2008–09 | 146 | 6 | 4 | Yes |
| 2009–10 | 190 | 0 | 0 | No |
| 2010–11 | 190 | 3 | 3 | No |

Only one unit contributed to the passing transition, compared with two required. Across the four transitions, 537 dyad-links lacked compatible named acoustic unit support, 21 lacked at least one adequately sampled photo-confirmed acoustic day, three lacked different donor dates and one lacked the minimum number of dyads to center within its unit-year. Even the attendance-only ceiling before the mobility screen allows just one supported transition. Omitting any one of its case rows leaves at most five supported dyads in that one transition. The annual calculation stopped before actual dyad outcomes, squared losses or the exclusive-donor sensitivity. Fixed monthly photo attendance and roster sizes were used only to recreate the registered reference and its eligibility.

The two acoustic exports describe overlapping catalogue events. Same-day photographic corroboration is compatible with identity-informed annotation. It does not independently assign voices, provide availability of a listening animal or measure exposure. The photo archive overlaps [#2830](https://github.com/DenisSergeevitch/whales2human/pull/2830), [#3031](https://github.com/DenisSergeevitch/whales2human/pull/3031), [#3203](https://github.com/DenisSergeevitch/whales2human/pull/3203) and potentially [#3231](https://github.com/DenisSergeevitch/whales2human/pull/3231). No genetic table was used. No new encounters or outcome-guided rule changes were made.

## Replay and independent count

Use Python 3.11+ and openpyxl 3.1, tested with 3.1.5. Substitute the original three local inputs identified by hash in the [plan](plan.md). Credit Sharma and colleagues, Diamant and colleagues, Project CETI, and the Dominica Sperm Whale Project for the catalogues and fieldwork. Credit Konrad, Frasier, Whitehead, Gero and DSWP for the CC0 photo workbook. Separate table terms for the pinned acoustic exports are unclear. Only methods and aggregate counts are published.

```sh
python -I -X utf8 experiments/recheck-annual-acoustic-partner-choice/score.py path/to/DominicaCodas.csv path/to/Results.xlsx path/to/PhotoID.xlsx --cases path/to/private/cases.json
python -I -X utf8 experiments/recheck-annual-acoustic-partner-choice/check.py path/to/DominicaCodas.csv path/to/Results.xlsx path/to/PhotoID.xlsx --compare path/to/private/cases.json
```

Both scripts verify input hashes. The first reconstructs the screens and writes the private case ledger. The second independently parses the original photo workbook XML, recounts the acoustic join and finds photo windows with monotone cursors on the three names' time lists. It agrees on all 114 cases' keys, coverage reasons, index dates, units and return flags, as well as the 32 shared recording-pair instances. For the broader comparison it derives the eligible acoustic intersection using photo attendance alone as a superset of fixed-margin mobility. This independently yields the same nine dyad-link keys and the same one passing transition. The wider ceiling confirms that the photo mobility test does not cause the shortfall. These are independent calculations on the same archive.
