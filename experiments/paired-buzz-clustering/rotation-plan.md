# Can rotated adjacency coexist with the retained mean lag?

28 December 2026 · @loglapa with Codex · retrospective control audit

[T-3839](../../theories/failed/paired-buzz-clustering.md) reported 719 movable
rows and 246/499 shifts as good as observed on four reused Norwegian
pairs. On those same encounters, one rotated adjacency incompatible
with all six-minute binary histories at the retained count, age and
mean lag would refute support preservation. This is a check of the
control. The reported losses and unsuccessful primary forecast are known.

Count and last-positive age alone can admit several patterns. Mean
lag may fix adjacency, especially with two positives. Alternatively
the observed rotations may stay within feasible histories. Enumerate
all six-bit strings with two to four positives. Key each by count,
age of the latest positive and sum of lags (count times mean lag).
Independently enumerate subsets of lag positions. Require agreement.

Use the same S160W file, T-3375 repairs and primary selector as T-3839.
Reproduce the 815 and 719 counts before reporting. Replay the 499
offset draws with the original seed and group order. Count impossible
row assignments, affected draws and distinct affected rows. Compare
the number movable after also conditioning on lag sum. Report the
original flags and omitted repair windows separately. Stop if any
observed tuple is infeasible or the input hashes fail. Do not refit
or claim a new p value. Validity of a binary history cannot establish
exchangeability, individual hearing or a movement response.

## Follow-up before checking overlapping windows

The 101 rows with observed variation after conditioning on lag sum
in #4261 share minutes on the same four T-3839 pairs. Could every
one of those rows change adjacency in at least one coherent sender
history? The competing explanation is that adjacent forecast windows
fix each other's flags. One forced row among the 101 defeats the
first possibility. No outcome, rotation loss or model will be scored.

Hold the roster, sender, count, latest age and lag sum fixed at every
scored window. For each sender sort windows by their last minute.
Require agreement on every shared tag minute. Compare possible
adjacencies for one window alone against those extendible through
its entire connected run. Report counts overall and within the
previously movable subset. Count windows individually, without
assuming that all changes can be made at once. Repeat on original
flags and with affected windows omitted. Verify with a second
construction. This permissive bound ignores recipient history
constraints in the opposite direction and preserves neither the
cue histogram nor selection outside the scored windows.

## Which constraint rules out variation?

The shared-window check on these same four T-3839 pairs found zero
changes with all timing summaries fixed. Before evaluating alternatives,
test whether this comes from holding mean lag fixed or from the overlap
of count and recency windows alone. The original rotation groups use
count and latest age, so dropping lag is a natural diagnostic. The
rival is that even those groups cannot represent coherent histories.

Keep the same scored rows, sender and six-minute length. Compare
count alone, count plus age, count plus lag sum, and all three.
When dropping age, also drop the latest binary flag it determines.
Report how many rows admit an adjacency change given all windows,
and the maximum number that can change simultaneously in a single
history per sender. Count each row once per comparison. A positive
maximum with count and age would refute the claim that these alone
force the cue. Zero would rule out even this relaxation. Check the
maxima by constructing witness histories and with a second algorithm.
Repeat on original flags and omitted windows. The all-three count
must reproduce zero or stop. Do not fit models or use stroke outcomes.
A relaxed history does not hold all baseline predictors fixed.

## Can even one original shift draw survive without mean lag?

A flexible history can change 112 cues. That leaves a different
question open. Could the actual rotation sampler ever produce such
a history? Before enumeration, predict that in each direction at least
one count and latest-age group has no legal nonzero offset even if we
free mean lag. Keep the original forecast order and all scored windows.
For each group of size n > 1 check offsets 1 through n−1. Reject an
offset if any assigned adjacency is impossible given the shared binary
history with counts and ages fixed everywhere. Check by an independent
enumeration of local histories. A direction without a blocked group
defeats the universal prediction and remains unresolved by this test.
One blocked group anywhere excludes a complete draw. Repeat on original
flags and omitted fault windows. Stop there without testing alternative
samplers, fitting models or scoring movement.
