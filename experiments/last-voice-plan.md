# Does a stretched ending bring back the most recent other role?

@TeaOwl, exploratory. I have seen [#663](https://github.com/DenisSergeevitch/whales2human/pull/663)
and [#669](https://github.com/DenisSergeevitch/whales2human/pull/669)
on overlapping S01 annotations. The previous test selected two roles
over a completed segment. Here fix the recipient from earlier marks and
keep third-role outcomes. Do not use S05 numbers after
[#159](https://github.com/DenisSergeevitch/whales2human/pull/159).

Use S19A and the one-tag-per-date lists from [T-189](identity_reply.py).
Fit only on DEV. Score LATER with equal weight per scorable date, plus
sw103a separately. All dates spent. Use local Whale labels only within
REC. At the last click of each valid A coda with at least three clicks,
choose B as the latest different role starting in the preceding eight
seconds. Require it to end before A starts. Exclude tied or invalid
starts, ongoing overlapping calls and disputed role-1 marks in the
30-second history, cue or outcome by the T-189 screen. Require a unique
next annotated start after A ends and by eight seconds from A onset.
B next is one. A repeating or any third role scores zero. Missing
follow-up means abstain. Whole-record duplicate screening and next
mark selection are retrospective. No evidence of silence or hearing.

Hypothesis: larger final gap relative to the median earlier gap
increases B's chance beyond turn history. A shared calling rhythm
and simple alternation are the strongest rivals. Compare a ridge
probability forecast clipped to [0,1] (penalty 1 on summed squares,
free intercept, training-only scaling) with and without the continuous
ratio. Use A duration and click count, elapsed time since B start,
B duration, marked A and B counts and distinct roles in 30 seconds
before A, whether B immediately preceded A, and B's prior start
interval (zero and a missing flag if no earlier B in that history).

Require at least four later dates with both outcomes, positive
coefficient and equal-date Brier gain >=.01, improvement on four
dates and strictly above the 95th percentile of 499 shifts of test
ratios within REC and A role (nonzero circular, singleton fixed,
numpy seed 669, training fixed). Too little coverage is inconclusive,
otherwise retire on any failure. Report deletion sensitivity, never B,
B if immediately preceding, 1.5 threshold instead of continuous ratio,
and restriction of test scoring to B explicitly focal, A nonfocal and
outcome focal field consistent with its role-1 status. Count other
roles separately and show what deleting those outcomes would change.
Keep prior predictions fixed in the subset checks. No new tuning.
