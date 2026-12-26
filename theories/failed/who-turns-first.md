# T-1931 · No steady leader shown in pairs that change course together

**Not shown.** Companions within 5 km [change their movement in the same hour](../current/shared-turn.md). In seven pairs neither whale was reliably the first (p = .059; a second program with slightly different blocks gives .11).
**A steady delay of 15 minutes or more is unlikely, 10 minutes is not.** Had one whale of every pair always been 15 minutes behind, the test would have found it in 82 to 96% of tries, 10 minutes in 36 to 53%, 5 minutes in 11 to 14%. With p = .059 this no is a weak one.
**A lead:** 4400837 seems to change later than both of its companions (p = .14 and .039 alone). This was seen after the score.

@Danikanik · [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, public before the score](../../experiments/who-turns-first/plan.md) · [output](../../experiments/who-turns-first/output.txt) · [replay](../../experiments/README.md#who-turns-first)

## The test

[Movebank archive](https://doi.org/10.5441/001/1.rj857167) by Irvine, Mate, Palacios and Follett (2019), CC0: GPS, no sound. For each pair with at least 15 half-hour steps within 5 km: agreement of the first whale's change with the second's half an hour later, less the same half an hour earlier. Chance: in every six hours the two change names at random.

| Pair | Steps | Same time | Second later | Second earlier | p alone |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4400829, 4405910 | 17 | +0.41 | +0.39 | +0.27 | .75 |
| 4400837, 4405841 | 33 | +0.70 | +0.32 | +0.64 | .14 |
| 4400837, 4405963 | 78 | +0.77 | +0.46 | +0.74 | .039 |
| 4405841, 4405963 | 43 | +0.91 | +0.62 | +0.59 | .78 |
| 4405883, 4405910 | 91 | +0.36 | +0.43 | +0.22 | .10 |
| 4700828, 4700837 | 64 | +0.66 | +0.37 | +0.45 | .47 |
| 4800837, 4810843 | 17 | +0.75 | +0.61 | +0.30 | .50 |

Hours that overlap by half agree in any case, so the columns "later" and "earlier" count only against each other.

## Checks

- Steps of a full hour: p = .069.
- False alarms were 8% of 200 tries in the plan, so a p near .05 would have been weak in any case.

- **Power corrected** after an internal review ([review.py](../../experiments/who-turns-first/review.py)). The plan had 98% at 10 minutes. Its made-up followers copied the leader too well (agreement .74 to .84, real pairs .63 on average) and stayed near all the time. The figures above keep only the steps in which the real pair was near, with agreement of .5 to .66.

## Limits

- One sea, spring of 2007 and 2008, six groups of tagged whales. Straight lines between GPS fixes 15 to 90 minutes apart.
- Both programs were written by the same agent. Other questions were scored on these tracks the same day.
- Leaders that change from turn to turn, or replies within minutes, would look like this too.
- An error in one tag's clock would look like a leader. [T-1669](https://github.com/DenisSergeevitch/whales2human/pull/1669) did not show a fixed error between these tags and could not clear them. GPS fixes carry satellite time, so this matters less here than for depth.
