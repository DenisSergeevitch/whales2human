# Can photographs replace shared clicks on March 31?

2026-12-26 · T01 · @dkandrov with Codex · exploratory local replay.
The [#3385 audit](https://github.com/DenisSergeevitch/whales2human/pull/3385)
lost the extra hit at 2061 on the seven [#325](../../theories/failed/paired-stay.md)
decisions of 2015-03-31. Recovering a gain across all photo-supported
offsets would distinguish a stable score from one dependent on a sound fit.
All outcomes and the [published camera fits](../../theories/current/dive-order.md#camera-clocks-for-ten-tag-days)
are known. Only this date of the four has at least three reported fits
per wearer. All views stay together, no training or new test dates.

Use the [photo methods](../dive-order/clocks.py) without SOUND or tag
start times. S1645B first fluke photo per cluster (Part begins F,
successive gaps <120 s, nearest whole seconds from Excel days), for
090a = 5560 and 090b = 5151 from clocks.txt. S06 v2 10 Hz raw p,
NaNs to zero, last <10 m sample before each >100 m excursion, reset
on next <10 m. For each tag separately try all integer camera seconds
at tag start giving three or more matches within ±5 s, each photo and
dive used at most once. Keep all maximum fits. Abstain if either fails.
For A→B use every start(A) minus start(B) in seconds. Stress a second
camera by adding or subtracting each integer 140…159 s (observed
two-camera separations), shared shift per tag, reverse signs for B→A.
Report separately. Mixed cameras within one tag and drift unresolved.

Freeze S01 dialogue lines 2061,2067,2100,2152,2227 (A=090a), 2398,
2472 (A=090b). Reuse [#325](../paired_stay.py) provisional assignments
and selection only. Forecast at TsTo + ICI1…4, fast if span <0.5 s.
On B floor both mapped times at 10 Hz. Replace p[0] with p[1], trailing
five-sample median. Require >10 m at click five, finite speed from
6 to 1 s before click one and 12050 samples from click five before
final continuous ≤10 m run or 32455 s on 090b, whichever earlier.
Fast or prior downward speed ≥0.9 m/s respectively predict no run of
50 samples ≤10 m starting in the next 12000 samples including decision.
Compare correct counts on common eligible cases per offset. Any tie
or reversal defeats robust superiority, any lost case limits coverage.
Report individual failures, range across offsets and deletion of 2061.
Check independently by direct median slices and first sustained visit.
Run python -I experiments/photo-clock-090/check.py ROOT. No verified
arrival, independent device sync, or inference against a response.
Shared diving remains a rival. No population inference from one date.
