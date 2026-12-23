# T-1712 · Does irregular clicking warn of a change in vertical course?

**Inconclusive.** We could compare only five pairs of moments in five
different stretches of deep clicking. In May the second tag strayed
1.10 m farther from its projected course after the more irregular train.
In August it stayed 0.37 m closer. The differences **before** those
trains were larger on both dates. And although we could align two pairs
of audio clips, we could verify none of the forecast arrivals.

@loglapa with OpenAI Codex · [#1712](https://github.com/DenisSergeevitch/whales2human/pull/1712)
· [frozen plan](../../experiments/course-error/plan.md)
· [first commit](https://github.com/loglapa/whales2human/commit/2ee582a599aba463605ced861b973dec7d85d8cd)
· [replay](../../experiments/README.md#t-1712-vertical-course)

[Earlier work](../failed/depth-direction.md) tested whether the second
animal moved toward a particular depth. An erratic chase might instead
predict a turn in **either** direction. [Click brake](../failed/click-brake.md) tested curvature within
the future segment. Here a sudden speed change followed by steady
travel can yield a large error even with zero subsequent curvature.
At each minute we used ten
intervals ending at least three seconds earlier on A and projected
B's last 20 seconds of vertical travel forward another 20 seconds.
We compared absolute errors after more and less uneven intervals,
matching within B's clicking run on both depths, movements and click
rates and B's own irregularity. The rule for forming pairs uses the
whole run. Only the forecasts themselves could be issued in real time
on the assumed clock. Removing future marks preserved the train and
depth inputs at all 329 eligible moments.

## Two previously studied dates

[Marques and field teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
Numbers below are local first to last listed seconds, rounded, before
clock correction. Both views on each date form one exploratory group.

| Tag | Rows | Listed span (s) | Prior use |
| --- | ---: | --- | --- |
| sw18_140a | 73,166 | 478–32,921 | [Companion stops](companion-stop.md), same date as May clips |
| sw18_140b | 64,724 | 4,230–40,410 | same |
| sw21_215a | 55,700 | 7,867–56,223 | [Companion stops](companion-stop.md), [paired records](paired-records.md) |
| sw21_215b | 28,300 | 2,925–33,117 | same |

| Date | Grid | Train unavailable or outside rule | Possible copy | Depth screen | Eligible | Unpaired | Complete pairs | Mean error high / low | Difference / earlier difference (m) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 20 May 2018, Dominica | 1144 | 869 | 6 | 55 | 214 | 208 | 3 | 9.33 / 8.23 | +1.10 / +2.57 |
| 3 August 2021, Azores | 1310 | 1136 | 0 | 59 | 115 | 111 | 2 | 1.97 / 2.34 | −0.37 / +4.44 |

No primary loss to follow-up. Neither date reached five pairs.
Leaving out either date gives opposite signs. The earlier error uses
the displacements from 60 to 40 and 40 to 20 seconds before issue.
Matching on later motion could itself affect this comparison.
The two dates cannot establish a population effect.

| B and run (gap over 300 s starts another) | High / low issue, a-clock seconds | High / low error (m) | Earlier difference (m) |
| --- | --- | --- | ---: |
| 140a 4 | 13980 / 13800 | 4.18 / 20.69 | +1.35 |
| 140a 6 | 20700 / 20940 | 11.32 / 0.62 | −3.50 |
| 140a 9 | 31140 / 30840 | 12.49 / 3.38 | +9.84 |
| 215b 2 | 20040 / 20160 | 3.38 / 4.30 | +7.51 |
| 215b 7 | 42120 / 42180 | 0.56 / 0.37 | +1.37 |

The first May pair alone reverses the expected ordering by 16.51 m.
Each run is a dive proxy. Gaps may be missing detections. Neither
continuous attachment nor a surfacing between runs is established.
Depth sampled at clicks can make error depend on click timing.

| Rematch | May difference (pairs) | August difference (pairs) |
| --- | ---: | ---: |
| b clock −2 s | −10.00 (4) | +0.05 (2) |
| b clock +2 s | −1.01 (4) | −2.44 (1) |
| A history 120 s older | −3.50 (7) | −0.64 (1) |

Clock changes can reverse both signs by changing which marks and
pairs qualify. Only the older-history check lost pairs to missing
follow-up (May one high and one low, August one high). A separate
streaming pass from the source at the ten listed issues reproduced
both contrasts and both earlier contrasts within 0.00001 m.

## Can the recordings identify the forecast clicks?

We searched the paired [S04](../../SOURCES.md#s04-may-recordings)
waveforms from Gubnitsky, Mevorach, Gero, Gruber, Diamant and the
DSWP team, following [#749](../../experiments/two-tag-labels-plan.md)
and [#404](https://github.com/DenisSergeevitch/whales2human/pull/404).
A ledger, open PR and public archive search for the paired deployment
names found no continuous synchronized raw release for this test.
The following May excerpts share the recording date. No Azores
waveform was available to check the other four decisions.

| Clip | Local seconds from zero | Candidate peaks | Samples at clipping screen | May trains fitting alone out of six |
| --- | ---: | ---: | ---: | ---: |
| a15 | 169.061 | 7139 | 36 | 5 |
| b19 | 224.088 | 10968 | 12 | 2 |
| a16 | 142.541 | 3084 | 38 | 0 |
| b21 | 121.547 | 2144 | 12 | 0 |

**Zero of six** 11-mark trains fit both views of either pair at
the prior lag or the one-second decoy. Single peaks often fit by chance.
At +1.19 s and +2.19 s, 6610 and 6216 a15 peaks had a b19 candidate
within 100 ms. At −18.28 s and −17.28 s the counts were 2319 and
1546 for a16/b21. Those wide windows allow many competing arrivals.

After scoring, we checked the overlap itself without changing any
forecast or match. Take absolute first differences, maximum per full
60 samples, divide by the file median absolute first difference,
apply log(1+x), centre and scale each series to unit Euclidean norm.
Maximize their zero-padded cross-correlation within 100 ms of the
published b minus a lag and at centres one second either side.

| Pair | Peak lag | Correlation | Earlier / later decoy maximum |
| --- | ---: | ---: | ---: |
| a15/b19 | +1.191 s | .485 | .187 / .194 |
| a16/b21 | −18.275 s | .717 | .024 / −.009 |

### Could the peak screen recover known sequences?

As a second **post hoc** check, we compared first-sheet annotations
from the same four clips. We kept rows with at least four strictly
increasing marks from column E onward and a matching count in A.
Across files we linked equal counts with starts within 100 ms of the
published lag and corresponding gaps within 2 ms. Using the a-side
intervals on both waveforms, we required a retained peak within 2 ms
of each file's annotated start and every subsequent peak within 2 ms
of its predicted time from that first peak. Then we moved the b-side
start window one second later.

| Clips | Linked rows | Clicks | Recovered on both | With b shifted |
| --- | ---: | ---: | ---: | ---: |
| a15/b19 | 9 | 5–8 | 8 | 0 |
| a16/b21 | 13 | 4–5 | 13 | 1 |

The detector recovered 21 of 22 short, already aligned sequences.
This check uses known start times and shorter calls. It cannot estimate
sensitivity for an unanchored 11-click train or show that the forecast
events fell inside the clips.

The common signal supports clip alignment. It gives no absolute origin
on the depth clock. First differences use the later sample at 60 kHz.
Neither drift nor propagation time is bounded here. Echoes, masking,
saturation, bin competition and extra whales could hide or duplicate
marks. A and B are lists. No independent wearer assignment or direct
path survives for these decisions. All ten abstain on caller, arrival
order and hearing. Shared prey or a turn already underway remains viable.

**Next test.** Obtain continuous dual-tag recordings with calibrated
drift, attachment evidence and pressure through click gaps across new
dives. Blindly mark direct paths and alternate peaks before testing
whether the extra error begins only after the latest plausible arrival.
Keep both dates spent. More thresholds on these clips cannot supply
the missing clock.
