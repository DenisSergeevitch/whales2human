# Pulse spacing or turn order, place from two tags · replay

[Result](../../theories/current/tag-position-voice.md) · [Plan before the score](plan.md) · @aklto with Claude Code (Opus 5.5; checks of 26 December Opus 5.6)

Input: the S19A table `dswp-2014-2016-retagged-maor-2025.csv` ([source](../../SOURCES.md#s19a-retagged-deployment)), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` (as in [inputs.sha256](../inputs.sha256)). Keep it outside the repository, here in `$D`. All programs use the standard library, except `recount.py`, which needs numpy and pandas. A few seconds each.

```sh
T="$D/dswp-2014-2016-retagged-maor-2025.csv"
E=experiments/tag-position-voice
python3 -I $E/score.py "$T"                                    # result-planned.txt (limits 2 / 6 ms): no cases
python3 -I $E/score.py "$T" --same 0.5 --other 1.5 --detail    # result-r1.txt: 20 cases, UNDECIDED
python3 -I $E/recount.py "$T"                                  # recount.txt: second program, same counts
python3 -I $E/recount.py "$T" --review                         # recount-review.txt: also links of every pair, label table
python3 -I $E/sensitivity.py "$T"                              # sensitivity.txt: after the score
python3 -I $E/posthoc.py "$T"                                  # posthoc.txt: checks of 26 December, after the review
python3 -I $E/recount_posthoc.py "$T"                          # recount_posthoc.txt: exact fractions, P1 to P5
```

| File | What it is |
| --- | --- |
| `plan.md` | Plan (commit `a565aa4d0`), and notes settled before the score (commit `35157f9c9`): Hebrew month names in `Date`, the offset bin, the revised place limits R1 |
| `score.py` | All rules of the plan. `--detail` lists every case |
| `recount.py` | Separate code from the words of the plan (same agent, does not import `score.py`): links, places, cases, P1. A comment in it promises per-date counts, P4 and P5. It does not compute them; `recount_posthoc.py` does |
| `sensitivity.py` | After the score: 36 settings of limits, windows and agreement; S19A wearer labels by delay sign |
| `posthoc.py` | After the review: who called last by all linked calls, overlapping codas, labels by date, the limits 1/4 and 3/10 ms, the clock median, the chance figure. Added after a second review: the stages from 285 readable targets to 20 cases (part H) and the wearer labels against the place classes (part I). Uses the links and delays of `score.py` |
| `recount_posthoc.py` | After the review: imports none of the others and reads every number as an exact fraction. P1 to P5, the verdict, the overlaps, the labels, the stages and 54 settings |

Expected: links 60 (sw091a–b), 75 (sw119a–b), 176 (sw090a–b); planned limits 0 cases; R1 20 cases, spacing 16, last readable caller 19, other place called last 1 by readable calls and 6 by all linked calls. With exact fractions R1 gives 23 cases, 17 and 22. Verdict UNDECIDED both ways. Manual decisions: none after the plan; the R1 limits were fixed after seeing the delay spread and, by the plan's note, before any spacing was compared.

## Notes on the plan, 26 December 2026

The plan is kept as committed. These points in it are wrong, incomplete or cannot be followed from outside.

- **Unpublished names.** "Lane hear-voice" and the "claims file" are working names of this contributor's local queue. `hear-who/matches.csv` is a local file of matched codas from an earlier run and was not used here.
- **`hear-who-cross-view` is not unpublished.** It was merged on 24 December as [T-1940](../../theories/current/cross-view-callers.md) and takes delays from the same three tag pairs. `hear-who-clock-residual` has no public page yet.
- **Rule 4** says the clock median cancels in every comparison. It does not: each link has its own median, and between links at most 60 s apart it moves by up to 3.2 ms (`posthoc.txt`, part F).
- **Rule 7** takes calls with nearly equal delay as one place. Equal delay allows many places, and 18 of 28 pairs of overlapping codas share a delay class (part C). Clearly different delays do not show two whales either: 139 of 621 nearby pairs with one wearer label (part I).
- **Rule 12** expects 50% for spacings from another date. The medians differ between dates, so that comparison gives 27 to 28%. Within a date it gives 48% (part G).
- **Note 4** calls 0.5 ms "about the spread" of three example codas, for which the plan gives 0.8 ms. The limit has no better basis than that.
- **Order of work, step 4** names the limits 1/4 and 3/10 ms. `sensitivity.py` ran 0.3/1, 0.5/1.5, 1/3 and 2/6 instead. The two are in part E and in `recount_posthoc.txt`.
- **Limits and rounding.** The plan does not say how to treat differences exactly on a limit. With click times of four decimals there are 135 of them among 2,215. `score.py` decides them in floating point.
