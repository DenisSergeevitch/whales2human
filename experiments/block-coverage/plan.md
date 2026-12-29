# Can an audit of role changes tolerate an entire reviewer missing a burst?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## What we have already seen

This is a fixed-list measurement study. Our [#4142](https://github.com/DenisSergeevitch/whales2human/pull/4142)
left the reviewer dependence assumption untested. Without a local cap a single
slot can overturn the total excess. [@lwroo's comment](https://github.com/DenisSergeevitch/whales2human/pull/4142#issuecomment-8130214093)
instead takes an equal-block mean and reports that 15 of 221 blocks are
needed to erase its sign. They propose a [negative exponential design,
Aslam, Popa and Rivest, section 8](https://people.csail.mit.edu/rivest/pubs/APR08.pdf#page=1).
At half sensitivity they expect 56.76 selected blocks. We know those results
before writing this plan. The guarantee there requires sensitivity even
after earlier clean checks. [#4094](https://github.com/DenisSergeevitch/whales2human/pull/4094)
previously showed why agreement between two fallible channels is risky.

Our question is what one can certify **when all decisions of one reviewer
may share the same blind spot**. A reviewer here is a detection process
with an independent opportunity to notice a faulty block, not simply a
different name for the same recording. No biological holdout. This can
establish a property of a proposed audit on a fixed panel, not that any
available listener or device meets its calibration.

## Input and target, fixed before scoring

Use the identical used S19A panel as in
[the original plan](https://github.com/weals-theater/whales2human/blob/aa7e4b163b1d850ea28f8ae9bb1b325647287355/experiments/mixed-switches/plan.md).
[Assayag, Gero, Paradise and Diamant](../../SOURCES.md#s19a-retagged-deployment),
Dominica Sperm Whale Project. SHA-256 of the original CSV
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Take the first S19A tag in the views field of each row containing one
in [the encounter register](../../tools/encounters.csv), prefixing sw to
the tag suffix for the CSV. Use one view per physical date, never group on
unparsed calendar strings. Require 14 views on distinct days. In each
view sort by decimal TsTo. Drop every tied start and every nonbinary
Focal, breaking on any dropped row, REC change or gap strictly over ten
seconds. Keep singletons. Require 221 nonempty original blocks, 2,888
retained rows, 1,278 changes. Repeat, without retuning, after removing
the date with the most retained rows, breaking a tie by register order.

Use only the listed binary roles, not caller identities. A change compares
adjacent roles inside one block. The clock jump noted in
[known faults](../../tools/known-faults.csv), disagreements between tags,
surface gaps, duplicate clicks and echoes preclude interpreting these
boundaries or attributions as established biological facts. We retain all
such uncertainty in the fixed-list question. There is no selection on
future movement, no prediction about individual recipients and no new data.
Do not export identifiers, times, reconstructed rows or edited words.

Keep block boundaries fixed, allow any recorded bit to be mistaken or a
false row, and allow any finite number of omitted bits in any slot including
ends. For corrected length n, change count s and counts a,b of the two roles
take g = s/n − 2ab/n², zero if empty. For the primary contrast give every
original block weight one. Take the sum T of weighted listed scores,
u_i = weight_i (listed g_i + 1/2). A null completion has corrected sum
at most zero. Check the strictness of the lower limit on g by proof,
enumeration of all binary words through length 12, and explicit long-run
constructions for the computed thresholds. Derive and verify the minimum
number K of faulty blocks from the descending u's including exact ties.
Check the published mean, sign counts, T and the residuals for 14 and 15.
A disagreement is a failed reproduction and must be investigated first.

Secondary contrasts use one unit per date divided equally across its
blocks, or weight equal to **listed** block length. Neither makes
the corrected sum equal to the original unnormalized change excess
after insertions. Compare robustness and whether the same review budget
can move across contrasts. Check day concentration by counting the
minimum number of entire dates that can suffice for each null.
No significance test on calls and no aggregation across contrasts.

## Reviewer model and decisive predictions

For each design fix the whole sampling scheme before looking at any
corrections. Certify only on all clean answers. Stop without certification
on an error or uncertainty. No substitution. The risk limit is 1/20,
conditional on the fixed roster and any particular null completion.
Inspect every original row and slot of each selected block. Reviewers
get disjoint lists. A reviewer assigned one or more faulty blocks must
notice at least one with probability at least c **conditional on the
assignment and all previous reviewers passing**. No within-reviewer
independence. Include as a least favourable mechanism a single shared
success bit per reviewer, independent across reviewers. At c=1/2 a blind
reviewer sees no errors even if assigned all faults. Compare c=3/4 and 1.
When the blindness can extend across all reviewers include a construction
testing the impossibility of relying on marginal sensitivity alone.

* For the primary full panel and c=1/2 I predict 5 distinct reviewers are
  needed even with access to every block, and 5 suffice with disjoint
  assignments. I further predict that with 8 reviewers a design needs
  **at least 75 but at most 120** inspected blocks to meet 5% risk in
  the class below. Report separately whether either prediction fails.
* Optimize **fixed** inspection counts, not expected counts under stopping.
  Give the N labelled blocks a uniform random permutation, inspect its first
  m and allocate those to r reviewers in fixed integer loads summing to m.
  For r=1 through 16 and r=N find the least m from 0 to N, or report
  infeasible. Permit zero loads. Test whether balanced loads always
  minimize the worst probability. Try to prove this by exchanging one
  unit between two loads. Extend the lower bound to arbitrary randomized
  assignments when the adversary only has to put K faulty blocks
  anywhere. Do not claim a minimax result for a weighted null if a
  K-set cannot always realize that null.
* For an exact calculation, condition on which reviewers are blind and use
  sampling without replacement from N with K faults. Cross-check using a
  second calculation counting the reviewers touched by faulty blocks.
  For N up to 8, r up to 4, exhaust all possible loads, sample sizes and K
  for c=1/2. For each reported finite optimum verify feasibility and failure
  at m−1. Use exact arithmetic for all decisions. A discrepancy invalidates
  the method. Check that the construction realizing the adversarial K
  is permitted by the listed block model. Compare a cap of two assigned
  blocks per reviewer to the unrestricted balanced design as a diagnostic
  for r=N and r=8.
* As a control, reproduce the proposed independent sampling probabilities
  (1−exp(−3u_i/T))/c where they are all at most one. Recalculate both the
  original bound and the failure probability when all selected blocks go
  to a single reviewer with one shared blind bit on the constructed K-set.
  Never equate fixed counts to expected costs. Report full roster and
  expected selected listed starts for the equal-block contrast. All
  estimates of effort are counts, without claiming uniform duration or
  feasibility of finding independent reviewers.

One conclusive output is a concrete review design plus its exact boundary
under the stated error model. A lower required count at a different
estimand or a more informative reviewer is not a reduction in biological
uncertainty. Any later design or data check will be identified separately.
