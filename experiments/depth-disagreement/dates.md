# T-1692 · Every date in the parent forecast tables

[Result](../../theories/failed/depth-disagreement.md) · [Replay](README.md)
· [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)

Rows and files on the left count all exported forecasts and recordings.
The rest use only opposite sides. Up and down tell which side of B held
the current neighbours. A win is lower squared error than the older
correction. Toward counts B's observed rate pointing toward the current
neighbours. Already counts B's last rate pointing that way before the
forecast. Gains are rival error minus current error in (m/s)².
A dash indicates no comparison on that date.

| UTC start date | Site | Rows | Files | Files used | Opposite | Up | Down | Wins | Misses | Toward | Already | vs older | vs history |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2020-08-17 | SAV | 11 | 2 | 1 | 1 | 1 | 0 | 1 | 0 | 1 | 1 | +0.0656293 | +0.0322587 |
| 2020-08-08 | CHB | 1 | 1 | 0 | 0 | — | — | — | — | — | — | — | — |
| 2020-07-06 | BLE | 147 | 20 | 11 | 39 | 27 | 12 | 31 | 8 | 30 | 28 | +0.0103147 | +0.0049256 |
| 2020-07-04 | BLE | 32 | 3 | 2 | 6 | 4 | 2 | 5 | 1 | 4 | 4 | +0.0052739 | +0.0026250 |
| 2020-07-03 | BLE | 30 | 5 | 2 | 6 | 0 | 6 | 1 | 5 | 2 | 4 | -0.0132650 | -0.0071550 |
| 2020-06-26 | BLE | 155 | 18 | 11 | 30 | 11 | 19 | 13 | 17 | 16 | 21 | -0.0047383 | -0.0025099 |
| 2020-06-21 | BLE | 11 | 2 | 1 | 2 | 2 | 0 | 0 | 2 | 1 | 2 | -0.0004045 | -0.0002031 |
| 2020-06-15 | BLE | 83 | 15 | 9 | 27 | 6 | 21 | 18 | 9 | 19 | 16 | +0.0116781 | +0.0056024 |
| 2020-06-12 | BLE | 13 | 3 | 2 | 6 | 0 | 6 | 4 | 2 | 5 | 5 | +0.0234679 | +0.0115495 |
| 2020-06-09 | BLE | 68 | 12 | 7 | 16 | 3 | 13 | 8 | 8 | 9 | 10 | +0.0048407 | +0.0023863 |
| 2020-06-08 | BLE | 35 | 6 | 3 | 11 | 7 | 4 | 8 | 3 | 6 | 2 | +0.0089549 | +0.0044054 |
| 2020-06-07 | BLE | 17 | 3 | 0 | 0 | — | — | — | — | — | — | — | — |
| 2020-05-03 | BLE | 15 | 6 | 5 | 8 | 4 | 4 | 3 | 5 | 4 | 5 | +0.0087213 | +0.0041181 |
| 2020-04-15 | BLE | 5 | 1 | 1 | 1 | 0 | 1 | 1 | 0 | 1 | 1 | +0.0217651 | +0.0106521 |
| 2020-04-05 | BLE | 1 | 1 | 0 | 0 | — | — | — | — | — | — | — | — |
| 2020-03-17 | BLE | 5 | 2 | 1 | 2 | 0 | 2 | 2 | 0 | 2 | 2 | +0.0208989 | +0.0103254 |
| 2018-10-08 | BLE | 3 | 1 | 1 | 1 | 1 | 0 | 0 | 1 | 0 | 0 | -0.1066838 | -0.0547132 |
| 2018-10-06 | BLE | 67 | 3 | 3 | 24 | 0 | 24 | 10 | 14 | 4 | 11 | -0.0137346 | -0.0070133 |
| 2018-10-04 | BLE | 42 | 5 | 2 | 11 | 0 | 11 | 8 | 3 | 8 | 6 | +0.0056532 | +0.0026374 |
| 2018-09-12 | BLE | 1 | 1 | 0 | 0 | — | — | — | — | — | — | — | — |
| 2018-09-11 | BLE | 162 | 9 | 7 | 35 | 8 | 27 | 19 | 16 | 20 | 17 | +0.0004042 | +0.0000333 |
| 2018-09-10 | BLE | 369 | 22 | 13 | 63 | 1 | 62 | 25 | 38 | 24 | 35 | -0.0011888 | -0.0006764 |
| 2018-09-09 | BLE | 1 | 1 | 0 | 0 | — | — | — | — | — | — | — | — |
| 2018-07-14 | BLE | 21 | 1 | 1 | 3 | 0 | 3 | 0 | 3 | 2 | 3 | -0.0016167 | -0.0008420 |
| 2018-07-10 | BLE | 11 | 3 | 2 | 3 | 0 | 3 | 2 | 1 | 3 | 2 | +0.0016773 | +0.0007424 |
| 2018-04-30 | BLE | 5 | 3 | 2 | 2 | 1 | 1 | 0 | 2 | 0 | 1 | -0.0336568 | -0.0176887 |
| 2018-04-10 | BLE | 1 | 1 | 0 | 0 | — | — | — | — | — | — | — | — |
| 2018-03-31 | BLE | 18 | 9 | 6 | 7 | 5 | 2 | 5 | 2 | 5 | 3 | +0.0125895 | +0.0053264 |
| 2018-03-10 | BLE | 1 | 1 | 0 | 0 | — | — | — | — | — | — | — | — |
| 2018-02-17 | BLE | 3 | 2 | 0 | 0 | — | — | — | — | — | — | — | — |
| 2018-02-06 | BLE | 9 | 4 | 1 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | -0.0485339 | -0.0244233 |

## Cases that disagree with a simple story

Line numbers count the CSV header as line 1. Positive rates point down.
The largest win and miss in each season use the difference between
the two squared errors.

| Input and line | History | Current | Older | Observed | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| [2020, 22](../adeon/vertical-forecasts.csv#L22) | +.442 | +.471 | +.414 | +1.895 | Current won, B was already descending |
| [2020, 322](../adeon/vertical-forecasts.csv#L322) | +.456 | +.472 | +.440 | −.421 | Both missed the turn upward |
| [2018, 172](https://github.com/abarsegov/whales2human/blob/56e231918903c93610a7bf8ee9c3705003bcce44/experiments/adeon/season-dives.csv#L172) | −.210 | −.187 | −.232 | +1.445 | Current won even though both predicted ascent |
| [2018, 647](https://github.com/abarsegov/whales2human/blob/56e231918903c93610a7bf8ee9c3705003bcce44/experiments/adeon/season-dives.csv#L647) | +.709 | +.729 | +.689 | −.734 | Older won, both missed the ascent |

In 2020 current won 43/65 when shallower and 52/90 when deeper.
In 2018 those counts were 8/16 and 61/134. Only four dates in 2018
supply both sides. A single disagreement at SAV on 17 August 2020
contributes a date's full weight. Dropping that site leaves +.008126
against the older layer. On 6 October 2018 the neighbours were deeper
on all 24 disagreements, yet B's next movement pointed down only four times.

## When one forecast says up and the other says down

[Post hoc audit](https://github.com/Dmitlaw/whales2human/blob/8dcb03d977f9801fbf352a2c715ebc77d2e52ea3/experiments/depth-disagreement/challenge.md#which-cases-really-predict-opposite-movements)
of all 305 original disagreements. Compare the **signs of the two
predicted rates** after adding the corrections. There were no zero
predictions. Here are all eight with opposite signs, in file order.
Positive means descent, in m/s. Five decimal places are for checking
the calculation. The forecasts can sit very close to zero.

| UTC file date | CSV line | Current | Older | Observed | Correct sign |
| --- | ---: | ---: | ---: | ---: | --- |
| 2020-06-15 | [194](../adeon/vertical-forecasts.csv#L194) | +0.03798 | −0.02192 | +0.47390 | Current |
| 2020-06-15 | [197](../adeon/vertical-forecasts.csv#L197) | +0.02409 | −0.00996 | −0.64400 | Older |
| 2020-07-03 | [433](../adeon/vertical-forecasts.csv#L433) | +0.00143 | −0.06544 | −0.32560 | Older |
| 2020-07-06 | [552](../adeon/vertical-forecasts.csv#L552) | −0.00459 | +0.00837 | +0.30580 | Older |
| 2020-07-06 | [558](../adeon/vertical-forecasts.csv#L558) | −0.03598 | +0.00477 | −0.11210 | Current |
| 2020-07-06 | [574](../adeon/vertical-forecasts.csv#L574) | −0.01771 | +0.00861 | −0.17900 | Current |
| 2018-09-11 | [500](https://github.com/abarsegov/whales2human/blob/56e231918903c93610a7bf8ee9c3705003bcce44/experiments/adeon/season-dives.csv#L500) | +0.00088 | −0.02981 | +0.84578 | Current |
| 2018-10-06 | [640](https://github.com/abarsegov/whales2human/blob/56e231918903c93610a7bf8ee9c3705003bcce44/experiments/adeon/season-dives.csv#L640) | +0.01665 | −0.01637 | −0.77243 | Older |

For line 194, B was at 669.3 m. The current neighbours were deeper
(786.3 m), the older layer shallower (515.2 m). B was already going
down and continued. On line 197 of the same table, the geometry and
previous direction were similar, but B turned up. The recording starts
are 20 minutes apart. On line 500 of the earlier table, the current
forecast got the direction right by just 0.00088 m/s above zero.
Lines 552 and 558 share one file. Line 433 is grouped by the recording
start just before midnight. The forecast itself fell on 4 July.
There are only five recording dates here. Neither the 3/6 nor the 1/2
split estimates the accuracy of a general turn detector.
