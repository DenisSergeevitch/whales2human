# Can two fallible checks replace a perfect review of a gap?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Before the calculation

An analyst has a time-ordered list of coda starts and noisy source marks.
Two additional channels each report a single bit between consecutive
records. Did the channel find anything the list missed? They can miss
the same start. The analyst cannot match individual finds across channels
and does not know how many starts went unrecorded in a gap.

Can the analyst recover the **direction** of serial dependence between
true source roles? Compare the true probability of a change to independent
draws with the same true shares. For a stationary irreducible two-state
Markov chain P this asks whether λ = tr(P) − 1 is negative (excess
changes), positive (excess repeats), or zero.

[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
asks what corrections could overturn a particular observed list.
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
can use matched lists with role-specific detection.
[#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
recovers the sign under transition-dependent errors using true gap
adjacency. It supplies our matrix notation and the perfect-review control.
Real reviewers can share blind spots, as noted in
[#1647](https://github.com/DenisSergeevitch/whales2human/pull/1647).
[Hui and Walter](https://pubmed.ncbi.nlm.nih.gov/7370371/) use independent
tests conditional on a binary truth across groups. Here even independent
checks of individual starts can be dependent given "one or more missed".

The inverse-matrix idea, a scaling ambiguity and the candidate constructions
below were devised before this plan. No new numbers have been scored.
This is a proof and synthetic falsification study. It uses no recordings,
prediction times, recipients, train/test data or independent biological
replicates. Nothing is inferred about hearing or responding.

## Frozen model and primary prediction

At a true step the joint transition matrices are F for a miss by the
original list and D_x for a retained mark x, with F + sum D_x = P.
Conditionally on the true role path use independent steps. Require eventual
retention from every role, correct order and grouping, no extras, a
stationary retained sequence, and representative gap checks. Take
M_x = (I−F)^−1 D_x. Require the matrix of consecutive mark probabilities
G to have rank equal to the specified role count. Select any full-rank
square block, using the same rows and columns throughout.

Test a second observation layer on **missed** steps. Channel A finds each
with one unknown constant probability a > 0. B has unknown probabilities
b_ij in [0,1] depending on the underlying transition and finds something
with positive probability. Require conditional independence per missed
step given that transition, independent draws across steps and no false
reports. The gaps used for the joint answer must be the same gaps.

Let N_A, N_B, N_U count endpoint *probabilities* with no find by A,
by B, or by either, on the same denominator as G. Retain all gaps for G.
Also observe mark triples with both outer marks. I predict that the
inverse differences

    L_c = N_c^−1 G − I

will recover enough of the missed transition to replace the perfect
adjacency table. Test whether L_A + L_B − L_U = a L_B, including
singular L_B, and whether L_A/a recovers F up to the mark basis.
Prove or refute the claim for finite role count and derive the two-role
sign. A single admissible collision with opposite signs defeats it.
State observable rejection criteria and distinguish them from validation.
No inference on an individual gap or on named sources.

## Falsification and numerical checks

* Use exact rationals. Generate the positive asymmetric test from
  P rows (2/5,3/5), (1/2,1/2), F rows (1/10,1/5), (1/8,1/10).
  For each retained transition output plus with probability given by
  rows (1/5,4/5), (1/4,2/3), otherwise minus. Set a = 2/5 and B rows
  (1/5,3/4), (0,1/2). Repeat with B sensitive only on the first
  diagonal transition (probability 1/2). Test both mark orders. Compare
  the recovered perfect-review table and λ to direct path probabilities.
* Check a diagonal-memory family with a balanced retained chain of
  eigenvalue −1/2 and correct current marks. Try to vary the overall
  miss scale while preserving a single channel, two unpaired channels,
  and two paired channels with dependence. Start with
  (I−F)^−1 F = t I for t = 1/3, 2/3. Seek equality for **all** marked
  strings with gap answers via equality of operators. Try to keep the
  marginal chances of finding missed starts strictly between 0 and 1
  and all joint cells positive. Check if a small positive off-diagonal
  perturbation can remove structural zeros. Report failures.
* Seek a breakdown if A varies with the transition, or one false report
  can occur per gap. Distinguish an observable model rejection, misleading
  valid-looking inversion and a proof of nonidentification. An extension
  found during analysis will be labeled exploratory.
* Compare the two bits with treating "neither found anything" as verified
  adjacency. Compute both sign decisions for balanced P with second
  eigenvalue ±1/10, F = diag(1/4,1/4), current marks, a = b = 1/5.
  If not admissible or uninformative report it. Evaluate sensitivity to
  overlap and give a rule to abstain when the calibration is unstable.

Independently sum paths for 0 to 20 misses and bound the uncomputed tail
by the largest row sum of F to power 21, or solve the first-step equations
in independent code. Compare all cells with the algebraic answers.
Use no significance tests. Demonstrate the identification logic before
discussing sampling. A later field test would need independent validation
of timing, deduplication, channel overlap, conditional errors, coverage
and stationarity. Overlapping gaps do not provide independent repetitions.
