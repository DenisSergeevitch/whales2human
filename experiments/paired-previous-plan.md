# Does the previous call predict a reversal without wrapping time?

25 December 2026 · @loglapa with Codex · exploratory forecast audit

In [#2941](https://github.com/DenisSergeevitch/whales2human/pull/2941)
cyclically shifting a final-gap label beat keeping it on the call.
This can assign the last call to the first or bridge long breaks.
If a listener takes a few seconds to reverse, the previous local
ending should beat both the current ending and the mere presence
of a recent predecessor. Shared movement or call clustering could
explain the ranking. See the [listener guide](../theories/current/listener-summary.md).

## What could this study detect?

All #2941 outcomes known including nine reversals on two dates.
No new scores seen. Refit on two whole dates and predict the third
in all three ways. Keep S01, excerpts and all simultaneous views by
date. No reservation or unused holdout. Even unanimous favorable date
signs give at best 1/8 one-sided or 1/4 omitting one. Training data
overlap and whales may recur. We can audit how much of the shifted
advantage belongs to temporally eligible cases. We cannot rule out
a response or pass a translation check.

## Frozen cohort

Use [T-2670](paired-context-plan.md) and [helpers](paired_context.py)
with the same pinned S19A CSV and six S06 v2 prh10 files.
Copy [#436](paired-swing-plan.md) linkage. On 2015 March 19 (078a/c),
March 31 (090a/b), April 1 (091a/b), second minus first tag offsets
are −2466.838, −1449.715, −2000.202 s respectively. Use every S19A
row per tag across RECs. Start at TsTo, end after the first nClicks−1
ICIs. Require equal counts 3–41, positive gaps each agreeing within
.002000000001 s, and both endpoint differences within .5 s of offset.
Require degree one both ways across all roles. A has Focal 1 and Whale 1,
B Focal 0 and nonblank Whale other than 1. Both tags need an A credit
somewhere. Reject A matching any opposite wearer by count and gaps
even outside the clock window. Keep five clicks.

These are retrospective labels and whole-record clock screens. Neither
continuous paired audio nor independent verification of attachment,
speaker, direct arrivals, echoes, masking, drift or sensor delay is available.

Use repaired 10 Hz pressure via tools/s06.py (faults and end).
Keep half-open seconds from zero through upper bounds 35538, 36143,
36851, 32423, 31504, 29500 in listed tag order except 091b starts
at 5373. Mask tick 163460 on 078c and 64320 on 091a. Require both
tags agree on fourth gap strictly longer than third (tie false).
Issue at t = floor(10 × (B end + 1 s)). Displacement is last minus
first one-second median depth over 50 ticks ending inclusively at
t−100, t−50, t and t+50 (w,b,c,y). Exclude incomplete windows and
zero b or c. The event is c*y < 0. The high-risk class is abs(c)<.50 m
or b*c<0. Earlier control substitutes (w,b,c) for (b,c,y) and refits,
so its target includes the call. Forecast from truncated histories
and check changing test outcomes cannot alter predictions. Report later
B starts in (t,t+50] after prediction only.

## Frozen comparison

Order eligible links by B start then B line within B tag. First
is wrap. For all others take the immediately previous link. Require
strictly increasing starts and previous end ≤ current start on
both clocks, else overlap. If either start gap exceeds 10 seconds
(the sequence limit from [#2913](https://github.com/DenisSergeevitch/whales2human/pull/2913)),
classify as distant. Otherwise local. Never search past a failed
predecessor. Intervening unlinked marks are possible.

Among n training calls in the same risk class with s events,
predict p=(s+.5)/(n+1). For a refinement use (r+10p)/(m+10)
where m counts matching training calls of that risk and r their
events. Reproduce #2941 with all calls matching current flag and
separately all matching cyclic previous flag including wraps.
Primary forecast uses p outside local cases. Within local cases
match only other local calls with the same previous flag. Compare
two more refinements also reverting to p outside local cases,
one matching local status alone and one matching local status and
current flag. Use exact fractions. Repeat for earlier target.

Score squared probability error equally by call within date then
by date. Gain is p error minus primary error. Report all cases,
predecessors, times, flags, histories, predictions, events, losses,
training cells, exclusions, local wins/ties/losses, dates and each
date omitted from scoring without refitting. Decompose the original
cyclic advantage over all-call current by category with the same
weights (sum to full difference). Report descriptive one-sided sign
flips for gain. Rebuild separately with means, t ±5 ticks, .10 s
clock tolerance, prior weights 2 and 50, and local limit 5 s and
20 s. Report membership and gains.

Require at least 30 locals spanning two dates with ≥5 of each
previous flag overall, else insufficient. Retire if gain ≤0 or
primary fails to beat either local comparator. Candidate only if
gain ≥5% of p error, exceeds earlier gain, beats all-call current
and is positive on every date with locals and in each rerun.
Otherwise inconclusive. No tuning. Independent arithmetic check.
Confirm only on unused paired dives with continuous sound and
synchronized depth, verified callers and arrivals. Replay via
python3 -I experiments/paired_previous.py "$D".
