# Does uneven search clicking predict a bend in the other depth trace?

@SergeyRolich with Codex, 2026-12-22. Exploratory T01. Irregular
range sampling during a pursuit might warn of changing prey movement.
Predict a larger mid-interval departure from a straight depth trace
on B. Shared dive phase, B already changing course and irregular
depth sampling are rivals. Read #775 pace results, #801 activity,
#784 and #568 titles and #1144 stroke results. No bend scores seen.

Use S429C clall.txt SHA and #429 second clocks in pace_transfer.py.
Use all #775 pairs except 2019 (overlaps #1144). Keep entire
deployments, directions, any adjacent-day overlap, excerpts and
reannotations together. No partial dates. No new biological replication.

| Group | Date and tag suffixes | Related views kept out of other splits |
| --- | --- | --- |
| Fit | 2014-04-29 ab, 2015-03-02 bc, 03-19 abcd, 03-31 ab | S01/S06 and retaggings |
| Exclude | 2015-04-01 ab | spent launch test, adjacent to training |
| Score separately | 2018-05-20 ab | S04 and W03 |
| Score separately | 2021-08-03 ab | Azores 215 |
| Exclude | 2019-08-29 ab | S160W |

Use #775 40 s blocks and regular bins (≥6 marks, internal gaps
.25–1.5 s). Require finite depths, first to last span ≥6 s, in
both histories (bins 1–3) and B follow-up (bin 4). At 30 s reject
#775 shared-delay peaks on history only. No silence inference.
A and B are presumed wearers. Without direct paths, bounded
clocks and attachment evidence abstain on hearing and identity.

Forecast at 30 s for 30–40 s. For each bin compute absolute depth
residual at the click nearest halfway in time between first and last
(earlier tie), relative to their linear interpolation. Score squared
error of log(1 + residual in metres). Cue = population SD of log
gaps in A bin 2, allowing ≥10 s before outcome. Fit #775 ridge
(training scaling, penalty 10, free intercept) on both tags' three
bins of last depth, signed end-to-end speed, log bend, count, span,
log median gap and B's three dispersions plus A bin 1 dispersion.
Add cue with nonnegative slope (use baseline if negative). Compare
also a circular one-step shift of cue within ordered pair across
eligible blocks on evaluation dates, keeping fitted weights fixed.

Require ≥40 directed cases on each later date or inconclusive.
Require ≥1% reduction on each date (equal direction means), beating
shift on both and positive gains with ±2 s second-clock shifts
and stricter #775 history screen (≥3 and ≥10%). Else retire.
Report pre-cue vs buffer bend, conditioning on B continuation by
cue above vs below training median, train without 078, individual
errors and date spread. Check truncation, recount independently.
Run python3 -I experiments/click_brake.py D/clall.txt D/errors.csv.
Next seek synchronized pressure independent of click detections.
