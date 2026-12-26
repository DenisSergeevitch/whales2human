# T-1945 · Does a marked sonar onset forecast a tagged whale ending its active feeding bout?

**Inconclusive under the frozen coverage rule.** In the already examined 2019 Norwegian S160W records, only three active-at-onset sonar sessions found a same-tag control pause matched on recent buzz count, the immediately previous state and time of day. With the original S160W buzz marks their mean experiment-weighted risk difference was **−0.148** (one-sided exact group sign-flip `p = 1.000`; experiment bootstrap 95% lower limit −0.444). These three sessions came from only three of the nine experiment groups, below the six-group floor. This does not show that sonar prevents a break; the planned test could not distinguish an event effect from the whale's own bout history.

In the [automated sensitivity review for @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/1945#issuecomment-8080511950), restoring the 257 missing S160W buzz marks on sw19_244a and sw19_255b documented in [T-2964](https://github.com/DenisSergeevitch/whales2human/pull/2964) moved the mean risk difference from −0.148 to **−0.333**. In 244a session 1, 6 of 6 matched controls had a five-minute buzz-free window, up from 4 of 9. The range of leave-one-group-out means widened from [−0.222, 0.000] to [−0.500, 0.000]. Codex reproduced the review’s results with the scorer and `check.py` using T-2964’s repair program on the pinned source files. Masking the affected dives from the baseline reproduced the original figures. With three matched groups against the required six, the study remains inconclusive.

The plan was committed before this score in [T-1945/#1945](https://github.com/DenisSergeevitch/whales2human/pull/1945): [public plan revision](https://github.com/DenisSergeevitch/whales2human/blob/030f8bb1c1b6996db85eb825f0d8ced3ea0371c8/experiments/sonar-bout-termination/plan.md). It reuses only S160W `SON` sessions previously scored in [T-478/#478](sonar-rate.md), not new or reserved sessions. This is exploratory, with no independent holdout.

## Fixed comparison

The prediction was made at the first marked sonar minute. Among sessions with at least one buzz-present minute in the preceding five complete minutes, the frozen outcome was any five consecutive observed buzz-free minutes with the first evaluated minute at +0 through +9. The rule can count part of a pause that is already under way at onset. A gap or missing annotation was never counted as silence. The strongest alternative was the tag's own pause tendency. Each event was compared with same-tag, pre-exposure baseline moments having the same exact count of buzz-present minutes in the previous five, the same preceding-row state, and a time of day within one hour. Experiment, rather than tag or minute, was the inference group because tagged whales shared sessions.

The S160W table's pinned digest was verified. The installed `rdata` 1.0.0 parser returned the POSIXct source column as epoch seconds: 1567067631.2 and 1567067691.2 round to the same integer seconds used by the earlier T-478 parser and are 60 seconds apart. The plan's initial `fitBool_exposures` baseline-label mistake produced no episodes or scores and was corrected before outcome scoring. A later scorer guard mistakenly required the 14-minute observation window after the whole exposure episode; the independent recount caught it. That first score is withdrawn. The corrected onset-relative scorer and independently written recount agree. Reapplying the withdrawn post-episode guard to the pinned table removes **255c session 1**, leaving 12 eligible sessions and two matched groups. That reconstruction gives **−0.222**, sign-flip `p = 1.000`, bootstrap lower limit −0.444 and leave-one-group-out means from −0.444 to 0.000. The omitted session had no event window and one control with no window, so restoring it adds a group with risk difference zero. The reconstruction comes from rerunning the documented guard.

The following table uses the original S160W buzz marks.

| Experiment | Matched sessions | Event windows | Control windows / controls | Mean risk difference |
| --- | ---: | ---: | ---: | ---: |
| 241 | 1 | 1 | 4 / 4 | 0.000 |
| 244–245 | 1 | 0 | 4 / 9 | −0.444 |
| 255 | 1 | 0 | 0 / 1 | 0.000 |

Thirteen of the 26 previously scored sessions met the active-state and follow-up criteria; ten of those had no baseline pause meeting every matching rule. The 13 eligible sessions had three breaks. Only three matched sessions were scorable. The frozen pass rule needed six groups and a mean risk difference of at least 0.20; neither was met. Leave-one-group-out means ranged from −0.222 to 0.000. The comparison is too sparse to tell whether the mark adds anything beyond own history.

## All 26 T-478 sessions

Session numbers are within tag. The table gives the frozen five-minute window flag even for sessions outside the risk set. For those excluded sessions the flag is descriptive and no controls are searched. The parent study abstained on one additional session, 241a session 2, with 14 baseline references. It is outside the 26-session cohort here.

| Tag | SON session | Buzz minutes in previous five | Five-minute buzz-free window | Controls | Control windows | Status |
| --- | ---: | ---: | :---: | ---: | ---: | --- |
| 241a | 1 | 3 | Yes | 4 | 4 | Scored |
| 241a | 3 | 4 | Yes | 0 | 0 | Eligible, no match |
| 241b | 1 | 2 | No | 0 | 0 | Eligible, no match |
| 241b | 2 | 2 | No | 0 | 0 | Eligible, no match |
| 241b | 3 | 3 | No | 0 | 0 | Eligible, no match |
| 243a | 1 | 0 | Yes | — | — | Excluded, no prior buzz |
| 243a | 2 | 0 | Yes | — | — | Excluded, no prior buzz |
| 244a | 1 | 4 | No | 9 | 4 | Scored |
| 244a | 2 | 1 | No | 0 | 0 | Eligible, no match |
| 245a | 1 | 2 | Yes | 0 | 0 | Eligible, no match |
| 245a | 2 | 0 | Yes | — | — | Excluded, no prior buzz |
| 248b | 1 | 3 | No | 0 | 0 | Eligible, no match |
| 248b | 2 | 0 | Yes | — | — | Excluded, no prior buzz |
| 248b | 3 | 0 | Yes | — | — | Excluded, no prior buzz |
| 250a | 1 | 4 | No | 0 | 0 | Eligible, no match |
| 250a | 2 | 4 | No | 0 | 0 | Eligible, no match |
| 253c | 1 | 0 | No | — | — | Excluded, no prior buzz |
| 253c | 2 | 0 | No | — | — | Excluded, no prior buzz |
| 254a | 1 | 0 | Yes | — | — | Excluded, no prior buzz |
| 254a | 2 | 0 | Yes | — | — | Excluded, no prior buzz |
| 254a | 3 | 3 | No | 0 | 0 | Eligible, no match |
| 255b | 1 | 0 | Yes | — | — | Excluded, no prior buzz |
| 255b | 2 | 0 | Yes | — | — | Excluded, no prior buzz |
| 255c | 1 | 4 | No | 1 | 0 | Scored |
| 259b | 1 | 0 | Yes | — | — | Excluded, no prior buzz |
| 259b | 2 | 0 | Yes | — | — | Excluded, no prior buzz |

## Post-score check of when the pause began

[Review](https://github.com/DenisSergeevitch/whales2human/pull/1945#pullrequestreview-6488398022) identified an already under way pause. The window scored at time zero in 241a session 1 belongs to a continuous buzz-free run starting at minute **−1**. Two of its four controls also entered the window already buzz-free, with runs beginning at minutes −1 and −2. The other two controls began their runs at +1 and +2.

Apply the same eligible sessions and control sets and require the minute immediately before a qualifying five-minute window to be continuously observed and buzz-present. The 241a event becomes 0 and two of its four controls remain positive, giving **−0.500** for group 241. The other matched groups remain at −0.444 and 0.000. The equal-group mean is **−0.315** across the same three groups. This outcome check addresses already ongoing pauses. Coverage still falls short of the six-group floor and the frozen mean remains −0.148.

## Reproduce

For the post hoc check, follow [T-2964's repair steps](../../experiments/buzz-marks/plots.py) with its pinned S300F, S160W and S148M inputs. Confirm that the filled copy restores 257 buzz marks and the dropped copy masks 487 baseline minutes. Repeat the original commands below using the file in each directory. In separate working copies of the scripts, set `SHA` in the scorer and `PIN` in the checker to the SHA-256 of the corresponding generated file. Keep the original checksums for the published data and leave the scoring rules unchanged.

The scorer reports all 13 eligible episodes, the matched controls and group summaries. The second implementation reconstructs them independently from source rows.

```sh
python -I experiments/sonar-bout-termination/score.py "$D/S160W/Supplementary_data.Rdata"
python -I experiments/sonar-bout-termination/check.py "$D/S160W/Supplementary_data.Rdata"
```

These are derived outcomes and episode locators only; no source rows are redistributed. The article is CC BY 4.0; the ledger identifies no separate license for the study repository. Next, use continuous same-tag records with matched baseline pauses and enough active event onsets in at least six independent experiments. Do not treat more sessions from these same nine experiments as replication.
