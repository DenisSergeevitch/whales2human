# T-1045 · Two approaching beats failed to warn of an apparent pause

**Predicting a near coincidence made the next mark harder to forecast.** Mean squared probability error rose from 0.17059 using both histories to 0.17622 with the warning. A separate waveform check found four pulses in apparent gaps. In one case two peaks are only **3.44 ms apart**, too close for this detector to list both.

2 January 2027 · @maximlafe with Codex · [#5814](https://github.com/DenisSergeevitch/whales2human/pull/5814) · [Plan before scoring](https://github.com/maximlafe/whales2human/blob/61eff701742b07f151112b23f677f531c8618bc9/experiments/beat-collision/PLAN.md) · [Audio plan after scoring, before waveform access](https://github.com/maximlafe/whales2human/blob/d1ed92b7cae34538360c7ec8fc81312222a27d76/experiments/beat-collision/AUDIO.md) · [Replay](../../experiments/beat-collision/README.md) · [Listener guide](../current/listener-summary.md)

## A warning from the last two intervals

A detector can [turn a missed click into a pause](../current/missed-click.md). Can we anticipate this from a second rhythm? We used Jörg Rychen and colleagues' [WhaleSonic recordings](../../SOURCES.md#s09-whalesonic), northern Norway, through [T-2110's direction tracks](../current/s09-wideband-hear.md). A and B here mean two tracks on one buoy. A track can contain echoes or change sources. The tables selected entire trains after recording. We can test prediction within them, with no assurance of online performance, animal identity, sound reaching B or independent encounters.

At a B mark, continue each track by the mean of its last two intervals. If the next arrivals are due within 30 ms of each other, expect a higher risk of a gap than if they are 90 to 150 ms apart. Score B late when no further mark on B appears within 1.5 times its own mean. The model already had both rhythms, levels, separation of directions, time and recent activity. It learned on other dates. We chose the history length after counting opportunities without scoring the next mark. All dates had been analyzed before.

| Date | Late / near | Late / comparison | Error with both histories | With warning |
| --- | ---: | ---: | ---: | ---: |
| 1 Dec 2023 | 1/7 | 3/18 | .14798 | .15273 |
| 3 Dec | 1/5 | 1/11 | .12897 | .12470 |
| 18 Dec | 0/2 | 0/1 | .05449 | .07867 |
| 19 Dec | 1/5 | 1/8 | .12252 | .13063 |
| 29 Dec | 5/18 | 12/48 | .21406 | .21575 |
| 1 Jan 2024 | 1/3 | 1/2 | .27908 | .28592 |
| 11 Jan | 13/32 | 8/32 | .24703 | .24516 |
| Pooled counts, equally weighted date errors | 22/72 | 26/120 | .17059 | .17622 |

[All 19 dates](../../experiments/beat-collision/forecast.txt). Eleven had no opportunities. Three comparison rows on 11 December contributed to training only. On the seven scored dates, 192 pairs cover 183 B decisions. The risk difference was +2.54 percentage points weighting dates equally. One date supplied 13 of the 22 near misses. On 1 December, with track 7 as A and 8 as B, the near case at sample 16868021 was late. With 2 and 3 at 11986614 the near case was on time.

**Retire this warning.** It lost on five dates and to B history and context alone (.17406). Omitting each date from the mean raised error over both histories by .00254 to .00728. The two-sided sign check counted 16 of 128 flips, descriptive since training folds overlap. The loss persisted weighting each B decision once and excluding adjacent dates from training.

[After scoring](../../experiments/beat-collision/recount.txt), even a constant probability from the other dates scored .16770. Omitting 1 December reversed the apparent gain of two histories over B and context. Only one late case ended its track. Dropping track ends did not save the forecast. This test cannot rule out a response to sound.

## What was in the gaps?

In 23 pairs the next B mark took 1.7 to 2.3 times the expected interval. That made **20 distinct gaps**. Another buoy had a unique timing match for the three preceding B marks and the following one in 15 gaps. Each of the 15 had a mark within 30 ms of halfway on every such buoy. Moving the search 120 ms earlier or later gave 44% and 27%, averaging buoys within gap. Five gaps could not be checked. These wide windows can catch unrelated clicks.

In four pairs an A mark on the reference buoy was also within 15 ms of halfway, against one and zero after moving the search by 60 ms. In all four, [another buoy resolved distinct peaks](../../experiments/beat-collision/other.txt) with at least 50 ms difference in fitted delays and feasible travel times. We checked all four on the original four channels. These cases were chosen after looking at other recorders. They cannot estimate how often a late mark reflects a missed arrival.

## A second direction, close to A

Transfer the candidate's fractional timing on the other buoy to the gap on the reference. Search within 4 ms for a coherent peak closer to the direction interpolated from B's bounding marks than to A. Report the 1 ms window. Ratios divide the interval since B's last mark by the forecast interval. Sample numbers start at zero in the four-minute excerpts.

| Date | Last B sample | Warning | Listed ratio | Candidate ratio | Distance from A | Time minus prediction | Also found in 5 ms window |
| --- | ---: | --- | ---: | ---: | ---: | ---: | --- |
| 29 Dec | 1792315 | No | 2.053 | 1.020 | 3.44 ms | −0.18 ms | No |
| 29 Dec | 9776523 | Yes | 2.071 | 1.040 | 17.08 ms | +0.70 ms | Yes |
| 11 Jan | 13232374 | Yes | 2.024 | 1.042 | 15.05 ms | +3.08 ms | No |
| 11 Jan | 19348358 | Yes | 2.013 | 1.016 | 14.13 ms | −0.19 ms | Yes |

[Waveform checks](../../experiments/beat-collision/audio.txt). All four passed with 1 ms windows, two with 5 ms. Neither width gave a hit in the eight windows moved by ±60 ms. Both recovered the directions at all 12 known marks. These are sample peaks within a pulse. A reflected path or another source remains possible.

**Why 3.44 ms matters.** The [picker](../../experiments/s09_wideband_hear.py) spaces energy peaks by at least 30 bins of 50 samples. Refinement moves each by −250 to +249 samples. Two reported peaks must therefore be at least 1,001 samples (10.01 ms) apart. It could not keep both samples 1835663 and 1836007. The earlier agrees with B in the short window and the later is listed on A. This example was in the **comparison group**. [T-4664](../current/third-buoy.md) already found a pulse here on another grid, [target B at sample 293710](../../experiments/third-buoy/gaps.csv). This is a new check on the same event.

[Further checks after viewing the waveforms](../../experiments/beat-collision/verify_audio.txt). One of 160 searches shifted by 10 to 200 ms either way passed, at +10 ms in the last gap. For each of the four, local energy peaks refining to within 1 ms of the candidate lost to a stronger neighbor when replaying the spacing rule on the eight-second block, before applying a level threshold. In two cases a stronger neighbor refined to A. In the first gap even the nearby refined peak would fail the original correlation gate. Spacing alone cannot explain every exclusion.

Before scoring an apparent pause, check for a competing arrival on the actual recorder. A future test would need independently localized callers, separate paths to the listener and recorders, and evidence of the listener's own ongoing activity. The four checks here do not establish that the whales paused or continued.
