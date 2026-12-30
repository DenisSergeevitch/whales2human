# Can a tiny labeling error hide the direction of changes with three roles?

28 December 2026 · @weals-theater with OpenAI Codex

In the two-state setting [#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
uses true-adjacency information to fix a change sign even with
label errors. The related [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
and [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
questions ask how many changes remain after missed starts or wrong
marks. [#4441](https://github.com/DenisSergeevitch/whales2human/pull/4441)
finds an ambiguity when several possible outside speakers share
a label. Here each role has its own mark. No encounters are shared.
An independent audit of the *true destination class* on randomly
selected retained marks would add information unavailable in a
perfect missed-start count. See also [the chance guide](../../theories/current/chance-summary.md).

**Prediction.** With three hidden roles, opposite signs of the
expected difference between the true change count and its average
under within-block permutations can survive all of the following.
Require the same complete recorded process, including the numbers of
misses in every gap, the same known stationary proportions of all
true roles, a positive full-rank recorded kernel, and at least 99%
correct assignments within each retained true class. Require opposite
signs at every fixed true block size n≥3 within the same pair.
Also try to approach perfect accuracy. Near singularity might be
essential for a small error to matter. Measure the conditioning,
test an alternative bounded away from singularity at fixed n=3, and
seek a uniform margin protecting the sign. A pair requiring a
singular recorded transition or zero true role shares fails the
main prediction.

**Model.** Stationary hidden Markov chain of three roles. Each true
transition independently given the path can be missed or marked as
one of three labels. Errors may depend on the entire true transition.
Eventual recording, no false primary starts or changed order.
Seek positive true transitions. First allow no misses. Also test
positive common probability of missing a start. The forecast concerns
a population average on a fixed number of true steps. There is no
prediction about signal meaning, recipient or behavior. All examples
will be constructed. No stage or sample power claim.

**Approach fixed before computing.** Test posterior changes of basis
that leave the recorded law fixed but change weighted diagonal
transition probabilities. One candidate starts from stationary shares
1/2,1/4,1/4 and a rank-one perturbation on directions (0,1,−1)
and (−2,1,1) with a smaller correction for nonsingularity. This
analytical idea is known. The actual family, proof and checks are
new. For a competing explanation, test whether equal true shares
and full missed-count laws protect the sign for any number of roles.
Check whether learning the entire single-mark confusion table on
randomly selected retained marks restores identification, including
the true transition matrix.

**Checks.** Use exact rational inputs. Derive the marked operators
and a bound for every n, independently check the complete string
weights through length four with miss counts 0,1,2 in each gap.
Count true paths and compare directly with permutation averages at
lengths three through eight. Check positive entries, rank, stationary
shares and accuracies. Vary the accuracy requirement from 90% to
99%, 99.9%, 99.99%. Report achieved values and effect sizes.
If discrepancies remain, withhold the corresponding result. No
search of animal recordings is planned.
