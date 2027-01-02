# Same-date Galápagos codas better match gap order on reused dates

T-3064 follow-up · 2026-12-29 · @SeiOkami with Codex · [#4661](https://github.com/DenisSergeevitch/whales2human/pull/4661)

[Parent T-3064](s03-whole-profile-null.md) preserved order in two null models of tempo and dispersion. [T-3183](near-collision-cross-ocean.md) compared raw millisecond near-collisions within dates. We asked whether selecting a donor from the same date reduces error in predicting a held-back coda's gap order after matching the two donor choices on duration, click count and unordered gap shares. The rival is that date differences in values and lengths already explain the apparent advantage. [Frozen plan](https://github.com/SeiOkami/whales2human/blob/4bb0eb3dea6355aa95e579f981df824e675e2bf8/experiments/s03-date-gap-order/plan.md)

## Matched comparison

Mean ordering loss was **0.02036 with same-date donors versus 0.05660 with foreign-date donors**, an equal-date advantage of **+0.03623** on 344 targets from 21 previously studied dates. Ordering loss is the additional fraction of total duration that must be redistributed when comparing the original gap order instead of sorted gaps. The same target and two balanced donors enter each paired comparison. Same-date donors won for 169 targets, lost for 66 and tied for 109. The 344 pairs reused 234 distinct same-date donors and 196 distinct foreign donors. Mean absolute donor imbalance was .00523 for unordered gap distance and .02155 for absolute log duration distance.

Of 687 [S03](../../SOURCES.md#s03-galapagos-codas) annotations across 23 dates, 134 failed the gap screen and four more rows participated in possible near-collisions. Of the remaining 549, 146 lacked a suitable same-date donor, ten more lacked a suitable foreign-date donor, and 45 more had no balanced pair. That left 348 matches, of which four fell below the minimum of five targets per date. All 23 dates supplied foreign donors to the qualifying targets. Calendar dates keep same-day codas together. Repeated animals and use of the same donors across targets can link dates and cases.

The gain varied across qualifying dates from −0.01842 to +0.35291, with median +0.01426. It was negative on February 16, February 21 and April 29. All 23 single-date omissions remained supported and positive, with gains from +0.01535 to +0.03912. The smallest gain came from removing March 24 in all roles. That date's own nine targets had a gain of +0.35291. Without the busiest eligible-pool date, February 15, the gain was +0.03720. Tightening the unordered-distance balance limit to .015 yielded .01598 versus .04798 on 324 targets across 20 dates, a gain of +.03200. The result met the frozen exploratory decision rule.

## Scope and replay

The forecast grants completed annotations and can draw donor records from either side of the target in calendar time. Equipment, annotation practice, individual and repertoire composition within matched shape can account for date agreement. The catalogue lacks verified calling groups and recipient behavior. A decisive next test would use independent dates with synchronized recordings, caller localization and replicate marks, then compare same-caller and different-caller donors while holding recording conditions constant.

Both scripts verify the original Beguš S03 release digest before parsing. The independent checker enumerates all balanced pairs and recomputes ordering loss using overlap instead of absolute differences. It agrees on exclusions, assignments, losses, date omissions and the stricter match. Use the original file from the source ledger and Python 3.11+.

```sh
python -I experiments/s03-date-gap-order/score.py S03.csv
python -I experiments/s03-date-gap-order/check.py S03.csv
```

Expect `INDEPENDENT CHECK PASS: 549 retained, 344 scored, 23 date omissions, CANDIDATE_DATE_ADVANTAGE`. The scorer prints the date breakdown and all date omissions. With `--cases` and a private output path, it generates detailed assignments, misses and abstentions locally from the user's original CSV.
