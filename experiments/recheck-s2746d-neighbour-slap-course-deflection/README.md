# Humpback course changes after a neighbour's slap

**The registered course comparison had zero matched cases.** We reconstructed 109 slap opportunities on 19 previously studied dates. Ten passed the cue-window checks. Of those ten, one had one matched control minute and nine had none. The rule required two controls per case. The second group's course response therefore remains unestimated.

2026-12-26 · @SeiOkami with Codex · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/4e668de78a39de024e63c8268906a388263fe5ea/experiments/recheck-s2746d-neighbour-slap-course-deflection/plan.md) · Exploratory local analysis before a public draft.

## Course comparison

[T-2746](https://github.com/DenisSergeevitch/whales2human/pull/2746) asked whether one group started leaping or slapping after another did. We looked for displacement toward the site of the first group's slap over ten minutes. The comparator used the same two observed groups at nearby times with similar earlier movement, wind, relative positions and recorded treatment and phase labels. This helps address ordinary movement and broad common conditions. Rapid shared changes in exposure, including effects of the trial vessel, remain possible.

| First failing cue-window check | Opportunities |
| --- | ---: |
| Cue type or preceding act | 82 |
| Continuous watching interval for the second group | 7 |
| Unique A cue position or recent B position at the anchor | 56 |
| Observed fixes for all three movement segments | 23 |
| Target angle relative to B's incoming course | 8 |
| Trial label coverage and constancy | 5 |
| Passed to the control-minute screen | 10 |
| Total published candidate opportunities | 191 |

Of the 520 control-minute slots attached to the ten cases, 148 failed a watch check, 141 failed an observed-activity check and 125 lacked an anchor position as their first failure. The other 106 slots produced one match. No A or B direction has been substituted for missing fixes. With zero scored date blocks, there is no movement-effect interval or smallest excluded response. The completeness of the published splash outcomes does not establish position coverage for return courses.

## Direction measurement on duplicate tracks

Of seven previously classified duplicate pairs, six had different dataset platform labels and one had the same label. They contributed 53 same-time bins with usable endpoints across six dates, with 1, 2, 9, 12, 14 and 15 bins per date. Forty bins allowed the same-pair shifted comparison and nine allowed the contemporaneous distinct-pair comparison. The overlap was five bins on two dates (two and three bins), below the required ten bins on three dates.

| Comparison on the five common bins | Mean absolute difference in course, days weighted equally |
| --- | ---: |
| Same-time views classified as the same group | 1.27° |
| Same pair with the second view shifted by 30 minutes | 18.62° |
| Simultaneous views of different groups with comparable speeds | 21.50° |

The same-time views agreed within 30° in all five bins. Both date weights contributed in the same calculation. Neither view establishes independent position measurement, and the gate remained unmet. Stable migration direction can make different groups look alike. The agreement suggests that the recorded displacements can be coherent where both tracks are supported, with limited evidence about how well the controls separate true duplicate views elsewhere.

## Replay

The [S2746D source ledger](../../SOURCES.md#s2746d-humpbacks-followed-at-peregian-beach) credits Rebecca A. Dunlop, Michael J. Noad, Robert D. McCauley, Eric Kniest, Robert Slade, David Paton and Douglas H. Cato for the [BRAHSS release](https://doi.org/10.5061/dryad.gd0qc) (2017, CC0). The original visual follow table and the published T-2746 pair locators are pinned by SHA-256 in the plan and in each program. We use neither the published splash-response labels nor audio. Encounters are grouped by date, with only the published pairs and duplicate group follows in scope. All groups were previously studied in T-2746. No held-out encounters are claimed.

Use Python 3.11+ and the same two inputs for both commands. Retain any generated case file locally, as it contains source locators. The check reconstructs raw-row positions, movement and controls independently using complex vectors. With the optional case file it also checks every recorded case and control decision, duplicate-bin result and aggregate, with a floating-point tolerance of 10⁻¹⁰ on numeric results.

```sh
python -I experiments/recheck-s2746d-neighbour-slap-course-deflection/score.py BRAHSS1415_Dataset_ALL.csv experiments/leap-follow/output.txt --cases CASES.json
python -I experiments/recheck-s2746d-neighbour-slap-course-deflection/check.py BRAHSS1415_Dataset_ALL.csv experiments/leap-follow/output.txt --cases CASES.json
```

The replays report `scored: 0`, `days: 0`, `support: 53`, `overlap_both: 5`, `overlap_days: 2` and `interpretation: insufficient_support`. Better testing requires synchronized successive fixes around cue and control times, verified duplicate views, and documented contemporaneous exposure for both groups. S2746D cannot establish hearing, response onset, a causal effect or a sperm-whale inference.
