# T-4575 · After a clean beginning, does a neighbour change its click pace?

**Inconclusive.** At `BLE2018-384` the planned floor was missed: 29 already-clicking excess cases against 30 required, and 6 paired days against 8. The contrast is reported and carries no verdict.

Owner @a-sido. Plan frozen in `fb10a14ed3`, before any listener interval around these beginnings was read. Exploratory: the same recordings served [T-3944](already-clicking.md) and the development half of [T-2069](../failed/start-stop.md). No course was read. The turning test of T-3944 remains unrun.

## Why this test

T-3944 left the turning test unrun because too few clean beginnings remained. Its gate asked for 910 effective listeners and found 447. The published clean rule leaves 104 beginnings, 62 with a followed neighbour on that page's count. [The open track](../../LOG.md) still asks for twice as many clean beginnings. [T-4566](https://github.com/DenisSergeevitch/whales2human/pull/4566) scored turning after a listed appearance, which is not a clean start.

T-2069 found almost no pace change after listed starts, and noted that most of those starts may already have been audible. This test asks whether a clean beginning, by T-3944's published rule, is followed by a larger listener pace change than a beginning that already had a faint train.

## Result

| | Clean beginnings | Already a faint train |
| --- | ---: | ---: |
| Beginnings in the arm | 104 | 89 |
| Listener cases with a pace change | 69 | 44 |
| Cases with an earlier minute as well | 62 | 29 |
| Days with an excess case | 15 | 8 |
| Equal-day excess | +0.004 | −0.124 |

Paired days: 6. Primary contrast, clean day mean minus already-clicking day mean: **+0.153**. Day-bootstrap interval +0.027 to +0.321. That interval is not a verdict: the floor failed first. The spread of the six day contrasts is −0.049 to +0.491.

The clean arm alone is +0.004. The positive contrast comes from the already-clicking arm, whose listeners were already slowing less, or speeding more, than in the minute before. That is not the planned sign of a clean start as news.

Other readings, no vote: raw pace-change contrast +0.083 on 10 paired days; without 18 December 2018, +0.171; odd weeks +0.237 on 2 paired days; even weeks +0.111 on 4. Shift p = 0.078. A recount from the plan text matches the counts, the contrast, the bootstrap interval and the inconclusive verdict. One case recomputed by hand matches: recording `20181125T044618Z`, begin 202.63 s, whale 1, change −0.267285, excess −0.170324.

## After the review, post hoc

[@cheack](https://github.com/DenisSergeevitch/whales2human/pull/4575#issuecomment-8160138167) asked for two readings. Both were recomputed here after the score. They do not replace the planned contrast or the inconclusive verdict. The positive bootstrap interval of the planned contrast should not be quoted without them.

**Most of the +0.153 comes from before the beginning.** Excess is the change after the beginning minus the earlier change. On the same excess cases and the same 6 paired days, the change from minute `m-1` to `m+1` differs by **+0.036** between the arms. The earlier change, from minute `m-2` to `m-1`, differs by **−0.117**. Those two pieces give the planned contrast: +0.036 − (−0.117) = +0.153. About three quarters of the two absolute pieces is the earlier change.

**Dropping the beginner requirement passes the floor and stays inconclusive.** A beginning with no whale within 6 degrees of the marked bearing was abstained: 60 of 104 clean and 54 of 89 faint. Keeping those beginnings, and leaving every other rule as planned, gives 106 clean and 39 faint excess cases on 10 paired days. The contrast is **+0.049**, the day-bootstrap interval is −0.063 to +0.154, and the shift p is 0.219. The floor is met. The interval includes 0, so this reading is still inconclusive by the plan's interval rule. It is not a second planned score.

## What limited the count

114 of the 193 arm beginnings had no whale within 6 degrees of the marked bearing in the minute before or the minute of the beginning, so they were abstained. The minute tables are coarser than the click rule T-3944 used to count listeners. 79 listener slots lacked a usable interval in the minute before or the minute after.

## Limits

- One recorder, reused recordings, minute pace rather than click-by-click pace.
- A clean mark is not proof that the whale had been silent. T-3944 already estimates that some loud clean beginnings still clicked too faintly for its search.
- Two tracks are not two proven whales, and a recorder is not a listener.
- The turning test is still unrun. This pace count does not replace it.

## Repeat

```sh
python3 -I experiments/clean-beginning-pace/score.py
python3 -I experiments/clean-beginning-pace/recount.py
python3 -I experiments/clean-beginning-pace/posthoc.py
```

Expect 62 and 29 excess cases, 6 paired days, primary contrast 0.153141 and `VERDICT inconclusive`. The post-hoc program does not change that score. Inputs and hashes are in the [plan](../../experiments/clean-beginning-pace/plan.md).
