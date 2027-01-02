# T-3348 · Does a speedup on one tag warn that the other hunt will end?

**The forecast missed its target.** A recent speedup in the search clicks listed on tag A
reduced the error in predicting B's last click within ten minutes by **0.84%** against a model of both
hunts. The [plan](../../experiments/paired-hunt-pace/plan.md) required **3%**, the threshold used in a
[forecast of the same endpoint from the whale's own gaps](hunt-gap-timing.md).
B's own history alone beat both of those forecasts. A smaller model, tried after scoring, gained
0.86% by adding only the speedup to B's history.

@Waland2 with OpenAI Codex · [#3348](https://github.com/DenisSergeevitch/whales2human/pull/3348) · 26 December 2026 · [Full results](../../experiments/paired-hunt-pace/output.txt) · [Movement and hunting guide](../current/listener-summary.md).

## Looking for an early warning

The [first plan](https://github.com/Waland2/whales2human/blob/6f2f79e4a38f93c02ce28efd58c494bf8156b450/experiments/paired-hunt-pace/plan.md)
and [counting details](https://github.com/Waland2/whales2human/commit/248cce09ab3fecb778cf34f0ee984f0ef2027996) preceded scoring.
The [extra comparisons](https://github.com/Waland2/whales2human/commit/a331e86cca18662e2f2ab445eeddb03fba0be82b)
and [Gulf split](https://github.com/Waland2/whales2human/commit/b3ad278d6fbbd5126ef69be8cf7b112fb32085de)
were recorded after the main results and before their own calculations.

A stop defined by eight minutes between detections can arrive too late to give warning
([T-1229](../current/companion-stop.md), [known stop](known-stop.md)).
Here the last minute of A's intervals **ending 90 seconds before issue** was compared with the minute before it.
Shorter median intervals mean a speedup. The timing control uses the two minutes before those.
Only past intervals were used. A's run could already have ended by B's forecast.
A faster pace during some ascents [motivated the direction](../current/ascent-descent-click-pace.md).
A whale could also change pace as it finds different prey.

At a listed B click near each whole minute of a run we forecast whether the last mark would fall
within ten minutes. A gap of at least 480 seconds starts a new run.
The issuing click could itself be last. This happened **zero** times among the 708 scored moments.
B was at least 200 m deep, near its deepest recorded point so far and up less than 50 m in two minutes.
Each tag needed activity in its own four pace windows. Later clicks were used only for grading and checking follow-up.

The [own forecast](../current/own-clock.md) inspired the predictors for B.
We refitted them on the other blocks, with prior hunt lengths, click pace, time in the run, depth and recent rises.
The rival added A's corresponding history with its pace averaged across windows.
A speedup must help beyond this since shared dive timing can warn of a joint finish by itself.

| Information available | Mean squared probability error | Misses at 0.5, out of 777 |
| --- | ---: | ---: |
| B alone | 0.096694 | 139 |
| Both histories, the rival | 0.108139 | 144 |
| Rival plus A's older speedup | 0.108130 | 144 |
| Rival plus A's recent speedup | **0.107229** | 143 |

Lower error is better. Each block weighs one, divided among B's forecast moments. In the Gulf, two A tags
could qualify at the same moment and split its weight. Misses count each pair separately.
The recent speedup corrected five misses and introduced four. Its largest loss was a false alarm.
At minute 26 of run 4 on sw02_254c, the speedup on sw02_254a run 5 raised the forecast from 33.5% to
53.7%. The run continued past ten minutes. Runs are numbered from one after trimming.

## What each date contributed

All eight dates reuse [T-1229](../current/companion-stop.md) data, including March 31 which supplied too
few stops for its main score. April 29 and March 2, 19 and 31 also overlap
[#3330](https://github.com/DenisSergeevitch/whales2human/pull/3330) by date.
Keep March 31 and April 1 together, leaving seven test blocks.
Each training set excludes every view of its test block.

| Date | B runs | B moments | Pairs | Ends in window, by pair | Gain over rival |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2002-09-11 | 11 | 170 | 239 | 47 | +1.72% |
| 2014-04-29 | 9 | 54 | 54 | 19 | +1.72% |
| 2015-03-02 | 7 | 63 | 63 | 21 | +1.38% |
| 2015-03-19 | 3 | 14 | 14 | 1 | −1.45% |
| 2015-03-31 | 10 | 140 | 140 | 38 | +0.13% |
| 2015-04-01 | 10 | 69 | 69 | 26 | −0.59% |
| 2018-05-20 | 13 | 138 | 138 | 30 | +0.67% |
| 2021-08-03 | 8 | 60 | 60 | 12 | +0.25% |
| Total, weighted gain | 71 | 708 | 777 | 194 | +0.84% |

The 194 positive rows cover 179 moments and 49 distinct listed B run endings. Ten-minute windows overlap.
Starts and endpoints come from the list. No inference assumes that minutes or tags are independent.
The fitted speedup coefficient was positive in seven of seven folds. Five blocks benefited.
The joined March–April block lost 0.14%. The 95% range from resampling blocks was **+0.14% to +1.45%**
with predictions fixed. This omits fitting uncertainty. Refitting without each block in turn gave
+0.48% to +0.81%, including +0.48% without the Gulf and +0.55% without the largest block by B moments.

Of 3,276 possible pair ticks, 208 had no B trigger, 944 failed B history checks, 1,014 failed A history checks,
230 failed the pressure comparison and 42 had matching trains. Short follow-up removed 27 of 409 speedups
and 34 of 429 other rows. We required the list to extend another 18 minutes, without assuming continuous coverage.

## Attempts to break it

| Planned refit | Pairs | Gain over rival |
| --- | ---: | ---: |
| Require B to rise less than 20 m in each of five preceding minutes | 232 | −0.45% |
| Screen possible copies within 65 s instead of 2.5 s | 488 | +1.65% |
| Move A earlier by 60 s in the Gulf and 3 s elsewhere | 788 | −0.24% |
| Move A later by the same amounts | 786 | +0.50% |

The [follow-up checks](../../experiments/paired-hunt-pace/diagnostics.md) were chosen after these scores.
On the 232 stricter movement rows the original fits gained +0.54%. The reversal appeared on refitting.
Adding just A's recent change to B alone lowered error from 0.096694 to 0.095859, while the older change
gave 0.096741. Omitting A's movement leaves a shared ascent as a possible explanation.

Moving A earlier lost 55 nominal rows and added 66. Moving it later lost 63 and added 72.
**Holding membership fixed did not prevent the reversal.** On 675 rows common to all clocks,
refitting at each clock gave +0.91% at the original times, −0.55% earlier and +0.29% later.
We then kept even the models and all other inputs fixed, changing only the recent speedup in the test rows.

| Same forecasts except for A's recent change | Original | A earlier | A later |
| --- | ---: | ---: | ---: |
| Gulf, 166 rows, shift 60 s | +1.86% | −2.09% | +0.23% |
| Six other blocks, 509 rows, shift 3 s | +0.66% | +0.51% | +0.71% |
| Together | +0.91% | −0.05% | +0.60% |

The pooled reversal came from the one-minute Gulf test. The three-second changes elsewhere kept a small gain.
These shifts test sensitivity. They are not measured error bounds.

## What remains uncertain

These are **tag lists**. Pressure readings at least 25 m apart near the cue and a five-click copy screen support
a comparison of different tracks. A single whale can still appear on both, or a third whale on either.
Attachment screens are available only on the older Dominica dates. We omitted 078c and 078d because of the
clock break, used the 091a–b offset measured from clicks and lagged depth by 20 s given the [091a discrepancy](next-click.md).
Some clocks rely on shared sounds. The 90 s buffer leaves at least 30 s under the shifts, before allowing
for unknown propagation or processing. No direct arrival, correct source or listener's hearing was established.
Detection loss can end a train on paper. The small number of reused blocks and possible repeated animals leave
biological response size unresolved.

A new test needs two independently attributed click streams, continuous movement before and after the cue,
measured arrival times and prey conditions on fresh encounters. Hold the forecast clock fixed before observing
the hunts and verify B's actual exit separately.

## Replay

Read `clall.txt` via Related Files in [Tiago A. Marques's 2024 supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd).
Credit the multi-site field and annotation teams including SWSS, DSWP and the Azores teams
([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)). No separate licence identified.
Keep the file and detailed CSV outside the checkout. The [plan](../../experiments/paired-hunt-pace/plan.md#views-and-clocks)
lists every tag, clock and prior source. We reuse Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture)
v2 attachment limits via T-1632 and [S174G](../../SOURCES.md#s174g-gulf-trio) timing via T-996 and T-1229.
No original audio or other sensor file needed.

From the root with Python 3.12 and NumPy 2.5.5, set D to your input directory.

```sh
python -I experiments/paired-hunt-pace/score.py "$D/S429C/clall.txt" "$D/paired-issues.csv"
python -I experiments/paired-hunt-pace/audit.py "$D/S429C/clall.txt" "$D/paired-issues.csv"
```

The [scorer](../../experiments/paired-hunt-pace/score.py) checks the source hash and synthetic cutoff,
then writes every nominal locator, cue, weight, probability, outcome and miss.
The [standard-library audit](../../experiments/paired-hunt-pace/audit.py) reads the source independently for
those locators, checks the two contrasts and outcomes, and reproduces +0.8419% from the probabilities.
It does not refit. A separate Codex reconstruction from the plan using four-interval tree queries and
independent weighted Newton fits agreed on all 777 nominal rows and all four forecasts within 10⁻¹².
This is an arithmetic check on the same data.
