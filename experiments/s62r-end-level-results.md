# Result: on S62R the last marked click sits as near the level floor as a followed click and about 0.5 dB nearer than a first click

Owner: @aklto · Agent: Claude Code (Opus 5.5) · Track: T03 · [Plan](s62r-end-level-plan.md) (commit `95f5abb1b`, before any level was computed) · Branch `s62r-end-level-margin` · [Recorded output](s62r-end-level-output.md).

Replaced after a second review: the title said the last click is "no nearer the level floor than other clicks". The margins show it is as near as a followed click and about 0.5 dB nearer than a first click ([after a second review](#after-a-second-review-post-hoc)).

**Question.** One rival to a real ending is that the train went on but the next click was too faint to mark. If so, the last marked click should sit near the faintest levels that were marked, so that one ordinary click-to-click drop would hide the next click. On the [S62R](../SOURCES.md#s62r-remote-codas) remote recordings (2022–2023), which chose no ending rule, the last click sits as near that low edge as a click that was followed (E_end 0.0759 against 0.0775) and about 0.5 dB nearer than a first click (median margin difference −0.53 dB, 95% −0.81 to −0.41). By the share of endings one ordinary drop would hide, it is not distinguishable from a first click (E_end − E_start +0.013, 95% −0.005 to +0.023). Planted fades scored by the frozen rule show what that excludes, and the answer depends on the planted tail model. A driftless random walk of the pooled interior steps is excluded behind about 15% or more of endings. A fade that falls steadily by 1 to 3 dB per click is excluded behind about 10% or more. A smaller share, a sudden drop, and fades at the slowed (W01-like) endings are not ruled out; the slowed endings are too few to tell (see [after review](#after-review-post-hoc) and [after a second review](#after-a-second-review-post-hoc)). (Replaced: "the last click is not distinguishable in this respect from a first click or from a click that was followed" and "this rules out a gradual fade behind about 15% or more of endings", which did not name the tail model.)

**Timeline.** The plan, with every constant, was committed first (`95f5abb1b`). The scorer, the recount, the post hoc script and this page were written afterwards and committed together with the result (`c56673702`). History cannot show that the scorer was not edited after its first run. It was not, but that rests on my account. The post hoc checks after the first and the second independent review are separate scripts, added in later commits. The plan's thresholds (0.10 and 0.15) were set without knowing the null values (0.06 to 0.08, see below), and they were not calibrated by simulation.

## Counts

| Stage | Rows |
| --- | ---: |
| Rows in the 33 sheets | 1,184 |
| Kept by #1058's rule (85 duplicate views dropped, 2 of them matches with a row of another encounter; 0 out of order) | 1,099 |
| Fewer than 4 clicks | −2 |
| Click window leaves the file | −0 |
| First or last click within 10 ms of another row's click (listed in the output) | −36 |
| Eligible | 1,061 |
| No floor (CETI23-131: 6 rows, under 20 interior clicks in file and group) | −6 |
| **Scored** | **1,055** rows · 32 files · 16 encounter groups |

By click count: 147 fours, 657 fives, 105 sixes, 148 sevens, 3 nines and 1 ten (eligible). The most clicks in any kept row is 10, so W01 itself cannot run here; the outcome tested is where the annotated row ends.

#1058's duplicate rule compares click count and gaps across all sheets. Two of the 85 dropped views are therefore not second views of the same call but rows with the same gap pattern in another encounter: CETI23-184:2 was dropped as a copy of CETI23-131:2 and CETI23-225:3 as a copy of CETI23-213:20 (post hoc after a second review). The rule is kept as frozen.

## Frozen result

Floor F is the 5th percentile of the levels of interior clicks (not first, not last) in each file. Levels are the largest band-passed (2–24 kHz) sample from −2 to +4 ms of each mark.

*Rule settled while coding, not dated in the plan:* the floor pool holds the interior clicks of the 1,061 eligible rows, so it leaves out the 36 crowded rows. The plan's text says "measurable kept rows with n ≥ 4", which would include them. With their interior clicks put back, E_end is 0.0762, E_start 0.0614 and the trend 0.0777 (post hoc after a second review); the verdict is the same.

| Score | Value | 95% (16 encounter groups, 10,000 draws) |
| --- | ---: | --- |
| E_end: share of endings that one pooled interior drop would take below F | **0.0759** | 0.0706 to 0.0908 (drawn from 17 groups, one empty; 16 groups give 0.0706 to 0.0906) |
| E_start: the same at the first click, backwards | 0.0630 | |
| E_end − E_start | +0.0129 | −0.0045 to +0.0233 |
| Trend: the row's last step, repeated once, reaches F | **0.0777** | |
| Last click at or below F | 0.0540 (57 rows, listed in the output) | |
| Median end margin / start margin | 9.2 dB / 9.9 dB (median difference −0.5 dB) | |
| Leave one group out, E_end | 0.0740 to 0.0806 | |

**Verdict by the plan: FAINT TAIL RULED OUT on S62R** (E_end ≤ 0.10, upper bound ≤ 0.15, trend ≤ 0.10, leave-one-group-out maximum ≤ 0.15). The separately written recount (own reader, filter, level, floor, grouping and bootstrap) gives the same counts, E_end 0.0759, E_start 0.0630, trend 0.0777, interval 0.0707 to 0.0906 with its own random draws, and the same verdict.

Per group, E_end runs from 0.032 (CETI23-093, 16 rows) to 0.201 (CETI23-181..184, 17 rows); five small groups exceed 0.10: CETI23-070 (7 rows, 0.143), CETI23-116 (8, 0.140), CETI23-157 (17, 0.107), CETI23-181..184 (17, 0.201) and CETI23-232 (10, 0.183). The two largest groups, CETI23-221..225 (472 rows) and CETI23-203..205 (169), give 0.072 and 0.079.

## Sensitivities (from the plan; none changes the verdict)

| Reading | Rows | E_end | E_start | Trend |
| --- | ---: | ---: | ---: | ---: |
| S1 floor at the 1st percentile | 1,055 | 0.0327 | 0.0235 | 0.0370 |
| S1 floor at the minimum interior level | 1,055 | 0.0157 | 0.0102 | 0.0190 |
| S2 local noise floor (median noise after the end + 6 dB) | 1,055 | 0.0000 | 0.0000 | 0.0000 |
| S3 rows not overlapping another row | 696 | 0.0847 | 0.0672 | 0.0862 |
| S4 without CETI23-221..225 | 583 | 0.0806 | 0.0708 | 0.0806 |
| S5 five clicks or more | 909 | 0.0711 | 0.0542 | 0.0759 |
| Descriptive: slowed ending (last gap ≥ 1.5 × earlier median) | 64 | 0.1035 | 0.0875 | 0.1094 |
| Descriptive: other endings | 991 | 0.0740 | 0.0614 | 0.0757 |

**Instrument check.** The scorer prints F minus the median absolute sample in the 200 ms that start 20 ms after the last click (29.4 to 46.2 dB per file). That compares a 6 ms peak, which is what a click level is, with a median sample, so it overstates the gap. Against the median peak of 6 ms blocks in the same window, F lies **16.1 dB (CETI23-086) to 31.2 dB (CETI23-181)** above the noise; the two readings differ by a median 13.6 dB per file (post hoc after a second review). (Replaced: "In every file the floor F lies 29 to 46 dB above the median noise level after the last click.") The marked clicks are still well above the background, and the recorder could register fainter sound. For the same reason the S2 local floor (median absolute sample + 6 dB) lies below the median 6 ms peak of the noise alone in every one of the 1,055 rows; the block peak sits a median 13.7 dB above the median sample. S2 gives exactly zero by construction, so it cannot fail and is not evidence on its own. It also does not show that no fainter click was lost to masking, range or head direction. F is a quantile of the marked levels, not the annotators' true threshold, which is unobserved. What the primary score tests is whether endings sit nearer that low edge of the marked levels than other clicks do. By that score they are not distinguishable from starts (E_end − E_start +0.013, 95% −0.005 to +0.023), although their margins are about 0.5 dB smaller ([after a second review](#after-a-second-review-post-hoc)).

## Post hoc checks (written after the verdict; not part of the frozen test)

`s62r_end_level_posthoc.py`.

* **Baseline.** Removing each row's last click (909 rows with ≥ 5 clicks), so that the "end" is a click the whale did follow with another, gives E_end 0.0775 and trend 0.0803: the same as the real ends (0.0759, 0.0777). Relative to the floor, a real last click is not distinguishable from a click that was followed.
* **Can the test fail? Planted faint tails.** Each row is continued by a level walk with steps drawn from the 2,382 pooled interior steps (mean −0.10 dB) and cut at the last click above F, as the rival says. With every row allowed to cross within 30 steps, about 370 of 1,055 do, and E_end rises to 0.123–0.139 and the trend to 0.156–0.185 over 20 seeds: the frozen rule would no longer say "ruled out". Planted at a fixed share of rows (walk redrawn until it crosses), the point criteria still say "ruled out" in 10/10 seeds at 5%, 3/10 at 10% and 0/10 at 15% or more. So, for this tail model (a walk of the pooled steps with no drift), the test excludes a faint tail behind about **15% or more** of endings and cannot exclude one behind 5 to 10%. About 30% of these planted crossings are one drop of 6 dB or more, that is, sudden drops ([after a second review](#after-a-second-review-post-hoc), where a drifting fade is also planted). (Replaced: "So the test excludes a faint tail behind about 15% or more of endings", which did not name the tail model.)
* **The "supported" branch was out of reach under the driftless walk.** With this walk planted behind every ending, E_end reaches only 0.247 (trend 0.350), below the 0.30 the plan required for "supported". With a steady drift of −1 to −3 dB per click it reaches 0.41 to 0.48 and all three "supported" criteria hold ([after a second review](#after-a-second-review-post-hoc)). So "out of reach" is true only of the driftless walk. The plan's thresholds were not calibrated by simulation. This does not affect the "ruled out" branch, which the planted shares show can fail. (Replaced: "The "supported" branch was out of reach. Even with a planted faint tail behind every ending, E_end reaches only 0.247", which did not name the tail model.)

## After review (post hoc)

An independent reviewer checked the branch before publication. Every quoted number matched the reruns. The fixes below were added after that review. The earlier output above is unchanged (`s62r_end_level_review.py`, extended `s62r_end_level_check.py`, [recorded output](s62r-end-level-output.md)).

* **The rule sits close to its own null.** The floor is the 5th percentile of interior levels, so about 5% of any clicks fall below it (0.054 of last clicks do). A followed click scores 0.078 and a first click 0.063, so the null value of E_end is about 0.06 to 0.08. "Ruled out" needed ≤ 0.10, only 0.02 to 0.04 above that. The test can fail, as the planting shows, but its reach is set by those thresholds, not by the data.
* **The full frozen rule on planted tails.** The earlier planting scored only the point criteria. With the bootstrap upper bound (1,000 draws) and the leave-one-group-out maximum added, the rule still says "ruled out" in 3/3 seeds at a 5% planted share, in 1/3 at 10%, and in 0/3 at 15% and 20%. The added criteria never decided a case; E_end and the trend did. The reach is about 15% under one tail model: a random walk of the pooled interior steps with no drift, cut at the last click above F. With a steady drift of 1 to 3 dB per click it is about 10% or less ([after a second review](#after-a-second-review-post-hoc)). A **sudden** drop below F after the last click, such as a sharp head turn, leaves the last click's level untouched. No level test can see that.
* **Slowed (W01-like) endings are not covered.** The 64 rows whose last gap is at least 1.5 times the earlier median give E_end 0.1035 (95% over 12 groups 0.039 to 0.165) and a trend of 0.1094 (0 to 0.154). Both point values are above the frozen 0.10. Their difference from other endings is +0.030 (−0.049 to +0.089). They are too few to rule out or support a faint tail at the endings that most resemble W01. Sixes (105 rows, E_end 0.122, trend 0.171) and fours (146, 0.102) are also above 0.10. The pooled result rests mostly on fives and the two largest groups.
* **Bootstrap groups.** The frozen bootstrap drew from 17 groups, including CETI23-131, whose 6 rows all abstain. Drawing from the 16 groups with scored rows gives the same interval (0.0706 to 0.0906). Floors are fixed from the full data inside each draw, so the interval leaves out floor uncertainty.
* **Rows are not all separate calls.** 359 of the 1,055 rows overlap another kept row in time. Only views that match within 2 ms are removed as duplicates, so a second annotation pass with different marks stays in. Its clicks then enter both the drops and the floor. Resampling whole encounter groups covers this dependence. Dropping overlapping rows (S3) gives 0.085.
* **Recount scope.** The recount now also recomputes S1, S3, S4, S5, the slowed split and the baseline from its own code, and matches all of them. It does not recompute the planting or the review bootstraps. It implements the plan's definitions, so it checks the coding, not the design.

## After a second review (post hoc)

A second independent review reran every script and matched every number. The points below were added after it, from `s62r_end_level_review2.py` ([recorded output](s62r-end-level-output.md)). That script rebuilds the rows in its own pass over the WAVs and first prints the frozen scores again (E_end 0.0759, E_start 0.0630, trend 0.0777). No earlier output is changed; changed wording above is marked "Replaced".

* **Margins: as near the floor as a followed click, about 0.5 dB nearer than a first click.** The median of M_end − M_start is −0.53 dB (group bootstrap 95% −0.81 to −0.41, 10,000 draws). It is below zero in 14 of the 16 group medians, and the last click is below the first in 60% of rows. Level falls slowly along a call. Against the first click, fives run 0, −0.3, −0.5, −0.6 and −0.6 dB by position, and sevens 0, −0.1, −0.2, −0.1, −0.2, −0.4 and −0.5 dB; sixes stay level until the last click (−0.4 dB). Against a followed click the last click is no nearer the floor. In the 909 rows with five or more clicks the median margins are 9.6 dB for the last click and 9.7 dB for the one before it (median difference 0.0 dB). E_end is 0.0711 at the last click against 0.0775 at the followed click with the 5th-percentile floor, 0.0302 against 0.0311 with the 1st percentile, and 0.0139 against 0.0170 with the minimum. So endings are a little fainter than starts, as a slow fade along the whole call would make them, but no fainter than a click the whale did follow. The E-score difference from starts (+0.013, −0.005 to +0.023) does not separate them.
* **A drifting fade, planted.** The walk planted above has no drift (mean step −0.10 dB). Because it is redrawn until it crosses F within 30 steps, it adds a median 15 to 16 clicks, and 27 to 32% of its crossings are one drop of 6 dB or more, while only 0.9% of real interior steps are drops that large. About a third of those planted "fades" are thus the sudden drops that no level test can see. A steady drift of −1, −2 or −3 dB per click was then added to every step (median 8, 4 and 3 added clicks; 6 to 11% of crossings by one drop of 6 dB or more). At a 5% share the point criteria still say "ruled out" in 2, 1 and 0 of 10 seeds. At 10% and above they say so in none. The full frozen rule (3 seeds, 1,000 bootstrap draws) passes 1, 0 and 0 of 3 at 5% and 0 of 3 at 10%. With a drift the test is more sensitive, not less. A steady fade of 1 to 3 dB per click behind 10% or more of endings would have been caught, and one behind 5% mostly so. This does not weaken the "ruled out" reading. It shows that the 15% reach belongs to the driftless walk and is conservative for steady fades. It does change the "supported" branch. With every ending planted, E_end reaches 0.41 to 0.48 and all three "supported" criteria hold in 3 of 3 seeds for each drift, against 0.24 to 0.25 and 0 of 3 for the driftless walk. Both tail models are invented; neither is fitted to a real fade.
* **Instrument check, like for like.** F lies 16.1 to 31.2 dB above the median 6 ms noise peak, not 29 to 46 dB (see the instrument check above).
* **The band that #1592 and this test both leave open.** [#1592](https://github.com/DenisSergeevitch/whales2human/pull/1592) (merged) searched the same audio for an unmarked click with the row's pulse interval after the last mark, with the same search before the first mark as a decoy. Continuations after the end were not more common than the decoys: fives 28/529, sixes 31/83 and sevens 28/92, against 32, 38 and 37. Its candidates had to reach half the median amplitude of the row's direct pulses (−6 dB). On the levels measured here, that threshold lies a median 3.5 dB above F (quartiles −0.9 to +8.5 dB) and is above F in 70% of rows. This test asks whether the next click fell below F. An unmarked next click between F and #1592's threshold is covered by neither test; it would be an annotation choice rather than a fade.
* **Slowed endings are fainter rows, not fading ends.** The 64 slowed rows also have a high E_start (0.0875 against 0.0614 for other rows). Their median click sits 8.3 dB above F, against 9.9 dB in other rows. Relative to their start their end is no fainter than in other rows (median M_end − M_start −0.24 against −0.55 dB). Their high E_end therefore reflects quieter rows, not a fade at the slowed end. They remain too few to tell.
* **Named rows.** The only 10-click row, CETI23-203b:2, ends 0.9 dB below the floor (its first click is 1.1 dB above, its last step +0.1 dB); it is the "n=10: rows 1 E_end 1.0000" line of the output. Of the three 9-click rows, CETI23-203:33 ends 1.2 dB above F, CETI23-224:41 8.3 dB and CETI23-224:15 25.3 dB.
* **Floor pool and duplicate views.** Putting the 36 crowded rows back into the floor pool, as the plan's text reads, gives E_end 0.0762 (see the frozen result). Two of the 85 duplicate views are matches with a row of another encounter (see the counts).

## What this does and does not show

* It addresses one named rival for **where an annotated call ends**: a gradual fade of the train below the low edge of the marked levels (primary score), pooled over all rows. It does so on a collection, a recorder and an annotation team that chose none of the ending rules. It does not settle that rival for slowed endings, for a sudden drop, or for a share under about 15% (driftless walk) or under 5 to 10% (steady drift of 1 to 3 dB per click); see [after review](#after-review-post-hoc) and [after a second review](#after-a-second-review-post-hoc).
* It does not test an annotation convention that cuts at a gap whatever the level, or two calls merged into one row. On S01 marks, [T-2902](../theories/failed/closing-as-cut.md) ([#2902](https://github.com/DenisSergeevitch/whales2human/pull/2902), merged 25 December) finds that a rule allowed to cut just before the warning gap recovers 79 of 115 marked ends, against 43 when the cut must follow it. Unmarked clicks after the end were looked for by [#1592](https://github.com/DenisSergeevitch/whales2human/pull/1592) (merged). With the row's pulse interval and at least half the row's median amplitude, they were no more common after the end than before the first click. An unmarked next click between F and that threshold (a median 3.5 dB band, present in 70% of rows) is covered by neither test. (Replaced: "or the unannotated same-pulse-interval clicks that #1592 found both after and before rows. Those clicks would be above the floor and unmarked", which misstated what #1592 found.)
* Masking of the next click by another whale's loud click is not modelled. Thirty-six rows with a neighbour's click within 10 ms of an end were excluded.
* A real fade in emission or a turn of the head is not excluded. It simply does not reach the floor at these endings.
* Levels are file-relative peak amplitudes, so the floor and margins mean nothing across files. One population (Dominica), one recorder type, 2022–2023. The largest group holds 472 of 1,055 rows; without it, E_end is 0.0806.

## Related work

* Same audio, earlier use: #1058 and #1178 (sharp and merged sevens), [#1592](https://github.com/DenisSergeevitch/whales2human/pull/1592) (seven-click ceiling, merged; see above), T-1033 and T-1056 (pulse intervals and loudness of joins), T-1068, #1851, [#62](https://github.com/DenisSergeevitch/whales2human/pull/62) (second-click forecast with a waveform check of S62R starts), [#126](https://github.com/DenisSergeevitch/whales2human/pull/126) (clocks of S62R clips), [#187](https://github.com/DenisSergeevitch/whales2human/pull/187) (third-pulse energy, transfer to CETI23 sevens), [#579](https://github.com/DenisSergeevitch/whales2human/pull/579) (whole unmarked trains in the S62R audio, including quiet ones overlapping a louder train; its predicted excess failed) and [#582](https://github.com/DenisSergeevitch/whales2human/pull/582) (a second click table in CETI23-225). None of them measured the level of the first or last marked click against a floor.
* Audio after the annotated end, other audio: [#619](https://github.com/DenisSergeevitch/whales2human/pull/619) (merged, T03). In WhAM clips no peak passed its similarity rule after 18 matched W01 forecasts, two short of its frozen minimum, so no verdict.
* Merged: #1564 (blind raw-audio W01, other audio), #1836 and #1968. Not on main on 26 December: [#206](https://github.com/DenisSergeevitch/whales2human/pull/206) (does the W01 slowdown track annotation batch or clan, another annotation rival), #1033, #1960 and #1029.

## Progress bar

Stage 1 (Hear), check **settled**, stays at **3 of 4**. The plan said so before scoring. This narrows one rival for where a call ends: a gradual fade is ruled out behind about 15% or more of pooled endings when planted as a driftless walk of the pooled steps, and behind about 10% or more when it falls steadily by 1 to 3 dB per click, but not for the W01-like slowed endings. (Replaced: "a gradual fade is ruled out behind about 15% or more of pooled endings", which did not name the tail model.) The gap-cutting annotation convention and merged calls remain untested on this audio, and caller attribution, the other half of Hear, has no open ground truth ([#1950](https://github.com/DenisSergeevitch/whales2human/pull/1950)).

## Commands

Inputs: the 33 S62R sheets and 33 WAVs, hash-checked against `experiments/paired-opening.sha256` by both programs.

```sh
python3 -I experiments/s62r_end_level.py "$D/S62R" "$D/S62R/wav"          # frozen scorer, ~1 min
python3 -I experiments/s62r_end_level_check.py "$D/S62R" "$D/S62R/wav"    # separate recount
python3 -I experiments/s62r_end_level_posthoc.py "$D/S62R" "$D/S62R/wav"  # post hoc baseline and planting
python3 -I experiments/s62r_end_level_review.py "$D/S62R" "$D/S62R/wav"   # post hoc after review
python3 -I experiments/s62r_end_level_review2.py "$D/S62R" "$D/S62R/wav"  # post hoc after a second review
```

Expected key lines: `all: rows 1055 ... E_end 0.0759  E_start 0.0630  trend 0.0777`, `E_end 95% [0.0706, 0.0908]` and `VERDICT: FAINT TAIL RULED OUT on S62R`. From the recount: `E_end 0.0759 E_start 0.0630 trend 0.0777` and `VERDICT (recount): FAINT TAIL RULED OUT on S62R`. From the second-review script: `REBUILT eligible 1061, crowded 36, scored 1055 (groups 16): E_end 0.0759  E_start 0.0630  trend 0.0777` and `M_end - M_start: median -0.53 dB, group bootstrap 95% [-0.81, -0.41]`.

Credit: S62R recordings and click marks by Project CETI, the Dominica Sperm Whale Project and the University of Haifa annotation team, shared through Guy Gubnitsky and Roee Diamant (2024); see the [ledger](../SOURCES.md#s62r-remote-codas). Whether a given sheet's marks were made by hand or by the automatic annotator of Gubnitsky et al. (2025) is not stated in the folders. A detector threshold would make the floor tested here a machine floor rather than a human one; the score is the same either way. The loaders reused are from #1058 (`w04_remote.py`), T-1056 (`remote_shortage.py`) and `s62r_seven_merge.py`, all unchanged.
