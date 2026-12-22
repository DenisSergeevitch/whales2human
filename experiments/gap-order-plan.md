# Which comes first on B, a break in detections or a turn?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory plan before scoring

Follow [T01](../theories/current/dive-intention.md). [#566](https://github.com/DenisSergeevitch/whales2human/pull/566) studied both turn directions after a gap. [#496](https://github.com/DenisSergeevitch/whales2human/pull/496) tested turn size after regular clicks resumed. Here B is still producing regular detections at prediction. If the animals change search activity together, a break on A might make a gap on B more likely to register before a turn. A turn might instead reduce detectability. We test which event is registered first and retain cases missing either or both events. No inference of silence, hearing or response onset.

## Data and prior checks

Use Marques et al. and the tag teams' [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt (26606776) and Jacobs et al., DSWP [S06](../SOURCES.md#s06-depth-and-posture) version 2 pressure, pitch and heading at 10 Hz. Check deployment names from Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment), using Name only for this assignment. Hold out each whole date and both directions against the other two.

| Dominica encounter | Tags | Recorded names | Add to second tag, s |
| --- | --- | --- | ---: |
| 29 April 2014 | 119a/b | Sally and TBB | 1870.17 |
| 19 March 2015 | 078b/c | Nalgene and Tweak | 1242.62 |
| 31 March 2015 | 090a/b | Pinchy and Fork | 1449.72 |

Use the pre-existing [#775](https://github.com/DenisSergeevitch/whales2human/pull/775) offsets from [#429](https://github.com/DenisSergeevitch/whales2human/pull/429). These are retrospective alignments. Absolute tag-on labels can disagree. Do not realign by outcomes. Omit 078a to avoid repeating Fork and April 1 due to the pressure clock step. Other files and S01 overlap these dates. The six distinct names and separate depth histories support different wearers, without assigning every click to that wearer. Verify pressure separation and report elapsed click to sensor depth disagreement. I saw previous results, file grids, names and time coverage. A preflight before lead or motion filtering found 177, 76 and 307 candidate A gaps respectively. No B event counts or scores inspected for this analysis.

## One prediction

Use exact deduplicated tag detection times rounded to ns. Set q to multiples of 5 s on the first tag clock. Each train at an anchor must end with five successive gaps of 0.2–1.5 s. At q A's latest detection age must be below 7 s. Age ≥2 s flags a break. At t = q+5 s B's age must be below 1.5 s with five regular gaps. Use detections through each anchor inclusive. Require both tags' detection extents to cover q−20 through t+50 s. Check shared patterns on the 20 s ending at q. Drop if any 4 ms closed interval within ±3 s holds at least four cross-tag differences and at least 20% of the smaller detection count.

Use trailing one-second circular mean headings, ending at the anchor and each preceding second back to −10 s. Floor local cutoffs to complete 100 ms samples, time zero is sample zero. Require finite pressure, pitch and heading, absolute pitch ≤60° and circular resultant ≥0.9 throughout these seconds and B's following 20 s. Require both mean anchor depths ≥100 m. Report losses from later readability.

At each of the 20 subsequent whole seconds on B record the first time since detection reaches ≥2 s and the first absolute wrapped departure ≥15° from the anchor heading. The gap is recognized when the threshold is reached. Do not backdate it. Outcomes are gap first, turn first, neither or tied (last two combined). A sole event wins. Also report both-event orders, sole events and ties separately. No use of future clicks or movement in the predictors.

## Fixed score

Use the nearest 20 eligible windows per training date by Manhattan distance, ties by B tag then q. For B use anchor mean depth /500, mean depth changes over 5 and 10 s /30 each, mean anchor pitch in radians, signed wrapped heading changes over 5 and 10 s /30° each, median last five detection intervals in seconds and latest detection age in seconds. Shared adds the same features for A through q except age. Add one to each class count, divide by 43. On A breaks move 0.05 from turn first to gap first capped by available mass. Compare shared, B alone and reverse transfer. Score mean sum of three squared errors on A breaks within each date, also all windows.

Require 15 breaks, 30 controls and ≥3 gap-first and ≥3 turn-first warnings per date. Otherwise inconclusive. Require at least 0.002 equal-date gain against shared, positive gain against each rival, positive shared gain on every date and with each date's test scores omitted. Otherwise retire. Check first eligible warning per B at least 25 s apart, no prior 15° B excursion in ten seconds, ≥30 m anchor depth separation, and shifting the second tag ±1 s with all opportunities rebuilt. Only descriptive for both-event cases. No diagnostic rescues a miss. Verify independently from pinned files.
