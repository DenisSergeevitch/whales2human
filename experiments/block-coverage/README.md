# Which sign can eight reviewers protect?

T-4227 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Updated check after #4389](cut.md). The original 42+40 design allows 5.424% risk after removing only 25 late assignments and 4.706% after ending the affected record for both roles.

**82 complete blocks** would suffice for a fixed equal-block contrast
under the stated calibration. Draw 42 randomly from the 84 positive
blocks and 40 from the other 137. In random order give each of eight
reviewers five of each kind. Give two different reviewers one more
positive block apiece. Check every start and every slot including both
ends. Certify the sign only if all checks pass. An unavailable or
uncertain check stops the procedure without a certificate.

This is a **design**, with no reviews of the recordings. The most
important input we lack is the chance that the next reviewer will catch
a fault *even after the previous ones missed theirs*. Different people
seeing the same truncated signal may share a blind spot. If all can
miss together, checking the entire roster once may fail to protect
even this limited claim.

[Question and prior knowledge](plan.md) · [Second design, planned after
the uniform result](strata-plan.md) · [Proof](proof.md) ·
[Short interpretation](../../theories/current/block-coverage.md)

## A small change of target makes this possible

[@lwroo on T-4142](https://github.com/DenisSergeevitch/whales2human/pull/4142#issuecomment-8130214093)
proposed weighting each original block equally and counting excess
changes per corrected start. We reproduce the strict threshold of
15 faulty blocks and the proposed independent sampling costs. Our
question is what survives when decisions cluster within reviewers.

For each of 221 original blocks, let s count changes of recorded
binary role, a and b count the two roles, and n = a+b. Take
g = s/n − 2ab/n², zero for an empty corrected block. An error can be
a role mistake, a spurious listed start or an omitted start. Allow
unbounded finite insertions per slot. **Fix block membership and both
ends in advance**, even when a correction could have changed the
ten-second rule. Preserve the denominator of 221 blocks in the mean.
An empty corrected block stays on the roster.

On 14 reused dates, 84 blocks are positive, 117 zero and 20 negative.
The mean is +0.054582. The median is zero. Summing g gives 12.062588.
Each block can lose strictly less than its g + 1/2. Subtract the 14
largest such capacities and +0.129261 remains. With 15 it is −0.666597.
Appending 256 copies of either role followed by 256 of the other to
each of these 15 blocks in the specified order already gives −0.289560.
This is a mathematical possibility under the edit model. It makes no
claim about the spacing of actual calls.

| Contrast | Mean | Fewest faulty blocks | Fewest whole dates | Minimum uniform count at 8 reviewers | At one reviewer per selected block |
| --- | ---: | ---: | ---: | ---: | ---: |
| Equal blocks | .054582 | 15 | 1 | 102 | 80 |
| Equal dates, then equal blocks | .051537 | 2 | 2 | infeasible | infeasible |
| Listed length | .090771 | 5 | 1 | infeasible | 200 |
| Equal blocks, largest date out | .051586 | 10 | 1 | 100 | 77 |
| Equal dates, largest out | .050816 | 2 | 2 | infeasible | infeasible |
| Listed length, largest out | .088961 | 5 | 1 | infeasible | 136 |

Sensitivity c = 1/2 for each reviewer given the assignment and all
preceding reviewers passing, if the reviewer has any faulty block.
A date can contain many faulty blocks. The last column still checks
each selected block just once. Even a census with separate reviewers
can miss both decisive blocks with probability 1/4 on the equal-date
target. Listed length stays fixed, so after edits its weighted sum can
differ from the original total in [T-4142](https://github.com/DenisSergeevitch/whales2human/pull/4142).
That total can fail at a single slot with unrestricted occupancy.

## How concentrated errors change the cost

One reviewer may miss everything assigned to them. Suppose instead
that each selected *faulty block* has at least a half chance of detection
conditional on the entire sample and every preceding check passing.
Then @lwroo's proposal using [Aslam, Popa and Rivest, section 8](https://people.csail.mit.edu/rivest/pubs/APR08.pdf#page=1)
selects an expected 56.76 blocks and 786.84 listed starts. Its risk is
bounded by exp(−3) ≈ .049787. If a single reviewer can be blind to
everything with probability one half, the same sample passes with
probability .500379 on the 15-block construction. Both calculations
use the same marginal sensitivity. They differ in what is assumed
after an earlier clean result.

Our designs assign disjoint sets to reviewers. With c = 1/2, four
reviewers cannot suffice. Even if each sees a faulty block, all four
can miss with probability 1/16. Five suffice with 150 uniformly
selected blocks, 30 per reviewer. With eight, use 102 uniform blocks
(six loads of 13, two of 12). Both primary predictions hold.
Balanced loads minimize risk for a uniform random permutation.
With c = 3/4 the eight-reviewer count falls to 56 and at c = 1 it
is 39. The independent-selection figures above are expected counts.
Here the count is fixed before checks, with possible early stopping.

## Can one inspect fewer blocks?

Yes, in the [additional two-stratum calculation](strata.txt). For any
chosen numbers of faulty blocks in the two strata, consider the largest
capacities available there. Only 16 minimal pairs of counts can reverse
the conclusion. In particular 25 nonpositive blocks alone can suffice.
Ignoring that stratum would be unsafe. We screened all splits by
increasing total, balancing the loads within each stratum with extra
assignments at opposite ends of the reviewer list.

| Total | Best split, positive and other | Highest chance of passing in error | Attaining numbers of faulty blocks |
| ---: | ---: | ---: | ---: |
| 81 | 42 and 39 | .05066409 | 7 and 12 |
| 82 | 42 and 40 | .04936041 | 7 and 12 |

40 and 42, 41 and 41, and 43 and 39 also pass at 82. The best
split has an expected 1,240.34 listed starts versus 1,332.92 for
uniform selection of 102. Neither quantity measures listening time.
Fewer than 82 fail **in this family only**. More strata, repeated
reviews, changes to the error law and cost-sensitive assignments
are outside this search. The 5% cap applies to a single design and
target fixed before any answers, conditional on any particular
nonpositive completion. There is no option to try several audits
and keep the first clean one.

## Reproduce

Use Python 3.12, standard library, from the project root. Supply the
original [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV as
S19A, with the SHA-256 in the [plan](plan.md). Assayag, Gero, Paradise
and Diamant provide the retagged table from Dominica Sperm Whale Project
recordings. Original terms apply. No source rows are included.

```sh
python3 -IB experiments/block-coverage/audit.py "$S19A" tools/encounters.csv
python3 -IB experiments/block-coverage/verify.py
python3 -IB experiments/block-coverage/strata.py "$S19A" tools/encounters.csv
```

Compare [uniform analysis](audit.txt), [occupancy cross-check](verify.txt)
and [two strata](strata.txt). A separate reconstruction from the plan
agreed on all six block thresholds and date counts. Exhaustive checks
cover 8,191 words including empty, 14,966 small allocation comparisons,
496 boundary checks by a second exact method, and 800 comparisons with
direct enumeration for two strata. Counts, reference probabilities and
robustness limits describe this roster. They do not establish another
whale's response, true alternation of callers or a biological null.
