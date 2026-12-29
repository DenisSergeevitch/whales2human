# Can three imperfect searches recover excess changes of role?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory mathematics. This is the initial plan. No field records.
I know the two-channel result and have sketched a proof route involving
quadratic equations and an alternative factorization. The proposed rank
and the exact examples have not been tested.

## Question and strongest rival

Take a correctly ordered list of coda starts with two recorded marks.
A mark can misidentify the source. When two different marks follow
each other, did the sender role tend to change in the true sequence?
[The closest test](https://github.com/DenisSergeevitch/whales2human/pull/4094)
requires one search with the same sensitivity on every missed
transition. No encounters are shared. Here all additional searches
can favor different transitions. Keep which combinations found
anything inside each gap. Variation across those combinations might
locate the hidden transitions, or all channels might miss a common
class in ways that conceal the opposite sign.

The target is the sign of the expectation of the
[excess change count](https://github.com/DenisSergeevitch/whales2human/pull/3974)
in a stationary true block of any fixed length at least three. Compare
with permuting the same counts, as in
[the sign calculation](https://github.com/DenisSergeevitch/whales2human/pull/4405).
The two roles need not be individual whales. This is a measurement
question after the recording. No recipient, response time or behavioral
prediction. No progress check or independent encounters claimed.

## Population and observations

Use two hidden roles, a positive stationary Markov transition P and
positive matrices F,D0,D1 adding to P. A true transition gives a miss
(F) or a report marked 0 or 1. Draw independently on different steps
given the role path. No false entries, duplicate reports, termination
or sorting errors. Use the stationary retained law, summing over any
number of misses before each report. Each extra channel independently
finds a missed event conditional on its transition i to j with unknown
probability strictly between zero and one. These four probabilities
may all differ by channel. There are no false finds. The only answer
per channel per gap is whether it found at least one missed event,
even if channels found different events. Every gap is checked. One
cannot count independent trials by treating reports from one gap as
independent. Common masking, clocks, echoes, linked path errors and
correlated search failures are excluded by assumption. They must be
checked independently before applying an identification result.

Use the 2 by 2 table G of adjacent retained marks, the lag two table J
and the joint tables N(S) of adjacent marks and no find by any channel
in nonempty S. Use all gaps in the denominator of every N. Require
G and every N invertible. No timing, number of misses, match between
finds, verified roles, calibrated rates or reference list is given.

## Predictions and decisions

1. Three channels suffice on a generic subset, meaning failure only on
   zeros of finitely many nonzero polynomials in the probabilities.
   The main test is identification of the sign for every admissible
   model giving the same tables, including alternatives outside the
   generic subset. Give a rule on the tables with a directly checkable
   rank condition. Abstain on failure of that condition. I predict we
   can recover both eigenvalues of P. A rank obstruction to this route
   counts against the proposed method even if a different test exists.
2. With two channels predict a counterexample of opposite signs even
   for all retained words with both answers at every gap, positive
   transition-specific sensitivities and nonsingular tables. I will
   first try keeping the retained report operators fixed, changing
   the missed matrix by mixing one hidden row into the other, and
   refitting sensitivities. Failure to find a pair is inconclusive.

For the first test form L(S)=inverse(N(S)) G minus the identity.
Use inclusion and exclusion to obtain same-step intersection operators
X(A) for each nonempty subset. A bilinear contraction r X(A) s is
written y(A). In a suitable basis each of four coordinate pairs is
expected to extract a single hidden transition, making these numbers
proportional to products of the sensitivities indexed by A. Test the
two equalities among y(1)y(23), y(2)y(13), y(3)y(12), then the three
equalities y(i)y(123)=y(ij)y(ik) for distinct i,j,k. Predict rank five
in the nine coefficients of bidegree (2,2). Attempt to complete the
empty subset using y(empty)y(ij)=y(i)y(j). If rank five fails record
it and label any new route separately.

## Check and stress test

Use exact fractions. For a first interior check take rows of P as
(2/5,3/5),(11/20,9/20). Miss each transition with probabilities
(1,2,3,4)/10 in row order, then mark zero among detected transitions
with probabilities (8,2,7,3)/10. Check channels with probabilities
(2,3,4,7)/10, (4,8,2,5)/10 and (8,6,3,2)/10.
Check also a repeated constant 1/2 channel design as a degeneracy
control. A nonzero rational minor is sufficient evidence of generic
rank when supported by the proof. If needed, look for a witness using
the same transition rule with channel numerators 1 through 9 and
report any search as exploratory. No frequency estimates or multiple
testing on recordings. Repeat the sign check by summing true strings
of lengths 3 to 8. Independently reconstruct measured tables by
summing paths or solving first-step equations without the fitted
operator transformation. For the counterexample verify all-word
equivalence algebraically and enumerate short marked words with the
answer patterns. Record exact inputs, script, commands and limitations.
The method is a population test. Near a singularity even a correct
population identity can be unusable with finite data.
