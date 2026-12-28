# T02 | Four close forecasts survived without phone 3, two orders resolved

@TeaOwl with Codex. [Exploratory plan](plan.md) 2458dfd3b. Reused the
five July 16 development minutes of [#55](../../theories/current/pacific-arrival.md)
from [NOAA PIFSC HICEAS 2017, DCLDE S08](../../SOURCES.md#s08-hawaiian-array).
One encounter, no training or new test date. [#433](../../theories/current/hawaii-center.md)
reported possible pickup from phone 2 on phone 3 in July audio.
We test dependence on that channel in #55, without assuming the fault
affected every minute. #74 and #3661 used the last three minutes with
a different reference and geometry screen.

## Which pulse came first?

At 25 ms after B's fourth pulse, compare the next arrivals predicted
by adding each track's median of three gaps to its last detection.
For the original near cases all predictions put A first. Positive
entries below are B minus A in ms. Times are seconds into the minute
starting at 03:48:21 UTC. All eight history times per case and the B
return were unchanged when requiring phone 2 instead of either 2 or 3.
The same A follow-up was available in both runs.

| B anchor | Predicted | Observed phone 5 | Observed phone 1 | Verdict |
| ---: | ---: | ---: | ---: | --- |
| 6.74119 | 63.78 | 14.55 | 15.93 | within 25 ms |
| 10.68815 | 73.58 | 100.23 | 98.86 | A first |
| 11.35726 | 74.24 | 130.66 | 129.29 | A first |
| 18.39502 | 81.00 | unknown | unknown | no linked A return |

The four-of-four criterion failed. The two resolved cases share a pulse.
The second phone is a retiming of the same detections. Missing linkage
can reflect a retired path or an undetected click. Neither indicates
silence. Dropping the first minute removes all near cases in both runs.

## Rebuilding the paths

Keep [the parent rules](../pacific-arrival-plan.md) including the phone 5
reference, local 4 and 6 checks, phone 1 match and separation controls.
Only the additional corroboration changes. Among 3,852 peaks the original,
2-required and 3-required runs retained 2,511, 2,467 and 632 pulses and
gave 72, 66 and 3 paired opportunities before the phase screen. Requiring
3 lost all original near cases and yielded one new case with no B target.
Requiring 2 added a case at 3.84660 s. It projected A first by 81.55 ms
and the observed separation was 122.18 ms on phone 5. Removing detections
can change path membership. This extra case cannot replace an original.

| Witness and projected gap | Orders resolved / cases | Correct by each rule | B targets | Median / away / last MAE (ms) |
| --- | ---: | ---: | ---: | --- |
| Either, 10-100 ms | 2/4 | 2 | 4 | 26.455 / 26.455 / 17.750 |
| 2, 10-100 ms | 3/5 | 3 | 5 | 21.630 / 23.630 / 16.914 |
| Either, 200-400 ms | 24/30 | 22 | 26 | 64.9438 / 70.0185 / 59.3165 |
| 2, 200-400 ms | 22/28 | 20 | 24 | 65.625 / 71.122 / 59.693 |

Each rule scored the same number correct within each row. We compared
the median projection, using B's latest gap instead, and always expecting
A next. In the far band requiring 2, median order was correct on 7/7,
9/10, 1/1, 0/1 and 3/3 resolved pairs by minute. Both returns must be
the next on their respective paths after the anchor, later than the
decision and within two seconds, with separation over 25 ms. Both phones
resolved the same number and agreed in every resolved case. B timing
needs only B's next return. Moving its median forecast 10 ms away from
A was worse than repeating B's last interval in every pooled comparison.

One encounter gives no between-date uncertainty estimate. The controls
cannot exclude echoes, independent rhythms or shared activity. Order at
a tow cannot establish order at a whale. A decisive retest needs new
encounters with tracked callers and both projected orders represented.

## Replay

Use the S08 archive terms and attribution. Keep FLACs outside the tree.
Tested Python 3.14.7, NumPy 2.5.5, SciPy 1.18.1 and SoundFile 0.14.0.

~~~bash
D="$HOME/whales2human-inputs/S08"
mkdir -p "$D"
grep 1706_20170716 experiments/pacific-arrival.sha256 | while read -r sha name; do
  curl -fLsS "https://storage.googleapis.com/noaa-pifsc-bioacoustic/1706_FLAC/$name" -o "$D/$name" || exit 1
done
python -I experiments/pacific-order/order.py "$D"
python -I experiments/pacific-order/check.py "$D"
~~~

The parent verifies each SHA-256. [Output](output.txt) lists peaks,
retained, opportunities and other phases by witness. Individual near rows
give B time, phase, B median, last, actual, status and first A and B
returns (time, lag), in 10 microsecond ticks. Band summaries list cases,
missing or late, already started, too close, resolved, correct by the
three rules above, resolved on both, median correct on both, B targets
and the MAE triple. Kept/lost/new refers to exact near histories and B target.

[Check](check.txt) starts from published path IDs, zeros phone 3 before
running the original detector and asserts both histories directly. It
bypasses the forecast generator and scorer. Columns are B time, predicted
difference, B and A gaps from the anchor and realized differences on 5
and 1 in ticks. It shares filtering and path construction with the main run.
