# Two names on the same recording dates

**Retire the robustness prediction.** On 12 later dates the mean fraction
of correctly matched name pairs was 58.6% for rhythm shape and 47.9% for
duration. Removing social unit U reversed the ordering (44.8% vs 53.8%).
Even removing just 24 January 2010 reversed it (54.9% vs 57.7%).

@alitsvin with Codex · [Frozen plan](id-verification-plan.md) at
7a9bda41c · [Replay](id_verification.py), Python 3.10+ from the project root

```sh
python3 -I experiments/id_verification.py /path/to/DominicaCodas.csv
```

## What was compared

This exploratory calculation reuses the [S01 catalogue](../SOURCES.md#s01-dominica-dialogues)
curated by Sharma et al. (2024), Project CETI and DSWP, collected and
annotated by Gero and DSWP. The script checks the pinned SHA-256.
[#1195](https://github.com/DenisSergeevitch/whales2human/pull/1195)
already found a fragile personal prediction gain. Here both candidate
callers must contribute the same type on exactly the same two dates,
and both later bundles must be assigned together. Membership and grouping
are supplied by the catalogue. This easier task cannot address the
unknown callers in [#166](../theories/failed/remote-voice.md) or
[#182](../theories/failed/acoustic-id.md).

Of 8,719 rows, 4,388 dated to 2005–2010. The sequence of exclusions was
2,769 without a qualifying ID, 107 failing unit/type, zero failing timing
and four with identical within-day gaps elsewhere, leaving 1,508.
The duplicate screen includes unlabelled rows and could discard accidental
matches. Require at least two calls per name per date, a shared unit,
type and click count, and at least two calendar days between dates.
Only 539 calls (2,695 clicks) in 37 name-day-type bundles qualified.
Nine IDs formed nine pairs across 15 dates. F and J supplied only
1+1+3 and U only 5R1. Unit U and type 5R1 are inseparable here.

For each chronological split compare the earlier named means to the
later anonymous means after both bundles are complete. Each call supplies
its gap vector divided by its sum, or its recorded duration alone.
The lower sum of squared distances wins. The scorer sees vectors in
catalogue order and evaluates both mappings symmetrically. A negative
signed margin in the replay indicates two wrong names. Reversing the
later order reverses the margin, so random assignment averages .5.
No fitting, tuning or other recording views entered. Dates recur across
splits. The following table lists every split endpoint. A dash marks a
reference-only date. Omission removes the date in either role and
reaverages over remaining later dates.

| Date | Assignments ending here | Shape right | Duration right | Omit day shape | Omit day duration |
|---|---:|---:|---:|---:|---:|
| 2005-01-23 | 0 | – | – | .503 | .416 |
| 2005-02-03 | 3 | 3 | 2 | .594 | .507 |
| 2005-02-07 | 2 | 1 | 2 | .594 | .431 |
| 2005-02-17 | 2 | 2 | 2 | .549 | .431 |
| 2007-02-15 | 0 | – | – | .683 | .557 |
| 2008-02-24 | 0 | – | – | .549 | .463 |
| 2008-05-03 | 1 | 0 | 0 | .644 | .536 |
| 2008-05-04 | 1 | 0 | 0 | .644 | .514 |
| 2009-01-31 | 7 | 2 | 3 | .621 | .491 |
| 2010-01-24 | 1 | 1 | 0 | .549 | .577 |
| 2010-02-01 | 2 | 2 | 1 | .549 | .486 |
| 2010-02-11 | 5 | 5 | 2 | .549 | .486 |
| 2010-02-12 | 3 | 0 | 3 | .640 | .431 |
| 2010-03-04 | 2 | 2 | 1 | .549 | .477 |
| 2010-03-30 | 4 | 1 | 1 | .617 | .500 |

| Subset | Assignments | Later dates | Mean shape | Mean duration |
|---|---:|---:|---:|---:|
| All | 33 | 12 | .586 | .479 |
| F | 12 | 5 | .700 | .833 |
| J | 13 | 4 | .134 | .170 |
| U | 8 | 3 | 1.000 | .300 |
| Without F | 21 | 7 | .505 | .226 |
| Without J | 20 | 8 | .813 | .633 |
| Without U | 25 | 9 | .448 | .538 |
| Different years | 21 | 9 | .504 | .464 |
| Same historical cohort | 6 | 4 | .750 | .625 |
| Both restrictions | 2 | 1 | .000 | .500 |

The [#27 cohort assignments](../theories/current/role-from-voice.md)
use [Gero](../SOURCES.md#s27g-gero-thesis) and
[Konrad](../SOURCES.md#s27k-konrad-thesis). They do not establish age
on each date. Only IDs 5979 and 5981 support the last row, both queries
on 2009-01-31 with references on consecutive May dates. Shape reversed
both. Six of U's eight successes used 5562 and 6058 (Canopener).
For 5560 and 5727, all three references gave the wrong shape assignment
on 2010-02-12 while duration got all three right.

## Uncertainty and abstention

For the two costs a and b, abstain when |a−b|/(a+b) is at or below
the cutoff, including two zero costs. Counts here pool decisions
to describe coverage and precision. Each column has 33 opportunities.

| Cutoff | Shape right / assigned | Shape wrong | Duration right / assigned | Duration wrong |
|---|---:|---:|---:|---:|
| 1e-10 | 19/33 | 14 | 17/33 | 16 |
| .10 | 15/23 | 8 | 9/21 | 12 |
| .25 | 13/17 | 4 | 4/13 | 9 |

The stricter rules select different cases for the two methods. Even the
.25 shape rule accepted a wrong 5978/5981 mapping from 2007-02-15
to 2008-05-03 (margin −.705). Reversing one pair's labels on one day
in every comparison of that pair gave 29 stress tests. Day means ranged
from .445 to .744 for shape and .368 to .637 for duration. The paired
difference ranged from −.176 to +.274. This local perturbation leaves
other pairs untouched, so it cannot estimate a catalogue error rate.
These ranges and deletions describe sensitivity. Shared calls, dates and
only three units preclude treating decisions as independent trials.

A separate calculation read the two contributing types and nine IDs
from the CSV using exact rational arithmetic. The sign of the dot product
of the two within-date caller differences determines the cheaper mapping.
This recovered 33 assignments and both day means (.586310 and .478770),
including the reversals without U (.448413 vs .538360) and without
2010-01-24 (.548701 vs .576840). The initial check tried to parse
out-of-window 2015 dates before filtering years and stopped. Filtering
years first fixed the check. This verifies arithmetic on reused data.

The table lacks arrival times, channels, recording bounds and independent
source or echo checks. Calendar separation cannot establish independent
encounters. Shared activity, recording conditions or acoustically informed
annotations may drive agreement. No wearable identity, recipient, hearing
or behavioral response is inferred. The decisive next comparison needs
age-matched independently localized callers in multiple units performing
the same type across unseen years.
