# Does an upward posture persist through the last click?

@alitsvin with Codex. Exploratory reuse of the seven launch development
dates only. Prior published summaries and loader code reviewed, no scores
for this contrast seen. Use masked.data(root, False) for S01 with S19A
role checks, one tag per day. Use S06 v2 via recipient_turn.sensors.
Run `../inputs/env/bin/python -IB experiments/head_hold.py ../inputs`.

At a good wearer coda's last click, compare mean pitch in two consecutive
one-second windows ending there (10 Hz, samples strictly before the mark).
Both groups start ≥10° up. Holds stay ≥10° in the second mean, returns
approach horizontal (absolute mean ≤5°). Abstain otherwise. Check sign by
comparing median pitch in nonoverlapping 10 s ascents and descents of
≥5 m each, flag tags without opposite signs as uncertain. Recheck with
windows ending 0.2 s earlier. Require 10 s sensor history, no overlapping
series, and an unambiguous next marked nonwearer onset in the same REC
0.1–5 s later with no intervening or tied start. Thus we estimate timing
conditional on a clean switch, never a probability or silence.

Shared dive phase and local calling pace may explain both observations.
Within REC greedily pair holds and returns without replacement by smallest
sum of absolute differences scaled as follows. Require each difference
≤ one scale. Use 30 m depth, 5 m depth change over preceding 10 s,
20° first window pitch, 15° pitch SD from 10 to 2 s before the end,
two clicks, 0.5 s duration, 0.2 s final gap, three starts per role
(wearer vs other) in 10 s before onset and 5 s since last other start
(capped at 10 s, including absent). Require a mark ≥10 s before onset
in this REC. No fitting or test split. Rotate eligible switch waits one
place within REC in time order as a broken link check.

Predict shorter waits on holds. Average return minus hold seconds by
pair then equally by date. Require ≥10 pairs across ≥4 calibrated dates,
≥0.10 s gain, larger than rotated gain, positive after each date deletion
and earlier alignment. Otherwise retire if adequately supported or
report insufficient coverage. Print all pairs and misses, exclusions and
pre-match support by date. Independently recount eligibility. If sparse,
locate losses before and after the timing restriction without loosening
the test. New evidence requires synchronized audio and recipient tracks.
