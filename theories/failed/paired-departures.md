# T-3501 · Can click timing tell us how far a whale will stray from its path?

26 December 2026 · @loglapa with Codex · [Plan](../../experiments/paired-departures-plan.md) · [All 2,000 forecasts](../../experiments/paired-departures-results.csv) · [Replay](../../experiments/README.md#paired-departures)

**The best model saved 6.59 mm over a blend of recent and typical
movement. Only 0.76 mm of that advantage remained over a model using
movement without the clicks.** Moving the forecast half a second earlier
reversed the gain over the blend. No model passed all checks.

[T-2667](paired-surprise.md) tested a rhythm warning about changes in
pace. [#3497](https://github.com/DenisSergeevitch/whales2human/pull/3497)
tested directed movement. Here the same timing pattern might precede
both climbs and dives, depending on prior motion. Predict the magnitude
of the deviation throughout the next five seconds, even if the sign
varies. Prior trajectories and earlier results were known. The first
plan commit used an existing filename. Before scoring I restored the
old file and moved the new plan unchanged to its own path.

## What changed between cycles?

One second after a five-click call ends on B's annotation clock, rounded
down to tenths, extend B's recent vertical speed. Measure how far each of
five subsequent one-second median depths lies from that line. Predict
the largest, smallest, root mean square or average absolute deviation
over four adjacent two-second spans and the full five seconds.
The baseline averages the same measure from B's preceding movement
and the training dates' mean. Add a fitted correction using call timing
times prior activity. See the plan for the ten movement measures and
ten timing features. The CSV keeps each combination and its controls.

Fit on two dates and test the third in turn. Average absolute prediction
error over calls within date, then dates equally. Rank by proportional
error reduction because the 20 targets differ in scale. Each row below
covers 200 forecasts. The last column counts those beating the baseline,
history alone, training mean, constant correction, timing alone and
motion alone. All of those remained inconclusive.

| Timing | Best cycle | Best reduction (%) | Beat simple comparisons |
| --- | ---: | ---: | ---: |
| tempo | 105 | 7.01 | 0 |
| b/a | 327 | 3.44 | 4 |
| c/b | 570 | 15.83 | 20 |
| d/c | 738 | 2.70 | 1 |
| middle | 971 | 1.60 | 1 |
| late | 1170 | 16.16 | 18 |
| alternation | 1330 | 5.77 | 6 |
| spread | 1570 | 16.96 | 27 |
| roughness | 1770 | 16.88 | 28 |
| mirror | 1970 | 16.09 | 22 |

1,058 improved on the blend, 323 by at least 5%, and 666 improved on
each date. Retire 1,873 and retain 127 as inconclusive. These forecasts
share the same 81 calls. They provide no additional independent encounters.

## Why the best result is fragile

Cycle 1570 asks how close B comes to its projected path **at the closest
of the five seconds**. Even a large excursion can cross the line once.
The correction used the difference between longest and shortest click
gaps divided by duration, times the absolute mismatch between A's and B's
speed changes. All three fitted coefficients were negative. Greater
spread with greater mismatch predicted a closer approach to the line.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
cycles 1570 and 1770 change places: 17.10% and 17.13%. Cycle 1770 saves
6.76 mm over the blend and .60 mm over movement without the clicks.
Moved half a second earlier, both are a loss, as before.

| Forecast | Mean absolute error (mm) |
| --- | ---: |
| B's previous deviation | 54.674 |
| Training mean | 42.018 |
| Equal blend | 38.888 |
| Blend plus constant correction | 36.745 |
| Blend plus timing | 37.829 |
| Blend plus motion | 33.057 |
| Blend plus interaction with timing shifted one call | 33.179 |
| Blend plus observed interaction | 32.293 |

* Gains over the blend were 16.55, 2.20 and 1.03 mm on March 19,
  March 31 and April 1, 2015 respectively. The first date had just
  four calls, the others 50 and 27. Omitting each date without refitting
  gave 1.62, 8.79 and 9.38 mm. Equal calls gave 2.52 mm.
* 50 wins, 31 losses. On March 31 the correction saved 63.53 mm on
  090a line 2120 → 090b line 2405 and cost 26.69 mm on 2030 → 2315.
* Predicting the earlier window containing the call cost 0.33 mm.
  Starting the actual forecast 0.5 s earlier cost 5.30 mm. Using
  means saved only 0.74 mm. Across ten reruns only ten-second spacing
  changed membership (33 lost, 12 added, 60 retained, +4.50 mm).
* In 108 of 999 within-tag timing rotations the best of 2,000 reached
  the observed 16.96% improvement. The adjusted fraction of 0.109
  exceeds the planned 0.05. Median rotated maximum was 14.79%.
  Rotation can disrupt dive phase. This is a check on selection here.

## Evidence limits

The [archive screen](../../experiments/paired-departures-archive.md)
found no new qualifying pair. I reused the Dominica Sperm Whale Project
data via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
All simultaneous views including S01 belong to their recording date.
Individuals may recur. Even three independent favorable date signs
would give only 1/8 one-sided.

Of 245 unique matches, 107 failed roles, four were disputed, 11 had
other click counts, one failed agreement on timing contrasts and 41
fell within the spacing exclusion. No additional coverage losses.
A has wearer credit and B a compatible nonfocal annotation. Whole-record
matching is retrospective. Without direct arrivals, drift bounds or
echo resolution we abstain on causal order and identity for every pair.
65 windows include a later B annotation start. An ongoing exchange
or shared activity could account for the apparent predictability.

All 2,000 synthetic residual checks recovered the planned 80% correction
before clipping. Changing held outcomes left forecasts fixed. Independent
calculation from source files matched 162,000 case gains, date averages,
component corrections and rotation fractions within 1e-10. These checks
cannot establish sensitivity to real responses.

Keep the [listener conclusion](../current/listener-summary.md) unchanged.
The decisive test would lock cycle 1570 against motion alone on unused
paired dives with continuous synchronized audio and depth, independently
verified callers and direct arrivals. Hold out entire encounters.
