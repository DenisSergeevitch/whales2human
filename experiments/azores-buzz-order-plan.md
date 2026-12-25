# Does the more recent feeding buzz forecast more variable vertical motion?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Within two consecutive one-minute segments with buzzes in exactly
one, I expect **more** variable vertical velocity next minute if
buzzing was in the later segment. A pursuit may leave the wearer
maneuvering. The alternative is that movement itself already carries
the useful information, or the association works equally well backward.

[Pérez-Jorge and colleagues](https://doi.org/10.1186/s40462-023-00393-2)
predicted prey capture attempts from movement. Here the target is
a later movement summary. [#340](https://github.com/DenisSergeevitch/whales2human/pull/340)
used these minutes as substitutes in a Norwegian comparison and
[#577](https://github.com/DenisSergeevitch/whales2human/pull/577)
screened overlap. The Azores records do not overlap in time. The
authors attributed the buzzes to the wearer. There is no second
identified caller, recipient or test of hearing.

## Cases and clock

Use [S340A](https://doi.org/10.1594/PANGAEA.964726), Pérez-Jorge et al.
2024, CC BY 4.0, UTF-8 tab export SHA-256
`48c17b4e8dc413f1158f98934f13f17986e67b4586e1002bf1a426cf0bfbbd54`.
I saw schema, coverage, timestamp gaps and previous uses before this
plan. No scores for this question. Only DDU 60 s, one row per event
and published minute. No mixing parallel segment lengths. Require
four same-event, same-dive rows exactly 60 seconds apart on the
published clock, A B C D. Require finite depth, nonnegative finite
depth and vertical velocity variances, and nonnegative integer
buzz counts in B and C. Require usable movement in A and D too.
Missing rows mean abstention. Do not bridge gaps. Count every C,
including overlapping windows. Ignore the dive phase labels.

At the end of C, if exactly one of B and C has a positive count,
predict log(1 + published vertical velocity variance) during D.
No use of A or D in the forward inputs. This is conditional on
available follow-up in the same dive. Time labels have minute
precision and do not locate a buzz or its end within a minute.
Selection of dives in the released archive can itself depend on
foraging. These limits preclude a real-time claim.

## Frozen comparison

Train on 2017–18, apply once to 2019. Keep overnight records together.
Baseline inputs are C mean depth, C minus B mean depth, absolute
value of that difference, log(1 + depth variance) and log(1 + vertical
velocity variance) separately in B and C, and log(1 + combined buzz
count). Add 1 if C contained the buzzes, 0 otherwise. Natural logs.
Give training events equal weight, then windows equal weight within
event. Standardize by training weighted mean and population SD.
Drop constant columns. Minimize weighted MSE plus .01 times the
sum of squared standardized slopes with free intercept. Floor each
prediction at zero. Also score copying the outcome variable from C.

Score squared error, first within event, then equally across events.
Gain is base minus augmented error, relative gain divides by base.
Compare swapping the flag on test rows without refitting. Separately
reverse every window to D C B A, refit both rules in the same years,
score against A and compare relative gains. This diagnostic asks
whether either edge of the buzz period predicts its nearest neighbor.
Report per-event errors, wins and losses, pooled errors, largest
weighted help and harm and deleting each test event without refitting.
Enumerate all sign flips of event gains, counting ties within 1e-12
for a one-sided descriptive tail. Five events limit inference.

Require at least 100 cases in each split and all five 2019 records
with both orders. Otherwise inconclusive. Retire if the primary
gain or fitted cue slope is nonpositive. To advance require at least
1% relative gain, strictly positive gain on each test event, lower
error than copying C and swapping the cue, and higher relative gain
than backward. Otherwise inconclusive. No search for replacement
cutoffs. Check the decisions and scores with an independent reader
and solver on the same table. Run `python3 -I experiments/azores_order.py FILE`
with NumPy and the pinned text export.
