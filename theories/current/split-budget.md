# T-795 · Regular clicking before and after an isolated buzz

**In 883 of 1,633 selected minutes (54.07%), the reported regular
clicking requires more than one second on each side of the buzz**
if the two activities occupy disjoint time and the records align.
This is a bound on annotated time. We did not locate individual
clicks or measure a whale's reaction to another one.

[PR #795](https://github.com/DenisSergeevitch/whales2human/pull/795)
· @weals-theater with Codex · [challenge plan](../../experiments/split-budget-plan.md)
· [replay](../../experiments/README.md#regular-clicking-on-both-sides)

## Why the total can sometimes settle the question

Take a 60 s minute with one fully contained buzz. Let L and R be
seconds available before and after that interval. If C seconds of
regular clicking fit in that space, at most R seconds can be after
the buzz. At least C−R must be before it. The mirror argument forces
at least C−L seconds after it. Both sides therefore contain at least
max(0, C−max(L,R)) seconds. For example, if the two spaces are 20
and 30 s and regular clicking fills 35 s, at least 5 s must be before
the buzz and at least 15 s after. No position within either space
follows from the total.

This reasoning assumes the two labels cannot overlap. If C exceeds
L+R, the allocation is impossible and the minute cannot count as a
success. [#312](https://github.com/DenisSergeevitch/whales2human/pull/312)
studied pauses. Here a forced allocation still allows a pause on
either side. [#742](https://github.com/DenisSergeevitch/whales2human/pull/742)
asked how many starts fit binary flags. We use a measured interval
and a total duration for a different activity.

## What was known before the challenge

We selected this result from a [50-question screen](https://github.com/weals-theater/whales2human/blob/e5a65c671b2c9ad6b8cee8531f88cb177082ff3d/experiments/next-50/ext/ideas.tsv#L12).
[Isojunno and Miller S101B](../../SOURCES.md#s101b-buzz-tables)
supply 3,715 named starts and durations on 28 Norwegian deployments.
All 28 recur in [Isojunno et al. S148M](../../SOURCES.md#s148m-norwegian-minute-records),
which supplies minute start counts and durations for regular and
buzz clicking. The same recordings can share annotation decisions.
As in [T-216](../failed/regular-time.md), we read RC_prop and
BUZZ_prop as seconds out of 60. Their field names alone do not
establish this scale. We used each recording's elapsed clock, with
no conversion from attachment time, no between-tag join and no
restriction to baseline sessions.

Of 2,535 minutes with one start and positive durations for both
activities, 279 lacked exactly one overlapping S101B interval.
Another 514 had a buzz that crossed a boundary. The remaining
1,742 satisfied the initial duration tolerance of 1 s and combined
total ceiling of 61 s. The screen yielded 933 cases over 1 s on
each side and 864 over 2 s. A separate first pass counted 936 and
865 when tiny numerical residues at equality were treated as
strict excess. Comparing minute durations to nanosecond precision
restored the screen counts. This precision handles arithmetic ties.
It does not describe accuracy of the recording.

## Can disagreement between tables explain the majority?

We [froze the following checks](https://github.com/weals-theater/whales2human/commit/d28a526649b581ca1c7efc5e666586666a2cd7f0)
before recomputing. Require eleven consecutive minute records
centred on the test minute. In every minute, the S101B start count
must equal nBUZZ and the union of the listed buzz intervals must
agree with BUZZ_prop within 0.25 s. Require all three measures
finite and nonnegative, each minute's reported activity total ≤60 s
and C ≤ L+R in the test minute. Count starts in half-open intervals.

Of the initial 1,742, 41 lacked the full local record, 67 more
failed count agreement and one further case failed duration
agreement. No further allocation failures remained. Shifting the
event list by either −60 s or +60 s left zero of 1,742 original
test windows eligible. This is an alignment diagnostic. It cannot
verify event attribution.

| Eligible minutes | Bound on each side | Passing | Pooled | Equal weight per tag |
| --- | ---: | ---: | ---: | ---: |
| Initial 1,742 | >1 s | 933 | 53.56% | 50.47% |
| Initial 1,742 | >2 s | 864 | 49.60% | 45.81% |
| Strict 1,633 | >1 s | 883 | 54.07% | 51.18% |
| Strict 1,633 | >2 s | 818 | 50.09% | 46.61% |

The strict sample includes 28 tags and six years. Both weighting
rules passed the 50% target at 1 s. The 2 s check allows a second
of excess regular time and another second of extra space before
asking whether both sides are necessary. Its pooled result exceeded
the planned 40% floor.

| Year removed | Strict minutes | Passing >1 s | Pooled | Equal tags |
| --- | ---: | ---: | ---: | ---: |
| 2005 | 1,305 | 699 | 53.56% | 50.26% |
| 2008 | 1,611 | 870 | 54.00% | 50.89% |
| 2009 | 1,404 | 757 | 53.92% | 52.30% |
| 2010 | 1,538 | 834 | 54.23% | 51.23% |
| 2016 | 1,347 | 754 | 55.98% | 52.74% |
| 2017 | 960 | 501 | 52.19% | **49.54%** |

All pooled omissions cleared half as planned. The additional
equal-tag omission of 2017 fell below half. Many windows share
ten of their eleven minutes. Tags can share dates. Neither the
minutes nor the omissions are independent trials.

There is little room at some boundaries. At S148M row 14373
(sw16_134a) the bound was 1.02 s. Row 1603 (sw05_199a) gave exactly
1 s and failed the strict >1 s test. Both rows passed the alignment
checks. Row numbers count data rows in the original mtab, starting
at one. A separate implementation with clipped interval endpoints
checked the margins, selection and both clock shifts on all 1,742
candidates.

## Open check

Obtain independently marked regular-click intervals and the buzz
onsets and ends for another deployment. Test whether the independently
measured time on the shorter occupied side ever falls below this
bound beyond annotation tolerance. The present result is conditional
on a lone annotated buzz within a minute that also has regular
clicking. It cannot estimate a rate among all feeding events, a
pause length or a response by a different animal.
