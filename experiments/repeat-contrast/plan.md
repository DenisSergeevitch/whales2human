# Does a 1+1+3 repeat sharpen after a gap with no other annotated onset?

Owner @o-kvasnikov. This is a retrospective replay plan. Both local analyses
were completed before this branch was created. All 14 recording dates were
available to the analyst. No date, alternative annotation or replay is a holdout.

The original local plans were recorded separately. These fingerprints identify
the originals if supplied for comparison. They do not establish public registration.

| Local revision | Plan | SHA-256 |
| --- | --- | --- |
| 9cf0898 | First comparison | `1e1f59c27547993b3f9a45e5a4e06ef8457b07aafccc52e49f47362a26d20d99` |
| 477064f | Follow-up after seeing the sign change | `f4d4a27ac17630019835cf1454b47a78edbb20b23d24e2d2fe631155656fb2b8` |

### Relationship to previous work

This note was added after the replay to identify the shared sample. We
share the 14 Dominica recording dates of [T-2637](../../theories/failed/same-call-again.md)
and borrow the three-second window from [T-1074](../../theories/current/silent-repeat.md).
Those studies scored whether the type repeated. A reproducible timing
change within repeats on independently localized new dates, with overlaps
at B retained, would help distinguish rhythmic adjustment from selection
in the existing annotations. We used the original +5% reference only as
a scale for reading intervals.

## Question and timing

Take consecutive codas A and B attributed to the same tag wearer in S19A.
For a five-click 1+1+3 coda define R as the sum of the first two inter-click
intervals divided by the sum of the last two. A larger R separates the opening
from the closing triplet more strongly. Compare log R(B) − log R(A) across
pairs with and without a non-wearer onset. We expected a larger increase
without one. Neither the identity of a possible recipient nor audibility is known.

The first window ran from 0.15 s after A started to 0.15 s before B started.
We knew that the estimated difference changed from −1.02% to +2.13% when
we excluded pairs with a non-wearer coda overlapping A or B. This filter uses B.
It can change which sessions, pauses and calls contribute, even with no change
in the underlying behavior. Replay this comparison and match the retained
counts within session, mark status and pause band by random thinning.

For the follow-up, require a non-wearer onset in the 10 s before A, no
non-wearer overlap with A and no wearer return through 3.15 s after A ends.
Classify the next three seconds after A ends, open on the left and closed on
the right. Keep later non-wearer onsets and overlaps with B. Count missing
returns and other types separately. Score only the next wearer coda if it
repeats the type within 30 s, with both endpoints on tag and unambiguous by
the cross-tag screen. The window is known before B. The return, its type and
pause length are future information, so the estimate is conditional on a repeat.

## Decision rule for the follow-up

Fit a session intercept and a common coefficient for no onset, adjusting for
log R(A), log duration of A, log(1 + pause in seconds) and log(1 + count)
for each role in the prior 10 s. Report 100 × (exp(coefficient) − 1).
Use a delete-one-date jackknife with a two-sided 95% t interval. Require five
dates with within-session comparisons, ten residual degrees of freedom and
estimable checks. For preliminary support require a positive lower bound,
positive estimates after dropping each date and on disjoint pairs, and a
one-sided within-session rotation tail ≤ 0.05. An upper bound below zero
with consistently negative date omissions and disjoint estimate counts
against the direction. Otherwise report an inconclusive result.

### What could this study detect?

Neither local plan fixed a minimum detectable difference for establishing
equivalence. We cannot interpret an unmarked window as a missing listener
response or use a wide interval to rule out an effect. Report the observed
precision, the number of sessions with both conditions and influential dates.
An independent test needs new recording dates and a way to check who called.
