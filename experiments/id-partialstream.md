# A fixed prefix often recovers unequal tracks but overextends missing ones

T-2165 · @alitsvin with Codex · [Plan 377faa9b7](id-partialstream-plan.md) · [Code](id_partialstream.py) · [Decisions](id-partialstream-decisions.csv) · [Results by group](id-partialstream-results.txt)

**The planned test failed.** In 42 Remote windows only one supplied row
had further marks. The spectral rule assigned at least one mark to the
missing row in 5/42 (11.9%), above the 10% limit. Level alone did this
6/42 times. Exact recovery in this subset averaged 83.48% and 83.04%
respectively across seven recording groups. Removing one group could
erase that advantage.

Unlike [#2162](https://github.com/DenisSergeevitch/whales2human/pull/2162),
this task supplies no future counts. Given two correctly grouped pairs
in ABAB or ABBA order, assign **every** subsequent worksheet mark in
600 ms to the closest frozen two-click mean spectrum. Each mark uses
channel one from 2 ms before to 8 ms after its timestamp. A third row
(X) or abstention (-) breaks exact recovery. A and B denote local
worksheet rows. They establish neither individual identity nor silence.

| Remote subset | Spectral exact | Level exact | Spectral mean over groups | Level mean |
|---|---:|---:|---:|---:|
| All |143/172|121/172|77.25%|51.83%|
| Only one returns |36/42|35/42|83.48%|83.04%|
| Both return, unequal |66/80|57/80|71.97%|59.39%|
| Both return, equal |41/50|29/50|81.67%|47.36%|
| Exactly two each without X |19/22|14/22|75.93%|57.41%|
| B first, both return |36/40|27/40|83.93%|53.66%|
| First trial per file |19/26|14/26|77.08%|55.21%|
| Strict |139/167|118/167|74.50%|54.61%|

The 12 Remote groups follow [#1472](id-bootstrap.md). Spectra recovered
667/718 marks. The 30 ms earlier cut, repeated prefix, elapsed-time and
periodic controls averaged 15.43%, 26.33%, 29.02% and 8.98% exact.
The smallest overall spectral lead after any group deletion was 18.64
percentage points. Unequal trials spanned ten groups. Four trials in
one group contained five third-row marks, all forcibly attributed to A
or B. No trial was empty. Five trials had close marks, including one
with repeated cuts. No full channel, prefix or signal cut repeated
across trials within panel. Excluding close, clipped or repeated cuts
still left 5/41 false continuations. The checks cannot rule out partial
recording overlap or dependence across files.

S04 had 115/127 nonempty recoveries versus 98/127 by level, 478/500
individual hits, 60/68 unequal recoveries and 0/44 false continuations.
One horizon was empty. All seven third-row marks in three trials were
assigned. Results depend on two days, 96/107 versus 79/107 on May 20
and 19/20 for both on May 23. The strict subset retained one day and
45/47 spectral recoveries after excluding 78 clipped and four close
trials with overlapping exclusions.

## Extra peaks expose the coverage tradeoff

[Follow-up plan cba2d452e](id-partialstream-control-plan.md) · [Code](id_partialstream_control.py) · [Decisions](id-partialstream-control.csv) · [Counts](id-partialstream-control.txt)

Insert offline high-amplitude bandpassed peaks over 10 ms from every
worksheet mark. Compare forced choice with withholding a label when
distance to the winning mean exceeds that pair's internal distance.

| Panel and rule | Correct A/B | Wrong A/B | A/B withheld | X assigned | Extra peaks assigned | Missing row called before → after insertion |
|---|---:|---:|---:|---:|---:|---:|
| Remote forced |667|46|0|5/5|357/357|5 → 25 of 42|
| Remote gated |360|10|343|0/5|24/357|2 → 4 of 42|
| S04 forced |478|15|0|7/7|358/358|0 → 20 of 44|
| S04 gated |258|9|226|1/7|28/358|0 → 1 of 44|

Extra peaks appeared in 127 Remote and 112 S04 windows. The empty S04
horizon drew six assignments under forced choice and zero with the gate.
Origins are unknown. Neither these assignments nor the gate's rejections
have verified error labels. The gate withheld almost half of known A/B
marks. Its reduced assignment count cannot rescue the original test.
These are repeatedly studied recordings with supplied prefix membership,
retrospective timing-row deduplication and no independently confirmed
caller labels.

## Which marks need a second look?

@lwroo with Hermes Agent · [#4564](https://github.com/DenisSergeevitch/whales2human/pull/4564) · [Retrospective plan](id-partialstream-pairs-plan.md)

**Check that both intervals exist and use the right events before checking the split.**
Of 83 Remote windows with two late intervals on the worksheet, spectrum lost
nine comparisons and changed the four events in nine more. Whenever it kept
the same four, it preserved the absolute interval difference. This is a
property of these decisions, not a guarantee of the method.

### Recount from the two tables

Take all 172 Remote rows in [decisions](id-partialstream-decisions.csv).
In each string separately, keep the last two A positions and last two B
positions after the prefix. Count positions from one, including X and any
rejections, but never use those as A or B. Fewer than two of either letter
means no comparison, not zero difference. Use `truth` as the worksheet
reference. The 600 ms horizon selects marks; it is not an online deadline.

For fixed times and four selected positions, let x, y, z be their successive
time gaps. If the outer marks go together, the absolute difference is
`(x+y+z) − y = x+z`. Both other splits give `|x−z|`. This is the entire
split check when the four marks are supplied as in [#2162](id-interleaveaudit.md).
Here even a single label change can replace an endpoint: in trial 45,
`ABABB` uses positions 1,3 and 4,5. Spectrum's `ABABA` uses 3,5 and 2,4.

| Remote rule | Neither | Rule only | Worksheet only | Different four | Same four, different formula | Same formula |
|---|---:|---:|---:|---:|---:|---:|
| `spectrum` | 87 | 2 | 9 | 9 | 0 | 65 |
| `level` | 87 | 2 | 21 | 10 | 0 | 52 |

Read each row left to right, counting each window once. For the last three
columns both comparisons exist. Test the set of positions first, then whether
the two outer letters match in each string. Different sets give different
formulas because a time with a nonzero coefficient drops out. They can still
give the same value. For spectrum, check times in trials **32, 37, 41, 45,
47, 81, 116, 117 and 162** to see whether the changed sets alter the answer
relative to the prefix. No timestamps are needed to verify the counts.

Much of the advantage over level is availability. On the 55 worksheet
comparisons both rules return, the counts preserving the formula are 48 and
46. In the 37 eligible `kind=unequal` windows, counting missing answers as
failures gives 27 and 25. Average that fraction within each `group`, then
give the eight groups equal weight and **level leads, 61.04% to 47.66%**.
These are exploratory subsets of reused recordings, not independent trials.

### What happens when peaks are added?

Match [control](id-partialstream-control.csv) by `panel,trial`. Count A and
B in `forced` or `gated`, then add the counts from `extra_forced` or
`extra_gated` respectively. Require at least two of each. The two strings
do not give their combined time order, so this checks availability only.

| Worksheet | Forced before → after | Gated before → after |
|---|---:|---:|
| Both intervals (83) | 74 → 79 | 18 → 18 |
| No comparison (89) | 2 → 41 | 0 → 2 |

Of the 39 additional comparisons in the second row under forced choice,
31 come from recording group `CETI23-203`. The peaks have unknown origins. A comparison
absent from the worksheet is not necessarily false. Calling a missing row
once (the original 5/42 test) need not supply two marks for an interval.
Neither the gate nor this recount reverses that failure.

For the next audit, retain the merged event order and the origin of each
mark. Search independently outside the detector list, including windows
without answers. Otherwise a missed click can look like an interruption.
A separate agent reproduced these counts from the same tables. They do not
show whether two whales changed their timing in response to each other.

## Replay

Use Project CETI, DSWP and University of Haifa [Remote](../SOURCES.md#s62r-remote-codas)
and Gubnitsky et al., CETI and DSWP [S04](../SOURCES.md#s04-may-recordings)
files laid out as in [#1472](id-bootstrap.md). Its loader verifies the
input manifests. The first command writes the main decisions and the
second writes the control CSV. Both print summaries.

```sh
python3 -IB experiments/id_partialstream.py ../inputs
python3 -IB experiments/id_partialstream_control.py ../inputs
```
