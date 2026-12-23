# T02 · Does the opening predict length, the ending identity and the sender timing?

2026-12-22 · @Nafarion with OpenAI Codex. Exploratory follow-up to
#1360. We know its 8i advantage and selection checks, W04, #158,
#165, #486 and the reused dates. We inspected tag and role coverage.
No independent replication. No linking old catalogue IDs to REC order.

## Same completed series, two labels

Use S01 2005–10 as in #1275, types 7i, 8i, 9i, names on two or more
dates per type. Compare disjoint first and last three log gaps and
their centered shapes on identical trials. Predict the count class
by nearest class profile (equal dates within ID then IDs within
class) without the test date. The opening uses through click four.
Final membership is known retrospectively. The ending is a benchmark
only. Predict the ID within the given type by nearest date-balanced
profile as before. Split Euclidean ties within 1e-10. Average hits
within ID-day, days per ID, IDs per type, types equally.

Require opening raw count accuracy five points above both closing
and 1/3. Require centered ending ID five points above opening and
uniform guessing, with gains over opening in two types and positive
after deleting any type. Require 75 calls, eight dates. Also show
count recognition after excluding the test ID as well as date.
To check a prefix without selection on eventual type, on all screened
historical calls with four or more clicks classify reaching seven at
click four by leave-day-out ridge (below). Compare mean log gap only
to adding the first three centered logs. Require .005 lower Brier.
This is broader than W04's two long gaps. Do not infer advance intent.

## Same listener, different source

Require independently assigned sender and listener, two senders per
listener and at least three dates for an individual claim. Inventory
S19A development tags 106a 114b 119b 061b 078a 085a 090a, one view
each, no spent dates. Check IDs before using them. If unavailable,
score only a local role proxy. Do not promote local IDs to names.

Use #1287's zero collapse and three REC exclusions. On the wearer's
clock, A is a non-1 role producing a clear five-click call. B is
role 1. At the final marked click (retrospective boundary) require
two B starts within 16 s with latest within eight, no B call or
other A call ongoing at issue, no B onset since A onset. Score
only the first later B start observed within eight seconds. Exclude
tied cue or target starts. This estimates conditional timing only.

Predict seconds to B onset. Context uses B recency, previous period,
counts of B and other starts in eight seconds, cue duration and
1+1+3 label. Require an earlier completed five of same A role and
type within REC. Add absolute change in the closing log ratio
(gap 4 / gap 3) vs that last call. Compare the same addition for
the opening (gap 2 / gap 1) and cycle the closing feature one place
within REC at test time. Does local rhythmic familiarity help?
Also test role directly. If both same and different A roles have
previously issued eligible forecasts with B already returned before
the cue in that REC, add the last same-role wait vs the last
different-role wait separately. Use the broader history before
requiring same-type five references. Check counterexamples.

Fit ridge, penalty 10, training-only standardization, free intercept,
clip to valid range, held dates and equal-date error. Require each
timing addition to beat context and all its controls by 50 ms MAE
on 50 trials across four dates, at least five trials per qualifying
date. Drop dominant date, omit both FORK days and shift nonwearers
±2 ms with reselection. Supported gains must persist. Sparse tests
are inconclusive. No hearing, silence or address claim. Independently
check cases from pinned rows. Report failures and counts.

## Additional checks after scoring

The raw opening scored 39.59% vs 33.00% for count, but held-ID
opening gave 36.03% vs 40.09%. Centered closing ID gave 25.98%
vs 27.19%. Shape worsened Brier on the broader prefix sample.
The local closing change worsened wait error by 4 ms. Same-role
history lacked a fourth date. No change to the primary verdict.

* Rebuild the catalogue predictions and timing panels independently.
  Show count and ID outcomes jointly and inspect direct W04 overlap
  (two initial gaps at least .220 s, third in [.015,.160), sharp
  below one third of the two-gap mean) in the broad prefix sample.
  Contrast with the same screen on all S01 development dialogue
  marks. Count only. This is not the matched W04 estimator.
* Five clicks might be too short for our original closing feature.
  Repeat the timing comparison with all 7–9 click cues and prior
  same-length same-role references, using Euclidean change in the
  centered first vs last three intervals. Keep the same sample floor.
  Include a separate 103a coverage check with development-trained
  models for the original five-click comparison where feasible.
* The catalogue mean may blur different opening families. Repeat
  the two primary contrasts on the same calls using nearest individual
  training call rather than mean templates. Keep original guesses.

## Joint decisions after the separate comparisons

The independent recount confirmed the main scores. Only seven of
94 raw calls got both the opening count and centered ending ID
correct with true type supplied at ID classification. Test the
complete cascade. Use the predicted count's roster and profiles
even if the count is wrong. Supply a fixed three-gap window with
no absolute timestamp or true length. Compare opening raw then
closing shape against opening then opening, closing then closing
and reversed. Score both labels correct and caller alone. Average
as above. Compare with independent uniform length choice and a
uniform name from the selected roster for joint accuracy. A useful
division of labor should beat every alternative on joint accuracy
and survive removing any one date (rebuilding both training and
test rosters). This diagnostic cannot rescue the primary gates.

Check the acoustic proxy once more. Use only cues with an observed
wearer return and same-role references, match the cue type as
before and condition on current activity. Remove all cues whose
first or last click lies within 2 ms of a different role's marked
click. Repeat with both FORK dates kept together at test time.
