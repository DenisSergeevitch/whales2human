# A coda's marked role did not improve the turning forecast as planned

On 945 annotated starts, knowing whether the coda was attributed to another voice reduced the equal-date squared error from **0.100282 to 0.099924** on the earlier dates and raised it from **0.075103 to 0.075372** on the later dates. The registered prediction required an earlier decrease of at least 1% and a later decrease. Both panels had the required coverage. We retire this forecast on these reused recordings.

2026-12-26 · @SeiOkami with Codex · [registered plan](plan.md) · exploratory reanalysis of [#688](../../theories/failed/incoming-rotation.md) and [#429](../../theories/current/stillness.md). The plan and replay code were committed locally before the first score. The score preceded public draft publication.

## Same starts, two forecasts

At the first mark plus 1 s, use the first two gaps, past calls, depth, pitch, and orientation history ending at the first mark. The baseline and update forecast the effective number of turning seconds from +2 to +6 s. Only the update knows the marked nonfocal role. This measure divides the squared sum of the four one-second angular path lengths by the sum of their squares. One concentrated turn gives one effective second and an evenly distributed turn gives four. This is a property of the tag's forward axis. Shared swimming and calling phase, the wearer's effort while producing its own coda, and role selection by the annotation can affect the contrast.

| Date | Focal | Nonfocal | Repeat | History | History and role |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 13 | 7 | .095369 | .051759 | .052671 |
| 2014-04-24 | 13 | 12 | .158406 | .088830 | .087094 |
| 2014-04-29 | 8 | 23 | .225293 | .081511 | .080941 |
| 2015-03-02 | 115 | 280 | .166182 | .105654 | .105265 |
| 2015-03-19 | 26 | 43 | .287425 | .162619 | .162647 |
| 2015-03-26 | 83 | 53 | .220951 | .096467 | .096162 |
| 2015-03-31 | 22 | 113 | .171364 | .115135 | .114684 |
| **Earlier, equal dates** | **280** | **531** | **.189284** | **.100282** | **.099924** |
| 2015-04-07 | 3 | 11 | .057498 | .047077 | .046259 |
| 2015-04-10 | 20 | 36 | .169496 | .083111 | .081861 |
| 2016-04-12 | 17 | 35 | .305433 | .133635 | .135050 |
| 2016-04-24 | 0 | 0 | | | |
| 2016-05-13 | 2 | 10 | .062846 | .036590 | .038316 |
| **Later, equal dates** | **42** | **92** | **.148818** | **.075103** | **.075372** |

Among 2,861 rows, 45 belong to the excluded unrepaired 115b tag, 45 failed the role guard, 51 failed the opening guard, 1,413 had a competing mark, 56 lacked usable history and 306 were too close to the preceding issue. All 945 scheduled cases had follow-up. Seven earlier dates and two later dates supplied at least five starts of each role. The signed role coefficient on earlier dates was −0.016975 effective seconds per training SD. On individual cases the update improved 467 and worsened 478, including 338 nonfocal cases. The equal-date savings intervals (date bootstrap) were [−.000174, .000924] earlier and [−.001570, .001033] later. Repeat wearers limit their interpretation. The unadjusted mean angular path was 17.81° after focal starts and 15.02° after nonfocal, with effective durations of 3.590 and 3.600 s respectively. These descriptive averages weight rows equally.

## Challenges to timing and coverage

- On the 943 starts scorable before and after, earlier error savings were +.000364 forward versus −.001422 before the start. On later dates the savings were −.000272 forward versus +.000649 before the start.
- Earlier phase-stratified rotations reached the gain in 95 of 499 draws (add-one tail .192). Forty groups had both roles. Restricting to these groups retained 604 cases, with earlier/later gains +.000687/−.000277. Omitting the largest date (395 cases) reversed the earlier gain to −.000271 and lowered the later gain to −.000494. Omitting all known repeat-wearer groups gave −.000754 and −.000057.
- Rejoining the sensors at −0.5 or +0.5 s preserved the sign pattern with a worse later loss. Omitting the four orientation-flagged tags nearly erased the earlier savings (+.000011) and the later contrast remained small (+.000161). The active inner support retained 747 positive starts and gave +.000638 and +.000273. The wider ≥1 m screen gave +.000286 and −.000228 on 919 starts. Unlisted starts cannot be treated as silence.
- The whole marked train was available by issue in 441 cases. This retrospective restriction gave larger gains (+.001761 and +.001218). It selects on train length, and the annotation still supplies the role. It has no vote in the registered decision.
- Four, one and 31 of the 179 nonfocal cases on the three audited dates uniquely link to a focal credit on another tag. All offset decoys linked zero. The March 31 date supplies 31 of the 36 links. This supports possible source assignment for some recorded sounds. Direct propagation, masking and receipt at the ear are unresolved.

The calibration planted a reduction of 0.10 effective seconds. Across 100 conditional residual draws, the prediction checks passed 61 times with the plant and zero times without it. Without the largest date, they passed 23 versus one time, and after concentrated thinning of nonfocal rows 61 versus one time. These counts concern the error and slope gates on fixed opportunities. They do not include the time-specific, coverage and hearing requirements. Thus a failed forecast leaves changes of this size unresolved.

## Offline replay

Use Python 3.11+, NumPy and SciPy. Put the pinned S19A retag table as retag.csv and the twelve S06 MAT files in a directory outside the checkout. The scripts verify the input hashes in the plan, including the wear-interval table in the checkout. The public inputs are credited to Assayag, Gero, Paradise and Diamant and the Dominica Sperm Whale Project (S19A), and Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen (S06 v2, CC BY 4.0). S19A and the S1639B wear-interval table are linked because separate table rights are unclear. No raw traces, row-level cases or annotation tables are supplied here.

    python -I -B -X utf8 experiments/recheck-nonfocal-turn-concentration/score.py INPUT_DIR --cases PRIVATE_CASES.json
    python -I -B -X utf8 experiments/recheck-nonfocal-turn-concentration/check.py INPUT_DIR --cases PRIVATE_CASES.json

The independent calculation shares the pinned source loader and sensor repair. It independently rebuilds eligibility with a cutoff, uses a half-angle chord formula to get angular distances, and fits the ridge model by augmented least squares. All 945 primary keys, 1,916 sequential refusals, targets, features, forecasts and losses agreed (numeric tolerances 1e−10 for extraction and 1e−9 for fitting). The case file contains every role, screen outcome and forecast needed to recover the complete miss list. The main replay prints aggregate comparisons and the calibration. Two parser/loader errors were fixed before any outcome was produced on 2026-12-26: absent role fields remain timed possible conflicts, and the repaired MAT reader must be asked for fs explicitly. The registered scientific rule and first commit are unchanged.

A stronger follow-up would match actual incoming calls by swimming phase and compare orientation with independently established source and arrival times on continuous synchronized recordings from new encounters.


## Post-score posture check

[The contributor's check](https://github.com/DenisSergeevitch/whales2human/pull/3953#issuecomment-8138518623) applied the S06 posture repair to all tags and excluded windows crossing a posture jump. They reported 936 cases after nine exclusions, with earlier loss 0.098959 to 0.098776 (−0.18%) and later loss 0.068483 to 0.068692 (+0.30%), and rotation tail .216. The original analysis requested compass repair and separately tested exclusion of the four flagged tags. The contributor's posture check also covers 061b and 103a. The direction of the verdict remains unchanged in that report. We have not independently replayed the posture variant here. The registered analysis and its results remain as reported above.
