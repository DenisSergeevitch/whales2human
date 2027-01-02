# Can a one-event calibration protect the sign of a role change?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

## Aim and scope

An event is a true coda onset with one of two local source roles. At
that onset the outcome of interest is whether the next **true** onset
has the other role. In a stationary balanced sequence the comparison
is a fresh fair role, so the sign is relative to 1/2. No time in
seconds, individual whale, recipient, hearing or behavior is inferred.
This is a mathematical test with no encounters, exclusions, fitted
parameters, training sample or biological replication.

The nearest results, already read, are
[#3674](https://github.com/DenisSergeevitch/whales2human/pull/3674)
on skipped history,
[#3803](https://github.com/DenisSergeevitch/whales2human/pull/3803)
on a detector with memory even with **correct** retained labels and
known step counts, and
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
on two lists and linked adjacency under memoryless recording given
the state. [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
counts finite-sequence edits.
[#3813](https://github.com/DenisSergeevitch/whales2human/pull/3813)
randomly recovers events or gaps with correct labels. We share no
encounters with them. Here the missing check is a trusted true role
linked to a particular end of a known adjacent pair. There are no new
data requests. See the [chance guide](../../theories/current/chance-summary.md).

## Primary comparison

Try to build two strictly positive, stationary four-state Markov
chains on (X,Y), the true and assigned binary roles before recording.
Both roles must remain symmetric Markov chains given the entire joint
past, including the last pair. X must change with probability p equal
to 12/25 in one world and 13/25 in the other. Y must change with
probability q = 13/25 in both. Thus neither role can be chosen by
looking ahead. Both single-event error rates must be 1/20. Require
symmetry on simultaneously complementing X and Y.

For a previous disagreement, choose probability 9/10 of exactly one
role changing. For a previous agreement choose that probability to
balance flows between agreement and disagreement. Determine the four
probabilities of change indicators by the two margins p,q, their
total mass and the probability of exactly one change. Reject the
construction if any transition is nonpositive. Check stationary
weights explicitly.

At each event draw independent left and right detections conditionally
on Y, using fresh randomness. Left probabilities are 3/5 for Y=0
and 4/5 for Y=1. Right probability is 1/2. Keep either detection,
the assigned role and the detection pattern. Supply the exact number
of true steps between successive kept events, hence also adjacency.
Grant the population table of (X,Y,left,right) at a random true
event including double misses, without linking X to adjacent events.
Require a retention fraction of at least 4/5 and independent left
and right detections also conditional on X **at a single event**.

Success requires equality of this entire table and a proof of equality
of the complete ordered observation laws for all lengths. Check the
joint laws of the first three true events separately by exact path
summation, including misses and all six visible symbols. Confirm a
nonzero association of successive role errors and of successive
omissions conditional on the true pair in at least one cell in each
world. As the rival explanation, fit the ideal population law taking
Y as the source state. Verify nonidentical mark rows, full rank of
the retained transition and the same sign from the mark and adjacency
inversion of #4005 as for Y. A counterexample would challenge transfer
of the interpretation to X outside that model. Any failed requirement
is reported. No search for replacement constants after scoring.

## Bounds, repair and controls

1. Find the infimum stationary assignment error for fixed p,q in
   (0,1) among such joint chains with a common error rate conditional
   on either value of Y. Optimize the two flows using all possible
   couplings of the change indicators. Distinguish positive kernels
   from boundary kernels. Check the formula at all p,q on tenths from
   1/10 through 9/10 and against all grid couplings with joint masses
   on tenths. Reject sharpness on a counterexample.
2. Select a representative sample of edges between successive retained
   events verified to be true neighbors. Verify X at exactly one end
   and compare with Y at the opposite end. Correct for selection by
   reciprocal inclusion probabilities, the product of the two known
   retention rates given the corresponding Y values. Test the late
   and early audits separately. Derive which direction, if either,
   identifies the sign for all such chains when the single-event
   error is below 1/2. Also check whether the full table including
   both recorded roles and detectors distinguishes the worlds in the
   unsuccessful direction. Abstain when accuracy is at chance or
   required selection probabilities vanish. A population identity
   makes no promise of a small required sample.
3. Replace the right probabilities by 2/5 and 3/5 for Y=0 and 1.
   Check the observation-law comparison and recompute within-X
   detection dependence. Derive when both detectors can discriminate
   Y while remaining independent conditional on each X in this family.
   Keep the single-informative-detector comparison primary.

Use exact rational calculations in Python with no downloads. Supply
the transition matrices, audit scores for each world, grid counts
and a second calculation checking the crucial claims. Run from the
repository root with `python3 -I experiments/coupled-roles/check.py`.
Exact comparisons have no sampling error. The strongest limitation
is reliance on a particular coupling and on verified adjacency. Audit
mistakes and field performance require separate study.
