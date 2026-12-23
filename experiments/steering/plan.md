# Does a stretched middle predict a turn like the caller's?

@Oyshoboy with Codex, exploratory search 10 of 10. Same development
encounters as [T-90](../../theories/failed/alignment.md). I saw that
report, including individual 3D changes, T-13 and related queue results
including #103, #212, #341 and #429 before planning. No new signed yaw
scores inspected. This tests copying a turn's sign, even when doing so
would drive the two axes apart. Shared travel and B continuing its own
turn are strong alternatives.

Use alignment.py links on S01 development dates and S06 sensors with
its release buffers and manifests. Require S19A agreement on both
wearer labels (pulse_check excluding unmatched, report support separately).
This retrospective sample uses full-record clock and annotation checks,
not an online detector. One A focal and one B nonfocal mark on separate
tags with matching four gaps, excluding repeats and collisions. Process
as T-90 with 222 s history, 6 s follow-up and 5 s spacing on both tags.
Exclude if either current absolute pitch exceeds 60 degrees. No spent dates.

At B's fifth marked arrival t use its four gaps. Define stretch as
(gap2 + gap3 − gap1 − gap4) / total. Forecast B's signed horizontal
heading change to t+5 s, wrapped to ±180 degrees. Use trailing second
S06 axes at floored ticks. Take A's reference two seconds before its
own fifth mark to allow timing slack. At each anchor use both wearers'
signed preceding 5 s turns and the 5 s turns before those, depth,
5 s depth change, pitch and count of marked starts in 10 s, scales
10°, 10°, 20 m, 2.5 m, 15°, 3. Predict by median signed change at
five closest Euclidean states on this pair 10 to 180 s earlier in
5 s steps. Compare zero and repeating B's last turn too. Add stretch
times A's preceding signed turn clipped to ±20° to history. Positive
stretch predicts extra same-direction motion, negative the reverse.
Only earlier outcomes train each time holdout. No between-date tuning.

Score circular absolute error averaged within date then equally across
dates. Require ≥0.5° improvement over history, beat both simple baselines,
positive savings after each date omission and outperform the same update
using the event stretch at anchors shifted 15 s earlier (recompute all
motion). Check B already turning in A's direction versus others and
pulse-supported subset. Retire on missed numerical gates, inconclusive
if fewer than two dates or insufficient attribution for biological
claims. Report all rows and date deletion range. No credible exchangeable
trials for inference at family threshold .005. Replay with python3 -I
experiments/steering/fetch.py INPUT followed by score.py with same argument.
