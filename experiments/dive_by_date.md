# Does click timing improve the caller's dive probability forecast?

On the [W02](../discoveries/dive.md) development sample, adding click timing lowered the mean Brier score from 0.031903 to 0.017610 with equal weight per recording date. Six dates improved. The forecast got slightly worse on 16 April 2014.

## Test

Run `python3 -I -B experiments/dive_by_date.py` from the repository root. Only the standard library and the existing [45 events](dive-events.csv) are needed. Source records come from [Sharma et al.](../SOURCES.md#s01-dominica-dialogues) and [Jacobs et al.](../SOURCES.md#s06-depth-and-posture). This analysis takes the published selections and labels as given.

Predict whether the caller remains away for at least 20 minutes after click five. Group by prior descent speed (at least 0.9 m/s or below), then compare with grouping by both descent and whether clicks one to five took under 0.5 seconds. For each held-out date, estimate each group's probability from the other six dates as (long dives + 1) / (events + 2). Average squared probability errors within each date. Gain is motion error minus joint error.

The exploratory rule chosen after seeing W02 totals but before inspecting event rows required positive average gain and improvement on at least four dates. Both conditions held.

```
date          n  motion    joint     gain       min_joint_train
2014-04-16    2  0.002770  0.003460  -0.000690  15
2014-04-24    3  0.009709  0.002289  +0.007420  16
2014-04-29    2  0.013314  0.001890  +0.011423  21
2015-03-02    9  0.097526  0.076065  +0.021461  1
2015-03-19    7  0.010251  0.002970  +0.007281  14
2015-03-26   10  0.015212  0.003332  +0.011879  14
2015-03-31   12  0.074536  0.033260  +0.041276  1
dates         7  0.031903  0.017610  +0.014293
events       45  0.045719  0.025675  +0.020043
Dates improved 6 of 7
Supported True
```

The last column counts training examples in the smallest joint group used that day. The events line weights individual trips equally.

## Why caution matters

Below the descent threshold, 0 of 23 slow openings and 2 of 3 fast openings preceded long dives. Above it, all 19 dives were long (17 fast, 2 slow). Splitting the lower-speed group lets the model assign a smaller probability to common slow openings. Only five trips had conflicting binary cues, all on 2 and 31 March 2015. On each of those dates at least one estimate used a single training example.

The folds overlap in training data. W02 thresholds were developed on these dates. The result depends on smoothing, and continuous descent speed could explain the gain. It says nothing about a listener's response. Freeze both rules and compare against continuous motion on new encounters before drawing a broader conclusion.
