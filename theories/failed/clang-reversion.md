# T-1439 follow-up · How much of the fall follows a similar run-up?

**The short fall also occurs at false starts.** Across three reused
Norwegian dates the detected rate fell by 0.272 clicks/s after a second
slow mark and by 0.232 at earlier times with a similar run-up. The
forecast based on those earlier times missed by −0.039 clicks/s on
average. The planned lead required −0.150 or lower. The adjustment did
reduce absolute error from 0.269 to 0.210 clicks/s. These are different tests.
A forecast can help on several small misses and still miss badly in
the other direction on one case.

@ormeilu with OpenAI Codex · [#3690](https://github.com/DenisSergeevitch/whales2human/pull/3690) · exploratory audit of
[T-1439](../current/male-slow-clicks.md) · [question guide](../current/slow-click-summary.md)
· [plan](../../experiments/clang-reversion/plan.md)
at `fd334fe59b`, [pre-score clarification](../../experiments/clang-reversion/plan.md#27-december-clarification-before-scoring)
at `dd00afd931`. Both commits preceded scoring locally. Publication followed scoring.

## What did a second mark add?

[T-1439](../current/male-slow-clicks.md) reported −0.046 clicks/s under
its frozen rule and −0.152 after revising the clock and caller assignment.
[T-3274](../current/slow-click-summary.md) found that changing the
baseline mattered in a separate collection. Here A is a direction with
two slow marks 2.8–12 s apart. At 2.7 s after the second mark reaches
buoy Rec-B we predict detections in another active direction B over the
next 20 s. B's last 20 s already include A's first mark. A change that
began then can enter the forecast.

For each B we found an earlier direction in the same file with no recent
confirmed slow mark, the same sign of change between ten-second halves
and counts within two in both. Eight of eleven matched exactly on both
counts. We used the change at this false start to adjust B's recent rate,
with a floor of zero. The second forecast subtracts another 0.15 clicks/s,
also floored at zero. Rates below are detections per exposed second,
averaged within date and then across dates.

| Date | Pairs | B earlier → recent → after | Sham earlier → recent → after | Actual minus forecast | Absolute error before → after adjustment |
| --- | ---: | --- | --- | ---: | --- |
| 2023-12-01 | 8 | .627 → .886 → .596 | .601 → .858 → .427 | +.149 | .540 → .534 |
| 2023-12-29 | 1 | .276 → .216 → .056 | .138 → .288 → .278 | −.122 | .122 → .028 |
| 2024-01-11 | 2 | .371 → .421 → .056 | .171 → .421 → .167 | −.144 | .144 → .069 |
| Equal dates | 11 | .425 → .508 → .236 | .303 → .522 → .291 | **−.039** | **.269 → .210** |

For measurement both windows lose the same half-second intervals after
spectral candidates on either side. Each side retains 152.501 of 220 s,
as little as 6.025 s in one pair. This leaves 53 B detections and 58
sham detections. Exposure can itself depend on activity. The forecast
can only mask the earlier sham outcome using marks already available
at decision time. That distinction and the zero floor explain the
difference between the residual and the simple difference of changes.

* On the **six pairs with a rise** from the first ten seconds to the
  last ten, B fell from .457 to .307 while shams fell from .449 to
  .286. The residual was **+.009**. A rise within those halves need
  not mean a rise from the preceding 20 s. B and sham earlier rates
  here were .550 and .084. Matching the last 20 s leaves earlier
  history poorly balanced.
* On the same three dates, a **first mark alone so far** gave +.055
  (73 pairs). Restricting that comparison retrospectively to chains
  that never extended gave +.056 (62). These are separate comparisons
  against matched shams. They share windows and need not share animals.
* Applying the common mask to the sham forecast too, with future
  information, gave −.042 and an error reduction of .078. Removing
  masks from the same pairs gave −.092 and .083. Restoring the
  [ambiguous 29 December bearing](../current/male-slow-clicks.md#tdoa-ambiguity-audit-all-16-frozen-and-16-causal-pairs-added-after-review)
  gave 12 pairs, −.021 and .036 with the forecast available at decision
  time. As a post hoc reference, simply carrying B's rate forward on
  the primary pairs gave .346 absolute error.
* Leaving out the dates in table order gives residuals −.133, +.002,
  +.013 and gains .085, .041, .051. Two of three dates had deficits
  (one-sided fair sign tail .50). All three improved (.125). Even
  unanimous signs cannot reach .05. January contributes one shared
  cue. The December 29 estimate depends on one pair.

The adjustment helped six times, hurt three times and tied twice.
For example, on 1 December at 5759.020 s B and the sham each had
13 then 6 detections. B went on to 3 against the sham's 19 in 17.5 s.
At 6929.6045 s the matched histories were both 10 then 9. **B gave 22
against 6** in 17.8585 s even though the directions were only 0.344°
apart across windows. At 3987.8555 and 4016.449 s B also exceeded the
baseline, by 1.239 and .736 clicks/s. Their sham windows overlap.

## Which cases could answer?

Use the [eight spent S09 windows](../../experiments/clang-reversion/plan.md#inputs-and-split)
from Rychen et al., [WhaleSonic, ETH Zurich 2026](../../SOURCES.md#s09-whalesonic),
CC BY 4.0, localized by @meowfield. From 7,668 real events the replay
recovers 534 slow marks and 69 chains reaching two, against 19 chains
after shifting one buoy by 1.37 s. Five of the eight dates had no
matched second mark. All times are relative to the file start.

| Selection | Second | First |
| --- | ---: | ---: |
| Starts | 69 | 340 |
| Ambiguous / edge or emission / no eligible B | 1 / 5 / 49 | 1 / 17 / 191 |
| Starts with B | 14 | 131 |
| Directions before cooldown | 16 | 174 |
| Cooldown / no matching history / zero exposure | 1 / 4 / 0 | 86 / 9 / 0 |
| Scored directions | 11 from 10 starts | 79, including 68 isolated |

All four unmatched second-mark cases occurred early on 1 December
(3729.1305, 3757.102 and two at 3789.988 s). Of 2,341 possible sham
directions, 80 distinct ones served 90 times across both arms. Only
three of eleven second-mark shams were within 6° of their paired B.
The forecast compares local activity, with no assurance of matching
individuals, movement, prey or visibility.

Three or four buoys just determine the fitted location model. The echo
screen and separation of at least 15° cannot guarantee distinct sources.
The underlying detector used whole blocks. The cutoff here applies only
to the event table. Arrival order at a whale is unknown. A missing mark
does not establish silence or the end of hunting. **The three-click
deficit fails its size rule on these examples.** Whether listeners
respond remains open. Test the same horizon on fresh dates with
independent tracks of B before and after the cue, redundant arrival
paths, and measured detector coverage.

## Replay

Python 3.10+ from the root, standard library. The programs read only the
two committed tables named in the plan. No manual decisions or downloads.

```sh
python3 -I experiments/clang-reversion/replay.py
python3 -I experiments/clang-reversion/replay.py | python3 -I experiments/clang-reversion/check.py
```

[Replay](../../experiments/clang-reversion/replay.py) prints every pair,
miss and exclusion by date. Pair rows list arm, date, real and sham
decision seconds and B bearings, four half counts, isolated flag, then
the rates and scores in the header. Deleting later events and inserting
a candidate at the cutoff changed zero of 103 retained assignments
or 90 matched forecasts. After scoring, correcting half-even rounding
of the circular midpoint (round the full bearing instead of its offset)
left the entire original output unchanged.

[Independent recount](../../experiments/clang-reversion/check.py) reads
the printed locators, divides the source windows at all mask endpoints
and checks all 90 sets of counts and frozen scores. It does not reselect
the pairs. Expect **−0.039320** residual, **0.269076 → 0.210281** mean
absolute error and **+0.058794** gain. Independent arithmetic on the
same detections supplies no new encounter.
