# T02 · A faster prefix did not predict a nominated track's marked start at the required level

**External engineering calibration, primary inconclusive; post-primary sensitivity failed the directional and gain criteria.** @hey-dmitri with ChatGPT, [PR #1346](https://github.com/DenisSergeevitch/whales2human/pull/1346), 2026-12-22. [Initial plan](https://github.com/hey-dmitri/whales2human/blob/dde07da1a85894518611d81825f0ff9b761c5cdd/experiments/prefix-opportunity-calibration-plan.md), [post-primary sensitivity plan](https://github.com/hey-dmitri/whales2human/blob/0858da3ffac0d9633df3fff625c2288e7e7ea7f1/experiments/prefix-opportunity-calibration-sensitivity.md). This follows [#1313](burst-end-calibration.md), which examined only retrospectively selected responses, and [#1330](https://github.com/DenisSergeevitch/whales2human/pull/1330), which measured the next annotated role conditional on a future mark in Physeter. Here ask about an already-nominated track's mark on every eligible issue, including no subsequent mark. This is **Kogia sima**, not Physeter, not movement, verified hearing, or a biological replication.

## Data and forecast

Reuse [S1313K](../../SOURCES.md#s1313k-kogia-burst-timing-calibration), Maia Austin, Jeremy J. Kiszka, Ilaria Coero Borga, Michelle Caputo, Leslie M. Paredes-Torres and Laura J. May-Collado (2026), [*Evidence for temporally coordinated click production in dwarf sperm whales*](https://doi.org/10.1038/s41598-026-84413-2). Credit their St Vincent and the Grenadines July–August 2025 field, detection, bearing-based track assignment, annotation and release teams. Two original CSVs from revision 2cfb8dd, exact pins in both scripts. Article CC BY-NC-ND 4.0; separate data license not identified; use by reference, no data copied. No downloaded notebooks or author code executed. Prior #1313 counts and timing results were known. All files are spent. Track labels are local, retrospective inferences, not ground-truth animals. No verified direct arrival, array/tag hearing, independent movement or calibrated raw-detection coverage. File numbers are not dates; each numbered block uses floor(recording_key numeric part/10), not proven encounter boundaries. The two tables lack date/animal crosswalks. Equal-file scores with whole-block holds avoid splitting same file or nearby-numbered files, but may still put the same animals or encounters on both sides. No independent biological observations claimed.

A is the current marked burst's track. Before its first click, nominate B using most recent distinct other-track prefix (third timestamp, in preceding 30 s); require prior A prefix too. At third click t, use visible portions of already-confirmed prefixes only, reject B starts already confirmed during A's observed prefix and B clicks within 2 ms of A's prefix. Count only marks from files with duration checked and t+3 s inside WAV duration, a retrospective coverage eligibility screen rather than knowledge of future recording availability on-line. In reference to the archived labels, feature values never use a future click; original labels/segmentation and file validity may depend on future information. A B onset not confirmable until after t cannot be screened at issue. A target is any B mark starting strictly in (t,t+3 s]; y=0 means no such **released burst mark**, not silence, and the original segmentation may miss real starts. All issued opportunities scored, no response-conditioned filter. If a third click is tied, the implementation conservatively abstains on any tied latest history, even within one track; zero such abstentions in either view.

Hypothesis: faster current prefix relative to A's last prefix (log previous/current span) positively predicts B mark, beyond elapsed times and click/prefix counts of both tracks, previous spans and other-track activity. Rival: shared activity, prior timing, detection and assignment. Logistic ridge with training-only standardization using equal-file weights for both means and standard deviations (implementation choice not explicit in initial plan, clarified after maintainer review; unweighted replay by maintainer .0531991→.0532971, also inconclusive), sum of weighted training log losses + .5 times squared slopes (weight sum n, equal mass per training file), unpenalized intercept. Held whole numbered blocks, equal-file Brier, intercept-only null, within-file cyclic shifted cue using same held model. Need >=100 decisions, >=10 files, >=5 blocks, >=20 positives and negatives, Brier gain >=.005, majority file gains, >=2/3 positive slopes, positive gain omitting largest file and better than shift. No effect size or threshold tuned.

## The strict screen and the separately frozen sensitivity

31 files, 1,895 raw bursts; five clock-duration-flagged files (425 bursts) excluded as planned. Of the 1,470 remaining bursts, **51 in 18 of 26 files have 81 zero ICIs (15 in first two gaps)**. Exact Decimal reconstruction verifies no other validation error in those 26 files (count, positive-or-zero range, endpoint and duration). A zero interval indicates a repeated timestamp, not necessarily duplicate physical clicks. Strict rule rejected entire affected files: 1,200 rows in the 18 excluded files. This is conservative and depends on a future-dependent whole-file validity screen, not proof their entire annotations are bad. The eight remaining files contain 270 candidates. After scoring this primary, we committed the separate sensitivity plan preserving the primary; collapse identical timestamps within each marked burst for features only, retain all original target starts, require three distinct times for nomination/issue, and keep every other rule. This is an annotation sensitivity, not a reconstruction of actual biological clicks. Five rows no longer have three distinct times. All 83 primary issues survive in the sensitivity with identical target labels; 562 additional issues enter.

| Gate | Strict | Timestamp coalescing (post-primary) |
| --- | ---: | ---: |
| Accepted files | 8 | 26 |
| Burst candidates | 270 | 1,470 |
| Fewer than three distinct times | 0 | 5 |
| File edges | 43 | 175 |
| Missing A/B history | 134 | 577 |
| Tied history | 0 | 0 |
| B start confirmable during prefix | 4 | 30 |
| B pulse collision | 6 | 38 |
| Issued and scored | 83 | 645 |
| B start in horizon | 5 | 87 |
| No B mark in horizon | 78 | 558 |
| B started during prefix but not confirmable at issue (nonexclusive) | 9 | 44 |
| Held numbered blocks | 4 | 9 |

Of the 44 sensitivity issues with a retrospectively known B onset during A's prefix that was not confirmable at issue, 43 have no additional B mark in the forecast horizon. We retain them: outcome-dependent exclusion would undermine the test. This is another timing/label caveat, not evidence that B reacted. In the 100 ms margin sensitivity, only 82 of 87 labels remain positive (the new target requires any B mark strictly after t+100 ms and through t+3 s).

## Score (lower Brier is better)

| Score / condition | Strict | Post-primary coalescing |
| --- | ---: | ---: |
| Intercept only | .045096 | .101718 |
| History & activity | .053484 | .103395 |
| + prefix speed | .053587 | .102955 |
| Brier gain | −.000103 | +.000440 |
| Pooled (not equal-file) history / + speed | .071773 / .071858 | .123365 / .123161 |
| Shifted cue Brier, same rows | .052738 | .107832 |
| Gain dropping largest file (fixed models) | −.000175 | +.000384 |
| 100 ms target history / + speed | .053484 / .053587 | .096571 / .096015 |
| Blocks with positive cue coefficient | 4/4 | 0/9 |
| Files with positive gain | 3/8 | 16/26 |
| 10,000 block-resample descriptive gain interval | [−.000485, +.000130] | [−.000879, +.001396] |

Strict primary fails four of five support floors (83/100 decisions, 8/10 files, 4/5 blocks, 5/20 positives); the negative count passes with 78/20. The initial sensitivity note said “all four”; corrected after review, preserving the original commit. **Inconclusive**, not proof of no predictive information. Sensitivity passes support, but gains <9% of the .005 minimum; all nine fitted cue coefficients reverse the predicted sign and intercept-only beats both models. It beats a one-step cyclic shifted cue, which alone cannot rule out the shared-activity or segmentation rival. Without the largest sensitivity file (92 of 645 issues) gain .000384; every block-deletion gain is positive but in [.000188,.000831], still below the floor. The interval uses whole numbered blocks, not independent animals, and does not support population inference. We preserve the opposing outcomes and do not rescue the hypothesis by changing sign. Losses below report file-equal aggregation inside held blocks.

| Numbered block | n | B starts | History | + prefix | Standardized coefficient |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2 | 8 | 0 | .006073 | .006500 | −.3560 |
| 4 | 256 | 34 | .097811 | .097363 | −.3987 |
| 6 | 47 | 5 | .084462 | .086889 | −.3834 |
| 7 | 103 | 17 | .107895 | .105585 | −.2587 |
| 8 | 17 | 2 | .062588 | .060662 | −.3488 |
| 9 | 39 | 6 | .149863 | .150574 | −.3322 |
| 10 | 139 | 19 | .146224 | .144723 | −.3758 |
| 11 | 20 | 3 | .128907 | .133150 | −.5376 |
| 12 | 16 | 1 | .071650 | .068884 | −.3301 |

Counterexamples by zero-based row locator in raw annotation CSV: strict T89 row 1833 has no target mark, probability .38918→.43870; coalesced T117 row 1568 has a target mark at row 1563, probability .10062→.03767; T45 row 698 target row 705, .10362→.05361. Locators are not copied source rows. Full per-file counts, losses and gates print from scorer.

## Replay

Python 3.11+ with NumPy and SciPy (verified 3.12.16, NumPy 2.3.5, SciPy 1.17.0). Run from project root, keep all inputs and details outside Git.

```sh
D=$(mktemp -d)
R=https://raw.githubusercontent.com/austinmaia/kogia_click_timing/2cfb8ddf1ad918893fdce27f6d3c4c0144a30a85/results
for F in all_bursts_revised.csv encounters_social_timing.csv; do
  curl -fLsS "$R/$F" -o "$D/$F" || exit 1
done
python3 -I experiments/prefix_opportunity_calibration.py "$D" --details "$D/strict.csv"
python3 -I experiments/check_prefix_opportunity_calibration.py "$D" "$D/strict.csv"
python3 -I experiments/prefix_opportunity_calibration.py "$D" --coalesce --details "$D/coalesced.csv"
python3 -I experiments/check_prefix_opportunity_calibration.py "$D" "$D/coalesced.csv" --coalesce
```

Independent Decimal reconstruction traverses the source tables rather than importing the scorer; it confirms the file and gate counts, all 83 and 645 issue/target/track locators, cue and 11 feature values, including the 100 ms labels. The checker constructs visible click lists truncated to issue before feature calculations, independently fits weighted Newton logistic regressions, and matches all held probabilities (including rotation) to max 1.76e−8 and 1.71e−7 respectively. It confirms the repeated-timestamp diagnostic (51 bursts on 18 files). During verification, details serialization was made plain Python floats so the checker can parse it without executing code; no scoring rule or values changed.

**Decision:** preserve the strict support failure and retire the positive faster-prefix rule at the stated gain in the explicitly post-primary coalesced annotation view only. Neither implies biological timing transfers, nor refutes the original Kogia coordination result. No discovery or progress change. No new suitable public Physeter record found in this search: two candidate studies with multi-whale spatial observations ([S1346A](../../SOURCES.md#s1346a-additional-tracking-source-screen)) describe data access by request and do not independently measure the recipient's ear arrival and movement together. For new measured-receiver experiments, record timestamps precisely enough to distinguish clicks, audit zero ICIs, nominate the recipient and issue from a causally available prefix, verify complete outcome coverage independently of clicking, and include all opportunities against the recipient's own prior movement and shared context.
