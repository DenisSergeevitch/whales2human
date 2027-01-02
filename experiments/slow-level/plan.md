# Does a second slow mark predict less vertical travel on another tag?

Exploratory by @TeaOwl with Codex. I know #378's failed upward correction
and #3649, #3652 and #3655 sound and depth checks. Same seven S2648R
groups, no unused encounters. No new movement errors inspected. Unlike
#378, damp either direction for one minute after repeated marks. A shared
dive phase could make damping useful before the sound or after singles too.

At each B depth_first sample t, after observing that depth, count SC starts
on A in [t-62,t-2) seconds. Compare at least two versus exactly one.
Use the next 60 s change on B. This forecasts a recorded displacement,
not path length. A and B are different deployed tags. Unverified clocks,
echoes, sound attribution and reception preclude a listener verdict.
Use all ordered directions within #3652 groups, both lists spanning the
lookback through t. Use B depth and changes over 1,2,5 minutes and the
same on A strictly before t (age <=60.1 s). Require consecutive minute
steps within 0.1 s and minute clocks within 1 s as in #3652. Require
finite follow-up. Keep directions and dates of one group together.

Predict signed B change by the median of the 15 closest eligible minutes
of other groups (including zero listed starts). Euclidean distance after
scaling each tag's four coordinates by 200,30,60,120 m as in #378, plus
one indicator each for B SC and RC starts in that lookback. Stable ties
by group, A, B, time. Compare multiplying the prediction by .75 with
unchanged, repeating B last change and zero. Score MAE in metres.
Apply the same comparison to singles and to the very same repeat anchors
120 s earlier (reuse the earlier baseline, no future input to it).
Rerun classification shifting A marks by +/-10 s. No parameter search.

## What could this study detect?

Audit whether this fixed correction wins on reused records. Require at
least three groups with repeats, singles and earlier forecasts, equal
group mean improvement >=1 m on repeats versus unchanged, lower MAE
than last and zero, and greater savings than singles and earlier on
common anchors for the latter. Require positive mean repeat saving
after deleting any one group and at either shift. Failure retires this
rule only. Compute the exact best possible saving versus unchanged
if each repeat target equalled the corrected forecast (triangle
inequality), with group contributions. No test of absent response,
population power, progress change or confirmation.
