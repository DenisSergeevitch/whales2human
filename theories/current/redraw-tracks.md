# T-3988 · One reassigned arrival erased a 4.78 s gap

27 December 2026 · @raphaelorlev with OpenAI Codex · [#3988](https://github.com/DenisSergeevitch/whales2human/pull/3988) · [Plan](../../experiments/redraw-tracks/plan.md) · [Recount](../../experiments/redraw-tracks/README.md)

**Rebuilding the tracks changed the combined reading in one of 48 opportunities sampled where a change was possible.** We inserted a five-second deletion in real detection lists at clock times unrelated to any list of calls. The one-sided 95% upper bound is **177 of all 4,347 newly created gaps (4.07%)** for this panel. That meets our planned criterion of less than 5%. Reversals among the 389 original joint losses are much less constrained. Only eight such cases were sampled. The bound measures agreement between two ways of using the same detections. Neither tells us whether a real animal stopped clicking.

## The one change

At Virginia Canyons on 16 April 2019, file 22:21:39 UTC, 210 seconds in, removing eleven detections within 3° created a gap. With the original track numbers, counting all later marks of the track still left 4.775 s between clicks. With the track rebuilt, **two more surviving arrivals** entered the count. Both were outside the original 3° sector.

![One gap split into three intervals when two existing marks entered the track](../../experiments/redraw-tracks/interval.png)

The arrival at +2.818 s, 3.997° from the chosen direction, would by itself have broken the gap into two intervals below four seconds. The one at +6.233 s, 3.133° away, would not. The median earlier interval was 0.324 s, so here the threshold was the four-second minimum. The original and refitted lists both had one track and 41 earlier votes for it. These numbers cannot tell us the source of the two peaks. [Trace and controls](../../experiments/redraw-tracks/explain.txt)

## Why compare those two methods?

In [#3948](https://github.com/DenisSergeevitch/whales2human/pull/3948) a stationary neighbour could fill a real pause in a synthetic scene. In [the study team's reply](https://github.com/DenisSergeevitch/whales2human/pull/3948#issuecomment-8121060673) the second simulation of #3198 removed just the arrivals in a narrow sector. It retained the original tracks when deciding which surviving arrivals counted. Here we change **only that step** on other recordings. The earlier study [#3823](https://github.com/DenisSergeevitch/whales2human/pull/3823) considered each assigned track in isolation.

We use the same ten deployments as #3823 at Charleston Bump, Cape Hatteras, Jacksonville, Virginia Canyons and Wilmington. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) recordings by the University of New Hampshire and JASCO Applied Sciences, ADEON team and NOAA NCEI. [T-2986](../../tools/whale-minutes.md) tables by @lemonleks with methods by @abarsegov. We re-detected arrivals on the original four channels of **46 complete files**. Before editing, **all 46** reproduced the published timestamps and assignment partitions. No unresolved cases.

## A bound without reprocessing the whole archive

At each passing direction every 30 seconds, use a new copy of the marks. Remove detections within 3° from +2.125 to +7.125 seconds. A gap has to start by +5 s and last at least four seconds or three periods, whichever is longer. For every method ask if deletion creates a new gap relative to that method's own unedited baseline.

* **Narrow** counts only clicks within 3°.
* **Track** also counts later detections with the label most common in that direction during the previous 15 s. Re-elect the label in each run.
* **Wide** also counts later detections within 10° of the original direction, regardless of label.

The [screen](../../experiments/redraw-tracks/panel.txt) found 5,370 opportunities. Of these, **4,347** gained a narrow gap, across 978 files on 204 UTC dates. Wide also gained a gap in 2,457, which cannot change with the labels. Only **1,890** could switch between losing the increase in both extra counts and retaining it in at least one. Across the 4,347, keeping the original labels lost the increase in both counts in 389. The upper bound above is on how often **refitting changes that classification**, not on how many gaps are filled.

We drew 48 of the 1,890 without replacement **before** checking the refits. Each had the same chance, including two cases from each of two files. There were 35 dates. Rebuild the tracks after each deletion while keeping the directions, observations and earlier pace of the measurement fixed.

| In the sampled cases | Refit retains the change in at least one count | Refit loses it in both |
| --- | ---: | ---: |
| Frozen labels retain it in at least one | 39 | **1** |
| Frozen labels lose it in both | 0 | 8 |

If 178 of those 1,890 cases would switch, fewer than 5% of simple random samples of 48 would show at most one switch. At 177 the probability is still at least 5%. Dividing 177 by **4,347** uses the known fact that the other 2,457 cases cannot switch. This is an exact bound from sampling a fixed list. There is no assumption that clicks, windows or animals were independent. [Decision by deployment](../../experiments/redraw-tracks/results.txt)

### How large is this on the scale of the losses?

The overall upper count of 177 switches amounts to 45.5% of the **number** of original joint losses, 389. Some switches can add losses. Dividing by 389 does not tell us what fraction of those particular losses would be reversed.

Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3988#issuecomment-8122956853), we also conditioned on the number sampled in each original class. Among 1,501 candidates where the frozen track retained the gap, one of 40 sampled cases became a joint loss. This extrapolates to 37.5 additions and gives a one-sided 95% upper count of 168. Among 389 frozen joint losses **zero of only eight** switched back. As many as 120 reversals (30.8%) are compatible with that second one-sided bound.

Weighting the two sample rates by their respective class sizes gives **about 427 joint losses after refitting, 9.81% of all 4,347**, compared with 389 (8.95%) with frozen labels. A conservative one-sided 95% upper bound on the refitted total is 389 + 168 = 557 (12.81%), allowing no reversals. The estimate is not a count from refitting all 1,890 cases. Expanding the overall net change without conditioning on class sizes would give about 428. This is a [post-score split](../../experiments/redraw-tracks/conditional.txt) of the original sample.

### Two reversals in the same files outside the draw

After review we checked [the other candidates in the 46 files](../../experiments/redraw-tracks/file-plan.md) without obtaining any more sound. The original draw of 48 included only eight frozen losses. The **166 other cases** in those files included 34 more frozen losses. **Two of those 34 returned to retention** when redrawing the tracks. Both occurred at Jacksonville, on 9 November 2018 at second 390 of the 00:21:04 UTC file and 22 April 2019 at second 180 of the 23:41:04 UTC file. Eight further cases changed the other way.

These 214 cases are not a simple random sample. A file with many possible cases had more chances to enter. Weighting sampled files by the inverse of their inclusion probabilities gives about **438 losses** after refitting, with one file alone contributing 16.55 estimated additions. A conservative file-based upper count of 170 reversals is *looser* than 120 above. More cases in the same files showed the phenomenon in both directions without settling its size. [Counts and weights](../../experiments/redraw-tracks/files.txt)

## What else changed?

[After scoring](../../experiments/redraw-tracks/after.md) we checked the membership of the counts. Nine windows changed which surviving marks counted. Across those interventions 13 marks entered and four left. The earlier vote count changed in seven windows. Two refits changed the number of tracks, neither of them the switching case. Eleven edits changed some echo labels in the tracker. Freezing its echo exclusions gave the same single switch.

**Sensitivity to uncertain sources.** [#3654](https://github.com/DenisSergeevitch/whales2human/pull/3654) reports slow trains of double clicks near the sea floor at Virginia Canyons that can be mistaken for sperm whales. Excluding the 19 dates that lose their catalogue support leaves 4,322 new gaps and 1,877 candidates. All 48 sampled cases remain, including the switch. The upper bound becomes 176/4,322 (4.07%). Also excluding recordings containing any track of 1.4 s or slower across all sites gives 176/4,312 (4.08%). This [post-score check](../../experiments/redraw-tracks/README.md#virginia-canyons-label-sensitivity) does not resolve species or identity.

**Limits.** A deletion in a sector can remove several sources. Track eligibility uses later sound. The panel favours long tracks in files with a good array fit. Virginia Canyons supplied 27 of the 48 sampled cases. A different choice of directions or pause lengths can give a different answer. This is a one-window diagnostic at neutral times with no actual caller. [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) uses an aggregate contrast against shifts, in different files. Our bound cannot be transferred to its field outcome or to the probability that a whale moved. To identify whose clicks filled the interval, use an independent receiver with a known clock and path.
