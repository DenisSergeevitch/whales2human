# Does the other voice keep the beat when a click is overdue?

21 December 2026 · @eugeneasib with OpenAI Codex · T02, exploratory.
The local plan precedes these scores. Earlier studies including our #310 and
#319 used this material. No blind biological replication. Unlike #36 (the
opening), #105 (entry), #231 and #242 (a present click), #359 (end to start)
and #482 (a whole turn), predict the next interval of a voice already
clicking. This tests one mechanism, not the W03 switch at the first click.

## Two predictions on a recorder clock

1. **Same phase.** B's next marked click should be easier to time if we
   nudge B's own forecast toward a beat extrapolated from A. Independent
   rhythms with similar pace are the rival. Without this gain and a loss
   of it when A's grid is displaced, do not infer a shared grid.
2. **Repair.** When A misses a deadline, B should align more strongly
   with the projected beat. Only applying the nudge on overdue trials
   must improve on both never and always applying it. This conditional
   rule is the operational information test. A normal ending, slowing
   rhythm or missed annotation can imitate the cue. Require a separate
   check on holes bracketed by actual marks before calling it skip-specific.

Use the original bytes of Sharma et al., CETI / DSWP S01 7228c8e,
SHA-256 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2.
One view per development day, as in #319, sw106a, sw114b, sw119a, sw061b,
sw078a, sw085a, sw090a. Leave six spent dates out. Separately describe
Assayag et al. / DSWP S19A aab40e2 sw103a only (12 April 2016, also used),
SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Never combine panels. Count CSV lines from header 1. Within exact REC use
TsTo and sum only nClicks−1 intervals. Exclude entire rows ending at or
after the dive.py flag minus 30 seconds, all roles, all views before
selection. Leave unlisted tags alone. Repeat with no margin. As in #319
flag disputed role 1 credits on another tag that day with equal count
and every gap <2 ms apart. Use these for exclusion only. Other tags never
score. Roles are local labels. Neither identity nor hearing is established.
Tag and disputed-credit screens are retrospective quality checks.

## Opportunities, fixed before evaluating B

For every A row consider every click k≥3 with both previous gaps in
[30,300] ms, larger ≤1.2 times smaller. Let t be that click and P the
mean of those two gaps. Log how often A continues within [.75,1.25]P,
earlier, later or has no subsequent mark in its row. Compare with using
the last gap alone. At D=t+1.25P the next A mark is on time if in that
window, overdue if none by D. Abstain if early, or another mark of A
also occurred by D after the timely one. Never wait for a later A mark
to classify overdue. Abstain if a different row of A's role clicked
from t−2P through D. Exclude disputed A. No future form, length or end
used in the trigger. Annotation boundaries are supplied, not detected live.

At D take the latest click b of a different role in that REC at or
before D. Require exactly one of A and B role 1. No ties at b, no
disputed B, and no third row's marks in [t−2P,D]. Do not backfill.
B must already have two clicks and last gap Q in [30,300] ms.
Require x=b+Q ≥ D+P/8 so even the strongest forecast advance is
not in the past. Keep the first qualifying D per (B row, B index),
breaking ties by A row then k. No moving on to a later B click if
the immediate next one is missing. Score timing only when that mark
exists in the same B row. Count unscored targets in each class.
Thus this is conditional timing, not a forecast of whether B continues.

## Score, controls, falsification

Nearest point g on t+nP to x (earlier wins ties). Predict x+(g−x)/4,
versus x. Primary scores in ms are mean absolute error of own minus
always, own minus overdue-only and always minus overdue-only, over the
same targets. A positive difference favors the proposed rule. Give
dates equal weight. Show pooled counts, date scores, leave-one-date
and largest REC omissions. Enumerate one-sided whole-date sign flips
as sensitivity, not a population test. Compare same-phase and overdue-
only rules to the corresponding nudges toward a half-period offset and
toward .8P and 1.2P grids anchored at t. Clip to D if necessary.
These keep B's history, A's rough speed, overlap and activity fixed.
Report results without A/B pairs sharing any clicks within 2 ms (post hoc
quality filter on whole rows), and with ≥50 ms from D to actual B target.
Report by k (3,4,5,6+) for possible ending confounding. No training.

Require ≥100 timed targets on ≥4 days with ≥10 each for shared phase.
Require ≥30 overdue timed targets and ≥30 timely, both observed on ≥4
common days for repair. Demand ≥1 ms equal-day gain for each applicable
comparison with own or always, positive after every day deletion and both
quality filters, better than all decoys and sign-flip rank ≤.05. Otherwise
retire a supported-size rule or mark it inconclusive if below support.
A qualitative positive control replaces each existing target by the
projected beat (first ≥D if nearest is earlier), separately on all and
only overdue cases (others follow x). Check the scorer senses this
injection. These checks do not estimate real-world power.

## What could actually be a skipped click?

On all regular, undisputed A prefixes, independent of whether B qualifies,
count next gaps in [1.75,2.25]P and those also followed by an ordinary
[.75,1.25]P gap. For equal-width flanks count [1.25,1.75)P and
(2.25,2.75]P separately. Print source rows and k for double gaps.
For a positive control hide exactly the next mark where it was on time
and had a successor. Count doubles recovered and recovery with a normal
following gap. For actual double gaps tally other-role marks within P/4
of the nominal missing beat before the deadline, and after D but before A
resumes. The former cannot establish a reaction to the missed deadline.
Report how many timed overdue forecasts actually have a double and a
normal following gap. Below 10 such timed targets on ≥3 dates, skip-
specific inference is unsupported regardless of the broader score.
Even above that floor require separate positive gain on those cases and
continuous audio with independent callers before any biological claim.
No data here verify silence, propagation delays, prior movement or intent.

Replay with Python 3.12, no third-party packages, from the repository root.

    python3 -I experiments/overdue_beat.py S01.csv S19A.csv > audit.json

Print exclusions, scores, controls and case locators. Keep inputs and event
lists private. Recount the central comparisons separately. Record any
amendments before using them and preserve the first results.
