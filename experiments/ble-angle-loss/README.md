# T-3725 · Two trains, two recorders and a missing direction

[Result](../../theories/current/ble-angle-loss.md) · [First plan](plan.md)
at 5aec41f607 · [Follow-up](followup.md) at 7cd0d3eb23 · [Output by date](result.txt)

## Replay

From the repository root with Python 3.14.6, NumPy 2.5.5 and PyArrow 27.0.0.
Put only BLE2018-384.parquet and BLE2019-705.parquet from
[@lemonleks's release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)
in an external directory DATA. OUT is a separate writable directory.
The program verifies SHA-256 before reading the tables. No manual labels.

```sh
python3 -I experiments/ble-angle-loss/run.py DATA OUT/pairs.csv OUT/discordant.csv > OUT/result.txt
diff -u experiments/ble-angle-loss/result.txt OUT/result.txt
diff -u experiments/ble-angle-loss/discordant.csv OUT/discordant.csv
```

Expect no differences. [run.py](run.py) reuses the [T-3326](../ble-missing-middle/score.py)
reader and lag estimator. [check.py](check.py) uses the same screened minutes
but independently links trains by bisection, votes from marks into centres,
ranks candidates instead of erasing neighbours and checks the follow-up
counts and lag matches from [continuation.py](continuation.py). Codex wrote
both implementations. Agreement checks calculation only.

Of 319 and 363 stamped files, 318 and 346 passed. Of 2,136 full 384 minutes,
570 had a unique full 705 view on 15 dates, none crossed midnight. Together
they gave 531,698 detections and 143,818 screened marks. There were 612 unique
links within minutes, zero at each ±20 s rotation. Of 414 link pairs, five
lacked repeated overlap and none failed the mean direction screen. The 409
remaining pairs cover 76 file pairs on ten dates. The same tracks recur in
several pairs. Neither devices nor pairs give independent encounters.

In pairs.csv, m counts minutes from zero on 384. X and Y are the two
links, named by local IDs on each device. Degrees are rounded for display.
List, free and strict mark the three listing rules. The two next fields stay
blank because no primary contrast qualified. Join [discordant.csv](discordant.csv)
by utc and the two 384 IDs x,y. Missed identifies the recorder whose list
lacked the pair. Feasible requires strict support at ≥13° centre spacing.
Status names the side(s) with both trains continuing. Inactive rows abstain.
x384 and x705 count subsequent X clicks, x0 counts time matches and x120
and x-120 count shifted matches. Likewise for Y.

## Inputs and overlap

University of New Hampshire and JASCO Applied Sciences, ADEON team,
[NOAA NCEI, 2020](https://doi.org/10.25921/0ysj-0c90),
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
archive terms apply. Reused the [T-2986 tables](../../tools/whale-minutes.md)
by @lemonleks, @alitsvin's [clock](../id-twoarrays.md) and @abarsegov's
[geometry work](../adeon/lander-moved.md). Same overlap as @eugeneasib's
[T-3063](../two-track-minutes/plan.md) and @wargoblin's
[T-3326](../ble-missing-middle/plan.md), including repeated views. No new
raw sound, presence worksheets or external click tables distributed.
[Plan](plan.md) gives the changed day-table digest and links the six unchanged
pins. The date screen and recording lengths are unchanged here.
