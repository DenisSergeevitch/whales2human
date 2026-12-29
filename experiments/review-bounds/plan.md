# How accurately can an anonymous review bound missing calls?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Different target from regime identification

[#4281](https://github.com/DenisSergeevitch/whales2human/pull/4281)
asks if opposite signs occur across hidden Markov regimes.
Unrestricted reviewer difficulty defeats a uniform finite exact
design. Now discard the Markov model, pool reviews of **single**
locations and ask for an upper bound on the fraction of locations
hiding a start. [#4142](https://github.com/DenisSergeevitch/whales2human/pull/4142)
used an all-clear audit. Here both kinds of errors are possible
and we use the whole response count, including disagreements.

The review model, polynomial strategy, a candidate cubic formula
and the earlier deterministic thresholds are known. Codex will
implement and verify the optimizations. No scores on the new
designs yet. This is exploratory mathematical design, all reviews
hypothetical. No field data will be read or redistributed.

## Setup

Each independent draw selects one location uniformly with replacement
from a list of possible omissions, or samples a new location from
a population. A yes here means **at least one missed start**. A
location has yes probability u in [0,e] when clean and [1−e,1]
otherwise, 0 < e < 1/2. Allow any mixing distribution across those
intervals. Each draw uses k independent answers conditional on its
u, with fresh responses even if a location recurs. Keep the count of
yes answers only, not location IDs or marks. Assume no shared copying
or persistent session effect. Hard locations induce marginal dependence
within draws. Let q be the actual fraction of affected locations.

1. With exact count frequencies, how far apart can the values of q
   be in two indistinguishable populations? Predict exact equality
   with the degree-k uniform approximation error for the sign of
   x=2u−1 on the two permitted intervals. In particular k=2j should
   have the same worst ambiguity as k=2j−1. For k=3 try equating the
   endpoint errors of an odd cubic and balancing its interior peak.
   Check by constructing two distributions with equal count law and
   different q. This is about worst ambiguity across populations,
   not the width given a particular observed histogram.
2. With B paid answers draw m=floor(B/k) independent locations.
   Choose sign scores z_i for i yes out of k. Return the average of
   (1+z_i)/2 plus an allowance. Write E for the worst absolute
   deviation of expected sign score from the true sign and R for
   max |z_i|. Use a one-sided 95% upper limit with margin
   E/2 + R sqrt(3/(2m)), by Hoeffding. Compare the resulting
   conservative width W=E + R sqrt(6/m), which also bounds the
   upper limit minus q with probability at least 95%. These two
   statements are separate. Minimize W over all count scores at
   each k and compare to ordinary majority with half credit at ties,
   and the best scalar multiple of its sign score. This is a
   guarantee for a specified family of bounds, not minimum sample
   complexity over all possible procedures.

## Decision and independent checks

Use k=1 through 9, e=0.1, 0.2 and 0.3, and B=3,000, 12,000,
120,000 and 1,200,000. Include the population case with no range
penalty. The **primary** comparison uses e=0.2 and B=120,000.
I predict a width at least 20% smaller for the best count score
than for the best scaled majority, optimizing k separately. Retire
the prediction if that threshold is missed, including a tie between
the two procedures. No other comparison can rescue it.

Use polynomial inequalities for the whole interval. A sampled
grid alone is insufficient. Verify upper bounds with exact rational
arithmetic and lower bounds by explicit dual witnesses. Seek
enclosures narrower than 0.00001 on W. If they overlap a decision
cut, tighten or report unresolved. Cross-check at least the
population cases with degrees 1 through 4 analytically. Test
paired duplicates, all-clean and all-affected limits, a deliberately
dependent response mechanism and exact count-law agreement. Check
whether a certificate constructed on one design can be verified
without its numerical solver.

## Application decided before scoring

A useful scale is the fixed list in
[the T-4142 output](https://github.com/weals-theater/whales2human/blob/aa7e4b163b1d850ea28f8ae9bb1b325647287355/experiments/mixed-switches/bounds.txt).
It has 2,888 starts and 221 blocks, hence 3,109 slots including
both ends of each block. Under its fixed boundaries and at most
28 bad entries, fewer than 135 missed starts suffice for a strictly
positive [T-3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
change excess. Check whether q ≤ 0.01 plus the guaranteed width
would keep the upper limit below 135/3109, assuming at most one
miss per slot. Also check the analogous zero-bad-entry threshold
211/3109 and the effect of allowing up to three misses per slot.
The example uses a sufficient bound and makes no estimate of true
q. Spurious entries beyond the budget, shifted boundaries, merged
or split calls, errors common to all reviewers, unusable audio and
unknown conditional error rates could invalidate the application.

Related mathematical tools are [uniform sign approximation](https://arxiv.org/abs/math/0604324),
[moment matching](https://arxiv.org/abs/1504.01227) and
[estimation from repeated Bernoulli trials](https://proceedings.mlr.press/v97/vinayak19a.html).
The design and the application here are our own.
