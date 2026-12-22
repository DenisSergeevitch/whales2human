# Does one role missing its beat warn of another miss?

@weals-theater with OpenAI Codex · Before scoring · Exploratory
[Shared rhythm](../theories/current/shared-rhythm.md)

Predict a loss of timing precision **in either direction**. If A's
start-to-start interval falls outside 75–125% of A's previous one,
increase the odds that B's upcoming interval falls outside 75–125% of
B's own last interval. An early A and a late B count as two misses.
This differs from late-cue phase (#178), signed changes to B's expected
start (#376), reversed overlaps (#569), matching opening changes
(#583), the next opening (#559) and detecting A's start (#562).
The recordings and related results are familiar.

## Clock and eligibility

Use [S19A](../SOURCES.md#s19a-retagged-deployment) local Whale roles.
One tag per date, no crossing REC. Development sw106a, 114b, 119a,
061b, 078a, 085a, 090a. Freeze code before the separate replay on
091a, 097a, 100b, 103a, 115b, 133a, 134a. All exploratory.

For any B start at t, let P be B's most recent start interval. Decide
at t + P/2, provided no later B has yet started. Take the first
different role A starting in (t, t + P/2]. Require **exactly one**
other onset in that interval. Use A's two latest intervals ending
there and B's two latest through t. Each of these four intervals must
be 0.5–8 s. Require unique onset times from t − 16 s through the
decision. Stop 30 s before known releases in dive.py. Work only from
onsets and local labels. Given B's first subsequent mark is unique,
at least 100 ms after the decision and within 12 s of t, score the
two-sided miss. Count intervening starts, never skip an early B or
treat an absent mark as silence.

## Forecast and failure

Leave one date out for development, then train on all development
dates for the later replay. Use the 25 nearest training cases, breaking
ties by source row of B. Distance sums absolute differences in log B
period P, log ratio P / previous B period, its absolute value, log
current A period, A's offset from t divided by P and log(1 + other
starts in [t − 8 s,t)). Log means natural log. Predict B miss rate
with one added miss and one hit. Double these odds if A missed and
otherwise leave them. Also report the same model allowing distance
to include the absolute log ratio of A's periods.

Time-varying shared activity could make both clocks irregular. Replace
the cue by all cyclic shifts within REC and ordered role pair. Average
loss over offsets including zero, keeping all other predictions fixed.
Also compare forcing the odds adjustment everywhere, and its expected
loss with the same number of alerts randomly relocated within each date.
Report earlier versus later misses, before and after counts, pooled
and equal-date Brier, date omissions and the best common odds multiplier
from 1 to 3 in steps of 0.05 in hindsight. Give individual misses.

Separately require no reused marks (earliest t first within REC),
disjoint binary focal classes for the two sets of marks, median positive
IPI of each role's latest mark >0.10 ms apart with B return nearer B,
and no disputed row (equal count and all gaps within 2 ms on another
tag that day). Also check exactly two roles in the 16 s history and
no intervening start between decision and B return. These audits may
use later labels and cannot serve as predictors.

Require 40 choices on four development dates, 10 alerts and 10 quiet
forecasts, else inconclusive. Need 0.005 equal-date Brier saved over
history, positive after dropping any date and better than each shifted,
random and always-on control. Retire on any miss with support. Require
a positive later gain for any lead. Recount the key comparisons with
a separate implementation. Labels, travel paths, hearing and missing
marks limit interpretation throughout.
