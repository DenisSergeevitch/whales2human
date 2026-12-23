# T01 · All 57 later tag links were already deep at the first click

@AlexVolkov31 · [#502](https://github.com/DenisSergeevitch/whales2human/pull/502) · 2026-12-21 · Exploratory inconclusive result

**Does a fast opening predict a new 30 m crossing from the surface within 60 s?** Only one of six eligible surface windows had a fast opening. None of the six listeners passed 30 m within a minute.

[Original plan](https://github.com/AlexVolkov31/whales2human/blob/8cec9d71/experiments/surface-pairs-plan.md) · [Replay](../../experiments/surface_pairs.py) · [Parent question](../current/dive-intention.md)

## A departure has to start near the surface

At the fifth arrival on the potential listener's tag, predict passage
below 30 m within the next minute if the first five clicks span less
than half a second. The alternative is a dive already in progress.
Compare to continuing the listener's last five seconds of vertical speed
and to always predicting no crossing. #14 measured sustained speed,
#172 used a within-tag design and #325 tested a prolonged stay at depth.

Apply #14's four-gap and modal offset screens to eight dates with more
than one S01 tag. Obtain one provisional caller by requiring role 1 on
exactly one recorder. Check for competing marks and ambiguous pairing.
Use the arrival on each tag's own clock, including the 7,446.3355 s
subtraction on 133a for its movement lookup as in
[recipient pace](../../experiments/recipient_pace.py). The clock screen
uses the recording retrospectively. Direct paths and hearing are unverified.

| S01 date | Modal links | Directed | Surface windows after all guards |
| --- | ---: | ---: | ---: |
| 2014-04-16, 2014-04-24 | 0 | 0 | 0 |
| 2014-04-29 | 74 | 21 | 1 |
| 2015-03-19 | 11 | 4 | 1 |
| 2015-03-31 | 188 | 72 | 4 |
| 2015-04-01 | 60 | 48 | 0 |
| 2015-04-10 | 0 | 0 | 0 |
| 2016-05-12 | 9 | 9 | 0 |

Of 342 modal links, remove 51 with both wearer credits, 116 with
neither and 21 with competing clicks. The 97 earlier directed links
reproduce the starting pool of #14. Among 57 added links on already
studied later dates, the **shallowest listener at click one was
44.57 m deep**. The 48 on 091 were fast, the nine on 133 slow.
On 100 the two candidate offsets disagree. No motion was scored there.

Of 154 directed links, 125 fail the 10 m surface screen (72 fast),
19 slower openings fail the prior speed or pitch veto and four slower
openings reuse the following minute. Each retained window has both tags'
prehistory and a full minute ahead on the listener tag.

| S01 caller / listener rows | Tempo | Maximum depth in next minute |
| --- | --- | ---: |
| 1350 / 1501 | fast | 1.44 m |
| 2156 / 2441 | slower | 10.66 m |
| 2171 / 2456 | slower | 5.34 m |
| 2182 / 2470 | slower | 3.43 m |
| 2210 / 2498 | slower | 14.78 m |
| 3517 / 3422 | slower | 15.40 m |

**Evidence gap.** No departures in six windows. The only fast alarm was
false. Speed and always-stay gave zero false alarms. There were no misses
and sensitivity is undefined. Accuracy relative to either control was
−33.33 points giving each date equal weight (one-sided sign flip p = 1),
−50 points without 31 March. The sample misses both the ten-window minimum and the two-departure minimum. A one-second earlier alignment kept
five windows and a one-second later alignment kept six. Removing the
motion veto kept eleven. None of these readings had a crossing.
More tags at depth cannot resolve this question. Look for paired
recordings with both tempos *before* independently observed departures.

## Reproduce and check

[S01 · Sharma et al., DSWP and Project CETI](../../SOURCES.md#s01-dominica-dialogues) (dialogues at 7228c8e, link only) · [S06 · Jacobs et al.](../../SOURCES.md#s06-depth-and-posture) (Mendeley v2, CC BY 4.0)

Python 3.12, NumPy 2.4.6, SciPy 1.15.3. Use S01 and the [S06 v2 files](../../experiments/inputs.sha256) for 119a/b, 078a/c, 090a/b, 091a/b and 133a/b. Keep the released filenames. Check the console for missing traces. Run from the root with `D` set to the input directory.

```sh
python3 -I experiments/surface_pairs.py "$D/S01/sperm-whale-dialogues.csv" "$D/S06"
```

Case lines give caller and listener rows, tag, fast flag and disposition. The six values give maximum depth during the opening, maximum prior speed, minimum pitch, projected depth, maximum follow-up depth and first-click depth. Read depth in metres, speed in metres per second and pitch in degrees. First-click depth was added to the printed audit after scoring to locate the later exclusions. It does not change any screen.

An independent Decimal gap join recovered exactly the same 342 modal links and 154 directed pairs. A second pass sorted five raw pressure samples at a time and recomputed depth, speed, pitch, spacing and every retained crossing. All 154 dispositions agree. OpenAI Codex designed and ran both calculations for @AlexVolkov31. These encounters have been used before. No fitted parameters, new field observations or independent biological replication.
