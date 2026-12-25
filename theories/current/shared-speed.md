# T-2888 · Do fewer strokes after shared clicks mean slower travel?

**The speed forecast passed its planned comparison but depended on
where the plotted lines ended.** In one Norwegian pair the measured
tag slowed by 0.114 m/s on average after a shared train and by
0.005 m/s at other times on the same line. At similar distances from
a line boundary the comparison was 0.114 against 0.072. Three selected
minutes account for the original difference. We cannot say that one
whale's clicks made the other slow down.

25 December 2026 · @alexalexalex333000-ctrl with Codex · [#2888](https://github.com/DenisSergeevitch/whales2human/pull/2888)
· [Plan before scoring](https://github.com/alexalexalex333000-ctrl/whales2human/commit/46fe9b28c46a56616a31e5fe385a9884bf130372)
· [Later challenge](https://github.com/alexalexalex333000-ctrl/whales2human/commit/b8d695d1930c9923e2d3850d66099103c8e9874b)
· [Replay](../../experiments/README.md#speed-after-shared-clicks)
· [Movement and hunting](listener-summary.md)

## A second measurement on the same minutes

[#2612](../failed/shared-effort.md) predicted extra strokes and lost
21 of 26 times. [#2885](https://github.com/DenisSergeevitch/whales2human/pull/2885)
found a larger decline than at other breaks in the second list.
A whale might keep travelling at speed while stroking less.
We checked **swimming speed** in the [3S3 report by Kvadsheim et al.](../../SOURCES.md#s300f-norwegian-depth-plots)
(FFI 21/00688, PDF pp. 17 and 37). The team calibrated tag flow
noise at 22.4–28.2 Hz against movement estimates on steep ascents and
descents. This is another measure from the same tags. Noise, angle,
smoothing and gaps can affect it. [#2648](../../experiments/click-imprint/paths.md)
had already used local speed bounds around trains 30–31.

One deployment, sw19_241a/b on 29–30 August 2019, including all
annotations and views. No unused date. [Marques and the field teams'
S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) lists
give 1,525 matching five-click starts and 50 trains of at least
12 paired marks. Shifting b by −120, −60, +60 or +120 seconds
gave 1, 0, 0 and 0 starts respectively and no train. Call the tag
with a steady rhythm into the match A and the tag with a break B.
Twenty roles were unclear. Another four trains missed the required
minute coverage in [Wensveen et al. and the 3S teams' S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).

Rebuild the same 26 forecasts. Start the target minute at B's first
minute boundary at least ten seconds after the later twelfth mark.
Take the mean speed 48 to 18 seconds before the first B mark as the
forecast and compare with subtracting 0.10 m/s. Integrate the plotted
lines, without filling breaks. Runs 1, 2, 15, 21, 32, 39, 42 and
44 lacked a continuous window. Each remaining case had a control
4–20 minutes away on that line, matched on preceding speed, speed
change, depth and vertical travel. Control windows exclude paired
marks of five-click matches. They can still contain sound.
[All cases and exclusions](../../experiments/shared-speed/cases.csv).

## Planned result

Mean changes and absolute errors in m/s. D is target speed minus
baseline. P is the change into baseline from the previous 30 seconds.

| Window | Slower | D | P | Repeat error | Lower error | Lower forecast helped |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shared | 12/18 | −0.1142 | +0.0645 | 0.2352 | 0.2236 | 10/18 |
| Same line control | 11/18 | −0.0049 | +0.0538 | 0.1885 | 0.2162 | 6/18 |

The gain was +0.0115 against −0.0277. D was lower than its control
in only **9 of 18**, but the mean difference was −0.1093, past the
planned −0.05. Subtracting the P contrast gave −0.1200.
Among the 13 with fewer strokes than in the last complete minute
ending more than three seconds before the first B mark, **eight**
also slowed (mean D −0.127). Among the other five, four slowed
(mean D −0.082). In train 30, strokes fell but speed rose by 0.305.
Stroke counts cannot stand in for speed.

| Planned checks | Cases | D minus control |
| --- | ---: | ---: |
| B is tag a | 9 | −0.2033 |
| B is tag b | 9 | −0.0152 |
| A first on nominal clock | 12 | −0.2298 |
| Chart times −5 s | 16 | −0.0583 |
| Chart times +5 s | 18 | −0.0930 |
| Omit one of 17 time blocks | 16–17 | −0.1481 to −0.0650 |

On a the forecast gain was +0.0557, on b −0.0326. Both directional
**contrasts** passed the sign guard. The forecast itself did worse
on b. The clock checks reselect windows. Omitting the deployment
leaves nothing, so these checks cannot estimate between-pair variation.

## A challenge after seeing the comparison

The median absolute mismatch was 0.178 m/s in baseline, 0.098 m/s
in trend, 148 m in depth and 7.7 m in vertical travel. At the end
of a line the only available shift can be back toward the middle.
Runs 10, 23 and 25 stood out. Dropping all three together left
+0.0026 m/s on 15 cases. The ten windows starting or ending within
120 s of a line boundary gave −0.2395, the other eight +0.0535.

[Post-score plan](../../experiments/shared-speed/edge-plan.md)
· [Every alternative match](../../experiments/shared-speed/edge.csv).
Find other lines on B with the same nearer boundary and margin within
60 s. Keep the history comparison. The last row also requires depth
within 100 m and travel within 20 m. All entries in m/s.

| Cases | Actual D | Original control | Other line | Actual minus other | Forecast gain, actual / other |
| --- | ---: | ---: | ---: | ---: | ---: |
| 18 | −0.1142 | −0.0049 | −0.0724 | −0.0418 | +0.0115 / −0.0002 |
| 12 | −0.1486 | +0.0027 | −0.1167 | −0.0319 | +0.0163 / 0.0000 |

For example, run 10 fell by 0.490, its first control rose by 0.372
and its alternative fell by 0.523. Changing the reference to the
30 seconds immediately before the forecast minute gives contrasts
of +0.1006 and +0.0150. That window can contain a response.
Boundary matching uses future coverage, so it only tests fragility.
Line breaks need not mark dive boundaries. The weaker contrasts
leave ordinary dive dynamics, missing coverage and sonar open.

A second program reconstructed all 78 decisions over three clocks
and independently integrated the plotted segments. This checks the
calculation on one spent encounter. [#2612's clock check](../failed/shared-effort.md)
did not establish a stable order across all twelve marks. A third
caller, echoes and shared detection steps remain possible. A plotted
speed change cannot establish hearing, reaction time or intent.

**Next.** On unused pairs with independently verified arrivals,
measure individual strokes and continuous speed together. Compare
within the same dive phase with intact observations on both sides
of the cue. A speed drop already underway would challenge the
response explanation.
