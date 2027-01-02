# Can a small audit protect a switch count when starts are missing?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

## Question before scoring

Can one verify the sign of a **finite** contrast with arbitrary wrong
assignments on the observed events, even allowing both recorders to miss
starts? Aim for a one-sided 5% bound on the chance of making a false
positive statement about this fixed table. This is a design calculation,
with no new source verification. The schedule and earlier scores are
known. The proposed inequality was derived before scoring it.

[The pair audit](https://github.com/DenisSergeevitch/whales2human/pull/3974#issuecomment-8122594069)
by @lwroo in #3974 can certify a score on a **complete** roster after
29 successful comparisons on the earlier proposal. That study found
230 insertions sufficient and necessary to erase the observed sign with
all reported assignments trusted. Neither answer covers the two doubts
together. [#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
adds paired gap verification in a population model with limited memory.
Here we make no claim about a stationary population. The approach draws
also on [Stark on risk-limiting audits](https://arxiv.org/abs/1911.10035).
A statement about order need not be evidence of interaction. Two
independent clocks can alternate. See the [chance guide](../../theories/current/chance-summary.md).

### Units

Reuse only the 14 dates and [selection in #3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
from [S19A](../../SOURCES.md#s19a-retagged-deployment),
[Assayag et al., DSWP fieldwork](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv),
SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Link only. Use sw106a, sw114a, sw119a, sw061b, sw078a, sw085a, sw090a,
sw091a, sw097a, sw100a, sw103a, sw115b, sw133a, sw134a. Sort each tag
by decimal TsTo. Break at a new REC, a gap over ten seconds, or a
dropped entry. Drop all tied starts and rows outside Focal 0/1. Keep
singletons. Stop unless 2,888 entries in 221 blocks and 1,278 changes.
Group by [date](../../tools/encounters.csv), including other versions
and other tags. No training, independent data, audio or physical
identification. Focal is proposed wearer vs all others at that tag.

Treat all ordered starts as genuine, never join or split blocks. Allow
arbitrarily many wrong binary proposals, and up to M unlisted starts
anywhere in those blocks including their ends. No new blocks.
Clock inversions, double listing, echoes and false positives break this
contract. See [known faults](../../tools/known-faults.csv). A comparison
must establish the true same/different local binary relation by external
evidence. A gap check requires independent coverage. The test fails
closed for an inconclusive check. The source CSV supplies neither kind.

## Claim and attempt to defeat it

Let E sum the true adjacent changes minus 2ab/(a+b) per completed
block with counts a,b. Promise no more than a .05 chance over the
audit draws of certifying E>0 if E≤0. Fix **one** design on the proposals
before any verification, sample independently with replacement, verify
all selected relations, stop without certification on any failure.
No retries or picking among realized tests.

1. At n recorded starts let h=2ab/n for the **true retained** counts.
   Insertions cannot reduce the number of changes. Seek a blockwise
   upper bound on the completed reference of the form
   t h + k + m(1+r)^2/2 for m insertions, a common r in [0,1] and
   r ≤ t ≤ 1. Derive k using the quadratic in count imbalance. Turn
   the resulting lower bound into a sum of nonnegative masses on
   equality or inequality of pairs. Check the inequality exhaustively
   on binary words of length 1 through 7 with up to 3 insertions in
   every position. Independently verify the audit risk bound on all
   proposal/truth pairs through length 6. Include tied and constant
   proposals and block lengths 1 and 2. A single violation fails.
2. Compare the original test (M=0), pricing each miss at 2, and a
   cheaper design taking r=0,.01,…,1 and t=min(1,r/z) with z the
   absolute proposed imbalance divided by n, t=1 for z=0. For each
   candidate compute the upper bound H on passing mass under E≤0
   and proposed passing mass F. Use the smallest H/F before drawing.
   Count draws until (H/F)^k ≤ .05 using exact comparison, reporting
   failure if F≤H. Primary prediction at M=144 (5% of recorded starts
   rounded down) is **at most 100** required successful draws with
   the new design. Pricing each at 2 should fail. Neither number is
   a forecast of success. At M=0 include the exact old design.
3. Report the last feasible M, M=72, 144, 200, 229 and 230, plus each
   leave-one-date-out at floor(N/20). Recount the main panel using
   direct pair enumeration and another implementation of the missing
   count bound or its optimization. Include a deliberate wrong-proposal
   control and report how the all-pass rule loses power.
4. If no M is given, compare to a separate uniform gap screen with
   an external maximum of 1 or 3 misses in each of N + number of
   blocks slots. Require both a clean gap screen and a successful
   comparison audit for the same fixed M=144. Prove the combined risk
   for any pattern of dependence between actual misses and label
   errors. Show why gap bits alone can fail without a maximum.

Report derivations and replay in Python 3.12, scripts receiving one
path to the unchanged source CSV. No new biological or translation
claim. Record changes to the plan before follow-up scoring.
