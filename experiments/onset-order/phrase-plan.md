# T02 · Do the shared openings in #1224 predict their own end?

@Nafarion with OpenAI Codex · 2026-12-22 · exploratory continuation
of the [15 matches](advance.md). The earlier experiment showed runs,
including 11/15 dual split prefixes and 23 scored regular and 27 split
decisions. I have seen those outcomes, the dated W03 examples, #161,
#272 and the titles of #257, #267, #593 and #595. The predictions
below are fixed before this analysis. No untouched test set.

## What counts as a phrase boundary?

Use [the preceding decision rule](advance-plan.md) unchanged on the same
pinned S01 views (106a, 114b, 119b, 061b, 078a, 085a, 090a), one per
development date. No spent dates or other tags. Hold 078a and 085a out
together as a sensitivity because their wearer repeats. Apply the S01
rule separately to S19A 103a. Reconstruct the seven corresponding S19A
views as a sensitivity only, collapsing zero intervals as in the 085a
audit. No pooling. Exclude S05 since its labels reset (#159).
This is about local annotations. Role identities, movement and true
click paths are unresolved.

At the current A5 decision, require matching first-five prefixes R/R
(regular) or S/S (split). Look back within the same REC for the
immediately preceding marked start of each role, within 16 s of its
current start. A previous round counts only if both previous prefixes
finished strictly before either current start, with unique starts,
uncontested first five marks (2 ms, through decision), and the same
form as now. Recurse to count consecutive rounds. The observed length
is a lower bound in the marked history, never proof of the true onset.
Distinguish an observed different preceding form from a missing or
ambiguous history. Freeze the count with future marks hidden.

Take the first next marked start of each role within 8 s of A5. Require
both opening fives and the original conflict screen. Censor missing,
tied, contested or incomplete returns. Score three mutually exclusive
outcomes: both repeat, both take the opposite named form, or the common
form breaks without that confirmed destination. Also record both leaving
the original form, including unclassified forms. Time the break by the
first changed row's start relative to A5, and a joint switch's completion
by the later new start. Classify retrospectively by their first five marks.
Disjoint starts need not mean silence. Also tabulate opposite switches
whose starts are at most 250 ms apart.

## Forward test

Hypothesis: after at least two observed matching rounds the next
return is more likely to break the pattern. Compare the Brier error
for any break, and separately the mean of the four cumulative Brier
errors for a break by 2, 4, 6 and 8 s. The latter refers only to
the next two returns and never extrapolates past a repetition.
Predict the three outcomes above by their most likely class, ties
in listed order. Report multiclass squared error (sum across classes).

For each held date, use all other S01 dates. Base distribution over
complete observed outcomes is the empirical distribution of the same
form and close-start flag (≤250 ms) plus four observations' weight
from all training rows, divided by cell size plus four. If no training
rows, abstain. After ≥2 rounds move 20% of remaining repeat mass to
breaks in the training panel's empirical distribution of break times
and destinations. With no training breaks abstain from this update.
Compare to always repeat and to shifting 20% toward repetition instead.
Show counts by length, strata and date. For 103a train on all seven.
For same-date alternate views, train on other S01 dates only.

Require ≥30 scores on ≥3 dates, ≥10 repeat flags, ≥5 breaks on flagged
rows across ≥3 dates, ≥.005 Brier gains on both break and timing vs
base, beat both rivals, positive gains after each date omission with
refitting and after grouping the two repeated-wearer dates. For the
time score rotate flags within REC and form in decision order (row
breaks ties), 9999 draws including zero offsets, sorted keys and Python
Random(1224). Require ≥15 rows in mixed blocks and upper tail ≤.05.
Require lower multiclass loss and ≥5 opposite switches on ≥3 dates for
a destination claim. For transfer require ≥10 scores and positive gains.
Stress-test using only close starts, observed preceding rounds, ≥250 ms
lead to both returns and ±2 ms non-role-1 offsets with reselection.
Report failures, counterexamples and the effect of unknown returns.
A loss retires this update. Insufficient coverage leaves inference open.
Independently recount the transitions from source. Run
`python3 -I experiments/onset-order/phrase.py S01.csv S19A.csv --details`.

## After the primary score

The time gain was .008959 but removing March 19 reversed it. On the
alternate view the reader stopped before any aggregate score because
row 396 declares 54 clicks and the table only has 40 gap fields. In
that sensitivity cap the gap list at 40, keep the planned zero collapse
and also remove all REC excerpts with fewer positive gaps across the
40 columns than declared (396, 1637, 1802). Never infer silence from
the missing marks. See [the audit](../../theories/current/audience-identity.md).
Print actual time bins by flag, median delay conditional on an observed
break and descriptive per-window scores. Compare to the unstratified
training distribution as a post-score check on the context baseline.
