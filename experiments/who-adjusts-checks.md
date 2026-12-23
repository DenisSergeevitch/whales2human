# Counts before scoring

Committed before any model was fitted and before any observed cue count was printed. [Plan](who-adjusts-plan.md). Commands: `who_adjusts.py "$D" --gate` and the independent `who_adjusts_check.py "$D" --gate`. The two scripts print the same cohort counts, exclusion reasons, rotation expectations and pre-committed window counts. Both self-tests pass, including the two synthetic worlds: the listener world gives β_pre −3.76 and β_post −5.99, the caller world β_pre −0.03 and β_post −4.78.

## Cohorts

| | Intervals | Wearer starts | Dates | Tags with cases |
| --- | ---: | ---: | ---: | ---: |
| S19A (T-465, post hoc duplicate rule) | 1,002 | 959 | 14 | 20 |
| S04 (T-738) | 244 | 234 | 2 | 3 |
| **Pooled** | **1,246** | **1,193** | **16** | **23** |

Both reproduce the published cohorts. Exclusions: on S19A, 157 rows on the unlabelled tag, 2 of unknown end, 363 by the duplicate rule, 6 with the origin inside an unknown-end coda and 50 without follow-up; on S04, 17 by the duplicate rule, 1 own overlap and 12 without follow-up.

## Exposure

Other codas within 60 s of each retained origin, counted as interval–coda pairs, without using when the wearer started next:

| | S19A | S04 |
| --- | ---: | ---: |
| Began at or before the wearer's end and ended after it | 274 | 34 |
| … of which end more than 1 s after it (they can cue after 3 s) | 9 | 2 |
| Ended in the 2 s before the wearer's end | 357 | 75 |
| Began after the wearer's end, ending within 60 s | 7,865 | 1,426 |

The recount counts every coda beginning within 60 s after the wearer's end, wherever it ends: 7,969 and 1,444.

Expected cue starts under 499 rotations of the other voices:

| | E_rot_pre | E_rot_post |
| --- | ---: | ---: |
| S19A | 30.72 | 265.54 |
| S04 | 8.98 | 49.94 |
| **Pooled** | **39.70** | **315.48** |

**Evidence floor met:** 1,193 events (at least 100) and pooled E_rot_pre 39.70 (at least 20). S04's E_rot_pre is at least 5, so the verdict requires β_pre to keep its sign on S04 alone.

**As the plan expected, pre-committed ends sit early in the pause.** Only 11 of 308 pre-committed codas end more than 1 s after the wearer's end, so this test can say almost nothing about the late part of the pause, where the residual sits.

## Note added after scoring, following review (21 December 2026)

This page was committed before scoring and is left as it was. Two of its statements need limits:

- **"Began after" count.** The plan requires the two scripts' gate counts to match exactly. The scorer counts codas that begin after the wearer's end and end within 60 s of it (7,865 and 1,426). The recount counts codas that begin within 60 s, wherever they end (7,969 and 1,444). The post hoc [`who_adjusts_posthoc.py`](who_adjusts_posthoc.py) prints both counts and the 104 and 18 codas that make up the difference. These counts enter no score, and every other gate count matches. Neither script was changed. Output: [who-adjusts-output.md](who-adjusts-output.md).
- **Synthetic β values.** The β values above come from `who_adjusts.py --test` only. The recount runs its own synthetic worlds (`Random(17)`, balanced cases) and prints only pass or fail.
