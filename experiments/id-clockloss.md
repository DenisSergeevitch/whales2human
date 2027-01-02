# Two missing clicks in different trains defeated 24 of 25 recoveries

[T-1627](../theories/failed/broken-clocks.md) · [Plan and amendment](id-clockloss-plan.md) · [Full search](id_clockloss.py) · [224 results](id-clockloss.csv)

The [#3534](https://github.com/DenisSergeevitch/whales2human/pull/3534) search can step over extra marks between matching clicks. Losing a matching click poses a different problem. In each of 28 mixtures we copied four eight-click trains from one tag into another date's active background at a known offset. Removing click four from each of the first two copies left 30 of 32 additions but only two intact trains. The rule asks for three separated minutes.

| Condition | Extended hits / 28 | Range after leaving out each date / 21 |
|---|---:|---:|
| Unchanged different-date pairs, any detection | 0 | 0 |
| Original additions | 25 | 18–19 |
| Two deletions | 1 | 0–1 |
| Four deletions | 0 | 0 |
| −0.5 ms/s | 5 | 2–5 |
| +0.5 ms/s | 2 | 0–2 |
| −1 or +1 ms/s, each | 0 | 0 |

Only the original additions reached the planned 23/28 floor. The [parent search](broken_clocks.py) recovered none in any arm. Both methods scanned both directions at all offsets. The extended method adds eight consecutive source marks matched with up to two intervening detections per gap on the other side. The parent already allows one interior omission against seven consecutive marks. A hit requires at least three nonadjacent source minutes in the best two-second band with its lower edge within two seconds of the true offset. Blanks have no target offset.

Pairs are zero-based combinations of the eight date codes in DAYS order, first sorted tag each. Removing a date excludes both roles. These ranges show sensitivity to reuse of eight recordings. The 28 pairs are dependent and use one jitter draw per mixture. They provide no field error rate. No unknown real offsets were sought.

## What supplied the surviving matches?

* After seeing the recovery at pair 4, we [repeated the experiment](id_clockposition.py) for every interior ordinal. Removing clicks 2 through 7 in the first two copies gave [2, 0, 1, 1, 0 and 0 hits](id-clockposition.csv) respectively. The fourth position repeats the primary arm. All four successes used three planted starts in the forward search. Removing the receiving background left only two minutes for the eight-mark rule in every case. Background marks can fill a hole by chance. We excluded the seven-mark rule from this diagnostic because stripping the background makes the seven survivors consecutive.
* [All 256 masks per train](id-clockdrop.md) give an expected 12.02 mixtures retaining three original matches at 5% independent loss. This calculation tracks particular paths only. Losing two clicks in different trains is deliberately disruptive.
* [Timing arithmetic](id-clocktest.md) explains the slope sensitivity. A slope of 0.5 ms/s consumes the 2 ms elapsed-time tolerance in four seconds before jitter. The imposed delay resets at each train and uses elapsed source time. Neither the slope nor the loss rate is a field estimate.
* [Independent search](id-clockcheck.md) agreed on all 40 rows including both minute counts and hit indicators. The five indices were fixed before this check, after the primary scan.
* [One real reference date](id-clocklag.md) gave 72 distinct matched pairs across 168 uses. A tag identifies the recorder. Matching times alone cannot assign a caller or recipient, and missing matches cannot exclude shared exposure.

## Replay

Credit Tiago A. Marques and the original tag teams including DSWP for [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Obtain clall.txt under Related Files in the linked supplement. No separate license identified. Keep it outside the checkout alongside search.py and check.py from [@raphaelorlev's pinned revision](https://github.com/raphaelorlev/whales2human/tree/428d7b2b1f33cab9f8283542b01faa92f9d2f515/experiments/interleaved-clock). Review those scripts before execution. The wrappers verify their hashes. Keep @vezmenov's parent file here unchanged. Set INPUTS to the external directory. Python 3.11, NumPy 2.3.5 and SciPy 1.17.1 were used.

```sh
python3 -IB experiments/id_clockloss.py "$INPUTS"
python3 -IB experiments/id_clockposition.py "$INPUTS"
python3 -IB experiments/id_clocktest.py "$INPUTS"
python3 -IB experiments/id_clockdrop.py "$INPUTS"
python3 -IB experiments/id_clocklag.py "$INPUTS/clall.txt"
python3 -IB experiments/id_clockcheck.py "$INPUTS"
git diff --exit-code -- 'experiments/id-clock*.csv'
```

Expect unchanged tables. To reproduce the date ranges, sum extended_hit within each condition excluding combinations containing each date in turn.

## Follow-up

[Allowing a missing mark and changing delay together](id-clockflex.md) caused false triggers on 13/28 blanks. Limiting intervening clicks removed those triggers on these same lists.
