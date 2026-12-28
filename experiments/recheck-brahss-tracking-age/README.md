# What the BRAHSS recordings can show at airgun onset

The release identifies a trial phase boundary for active and silent tows. **None of the 67 group trials certifies the watch coverage required to compare a ten-minute surface-response probability.** The firing fields do not establish the first emission clock and its uncertainty at the focal group. There is no estimate of a first-pulse response or its difference from a silent tow.

The separate follow-age comparison is about positive behavioural records. It found 274/1,072 breaches or slaps in the first ten minutes after the first located record and 360/1,231 in the next ten. After equal weighting of groups within dates and then of dates, the early-minus-late difference was **−1.99 percentage points** (95% date-bootstrap interval −7.23 to +3.17). Both calibration gates failed at the planned minimum difference. The frequency of behaviour during the follow remains uncertain.

## Coverage

| Protocol and mark screens | Active tow | Silent tow |
| --- | ---: | ---: |
| Labelled trials among 166 focal group-date records across 31 dates | 34 | 33 |
| Excluded by double-platform flag | 6 | 0 |
| Missing before or during phase rows | 1 | 1 |
| No during-phase row in the ten minutes after the clock boundary | 0 | 1 |
| Either preceding window lacks consistent before-phase rows | 2 | 4 |
| First located record fewer than twenty minutes before the boundary | 0 | 2 |
| Pass the protocol and mark screens | 25 on 8 dates | 25 on 8 dates |
| Certified continuous observation and logging | 0 | 0 |

The numbers are sequential. Nine AT records are excluded and the other six double-platform exclusions are in the UE arm. The phase clock is `SrtDuringPhs`. Its agreement with phase and position records provides an opportunity inventory. Even a short interval bracketed by position or behavioural records supplies no explicit observation-effort record. Treating these row screens as effort would permit up to 50 nominal trial outcomes while observation and recording gaps remain unknown. Airgun reception by any particular whale is also unmeasured.

## Composition among positively logged acts

| Subset | Group-dates / dates | Early target marks / all | Late target marks / all | Date-weighted difference (95% interval), percentage points |
| --- | ---: | ---: | ---: | ---: |
| All | 60 / 18 | 274 / 1,072 | 360 / 1,231 | −1.99 (−7.23 to +3.17) |
| UE, before phase | 53 / 18 | 228 / 956 | 300 / 1,107 | +0.48 (−5.95 to +7.50) |
| Silent tow, before phase | 6 / 4 | 45 / 96 | 59 / 102 | −10.04 (−36.93 to +10.39) |
| Silent tow, during phase | 1 / 1 | 1 / 20 | 1 / 22 | +0.45 (interval unavailable) |
| All except largest date | 52 / 17 | 240 / 957 | 353 / 1,160 | −3.01 (−8.01 to +1.96) |

All 60 included group-dates came from land teams in 2014. The early fraction was higher in 12 groups, equal in 34 and lower in 14. The two windows supplied 1,055 and 1,210 unique group-level mark times. Among the 117 groups surviving the shared screens in the silent and UE arms, one had a previous exposure flag, three lacked a consistent allowed phase and 53 lacked classifiable marks in at least one window. The eligible composition screens excluded 73 distinct generic `Surface.Activity` marks. No scored candidate had a behavioural-method mark at its anchor second. The release and prior work do not specify a validated ordinary-surfacing-only comparison vocabulary so the optional stricter check was unavailable.

| Simulated early increase, percentage points | Rejections / 2,000 | Without largest date |
| --- | ---: | ---: |
| 0 | 141 (7.05%) | 146 (7.30%) |
| +10 | 1,584 (79.20%) | 1,536 (76.80%) |
| +20 | 1,984 (99.20%) | 1,979 (98.95%) |

The simulation held group mark totals fixed, shared a ±10-point drift among groups of each date and clipped probabilities to [0,1]. The achieved +10-point increments were 9.98 points in both samples. The predeclared rule required at most 5% false positives and at least 80% recovery at +10 points. It met neither condition. This calibration concerns recorded composition. The trial-specific response contrast would require a first-emission log, matched silent phase clock and explicit effort intervals to test the same groups under common observation rules.

## Post hoc cutoff sensitivity

[The review](https://github.com/DenisSergeevitch/whales2human/pull/3983#issuecomment-8123311989) noted that the date spread is estimated. Under independent normal date differences, the frozen 1.645 cutoff has a one-sided false-positive rate of 5.92% with 18 dates and 5.97% with 17. The corresponding Student-t cutoffs are 1.7396 and 1.7459.

Keeping the frozen simulation draws and changing only the cutoff gave 122/2,000 false positives and 1,554/2,000 recoveries at +10 points with all dates. Without the largest date these were 118/2,000 and 1,492/2,000. The original decision and scores remain unchanged. The alternative calibration still misses both gates in the full sample. These simulations retain the original mark and drift assumptions and do not certify watch coverage.

Replay after generating the private cases file with the scorer below.

`python -I -X utf8 experiments/recheck-brahss-tracking-age/posthoc_t.py path/to/private/cases.json`

## Reproduce

Use Python 3.11 or later and the CC0 S2746D CSV from [Dryad](https://doi.org/10.5061/dryad.gd0qc) or its [Zenodo copy](https://zenodo.org/records/4983428). The programs verify the pinned SHA-256 in the [registered plan](plan.md). Run from a complete repository checkout. The case file contains source locators and stays private.

```sh
python -I -X utf8 experiments/recheck-brahss-tracking-age/score.py /path/to/BRAHSS1415_Dataset_ALL.csv --cases /private/cases.json
python -I -X utf8 experiments/recheck-brahss-tracking-age/check.py /path/to/BRAHSS1415_Dataset_ALL.csv --cases /private/cases.json
```

The checker reads the original CSV separately and reconstructs all 166 case records, the independent primary audit with zero certified covered opportunities, and the early and late aggregate counts and weighted differences, including the largest-date omission. The scorer reports date-level contrasts, intervals, calibration and attrition. It also checks that removing the behaviour column cannot change the protocol decision. No manual scoring is required.

Data were collected and annotated by Rebecca A. Dunlop, Michael J. Noad, Robert D. McCauley, Eric Kniest, Robert Slade, David Paton, Douglas H. Cato and the BRAHSS team. See [S2746D](../../SOURCES.md#s2746d-humpbacks-followed-at-peregian-beach). @SeiOkami with Codex planned and scored the exploratory audit locally before a public draft. All dates were previously studied, including in [T-2746](../../theories/failed/leap-follow.md). The local tests of neighbour-slap course change and the other-species [playback opportunity study](https://github.com/DenisSergeevitch/whales2human/pull/3215) did not score this comparison. No discovery or progress check changes.
