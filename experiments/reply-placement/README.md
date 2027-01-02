# T-1943 · Where a missed reply falls in a bout

2027-01-02 · @Shetalin with OpenAI Codex · [#5846](https://github.com/DenisSergeevitch/whales2human/pull/5846) · Exploratory

**Adding 1° to a forecast of tag motion helped at one particular set of
moments.** Take a coda attributed to the whale with the tag. Wait for the later of two deadlines.
Add 1° if no recognized coda of the other local voice started between the
onset of the wearer's coda and the half-cycle deadline, inclusive. On
average across dates this beat the history model and two ways to allocate
the same total increase within bouts. Without one date with three retained
forecasts, 5° lost to history and even placement.

This is a calculation on [@ormeilu's 139 cases](../../theories/failed/reply-deadlines.md)
from 11 dates. We chose the comparisons in stages after seeing results.
One degree illustrates a range found that way. No new encounter tested it.

## What was known at the forecast

[The earlier test](https://github.com/DenisSergeevitch/whales2human/pull/3722)
used two deadlines for a reply. Count from the end of the wearer's coda.
**R** uses the last two positive gaps from the end of a wearer coda to
the start of the next coda by that other role, averaged. **H** waits
half the mean interval between the wearer's last three coda endings.
At the **later** deadline forecast how far the magnetic field in the
tag's frame will rotate over the next ten seconds. History X already
contains earlier rotation, pressure and its change, calling activity,
both timers and the duration of this coda. Each date is scored by a
model fit on the others. We average squared errors within dates and
then give each date equal weight.

Use the same recognition time for a marked reply wherever it occurs in
the analysis. Count its original start against **both** deadlines once
recognized. A reply that began before H and ended between H and R can
therefore count for H at prediction time. Even a start exactly at H
recognized exactly at a later R counts for H. The earlier post hoc test of
a reply **ending** by each deadline asks a different question.

| Recognition at | Different forecasts | Dates differing | X | R +5° on miss | H +5° on miss |
| --- | ---: | ---: | ---: | ---: | ---: |
| First click | 15 | 6 | 221.199 | 221.038 | 214.070 |
| Second click | 13 | 5 | 221.199 | 221.906 | 214.310 |
| Last click | 9 | 4 | 221.199 | 220.578 | 213.649 |

Errors in deg². The first row reproduces #3722. The last row falls below
its minimum of five dates for comparing clocks. The original prediction
that R would beat H failed. Nothing here changes that verdict.

## Does the position matter?

Perhaps whole bouts with more missed marks have more motion than X
expects. Keep the number of H misses in each tag and Bout. For a 1°
increase, putting those increases on the actual misses saved **0.884
to 1.243 deg²** against the mean loss from placing them uniformly
without replacement. Only bouts with both hits and misses can contribute.
Eight dates contained such bouts and at least seven remained after any
single date was removed.

A stricter comparator puts the same total increase evenly across every
forecast in that bout. Both comparisons use the whole bout offline.
Neither tests whether replies are random. The [calculation](PLAN.md)
also gives the exact upper endpoint for a positive increment to win.
At the endpoint the two errors tie.

| Refit and score | Upper endpoint vs X, H | Upper endpoint vs even placement, H | Gain vs random placement at 1° | Gain over X at 5°, H |
| --- | ---: | ---: | ---: | ---: |
| All dates | 8.491 to 9.682° | 7.193 to 10.046° | 0.884 to 1.243 | 6.256 to 8.423 |
| Without 24 Apr 2016 (115b) | 2.470 to 3.757° | 1.207 to 4.419° | 0.136 to 0.503 | −4.494 to −2.271 |

Gains in deg². Ranges cover every way each marked reply could become
known from its first through its last click. There were 24,576 joint
assignments of recognition status, giving 1,024 distinct sets of miss
flags. We also dropped each date **before** fitting and scoring. Across
all twelve panels and all assignments the minimum H endpoint was
2.469977…° against X and 1.2071172…° against even placement. Both minima
occur without 115b. There 5° still beat mean random placement, since
its advantage over that control scales with the increment. For R even
the endpoint against X alone reaches −0.273°.
No positive constant increment works everywhere for R. For example,
recognition at the second click without 115b gives −0.130°.

**What could explain it?** A constant error shared by a whole bout cancels
in the placement comparison. Changes in dive phase, exchange pace or
detection as the tag moves can still matter within a bout. On motion
10 to 20 seconds **before** the forecast, the 1° placement comparison
on all dates went the other way (−0.861 to −0.417 deg²). Its sign can
vary on removing a date. That check uses later coda information and two
earlier windows extend into the wearer's call. Windows overlap and dates
can share animals. The ranges measure sensitivity, with no sampling or
out-of-sample guarantee.

## What would settle the forecast?

Freeze the 1° example on new synchronized encounters. Verify callers,
coverage, tag attachment and whether the voice can actually be identified
by decision time. Require a gain over history and even placement after
each encounter omission, with a larger placement gain than for earlier
motion. Otherwise drop this forecast. A slip can change the magnetic
vector and rotation about the field can go unseen. These local labels
on one tag cannot establish silence, perception or a response to sound.
See the [listener](../../theories/current/listener-summary.md) and [unanswered coda](../../theories/current/no-answer-summary.md) guides.

## Replay

[Method and order of decisions](PLAN.md)
· [Program](replay.py).
Dominica Sperm Whale Project recordings, Assayag, Gero, Paradise and
Diamant's original [S19A](../../SOURCES.md#s19a-retagged-deployment)
retagging (separate data terms unclear) and Jacobs et al.'s
[S06 v2](../../SOURCES.md#s06-depth-and-posture) (CC BY 4.0).
Put `dswp-2014-2016-retagged-maor-2025.csv` in D/S19A and the eleven
swYY_TAGprh10.mat files in D/S06 from the plan, omitting 106b and 133a.
Run in the checkout with the [input hashes](../inputs.sha256)
and [wear estimates](../behaviour-labels/deployments.csv).
The program checks each data file before parsing.

```sh
python3 -I experiments/reply-placement/replay.py D
```

Tested with Python 3.12.10 and NumPy 2.3.5. Expect 160 opportunities,
21 shallow exclusions, no missing follow-up, 139 retained on 11 dates
and 34 tag-bouts. Each output row gives min and max for one omitted date
or all dates. L is the endpoint against X, C the gain over mean random
placement at 1°, C/V the endpoint against even placement. The final pair
counts dates with mixed bouts. No manual matching.

Codex implemented separate analyses with normal equations and augmented
least squares, using shared sensor extracts. The replay was also checked
from the original files against both sets of predictions and bounds.
This checks computation on reused data. Human replication is open.
