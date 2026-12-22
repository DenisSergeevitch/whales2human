# Does a late second start lead to a shorter last coda?

21 December 2026 · T02 · @eugeneasib with OpenAI Codex. Exploratory.
A coda is one annotated series. We use two consecutive codas of one
local role, including the intervening pause, as a proxy for a phrase.
These are sliding units, not independently established linguistic boundaries.

Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) discuss
duration matching despite different click counts. See #34, #151, #177,
#214, #219, #250, #338, #473, #533, and our #310, #319 and #519.
All observations were studied before. A screen of onsets, histories
and quality filters found about 290 four-row cases (259 rotatable),
versus 364 allowing intervening rows, and 16 cases on sw103a. We chose
the stricter adjacency screen before scoring final gaps or endpoints.

## Pairs

Read [S01](../SOURCES.md#s01-dominica-dialogues) 7228c8e (Sharma et al.,
DSWP and CETI, SHA-256 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2).
Use the seven development dates only and one view per date as in #519,
sw106a, sw114b, sw119a, sw061b, sw078a, sw085a, sw090a. Leave the six
spent dates out. Separately show [S19A](../SOURCES.md#s19a-retagged-deployment)
aab40e2 sw103a only (Assayag et al. / DSWP, SHA-256
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856,
2016-04-12, previously used). No pooling or claim of replication.
As in #519 read whole rows by original CSV line (header = 1), TsTo plus
active intervals. Exclude rows ending at or after the dive.py flag
minus 30 seconds across all views and roles before any other selection.
Unlisted tags unchanged. As a check repeat at the flag. Reject disputed
role 1 rows (another tag same day, role 1, equal count and each interval
strictly <2 ms apart). Other tags are used only to check credit.

Within full REC in onset order, take each consecutive quartet ending
with A2 then B2, exactly one role 1 and one specific other label. The
first two must be the same two roles once each, either order (A1 and B1
by role). Both start pairs must be >0 and ≤2 s apart with no tied starts
in REC. Own start-to-start intervals ≤10 s. A1 and B1 must end before
their own next onset, both ≥400 ms before B2. No disputed row. No
selection by actual overlap, click counts, or duration of A2 or B2
beyond the retrospective release and credit screens. Count each B2
only once. No substitution. Local labels do not verify identity.

## Primary challenge to a shared phrase clock

Let L1 and L2 be the signed lags B−A at first and second starts.
Let R=L2−L1 be the drift and C=duration(B2)−duration(A2).
The difference between whole spans (first start to second end) is
R+C. The difference between the two recording-clock endings is L2+C.
Equal last-coda lengths alone give C=0. A shared phrase duration
predicts C compensates R. A common ending predicts C compensates L2.

Hold all starts fixed. Within full REC × ordered (A2 role,B2 role),
in B2 onset order, rotate the **two final durations together** by
every cyclic offset including zero, excluding singleton blocks.
This preserves the full joint distribution of last-coda lengths,
their matching, the two start periods and drift. It breaks the link
between this pair of lengths and this particular drift. Test whether
the observed mean |R+C| is smaller than the average after rotation.
Score each date equally, report pooled and daily ms. The primary gain
is rotated minus actual. Only that excess is evidence of compensation.
This is a retrospective alignment test. It never forecasts with a future
endpoint. It can still reflect individual rhythm or shared activity.

Require ≥120 rotatable cases, ≥4 dates with ≥10 each, ≥10 ms gain,
one-sided inclusive upper rank ≤.05 using 19,999 independent uniform
block rotations (NumPy default_rng seed 10519, plus observed),
positive after deletion of each date and largest REC, with wrong sign
|R−C| giving less gain. Rebuild after excluding any pair with cross-role
clicks ≤2 ms apart among the four rows, and after keeping disjoint
quartets greedily by time within REC. Require positive on both when
≥30 rotatable, otherwise flag weak coverage. If supported in size but
missing primary gain or stability, retire the specific prediction.
Check power to detect a strong synthetic compensation by replacing C
with −R clipped to ±200 ms, on the same design.

Also show |L2+C| for a common end, |L2−C| as a decoy and |R| and |L2|
before the final codas. Report the subset with different final counts
and the subset with the same counts (rebuild blocks). Compare first
interval, last-coda duration and start-to-start period gaps with
rotations of B alone in the same groups. For first intervals use only
pairs with both defined. For comparisons of these single features,
rotate the entire B side together. These secondary contrasts cannot
rescue the primary. Show results by original first-pair order. A
rotation rank is a sensitivity check on dependent annotations.

## A separate prediction with no future endpoint

At B2 onset predict its duration. No future data from A2 or B2.
Baseline B1 duration. Use A1 duration as a simple forecast for A2.
Move the baseline a quarter of the way toward (i) A1 duration, (ii)
A1 duration minus R, (iii) A1 duration minus L2 or (iv) A1 duration
plus R. Limit each shift to ±50 ms and floor predicted durations
at zero. Score absolute errors on all eligible quartets, including
singletons. Show equal-date and pooled means, by date and on dropping
each day. The phrase rule (ii) must beat own and (i) by ≥5 ms each,
beat (iii) and (iv), remain better than own and (i) after removing
any day, and reach one-sided whole-date sign-flip ranks ≤.05 over own
and (i). Require ≥120 forecasts with ≥4 days of ≥10. Diagnose cases
where periods diverge and the internal click counts differ. Timing
the B2 start, transmission or hearing are outside the prediction.
Prior movement, propagation, missing labels and annotation errors
are unobserved. A purely retrospective win cannot establish following.

Run with Python 3.12 and NumPy. Print counts, first exclusions, source
locators, errors, comparisons and controls. Never publish event lists.

    python3 -IB experiments/paired_span.py S01.csv S19A.csv > audit.json

Preserve every primary result. Independently reconstruct the cases
and main numbers. Any further change requires a separate dated note.
