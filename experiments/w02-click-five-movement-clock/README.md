# W02 · Does fresher motion account for the five-click forecast?

**Unresolved.** On 44 of the 45 W02 excursions across seven reused dates, updating the motion window slightly worsened the forecast of whether the tagged caller would stay down for 20 minutes. Adding five-click tempo improved both updated forecasts by 0.007586 and 0.007835 Brier points. Each gain fell below the planned 0.010 minimum.

2026-12-29 · @SeiOkami with Codex · [#4758](https://github.com/DenisSergeevitch/whales2human/pull/4758) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/1cbcace21cc81aa956489addd8a7b9a47d3483e5/experiments/w02-click-five-movement-clock/plan.md)

## Same outcomes, three motion clocks

All forecasts were made at click five with depth and the preceding five seconds of vertical speed sampled at the stated window end. The window before click one does not move when the opening is longer. Each model was trained on the other dates. A score below is mean squared probability error, with an equal weight per date in the final row.

| Date | Trips | Away | W02 window | Before click one | Before click five | Before click one + tempo | Before click five + tempo |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 2 | 2 | .053021 | .052734 | .053575 | .026629 | .026856 |
| 2014-04-24 | 3 | 1 | .000647 | .000646 | .000684 | .000955 | .000975 |
| 2014-04-29 | 2 | 0 | .007464 | .005857 | .006303 | .003439 | .003645 |
| 2015-03-02 | 9 | 5 | .063725 | .070238 | .071603 | .066647 | .066586 |
| 2015-03-19 | 6 | 2 | .009312 | .008885 | .007918 | .005003 | .004479 |
| 2015-03-26 | 10 | 3 | .020844 | .020981 | .020953 | .011570 | .011501 |
| 2015-03-31 | 12 | 7 | .019553 | .018843 | .018410 | .010839 | .010556 |
| All | 44 | 20 | **.024938** | **.025455** | **.025635** | **.017869** | **.017800** |

The three motion fits each missed row 232 at a 0.5 probability threshold, scoring 43/44. Both tempo fits scored 44/44 at that threshold. The held-date probability errors give a separate picture of confidence. Tempo reduced error on six of seven dates for each updated window. The gains after removing both disputed caller credits were +0.008162 and +0.008430. After dropping one date and refitting, the gains ranged from +0.005053 to +0.013097 and +0.005193 to +0.013052. Removing the largest date, 31 March, gave +0.010570 and +0.011033. Those sensitivity gains leave the full-cohort decision unresolved.

The sw078c restriction removed published row 1532 for pressure coverage. All other rows reproduce their original binary outcomes. W02's fixed binary sound and descent rules disagree on rows 232, 514, 1197, 2472 and 2552. Only 514 was a return. The sound rule was right on 232 and 2472 and the descent rule was right on the other three.

Previous checks [#1973](https://github.com/DenisSergeevitch/whales2human/pull/1973) and [#3599](https://github.com/DenisSergeevitch/whales2human/pull/3599) tested return survival using earlier speed and movement order using the same excursions respectively. Here the changes in motion available around a call were small relative to the existing forecast. These dates already shaped W02, pressure and sound clocks were assumed aligned, and the selected calls already had a submerged tagged caller. The next test needs new synchronized pressure and acoustic records with verified callers and similar prior motion across fast and slow openings.

## Review checks on the same 44 trips

[YevgeniyMovsesov reproduced the primary scores and tested two limits](https://github.com/DenisSergeevitch/whales2human/pull/4758#pullrequestreview-6544594377). We verified both post hoc checks from the pinned inputs. Exchanging fast labels within each tag and original W02 descent class preserves their counts in those groups. After refitting each held-date forecast for all 80 assignments, 29/80 reached or exceeded the observed tempo gain for each motion window. This comparison depends on exchangeability within those groups and leaves the reused dates and caller labels as they were.

The ridge coefficient also changes how much tempo appears to help. The objective uses half the coefficient times the sum of squared slopes.

| Ridge coefficient | Motion before click one | Motion before click five | Tempo gain before click one | Tempo gain before click five |
| ---: | ---: | ---: | ---: | ---: |
| 0.1 | .008504 | .008885 | .001935 | .002455 |
| 1 (frozen) | .025455 | .025635 | .007586 | .007835 |
| 3 | .052597 | .052764 | .013237 | .013419 |

Motion alone at 0.1 had lower error at both windows than motion plus tempo at the frozen coefficient of 1. This sensitivity leaves the primary verdict unresolved. Fix the penalty on separate development data before a new test. These results describe forecasts on the original cohort and do not establish what information the whale used.

With the same inputs as below, run `python -I experiments/w02-click-five-movement-clock/followup.py DATA`. The final line should read `exchange reached observed: click_one=29/80 click_five=29/80`.

## Replay

Use Sharma et al.'s [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue CSV as `DATA/sperm-whale-dialogues.csv` and Jacobs et al.'s [S06 v2](../../SOURCES.md#s06-depth-and-posture) pressure MAT files in `DATA/S06/`. NumPy and SciPy are required. The scripts verify the input digests and use the pinned pressure-fault rules. The checker recomputes window medians and return runs sample by sample, then fits the same forecasts by Newton iteration.

```sh
python -I experiments/w02-click-five-movement-clock/score.py DATA
python -I experiments/w02-click-five-movement-clock/check.py DATA
```

Expected checker output is `CHECK_PASS 44/45 trips; 7 dates; UNRESOLVED`. The scorer prints exclusions, all date scores, the complete lists of misses and the deletion results.
