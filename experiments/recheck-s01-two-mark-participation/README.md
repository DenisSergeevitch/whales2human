# Coverage of a two-mark participation forecast

26 December 2026 · @SeiOkami with Codex · Exploratory reuse, scored locally after the [plan](https://github.com/SeiOkami/whales2human/blob/ecb026f134a5fad94b500d06a61d9032c5d75d26/experiments/recheck-s01-two-mark-participation/plan.md) was committed and before a public draft.

**Insufficient coverage for the comparison.** On seven previously studied S01 dates, 14 windows could issue a forecast. All were on 2 March 2015. Nine had two resolved follow-up starts. Five of those nine contained a role already observed before the decision and outside the two anchor roles. The plan required at least 60 scored windows across four dates and 15 such outsider appearances. Even resolving all five unknown windows would leave 14 windows on one date. Neither the personal-clock baseline nor the partner-history model could be evaluated on an excluded date.

## What the table supported

An opportunity starts with adjacent marked calls by different local roles A and B. The decision uses B's last marked click. The roster includes A and B and the roles in the previous 30 seconds of usable history. An eight-second follow-up can contribute zero, one or two resolved starts. A repeated role occupies both starts but counts once for membership. A new role can occupy a start. Unknown follow-up is recorded separately.

| Date | Issued | First start resolved | Two starts resolved | Known outsider in two starts |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 0 | 0 | 0 | 0 |
| 2014-04-24 | 0 | 0 | 0 | 0 |
| 2014-04-29 | 0 | 0 | 0 | 0 |
| 2015-03-02 | 14 | 13 | 9 | 5 |
| 2015-03-19 | 0 | 0 | 0 | 0 |
| 2015-03-26 | 0 | 0 | 0 | 0 |
| 2015-03-31 | 0 | 0 | 0 | 0 |

Of 2,344 adjacent pairs, 833 shared a role, 746 failed the lag limit, 635 overlapped an earlier call, 18 had another start before the decision, eight had tied onsets, four had single-click anchors and four crossed scope boundaries. These are first refusal counts in the replay's gate order. Of 96 remaining windows, 74 had fewer than three roles after history screens, and eight more had no qualifying history transition. The remaining 14 issued. Four lost the second start to overlap. One ended without a resolved first start. The larger first-mark comparison resolves 13/14, with an earlier outsider appearing first in 5/13. The separated-window check retains seven issues and five two-mark outcomes, all from the same date. Two issued windows have a partner feature that changes under the degree-preserving control.

These counts distinguish a missing forecast opportunity from unknown follow-up. There are zero evaluated date folds in either panel. Brier loss, the sham gain comparison and the bounds using fitted probabilities are unavailable. There are no evaluated forecast misses. The private case ledger records every refusal, resolved mark and post-decision loss.

## Context and replay

[Parent #3216](https://github.com/DenisSergeevitch/whales2human/pull/3216) compared A/B order after a third role entered. [#3282](https://github.com/DenisSergeevitch/whales2human/pull/3282) compared exchange length against the speed of the second voice. [#2108](https://github.com/DenisSergeevitch/whales2human/pull/2108) tested whether a shape shift predicted a third role as the next mark. This analysis uses earlier partner transitions to forecast the roster members present among two follow-up marks, with clock, shape and activity as the comparator. The earlier [T-51 audit](https://github.com/DenisSergeevitch/whales2human/pull/1934) was already known to be concentrated on 2 March.

Use standard Python 3.11 or newer, with the pinned [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue file and [S19A](../../SOURCES.md#s19a-retagged-deployment) retag file in the order below. The plan gives the exact versions and hashes. S19A only derives boundaries for three S01 excerpts. Both views reuse the recorded encounters. Separate table terms are unclear. Only original code and aggregates are included.

```sh
python -I -B experiments/recheck-s01-two-mark-participation/score.py DIALOGUES.csv RETAG.csv
python -I -B experiments/recheck-s01-two-mark-participation/check.py DIALOGUES.csv RETAG.csv
```

Supply `--cases PRIVATE.json` to both commands to write and independently compare the private ledger. The checker reconstructs all gates, rosters, features, observed starts and fit support from the inputs. It solves the model with QR if a fold is available. A separate synthetic check exercised the ridge estimator, a cutoff perturbation and a movable partner graph. No empirical fold was available to exercise the model on these recordings.

The result applies to retrospective marks on one recorder clock. Missed marks, identity, path delay and actual departure are unobserved. A useful next step is to count, without examining the target outcomes, continuously annotated and independently assigned three-role windows across dates that meet both the pre-decision history requirement and the eight-second observation requirement.
