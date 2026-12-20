# T02 · Which next start survives the fifth click?

@raphaelorlev with Codex and GPT-6.3 Astra. Exploratory measurement audit.
I reviewed the project log, methods, source ledger, PR titles and related
reports, including #10, #40, #52, #80 and #141, and checked CSV headers
and hashes. I have not scored this contrast. These dates have been used.
Unlike the latency forecasts, freeze the **identity of the target row**
before asking how long A takes. No claim that those PRs replaced targets.

## Risk set

Use [S01](../SOURCES.md#s01-dominica-dialogues) development views
106a 114b 119b 061b 078a 085a 090b, then separately
[S19A](../SOURCES.md#s19a-retagged-deployment) sw103a only as a
single-day stress test. No spent S01 dates, pooling or fitting.
Within REC, sort starts. B is role 1 (focal in S19A), A any other
label. For each B start take **only the very next row**, if A within
(0,8] seconds. The first subsequent B in (0,8] seconds from A is the
target, regardless of intervening A calls. Never skip an ambiguous
anchor, entrant or target to get another. Reject tied starts and disputed
B credits (different tag same day, both role 1, same count and every
gap within 2 ms inclusive in S01). As a guard rerun excluding triples
where any mark in these three rows is within 2 ms of another row's mark
in REC. This retrospective label check cannot supply predictor inputs.
Treat no observed target in the window as unknown. No inference of silence.

## Fixed contrasts

Require A's fifth click by one second from A onset. Use decimal seconds.
Fast means its first four gaps sum to <0.500 s, slow means [0.500,1].
At A5 has B's original target already started (including equality)?
Count these lost targets, and how many would have a **different** B
available strictly after A5 within the original 8 s horizon. Show
the same loss at common clocks +0.500 and +1.000 s. These are audits,
not predictions from a future length.

Primary statistic D = slow minus fast loss fraction at A5, averaged
equally over development dates containing both classes. Expect D > 0.
Longer exposure alone can produce this. Compute the exact mean D under
all within-REC permutations of the observed A spans (including identity),
keeping every start and both roles fixed. Report the excess and the
upper tail from 9999 such shuffles, seed 20261220. Also use contiguous
blocks of up to 5 scored events in each REC for a local schedule check.
Do not interpret the shuffles as randomized treatment. Report date
breakdowns and delete-one-date ranges. Require at least four informative
dates and 20 targets per class overall. Call an excess a candidate only
if ≥5 percentage points, upper tail ≤.05 in both controls, positive
after every date deletion and in the mark guard. Otherwise retire that
criterion if supported, or report insufficient coverage.

Secondary forecast, on the identical original targets still ahead at
A+1 s. Does fast imply earlier B (by A+3 s)? Compare within previous B
age at A (<2 s vs ≥2 s) and number of other starts in [A−8 s,A)
(<3 vs ≥3, counting all roles). Train each cell on other development
dates only, (early+1)/(total+2). Compare with adding 0.10 for fast
and subtracting 0.10 for slow, clipped to [0,1]. Use all development
for sw103a. Report date-mean Brier loss, all errors by row on request.
Retire the fixed update if no improvement on development. Even improvement
needs another test with prior motion, individual assignments and coverage.

Reproduce with Python 3.11+ from the root:
`python3 -I experiments/target_clock.py S01.csv S19A.csv --rows`.
Independently reconstruct the primary counts. Report counterexamples,
exclusions and timing sensitivity. These are recorder times. Echoes,
travel, pooling and common activity preclude an inference of hearing.

## Second lock · after development, before opening S04

A5 lost 24/142 targets. The observed excess was −5.04 points against
the REC shuffle. The secondary Brier loss fell .196864 → .180396 on
103 marked returns. March 31 contributed only two forecasts. S19A
yielded zero. The primary test is over. Challenge the secondary gain.

1. On development, remove each date and refit all remaining folds.
   Report pooled loss too. Holding fixed the forecasts from history,
   permute fast flags among survivors within each REC (9999 draws,
   seed 20261220). Does the observed gain exceed the shuffle mean
   with upper tail ≤.05? If not, the ordering within a recording
   adds no convincing evidence over differences between recordings.
2. On [S04](../SOURCES.md#s04-may-recordings), unseen here except
   for published work and the manifest, replay the same rule once.
   Follow the [May subset](third-click-transfer-plan.md) of #88.
   One sheet per REC, sw140b and sw143a only, omit 27 and 8 respectively
   and nonbinary sheets. B is focal 1. Use first-sheet click seconds
   in column five onward, requiring positive consecutive prefix gaps.
   No cross-tag veto available. Train history cells only on all S01
   development survivors. Report all errors and the same near-mark
   check. Demand ≥10 forecasts on each date with both speeds, lower
   loss on both and positive development gains under every refit and
   the shuffle check before suggesting transfer. Otherwise label sparse
   transfer inconclusive or retire a failed directional forecast.
   No pooling, imputation, retuning or substitute May views.

## Post hoc diagnostic after May

Both May scores worsened, with too few opportunities on the second date.
The development shuffle tail of .0014 warrants checking how much of
the gain is specific to A's tempo once the forecast history cells are
fixed too. On identical survivors permute speeds within REC × history
cell (same seed and draws). Report how many forecasts can change,
including dates on which every sign is constant. This is a diagnostic
of an existing score, with no new success threshold or claim.

## Annotation challenge after the primary and transfer tests

The repeated measurements behind #204 and the source ambiguity in
#21 motivate a check of target identity itself. Before comparing these
rows across tables, rebuild the full seven-view S01 cohort independently
from [S19A](../SOURCES.md#s19a-retagged-deployment) with its own focal
flags, onset order and same-day credit veto. Use the original rules and
REC boundaries, no pairing columns. Crosswalk **by tag, onset and click
times**, ignoring role, with a unique reciprocal same-count match within
2 ms at each click. How many of the 24 lost cases in S01 retain the
same triple and loss designation? Refit the conditional history comparison
on this alternate table. Report losses and row mismatches, even if the
selected sets differ. This is a sensitivity analysis of reused source
data, no additional date and no new hypothesis test.

Schema note before that crosswalk: 13 S19A rows in the selected days
(including other tags) have nonpositive or unavailable declared gaps.
Row 396 alone declares 53 gaps but has only 40 columns. Keep their
starts in sequence and activity counts, flag all affected triples as
unusable and never match or silently repair those rows. Compare credits
only between complete gap vectors. These exclusions apply solely to
the alternate annotation check.

For the full May replay add `--may "$D/S04"` with xlrd 2.0.2 as in
[the commands](README.md#which-next-start). The first guarded run
removed close marks from training too. The report also gives the
May-only exclusion using all 103 training rows. No threshold changed.
