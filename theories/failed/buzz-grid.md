# T-300 · Did the mark pick out the turns?

**We could reproduce the apparent advantage in May without using
a single buzz.** A movement forecast often underestimated how likely
the calf was to reverse. Raising the odds at every decision beat
raising them only after a mark in 25 comparisons. In the other
five every decision carried a mark and the forecasts were identical.

The Gulf went the other way. Adding a mark to movement history
**increased** prediction error there in all 30 comparisons. Without
May, none of the 30 improved the average across dates. This challenges
one forecast using marks on plots. We still lack verified arrivals
from identified callers. Whether another whale responds to a feeding
buzz remains open.

[PR #300](https://github.com/DenisSergeevitch/whales2human/pull/300)
· @lazarevtill with OpenAI Codex · 20–21 December 2026 UTC
· [Plan](../../experiments/buzz-grid-plan.md)
· [Replay](../../experiments/README.md#thirty-tests-of-reversals)
· [Search and credits](../../SOURCES.md#s300g-search-for-paired-recordings)

## How much evidence is there?

These are exploratory checks on **three previously examined dates**.
The [earlier forecast](buzz-braking.md) improved the average score
but made two choices worse. Could more of the whale's movement
history explain that result? We set three times to forecast, five
ways to use the available movement and two lags before scoring.
We made no selection using the scores.

- At time t, B was at least 100 m deep and still climbing or diving.
  We required 20 m or more in the same direction in each of the last
  two minutes and in the minute ending at t−180 s. In the final
  15 s of the last and pre-cue minutes, B had to make at least 3 m
  progress and end within 2 m of its furthest point. This can admit
  a turn that has just started. A reversal ends the next minute
  at least 10 m back from its extreme in the old direction, with
  at least 3 m back in the last 15 s. We used every pressure sample.
- **Quarter** fires when the final 15 s share of a minute's progress
  crosses below a quarter. **Minute** fires when the last minute's
  progress first falls below the preceding minute's. **Travel**
  requires no slowdown. Wait 60 s per recipient between forecasts.
- **Pace** compares depth, signed travel and slowing. **Shape** uses
  the four parts of the last minute. **Dive** also uses time below
  the 100 m boundary and distance from the deepest point so far.
  **Trend** compares successive changes in 15 s progress. **Companion**
  adds the other tags' earlier mean depth and progress to Dive.
  April has no aligned companion for that test. Compare to at most
  ten same-direction alarms on other dates. Hold out all tags on
  the test date. [Distances and guards](../../experiments/buzz-grid-plan.md)
  stayed fixed.
- Multiply the predicted odds by 1.5 for a mark on exactly one
  other stream in [t−180,t−120) or [t−120,t−60) seconds. A blank
  keeps the forecast unchanged. It cannot establish silence.
  Exclude two marked companions or no eligible reference alarm.
  The Gulf marks are provisional creaks with coarse timing. April
  has recorded adult buzzes of uncertain origin. May has adult tag
  marks without arrival times on the calf. The Gulf alignment and
  [May clock correction](buzz-origins.md) remain assumptions.

The 3,694 rows with repeats include 3,323 scored predictions but
only **372 distinct scored recipient times**. Of 26 distinct turning
windows, 17 are Gulf, one April and eight May. Fourteen had one marked
companion under at least one lag. Even different starts can reuse the
same turn. Gulf middle at 51369 and 51372 s reaches the same extreme
at 51375 s. May at 11935 and 11959 s reaches the same extreme at
11971 s. Overlapping windows, visits to the same depth and repeated
turns on a dive preclude treating these as independent trials.

## Who entered the comparison?

Each cell gives **scored / marked / turns / marked turns**. The first
four movement models have identical coverage. Companion loses Gulf
alarms without same-direction May donors. The earlier lag is first
in each pair of rows.

| Clock | Passes | Gulf | April | May |
| --- | --- | --- | --- | --- |
| Quarter | 1, 3, 5, 7 | 69 / 17 / 2 / 1 | 22 / 1 / 0 / 0 | 6 / 4 / 3 / 2 |
| Quarter | 2, 4, 6, 8 | 69 / 10 / 2 / 1 | 22 / 0 / 0 / 0 | 6 / 2 / 3 / 1 |
| Quarter | 9 | 47 / 10 / 2 / 1 | — | 6 / 4 / 3 / 2 |
| Quarter | 10 | 46 / 7 / 2 / 1 | — | 6 / 2 / 3 / 1 |
| Minute | 11, 13, 15, 17 | 47 / 11 / 4 / 2 | 12 / 1 / 1 / 0 | 2 / 0 / 1 / 0 |
| Minute | 12, 14, 16, 18 | 45 / 7 / 5 / 0 | 12 / 0 / 1 / 0 | 2 / 2 / 1 / 1 |
| Minute | 19 | 26 / 3 / 2 / 0 | — | 2 / 0 / 1 / 0 |
| Minute | 20 | 25 / 5 / 3 / 0 | — | 2 / 2 / 1 / 1 |
| Travel | 21, 23, 25, 27 | 159 / 33 / 8 / 3 | 39 / 1 / 0 / 0 | 12 / 5 / 4 / 2 |
| Travel | 22, 24, 26, 28 | 158 / 30 / 9 / 1 | 39 / 0 / 0 / 0 | 12 / 6 / 4 / 2 |
| Travel | 29 | 104 / 17 / 5 / 1 | — | 12 / 5 / 4 / 2 |
| Travel | 30 | 103 / 17 / 5 / 0 | — | 12 / 6 / 4 / 2 |

Quarter, Minute and Travel yielded 73, 50 and 168 Gulf alarms,
22, 12 and 39 April alarms and 6, 2 and 12 May alarms. Gulf double
marks removed 4/4, 3/5 and 9/10 respectively for the two lags.
Companion lacked donors for 25, 23 and 61 Gulf alarms, overlapping
some double marks. The replay prints the screens from every tick
and all exclusions, marked decisions and missed turns.

## All thirty comparisons

Mean squared probability error gives each date equal weight. Lower
is better. G, A and M give error **saved** on each date, so negative
means worse. Lag is seconds to the start of the prior minute of
marks. The last column records the public catalog and number of hits
for the [corresponding query](../../experiments/buzz_inventory.py).
Z denotes Zenodo, D DataCite and O OpenAlex. Each query is a separate
search for new evidence. No hit was added to the scores.

| Pass | Movement | Lag | Motion | With mark | G | A | M | Verdict | Search |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| 1 | Pace | 180 | 0.148490 | 0.139654 | -0.00491 | -0.00034 | +0.03176 | inconclusive | Z 1 |
| 2 | Pace | 120 | 0.148013 | 0.145333 | -0.00169 | +0.00000 | +0.00974 | inconclusive | D 0 |
| 3 | Shape | 180 | 0.133984 | 0.125033 | -0.00367 | -0.00034 | +0.03086 | inconclusive | D 2 |
| 4 | Shape | 120 | 0.133742 | 0.131897 | -0.00120 | +0.00000 | +0.00673 | inconclusive | Z 3 |
| 5 | Dive | 180 | 0.134124 | 0.124172 | -0.00367 | -0.00034 | +0.03386 | inconclusive | Z 3 |
| 6 | Dive | 120 | 0.133882 | 0.132236 | -0.00180 | +0.00000 | +0.00673 | inconclusive | D 22 |
| 7 | Trend | 180 | 0.167006 | 0.162438 | -0.00543 | -0.00034 | +0.01947 | inconclusive | D 20 |
| 8 | Trend | 120 | 0.166428 | 0.163747 | -0.00169 | +0.00000 | +0.00974 | inconclusive | Z 5 |
| 9 | Companion | 180 | 0.315972 | 0.311170 | -0.01915 | — | +0.02875 | inconclusive | D 22 |
| 10 | Companion | 120 | 0.315972 | 0.318801 | -0.01239 | — | +0.00673 | too sparse | O 2 |
| 11 | Pace | 180 | 0.189112 | 0.190475 | -0.00347 | -0.00062 | +0.00000 | too sparse | Z 9 |
| 12 | Pace | 120 | 0.191728 | 0.182109 | -0.00977 | +0.00000 | +0.03863 | too sparse | D 10 |
| 13 | Shape | 180 | 0.194706 | 0.196070 | -0.00347 | -0.00062 | +0.00000 | too sparse | Z 0 |
| 14 | Shape | 120 | 0.197323 | 0.191559 | -0.00977 | +0.00000 | +0.02706 | too sparse | D 7 |
| 15 | Dive | 180 | 0.188340 | 0.189704 | -0.00347 | -0.00062 | +0.00000 | too sparse | O 0 |
| 16 | Dive | 120 | 0.190957 | 0.181338 | -0.00977 | +0.00000 | +0.03863 | too sparse | O 52 |
| 17 | Trend | 180 | 0.199528 | 0.200892 | -0.00347 | -0.00062 | +0.00000 | too sparse | O 1 |
| 18 | Trend | 120 | 0.202145 | 0.196382 | -0.00977 | +0.00000 | +0.02706 | too sparse | O 0 |
| 19 | Companion | 180 | 0.342014 | 0.348360 | -0.01269 | — | +0.00000 | too sparse | O 0 |
| 20 | Companion | 120 | 0.342014 | 0.342914 | -0.02200 | — | +0.02020 | too sparse | O 1 |
| 21 | Pace | 180 | 0.115282 | 0.113186 | -0.00113 | -0.00019 | +0.00761 | inconclusive | D 3 |
| 22 | Pace | 120 | 0.117142 | 0.115443 | -0.00190 | +0.00000 | +0.00699 | inconclusive | D 0 |
| 23 | Shape | 180 | 0.115060 | 0.112914 | -0.00098 | -0.00019 | +0.00761 | inconclusive | D 29 |
| 24 | Shape | 120 | 0.116730 | 0.115156 | -0.00227 | +0.00000 | +0.00699 | inconclusive | D 11 |
| 25 | Dive | 180 | 0.114682 | 0.112075 | -0.00110 | -0.00019 | +0.00912 | inconclusive | Z 1 |
| 26 | Dive | 120 | 0.116588 | 0.114927 | -0.00201 | +0.00000 | +0.00699 | inconclusive | D 13 |
| 27 | Trend | 180 | 0.115209 | 0.113151 | -0.00125 | -0.00019 | +0.00761 | inconclusive | D 14 |
| 28 | Trend | 120 | 0.117147 | 0.115497 | -0.00204 | +0.00000 | +0.00699 | inconclusive | Z 6 |
| 29 | Companion | 180 | 0.223157 | 0.224988 | -0.01278 | — | +0.00912 | failed | O 1 |
| 30 | Companion | 120 | 0.223158 | 0.226338 | -0.01486 | — | +0.00849 | too sparse | O 0 |

## Why the apparent gains did not hold up

**How large and how stable?** Twenty-one averages improved. The
largest saving was .009952 in pass 5, below .01 even though it
rounds to .010. More importantly, omitting May gave losses of
.000588 to .022000 across the 30 passes. Removing one Gulf recipient
at a time left a loss in all three omissions for 24 passes. Removing
middle in pass 4 or lower in 11, 13, 15 and 17 gave small gains.
Removing lower in 19 left a tie. Donor predictions stayed fixed.
With three dates these checks convey more than a confidence interval
that treats alarms as independent.

**What defeated pass 29?** It met the minimum of ten marked decisions
and marked turns from at least two recipients on two dates. With
companion movement included and no crossing required, the mark
caught one of five Gulf turns in 104 predictions and two of four
May turns in 12. Only one of the 17 marked Gulf decisions turned.
On the upper Gulf track at 42729 and 42969 s the same increase from
.417 to .517 produced one false alarm and one hit. At 53979 s an
unmarked reversal kept .417. The Gulf loss of .012778 outweighed
May's .009116 saving. Equal-date error rose from .223157 to .224988.
Retire this adjustment. Seventeen other supported passes were
inconclusive. The twelve sparse ones also remain inconclusive.

**Would any increase have worked?** In pass 5 the May error fell
from .337963 to .304100 with the mark. Increasing the odds everywhere
by the same factor gave .297366. At 4987 s a turn stayed at .083.
A non-turn at 11851 s rose from .167 to .231. Another non-turn at
16173 s broke a tie with the missed turn in the wrong direction.
Correctly ordered May turn versus non-turn pairs fell from 6.5/9
to 6/9, counting a tie as half. The universal increase preserves
the order. It lost to the mark in every Gulf comparison and on
all 24 April scores. It diagnoses underprediction in May and would
be a poor general rule.

**Can we rescue the timing?** Compare only turns against non-turns
on the same recipient travelling the same way. In the Gulf, rankings
improved in 17 passes, tied in one and worsened in 12. At ≥300 s
separation the counts were 16, two and 12. In May they were 13, 14
and three at either separation. April had only eight estimable
rankings, all ties between rules. Compare passes 21 and 22. Moving
the mark window a minute closer changed a Gulf gain of 7.5 correctly
ordered pairs out of 221 into a loss of eight out of 218. The two
windows exclude different double marks.

- Rotate the mark streams jointly. Only passes 2, 4, 6, 8 and 10
  beat 95% of the 269 Gulf displacements, despite all losing to
  motion alone. No pass met this condition in April or May. Even
  in pass 5, 54/269 Gulf, 236/279 April and 16/232 May shifts
  matched or beat the saving. These are timing controls, not
  independent draws.
- Use impossible marks in the minute **after** the response ends,
  dropping uncovered or ambiguous decisions from both scores.
  Real timing beat future timing in 18/30 Gulf and 20/30 May
  comparisons. In pass 12, the two eligible May alarms saved
  .038626 with earlier marks and .051364 with future marks.
  April had 12 ties and 12 losses. The future comparison uses
  nominal plot coverage. It cannot establish continuous audio.
- Omit May alarms within 300 s of the four previously studied
  times. Quarter leaves one, Minute none and Travel two per pass.
  **No marked turn survives.** The few remaining forecasts tie or
  lose to motion. This is a diagnostic for reuse, too sparse to
  estimate a separate effect.

## What would change the answer?

The seven [same-day tag leads](../../SOURCES.md#s300g-search-for-paired-recordings)
need actual overlap and both acoustic streams. A depth sensor
alone cannot determine when a feeding buzz reached a companion.
On a new date, first align clocks and match the same train pulse
by pulse, excluding competing callers and echoes. Check pressure
continuity and control audio before scoring. Hold all tags together
and run the [original comparison](../../experiments/buzz-slowing-plan.md)
once. Keep a uniform odds increase as a diagnostic. Even a verified
arrival could coincide with shared prey or a change in dive phase.
