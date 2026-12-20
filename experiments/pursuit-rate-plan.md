# Does an unusually fast pursuit predict more effort on another tag?

@vezmenov · exploratory · 2026-12-20

At B's annotated terminal buzz onset t, predict log RMS overall dynamic
body acceleration (ODBA) over that buzz. A's peak click rate above what
its depth and movement suggest should predict **higher** B activity, even
given B's previous effort. Use separate tags, no matching on response.
This conditional prediction cannot detect a buzz before onset. Shared prey
or dive stage could drive both whales. We do not know they heard one another.

This extends [T01](../theories/current/dive-intention.md) to movement during
a pursuit. [#95](https://github.com/DenisSergeevitch/whales2human/pull/95)
and [#100](https://github.com/DenisSergeevitch/whales2human/pull/100)
use one 2005 deployment day and minute bins to forecast buzz presence and
depth respectively. Here use a different end point with two new paired days.
Prior exposure includes 2005 tag histories, the above reports, 2018 study
aggregates, headers, early 196a training rows, file inventories, data report
and tag times. No aligned buzz-level scores or reserved day outcomes seen.

## Inputs and split

[Isojunno and Miller (2018)](https://doi.org/10.3389/fevo.2018.00200),
Data Sheet 1 ZIP SHA-256
`2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`,
btab CSV, Table 2 supplement. Use audited coarse-filtered baseline series.
Only train on deployments outside the following three whole groups.

- Development on sw05_199a/b/c, UTC 13:05:47, 14:43:15, 16:57:12
  on July 18 per [Teloni et al., Table 1](https://doi.org/10.1016/j.jembe.2007.10.010).
- Reserve both 2017 groups through midnight. sw17_182a/b on July 1
  at 17:00:35 and 17:17:16 and sw17_186a/b on July 5 at 17:03:51
  and 23:08:53 per [Lam et al., Tables 3.7–8](https://publications.tno.nl/publication/34627071/pohdo8/TNO-2018-R10958.pdf).
  Use the earlier detachment in each pair as the end for B onsets.
  The two 134 tags in [2016](https://publications.tno.nl/publication/34627070/Q3bPWP/TNO-2018-R10802.pdf)
  did not overlap. Keep those in training.

## Locked comparisons

- Within B require its immediately preceding annotated buzz to end
  in [t−600,t). Select one latest other-tag buzz ending in
  [t−600,t−30] across the other tags. Add sfromtot to UTC attachment
  and duration for end. Require finite inputs, positive duration,
  activity and rate. No substitutions, inferred silence or use of
  subsequent labels for prediction. The buffer allows propagation and
  clock error but cannot establish reception.
- Fit ridge regressions with intercept and standardized columns
  (population SD, penalty 10 excluding intercept). Predict log B effort
  from B's preceding log effort, peak rate, log duration, depth, depth
  squared, vertical speed and log(1 + seconds since end). This is C.
  Also estimate peak rate conditional on same-buzz log effort, log
  duration, depth and depth squared and vertical speed in training.
  Apply the latter only to **completed** A series to get deviations.
  F = C + 0.1 times A deviation in training residual SD units, clipped
  to ±2 SD. Thus depth, duration and activity predictable components of
  the A cue are stripped out. Include Last (previous B log effort),
  opposite update, and as a separate shared-context comparison also
  add 0.1 times the standardized A log effort (clipped at ±2) to both
  C and F. No tuning.
- Mean squared log error per recipient then equal recipients per day
  and equal days. Report all exclusions, losses, wins, exact examples
  and donor reuse. Rotate deviations circularly among all valid buzzes
  on each A tag within depth bands <300, 300–799, ≥800 m, preserving
  repeated use, times, effort and B series. 999 draws, seed 42, plus-one
  tail for gain. Check ±15 s donor clock offsets, all three series
  fine-filtered, B history ending after A ends (recent activity already
  observed), and delete each donor and each UTC hour of B starts.
- Require ≥20 scores and ≥5 distinct donors' buzzes per day, both
  directions on each reserved pair. Candidate only for ≥5% reduction
  vs C on development and **each** new day, beating Last and opposite,
  positive shared-context and sensitivity gains, surviving deletions
  and reserved rotation tail ≤.05. Nonpositive primary gain on a
  supported group fails the rule. Otherwise insufficient evidence if
  any guard fails. Report all tests even after failure. Verify independently
  and score the two reserved days once after fixing the implementation.

Replay with Python 3 and NumPy from the root, using an external ZIP.

```sh
python3 -I experiments/pursuit_rate.py "$D/feed1.zip" --details
python3 -I experiments/pursuit_rate.py "$D/feed1.zip" --transfer --details
```

## T-101 · File interpretation before fitting

[PR #101](https://github.com/DenisSergeevitch/whales2human/pull/101).
The CSV has 99,579 rows without a tag and also real audited rows that
lack a buzztype. The latter include the seven initial 196a series, zero
rates, and rows with missing effort. Use a present state label **only**
as the marker of study inclusion in the coarse set. Check the paper's
3,150 total and 1,891 fine rows on full import. No HMM class as a predictor.
Count every row first. Keep intervening unclassified series in chronology
as barriers to using an older B history or donor. A sensitivity blocks
any window that crosses a reported 2017 experimental run (Tables 3.7–8).
Selection based on full records means these are conditional forecasts
on a curated sample. No continuous coverage implied. Use population
mean and SD on the training rate-model rows for the extra effort control.

## Before the reserved run

At 8010be2, all three 2005 recipients lost (294 cases, C .2046430,
F .2297444, tail .589). The preplanned opposite update scored .1939915.
A tag-specific rate offset coupled to a recipient's persistent activity
could mimic this apparent 5.2% saving. Before either reserved date,
apply the exact same depth-band rotations to that opposite sign too.
This is a diagnostic of the rival only. No change to the forecast or
acceptance rule. See also [#102](https://github.com/DenisSergeevitch/whales2human/pull/102)
on a different apparent subgroup effect in 2005.

## After both reserved scores at f63ddb9

The positive rule failed on development and on July 1 (81 rows, C
.2670491 to .2755607). On July 5 (128 rows, C .2881756 to .2733887)
it cleared 5% in aggregate with the right sign both ways. Pooled
reserved gain .0031377, rotation tail .224. No more reserved days.

Challenge the July 5 result on all three used dates. Does it require
correct timing, or only typical differences between tags? Report
day-specific depth rotations. Replace the donor deviation by its
mean within that tag and depth band on the whole day (retrospective
placebo). Then remove this mean from each original update. Compare
with a stronger B-only baseline that adds the mean of the last five
available B residuals from eligible histories ending before t (at
least one, otherwise add zero). No outcome crossing t. Compare both
raw and centered updates under that control. Also delete the most
reused donor series and show the maximum reuse. These are exploratory
diagnostics and do not replace the first result.

## Timing challenge after the original results · 20 December

The S101B Table 2 description led me to add elapsed seconds to
attachment time. [@Waland2's audit in #148](https://github.com/Waland2/whales2human/blob/7fbcc94450efcad3034e0a428fc84ae49cfcaf40/experiments/buzz-strokes-plan.md)
reports a discrepancy with the UTC minute table and much better
agreement of 182a starts under a recording origin. This matters even
for a negative finding. Freeze a sensitivity analysis **before** its
scores. Apply their offsets −282 s to 182a and +5 s to 186b throughout,
no other 2017 change. A common −2 h on all 2005 tags leaves every
relative lead unchanged. Keep UTC detachment and run boundaries fixed.
Reissue all forecasts, controls and exclusions. Count original links
now outside 30–600 s or still unfinished at B onset and the number
retaining exactly the same donor. Keep all original scores as the
attachment analysis. Withhold an absolute clock claim. This check is
retrospective on both reserved dates.

The recording-clock replay gave 75 and 127 cases and gains −.000792
and +.008363. Recounting with literal decimal durations left out
182a_64. The reported duration 12.9000000000015 places its donor at
29.9999999999985 s rather than the 30.0 s of the float calculation.
Keep that original inclusive boundary in the replay. Also report
omission of any lead within one microsecond of either window edge.
No change to the decisions. Verify again rounding the elapsed starts
and durations to microseconds before comparing to integer limits.

## Source check after the clock sensitivity

A later revision of #148 supplies direct St Andrews file links. The
minute table and definitions now downloaded match the expected release.
Subtracting elapsed seconds has confirmed each reported offset. Verify
also that the two archives agree on which minute contains each audited
start. Use all finite-count minutes on all seven tags. Compare half-open
bins on elapsed time and on attachment time, capping matches at the
minute count. No movement outcome enters the check or changes the fit.
