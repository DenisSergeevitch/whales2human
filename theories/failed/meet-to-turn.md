# T-1931 · Whales change course together also with little joint time at the surface; whether meeting helps is open

**No need to meet was shown.** Companions within 5 km [change their movement in the same hour](../current/shared-turn.md). They did so as well when they had been up together little (agreement +0.75) as when much (+0.66). The difference is not shown (p = .33).
**With less than one minute up together** in the two hours the agreement was still +0.56 (p = .026). That rests on 17 pair-hours of 4 pairs in 7 blocks, 9 of them from one pair.
**An advantage of meeting is not excluded.** With blocks drawn again the difference runs from -0.36 to +0.16.
**No proof of sound.** Both whales may answer the same food.

@Danikanik · [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, public before the score](../../experiments/meet-to-turn/plan.md) · [output](../../experiments/meet-to-turn/output.txt) · [replay](../../experiments/README.md#meet-to-turn)

## The test

[Movebank archive](https://doi.org/10.5441/001/1.rj857167) by Irvine, Mate, Palacios and Follett (2019), CC0: GPS, and depth once a second, no sound. 144 pair-hours of 12 pairs in 2007. Joint time is when both were above 10 m, from an hour before the change to its end, median 10 minutes. Chance: the joint times of six-hour blocks change places.

| Time up together | Agreement | Pair-hours |
| --- | ---: | ---: |
| Below the median | +0.75 | 72 |
| Median and above | +0.66 | 72 |
| Under 1 minute | +0.56 | 17 |
| Under 3 minutes | +0.75 | 24 |

## Checks

- Joint time beyond what the two whales' shares of time up foretell: +0.57 with much, +0.80 with little, p = .017. It points against a meeting, was one of several checks, and is not claimed.
- 0 to 2 km apart: +0.70 with much, +0.86 with little. 2 to 5 km: +0.51 and +0.48.
- A second program sharing no code gives the same 144 pair-hours and agreements. With joint times moved within each pair, p = .24.

## Limits

- One sea, 2007, 8 whales in three groups. Straight lines between GPS fixes 15 to 90 minutes apart.
- Both programs were written by the same agent. Other questions were scored on these tracks the same day.
- 144 pair-hours fall into only 29 blocks of six hours. The planned power took hours as independent and is too rosy. After an internal review ([review.py](../../experiments/meet-to-turn/review.py)): with the agreement of the hours with little joint time weakened by hand, a difference of 0.26 is found in 43% of tries, 0.64 in 85%. The plan had said 100% at 0.3.
- Up together does not mean side by side. The whales could be 4 km apart.
- They may have agreed on a course more than an hour before. Joint time is counted for two hours only.
