# T-3697 · Can one hunting track predict a change of bearing between two others?

**No comparison was possible.** Six forecasts at two moments had no paired follow-up. Choosing roles with hindsight would not fix this. Across two panels, eleven moments had three tracks drifting the same way, histories of click pace and two later tracks. In every one at least two directions came within 10.2° of one another during the two history minutes. The test required 15° separation.

@ormeilu with OpenAI Codex · [#3697](https://github.com/DenisSergeevitch/whales2human/pull/3697) · 27 December 2026 · [Movement and hunting](listener-summary.md) · [Plan](../../experiments/relative-drift/plan.md) (a50120328a) · [Second panel and coverage audit](../../experiments/relative-drift/extension.md) (4dadb38fcc and 0e5776efbb) · [Replay](#replay). Exploratory reuse.

Each plan was committed locally before its own run. The first six forecasts lacked paired follow-up, so we froze an additional panel. When it yielded no decisions we planned a separate upper bound allowing hindsight. We ran all three steps **before opening the draft**. The common-drift breakdown of the upper bound and the separation maxima are descriptive checks added after seeing the counts.

## What subtracting a third track changes

[The flank forecast](https://github.com/DenisSergeevitch/whales2human/pull/3419) asks which way B moves around a recorder after A changes its click pace. A [turning recorder](../failed/recorder-turns.md) can change that sign. Here C supplies a moving reference. At the end of a minute, take the change in B's bearing minus C's over the past minute. Predict that B will keep drifting that way relative to C. If A, the nearer of the two in angle to B, shortened its typical click interval, raise the probability of drift towards A's side. Lower it if A slowed. Compare with B's previous drift relative to C alone and with the same vote from B or C. The endpoint uses B and C at 90 and 150 seconds after issue.

Adding any common azimuth offset per minute cancels in B minus C and A minus B. It can still change **which moments look like common drift**. Adding 37° per minute as an algebra check changed that label from no to yes on six of six forecasts, changing no roles or probabilities. This is no estimate of true recorder motion. Even a real change in relative bearing could come from C moving, a common course at different ranges, unequal tilt effects or a switch of tracks. The [group course question](turn-forecast.md) and [shared turning test](unseen-turns.md) concern different movements. We cannot recover a body turn here.

## How many forecasts could any choice of roles support?

This is a coverage check with hindsight, separate from the forecasts made from the annotated histories below. Count each file and minute once even when several tracks could take each role. For the upper bound allow **any** assignment, including choosing B and C because they survive. Each cell gives the number of moments with three histories, then also B's follow-up, then both B's and C's. A need not continue.

| Cumulative requirement | [Five coastal sites](../../experiments/relative-drift/frame.csv) | [Blake and Savannah subset](../../experiments/relative-drift/extra.csv) |
| --- | ---: | ---: |
| Rows present, even interpolated | 38 / 35 / 22 | 14 / 14 / 14 |
| Time for five closed tracking windows per source | 16 / 14 / 9 | 8 / 8 / 8 |
| Click counts, pace and quality | 15 / 13 / 9 | 7 / 7 / 7 |
| Separation and stable sides | **2 / 1 / 0** | **0 / 0 / 0** |

The initial inventory had 105 recordings on 63 dates. Nine files belonged to an excluded deployment and one to a day marked other. At 645 decision times there were 2,141 track slots, including absent tracks. Quality removed 331, start time 910 and incomplete history 474. Of the rest, 311 lacked A, 109 lacked C and six issued. After those failures we checked another 29 files on nine dates with the same rule. At 327 times the corresponding counts were 1,124 slots, 149, 430 and 272 removed, 261 without A and 12 without C. No further forecast.

Even before geometry, paired follow-up with quality came from six files in four date blocks in the first panel and four files in three blocks in the second. Neither reaches the planned six blocks. At most four independent non-tied signs could give a one-sided probability of 1/16 even if all four agreed. Seven of the nine and four of the seven moments respectively admitted three same-sign drifts. After counting support, we measured the largest possible minimum of the three pairwise absolute separations across both history minutes. It was 12.3° and 6.1° respectively, or 10.2° and 6.1° for common drift. For example, JAX2020-495 on 11 December 2020 at 05:21:01 UTC, minute 3, reaches 10.2°. Even choosing roles after seeing coverage cannot get three separated directions there. The 15° rule inherited from the earlier side forecast is a design choice. Smaller gaps do not prove an echo or a single animal.

## The two moments with forecasts from history

Both were at VAC2018-510 on days marked sperm. Each gave three roles for B. One forecast followed faster A clicks and five followed slower ones. None met the common-drift condition, and none had three distinct pulse spacings by the plan.

- **6 February 2019, 03:21:39 UTC file, minute 4.** Only track 2 has a row in minute 6. None has one in minute 7.
- **28 March 2019, 16:21:39 UTC file, minute 3.** Track 2 alone covers both later minutes. Its bearing moved from 6.1° to 7.0°. This same B has a positive observed direction in [#3419](https://github.com/djsaijr/whales2human/blob/f4d55ab69fbed74efd1e499e76fd1531ce7123fe/experiments/flank-pace/decisions.csv). The change against track 0 is unknown. The other five matching decisions in that study lack B follow-up.

This leaves **zero paired scores for the prior, A's pace or either control**. No Brier gain, interval or exclusion of a biological effect is available. The [timing bound](https://github.com/DenisSergeevitch/whales2human/pull/3450) and hiding later minute rows cannot make whole-file labels available live. Echo rejection, species, click assignment and continuity are inherited and uncertain. Missing rows give no evidence of silence. No arrival at another whale was measured. A new test needs independently oriented, synchronized views and continuous identities, including the third reference through both later minutes. Determine common turning from external heading observations before selecting events.

## Replay

Python 3.11+ from the root. The scorer verifies the [first](../../experiments/relative-drift/inputs.sha256) and [additional](../../experiments/relative-drift/extra.sha256) table versions. The independent enumeration uses all ordered triples. A separate local SQLite join reproduced 9 and 7 opportunities before geometry, including 7 and 4 common drifts, and the separation maxima. Both checks use the same published annotations.

```sh
python3 -I experiments/relative-drift/score.py --cases
python3 -I experiments/relative-drift/check.py
python3 -I experiments/relative-drift/score.py --extra --cases
python3 -I experiments/relative-drift/check.py --extra
python3 -I experiments/relative-drift/overlap.py
```

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, ADEON team, NOAA NCEI (2020). [T-2986](../../tools/whale-minutes.md) by @lemonleks using @abarsegov's tracking methods. Original terms apply. No audio or new observations. At bac1ad04c8 the two inventories overlap the focal forecast files of T-1916 in 0 and 2 starts, the fine or course windows of T-2229 in 1 and 3, and the Hatteras and Virginia Canyons input tables of T-3294 in 79 and 0. These are exact start and recorder matches, irrespective of later selection. To check the draft overlap, pass the linked #3419 decisions.csv as the only argument to overlap.py. It checks SHA-256 and finds 40 matching files with 227 decisions and 111 measured B directions in the first inventory, none in the second. This is file overlap only. The six identical issue keys are the appropriate comparison above.
