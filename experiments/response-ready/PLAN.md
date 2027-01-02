# Could we issue an opening forecast on a new synchronized pair?

2 January 2027 · provisional local T02 design by @maximlafe with Codex.
No field outcomes used. [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8122272881)
asks about a one-second horizon. [#4009](https://github.com/DenisSergeevitch/whales2human/pull/4009)
predicted pace conditional on a start. Here the endpoint is occurrence.
[Joining review](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/current/joining-summary.md#next-test):
do not re-cut S19A or S04 for this outcome. The same known dates remain
ineligible. Audit only the aggregate time-screen results in #5562.
No new recordings, outreach, reservation, or inference about whales.

Prospective design. One preselected ordered pair and one view per encounter.
Use direct arrival times of A's first three clicks at the location of B,
in milliseconds on the response time scale. Issue when click three and
the two source assignments are available, at most 100 ms after arrival
of click three. Source evidence must be independent of synchrony and
loudness, both wearers confirmed, competing paths checked. Require
each opening gap to stay within 25–500 ms across ±e per timestamp.
Take e from independent bounds on the clock, marking and travel times.
Unknown e or missing evidence means abstain. Require continuous
observation of both animals and usable sound and motion for 60 s before
issue and the full next second with margin 2e. Missing follow-up is
unscorable. Never infer absence from a gap. Use preselected 1 s windows
in issue order, skip later overlapping windows. Reuse an encounter only
in its own date group. No date split across tuning and testing.

Endpoint: B makes a new start strictly after issue and at most one
second later. Use the first subsequent independently attributed start.
For a relative time d the conservative interval is [d−2e,d+2e].
Discard uncertain order or a possible crossing of either endpoint.
No later start can be scored as zero only under exhaustive observation.
The cue features use only the two incoming gaps. Record a previous
start distance and count over 60 s, B's earlier vertical speed, and
the number of other nearby calls available at issue. Never select
a particular recipient by who started next.

A prospective exploratory comparison would hold out whole dates. Use
a ridge logistic model on B's history and shared activity vs the same
model plus log first and second gaps. Compare mean Brier loss per date.
Require a decrease on average and across a majority of held-out dates.
At least three independent date groups with both classes in every train
split are needed even to run this diagnostic. This is a feasibility
minimum, not a power calculation. Synthetic examples below only exercise
the rules. Do not advance a biological claim without a separate plan,
sample-size study, clock extremes, pre-cue and within-bout controls,
verified coverage, and held-out encounters.

Implementation conventions before synthetic scores · 2 January.
Use one row per opportunity, one ordered pair per encounter throughout.
Guard against an uncertain preceding B start crossing the decision, and
require a confirmed complete list in the previous 60 seconds. If no
start in those 60 seconds code recency as 60 s and count as zero. Issue
using pre-issue information alone. Exclude overlapping issue windows
before evaluating outcomes. Unknown or unobserved follow-up stays out
of both denominators for scoring but remains in the issued count. All
time units are integer ms. Keep whole dates and encounters together
using one grouping key per connected set. Standardize features by
training means and population deviations (floor 1e-8), include an
intercept. Minimize summed logistic loss plus half the squared slopes
with Newton updates, clipping the linear predictor at ±30 for stability,
50 iterations maximum, step tolerance 1e-8. Average event losses within
each held-out group then weight groups equally. Report the difference
history minus extended, positive favors the added gaps. No outcome-
dependent threshold tuning. The model omits many shared influences.
