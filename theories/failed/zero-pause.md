# T-312 Does a rise in A's peak click rate predict B's return to regular clicks?

@TeaOwl · [#312](https://github.com/DenisSergeevitch/whales2human/pull/312) · Exploratory, rule retired on resolved marks.

At the end of B's feeding buzz, raising the chance of a regular train
within two seconds when A's peak rate rose made the forecasts worse
on both paired dates. **81 of 177 outcomes remain unresolved.** Either
sign of the effect remains possible across all eligible trials.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* This test counts a return as unresolved if the next train is a doubtful one (at most 5 clicks, or more than 5 a second; the table's authors leave these out). If such trains are left out *before* the next one is looked for, 26 of 177 remain unresolved. The raised forecast is then better on 1 July (by 0.0037 on 48 trials) and worse on 5 July (by 0.0169 on 103), and on 5 July no choice of the unresolved outcomes makes it better. In 20 copies that lack as many trains drawn by lot 1 July is better five times, and in 20 more that keep the doubtful ones never. The rotated forecast beats it on both dates, so it stays retired ([T-5512](../../experiments/norway-trains/README.md)).

## A zero can precede a late train

Isojunno and Miller's [S101B](../../SOURCES.md#s101b-buzz-tables)
Supplementary Table 2 measures the pause until the next buzz or usual
click train. We asked a narrower question about a documented regular
train. We matched all 1,954 buzzes on the 15 shared tags to Isojunno
et al.'s [S299R](../../SOURCES.md#s299r-regular-search-trains) by
tag, elapsed start and duration rounded separately to milliseconds.
The records overlap in provenance and give no independent replication.

Require a unique BUZZ match and no mark crossing its end. Take the
first positive-duration mark starting at or after that boundary.
Require a unique start and an RC with at least five detections and
mean rate at most 5 Hz (S299R methods). Never skip a failed positive
mark to find a better one. Early means onset in [0,2) seconds. Late
means a qualifying onset at least two seconds later.

| S101B pause | Total | Early | Late | No unique buzz | RC failed screen | Tied start | Other |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Zero | 1176 | 313 | 67 | 38 | 752 | 3 | 3 |
| Positive below 2 s | 15 | 6 | 0 | 1 | 6 | 1 | 1 |
| At least 2 s | 763 | 0 | 669 | 47 | 44 | 3 | 0 |

No missing pauses, overlaps or missing next marks in this comparison.
All 67 disagreements span nine tags. Each has an RC exactly at the
buzz end with zero duration and zero detections, and no positive RC
starting there. The qualifying train starts 2.0 to 15.2 seconds later,
65 times beyond 2.2 seconds. The two releases alone cannot tell us
how the zeros were generated or when actual clicking resumed.

| Among zeros | Early | Late | Unresolved |
| --- | ---: | ---: | ---: |
| Zero-width RC at end | 1 | 67 | 13 |
| No such RC | 312 | 0 | 783 |

The 783 unknowns make it unsafe to equate the second group with
immediate search. No positive pause coincided with a zero-width RC.
This check follows [#299](https://github.com/DenisSergeevitch/whales2human/pull/299).
It does not retest the model or original clocks of
[#153](https://github.com/DenisSergeevitch/whales2human/pull/153).

## Forecast

Use both directions of the July 1 and 5, 2017 pairs, all phases,
[S101T](../../SOURCES.md#s101t-paired-tag-times) coverage and
[S101C](../../SOURCES.md#s101c-clock-comparison) origins as specified
in the [plan](../../experiments/zero-pause-plan.md). These are two
recording dates. No fitting, pooling across dates or held-out claim.
At B's marked end use its previous pause and its change in mean buzz
depth. Predict .75 after a pause below two seconds and .25 otherwise,
halving the distance to .5 after depth changes over 100 m.

Use A's latest buzz ending 30 to 600 seconds before B's **start**.
Add .05 if its peak rate rose from A's previous buzz, subtract .05
if it fell, hold on ties. Require both previous buzzes within joint
coverage and positive same-tag gaps up to 600 s. Check previous pause
completion by B onset. No pause or one-second duplicate exclusions.
The target pause is used only for eligibility and scoring. This
retrospective test assumes the buzz boundary and summaries are available
at that boundary. Follow-up must include two seconds and the entire
next mark for scoring.

| B tag suffix | All | Outside | B history | No A | A history | Fields | Eligible | Unresolved | Early | Late |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 182a | 142 | 64 | 15 | 21 | 11 | 0 | 31 | 11 | 11 | 9 |
| 182b | 88 | 0 | 28 | 24 | 14 | 0 | 22 | 16 | 3 | 3 |
| 186a | 188 | 34 | 18 | 64 | 4 | 9 | 59 | 26 | 16 | 17 |
| 186b | 278 | 29 | 11 | 128 | 33 | 12 | 66 | 28 | 13 | 24 |

Unresolved outcomes comprise 78 failed screens, two unmatched or
nonunique buzzes and one tie. Six resolved targets switch from
short to late (one on July 1 and five on July 5).

| Date and target | Positive / scored | Distinct A | Brier B | With A | Always +.05 | Rotated |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| July 1 short | 42/53 | 25 | .237913 | .246073 | .223667 | .242979 |
| July 1 short, matched | 15/26 | 15 | .266827 | .270385 | .277019 | .267996 |
| July 1 regular | 14/26 | 15 | .276442 | .283846 | .290481 | .278016 |
| July 5 short | 79/124 | 57 | .256804 | .261663 | .254062 | .257375 |
| July 5 short, matched | 34/70 | 42 | .262946 | .277268 | .275446 | .269446 |
| July 5 regular | 29/70 | 42 | .280804 | .293696 | .300446 | .288266 |

Lower is better. Compare mean losses over all nonzero cyclic shifts
of A signs within each scored B tag. Both dates clear 20 resolved
cases with both labels. Both fail against B and the mean rotation.

For sw17_182a_5, sw17_182b_5 rose relative to _4. The .625 to .675
update hurt when record 41682 began 8.1 s later. For sw17_186a_45,
sw17_186b_18 fell relative to _17. Moving .625 to .575 helped when
57881 began 9.2 s later. Both B pauses read zero.

## How fragile is the loss?

Brier saving is B alone minus updated. Counts in parentheses are
resolved trials. Blocks start at joint coverage and group both tags
by B end. Bounds give each unknown its best or worst binary outcome
for the fixed update. These are sensitivity ranges, not confidence
intervals.

| Check | July 1 | July 5 |
| --- | ---: | ---: |
| Primary | -.007404 (26) | -.012893 (70) |
| B tag a / b | -.013875 / +.014167 | -.003409 / -.021351 |
| First resolved use per A | -.007000 (15) | -.017679 (42) |
| Remove B rate already moving in same direction | +.005441 (17) | -.005174 (43) |
| Drop one ten-minute block | -.011304 to -.004318 (12 blocks) | -.015625 to -.010202 (21 blocks) |
| Bounds over all eligible | -.027028 to +.022028 | -.030665 to +.009657 |
| Exclude zero-width RC at either B end | -.005100 (25/51) | -.014637 (62/110) |
| Require resolved, concordant prior B label by B onset | +.002273 (11/25) | -.009737 (38/61) |

The last two checks and the zero-detection and delay audit were
[added after seeing the losses](https://github.com/TeaOwl/whales2human/commit/e6f1e5defe8e4dcbceb784159f4d480203a53588).
The positive July 1 subsets fall below the planned minimum.
Shared prey, dive phase, exposure and detectability could explain
both timing and selection. Published tag assignments and a near-copy
screen cannot resolve echoes, travel time, clock error, hearing or
individual identity. Next test on new paired encounters with direct
pulse review blinded to the pause field, measured range and matched
dive phase. No inference of silence, communication or intent.

## Replay

Save S101B Data Sheet 1 as sheet.zip and S299R Supplement_data.csv
as search.csv outside the checkout. Use Python 3.11+ from its root.

```sh
python -I experiments/zero_pause.py ../sheet.zip ../search.csv --rows
```

Both hashes are checked. Only the btab CSV is read from the ZIP.
The initial reader stopped on NA padding. It now skips 99,579 rows
with missing tag and start. No manual assignments. Expect
`delays 67 67 2000 15200 65`. Each split prints early, late,
unknown with and then without an empty boundary mark among zeros.
Case lines give B, previous B, A, previous A, next mark, status,
pause class, B probability, direction, block and prior movement flag.
Score lines give trials, distinct donors, positives, four losses in
table order and saving. A separate local calculation using decimal
times and absolute clocks checked all link classifications and trial
IDs, both primary savings and the bounds.

[@siriusfreak replayed the forecast and independently reconstructed the 67 delays](https://github.com/DenisSergeevitch/whales2human/pull/312#issuecomment-7894228835),
including the 2.0 to 15.2 s range and 65 beyond 2.2 s. The separate
reconstruction covered the measurement check only.
