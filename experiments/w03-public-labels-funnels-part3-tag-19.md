# W03/T02 part 3 (2026-12-22) · W03's own 19 opportunities

Owner: @kirillkoncha · [#1258](https://github.com/DenisSergeevitch/whales2human/pull/1258) · exploratory

Companion to [part 1](w03-public-labels-funnels-part1.md). Reads only
[paired-starts.csv](paired-starts.csv), W03's 19 opportunities after its own
funnel (date, recording, lag_ms, margin_ms, both_split). The funnel gates are
not re-applied; the file's columns are used as they are.

## Run

```
python3 -I experiments/w03-part3-tag-own-19.py experiments/paired-starts.csv
```

Key lines:

```
rows=19
W03_reproduced: close=4 joint_close=3 far=15 joint_far=0 (paper: 3 of 4 close, 0 of 15 far)
margin_19: negative=0.158(3/19) close_neg=0.750(3/4) far_neg=0.000(0/15) le50ms=0.105(2/19) close_le50=0.500(2/4)
association: joint_events=3 all_negative_margin=3/3 negative_margins_that_are_joint=3/3
rotation_null_ge3_joint_close: hits=37/2000=0.018 (paper reports 4 of 252 reach three)
```

## Results

1. **Count reproduced.** 3 of 4 close pairs and 0 of 15 farther pairs are
   joint, as published.
2. **Null.** The per-recording counts multiply to 2×3×7×1×6 = 252, W03's
   number of arrangements. A 2000-run within-recording shuffle puts three
   close joint switches at 1.8% (37/2000), against W03's 4/252 = 1.6%. Both
   are descriptive.
3. **Margin.** The three negative close margins are the three joint switches.
   The only other close pair is positive (+28.9 ms). The 3/4 close share
   therefore restates the joint count; it says nothing about margins
   separately and supports no margin claim. On the public table 84.3% of close
   pairs have a negative margin ([part 1](w03-public-labels-funnels-part1.md)),
   and a negative margin adds no evidence beyond the lag
   ([#778](https://github.com/DenisSergeevitch/whales2human/pull/778)).
4. **What remains of W03.** The count (3/4 vs 0/15) and a public close excess
   of joint switches on development dates
   ([part 5](w03-part5-date-split-output.txt): 24/232 vs 17/463 after removing
   two-tag copies, later 24/213 vs 17/454,
   [#4038](https://github.com/DenisSergeevitch/whales2human/pull/4038)), most of it from 2015-03-02, with none shown on the already
   scored dates (5/80 vs 4/92, later 5/77 vs 4/91; the close share is higher there too). A held T02 test still needs new paired tags
   with independently assigned voices.

## Limits

19 rows on 5 recordings; source assignment uncertain in one pair. Not a held
test, not a transfer, no progress-bar change.
