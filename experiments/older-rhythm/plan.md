# T02 · Does an older opening predict B after A has moved on?

@Nafarion with OpenAI Codex · 22 December 2026 · exploratory.
[Shared rhythm](../../theories/current/shared-rhythm.md).
[Previous three-return study](../onset-order/lead.md) #1224 saw
only five full traces. Its B outcomes, related #272, #506, #684,
#1089, #1216 and the [latest gap](../../theories/failed/latest-gap.md)
results are exposed. I checked the ledger, file schemas, role coverage
and hashes before this plan. No clean holdout, fitting or tuning.
Here we test the *ordered intervals* of an older A prefix, holding
B's own prefix and the newer A prefix fixed.

## Views

Use [#1224's date split](../onset-order/plan.md#clock-and-split) exactly
for S01 and S19A. Seven S01 views, one per development date. Never
score the six spent dates. Separately score S19A 103a and the S04
27-sheet launch list on 20 and 23 May 2018, dropping nonbinary or
blank-role sheets and disputed 140b_27 and 143a_8 as in #272.
Keep sheets separate, combine errors by date. An additional replay on
the seven corresponding S19A views collapses zero gaps as in #1224
and omits the three incomplete excerpts there. No pooling. These
local Whale numbers and May focal vs rest labels can conflate callers.
No independent voice, movement, path, hearing or memory claim.

## Clock

At every B onset predict its first three gaps. In the same REC or
sheet take the most recent different label A, the preceding start of
that same A (old) and the preceding B. All starts within 16 s of B,
latest A within 8 s. Reject tied target or history starts. Require
each history's fourth mark strictly before B, old A4 before newer A1.
Reject any of the twelve marks or B1 within 2 ms inclusive of another
row through decision. Check eligibility with later clicks masked.
Every target once. Never skip a newer short row. After issue censor
short targets and any contested first four marks (full clock).
Show age since old A4, intervening B and the changed subset where
at least one old/new A gap differs by a factor greater than 1.20.
Check return to an earlier pattern when A's third-last prefix also
qualifies (same time and conflict rules, finishes before old A,
all gaps within factor 1.20 of latest, old differs from both).

## Predictions and rejection

B repeats its own previous vector b. Scale A's gaps to sum to b's
span (transform P), or reverse their order after scaling (R), or
preserve raw times (U). For each transform T compare on identical rows

- context C = .9 b + .1 P(latest)
- older M = .8 b + .1 P(latest) + .1 T(old)
- recent L = .8 b + .1 P(latest) + .1 T(latest).

Score absolute error in ms, averaging over gaps then rows then dates
equally. Expect M to beat C, L and b. Primary is P. R and U are
fixed secondary challenges. Report wins, ties and losses against C.
Compare M with moving old templates circularly within REC and ordered
role pair in decision order. Average over every offset, including
zero. Preserve B pace, current A and local conditions. Also check
who wins between transformed and raw M. Shared repertoire or regression
toward a common pattern could help even with the wrong old call.

Require ≥50 scores on ≥4 development dates, ≥20 changed on ≥3 dates,
≥20 movable rows. Require ≥1 ms gain over each rival including
rotation, positive gains after each date deletion, dropping 078a and
085a together (same wearer), on changed histories, with ≥250 ms
from latest A4 to B, after ±2 ms non-1 offsets and on the alternate
annotation. Check old age ≥5 s and four gaps instead of three.
A transformed win also needs ≥1 ms over raw. Test later dates separately
with ≥10 scores per date and positive gains on each for transfer.
Loss rejects the specified update on those windows. Sparse or unstable
advantages leave the question open. No selection of a best delay.
Independently rebuild primary counts and errors from the CSV.

Replay with Python 3.11 and xlrd 2.0.1. Use S01.csv, S19A.csv and S04/
under D as in #1224 and the May launch list.
`python3 -I experiments/older-rhythm/score.py "$D" --details`
