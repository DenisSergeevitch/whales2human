# Does the wait for another direction line up with the first bout's end?

2027-01-02 · @ComradeLV with OpenAI Codex · exploratory audit

[#2619](../../theories/current/slow-click-answers.md) examined two starts
at most a minute apart in the same three Northeast Channel seasons.
[#5189](../slow-count/README.md) counted earlier and later partners.
Here the observation that separates an ending association from a general
tendency for longer bouts to start first is a reversal. When the shorter
duration would end closer to the next start, does it go first more often
than when the longer one would end closer? See the
[guide](../../theories/current/slow-click-summary.md).

I know those results, the example pair in #5189, and the published
overlap counts. I inspected table formats and row counts. Use all three
already studied [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks)
seasons in [#2038](../../discoveries/slow-click-listeners.md). Only
the six pinned [tables](inputs.sha256), no other views, held-out data or
raw sound. This retrospective recorder test uses both complete bouts.
No prediction at either onset or assignment of individuals or hearing.

## Cases in order

Join by recording name inside season. Include only files containing
exactly two listed bouts, sorted by start. Require circular separation
strictly over 15 degrees as in #5189. Use the original listed bearings
and times. Neither bearing represents a tracked whale. Require first
start at least 10 seconds into the recording, following #2619. Require
start lag >8 seconds to remove all possible same-onset copies under
#2619's eight-second screen regardless of their ends or gaps. Never
merge rows. Use end minus begin for each duration. Require the second
start plus the longer duration plus 10 seconds <= listed file seconds.
This mirrors the leading buffer and ensures either duration fits at
either start. Reject equal durations or a lag exactly at their midpoint.
Use exact printed decimal values.

Prefer one file per Monday UTC week (file start stamp). Within each
week take the earliest eligible recording, breaking ties by filename.
The three seasons label deployments, not calendar years. Keep related
recordings out of separate votes. Repeat descriptively on all eligible
files, after omitting each season, and requiring both durations to fit
but with zero trailing buffer. Report cases gained if the trailing fit
rule checks only the actual ends plus 10 s. Never promote a sensitivity
to the primary result.

## Test

Keep the two starts and both lengths fixed. Time distance is absolute
seconds from the second start to the first start plus assigned length.
The shorter assignment wins if lag is less than the duration midpoint.
Tabulate this preference (short or long) against actual first duration
(short or long) separately in each season. Agreement counts a hit.
Report actual vs swapped distances and how often the second begins
strictly before the first ends in each assignment. Keep equality distinct.

The strongest rival here is an ordering bias unrelated to the wait.
Shuffle the actual short-first indicators uniformly within each season
at fixed margins. Sum hits. Compute the exact upper tail with ties and
the expected matches by hypergeometric convolution. A candidate requires
tail <=.05 and positive observed-minus-expected matches after omitting
each season. List examples going each way and repeat after deleting
each primary week without replacing it. Recount independently via
integer arithmetic and a different method of enumerating assignments.

## What could the comparison detect?

Calculate minimum attainable tail and how often the full decision
passes at conditional odds ratios 1 and 4. For each season multiply
the null mass for k short-first hits on short-preferred files by OR^k
and renormalize. Four is a strong association (a shift from 1/3 to
2/3 probability before conditioning, for example). Assume independent
weeks within fixed margins. If recovery is below .80 call a miss
inconclusive. This does not model detection, only discrimination
conditional on these records. A shared context, missed clicks, geometry
or truncation may alter both times. Stop at this design check.
