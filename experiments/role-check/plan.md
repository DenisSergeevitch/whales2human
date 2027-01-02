# Which extra observation turns a tendency into a switching frequency?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Aim

At each true coda start consider the local source role. How often
does it differ from the role at the next true start? An event missed
by both recorders can change that comparison. [#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
identified the sign of a binary tendency. Its examples gave 3/8 and
9/32 true changes with the same observations, even including the
positions of all misses. Here we want the **fraction** changing,
allowing an additional check of only one endpoint. No time in seconds,
animal attribution, hearing, listener outcome or behavioral forecast.
No recordings, dates, labels, fitting, holdout or biological replication.
All data are artificial probabilities. The earlier examples are known.
The proposed identities below were derived before these checks.

[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
already recovered this fraction under a stronger observation law.
[#4030](https://github.com/DenisSergeevitch/whales2human/pull/4030)
verified a later true role in a persistent-error model. [#4044](https://github.com/DenisSergeevitch/whales2human/pull/4044)
compares finite budgets for a sign. We study exact identification and
errors in the extra labels. Do not equate exact identification with
a practical number of checks.

## Input and prediction

Use the stationary irreducible K-role Markov model and notation from
[#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031).
At each true step F is the joint matrix of moving and missing,
D_x of moving and recording mark x. Their sum P is stochastic.
Marks and misses can depend on both true endpoints, independently
across steps given the roles. No independence of the recorders.
Require correct order and matching, no extras, eventual detection
and stationarity at retained starts. A miss or a wrong link in the
extra check is not automatically covered.

For retained marks X,Y a step apart, take population pair table G,
table A for the same pair with no missed start in between, and H
for two marks two retained steps apart with the middle mark summed
out. Use all gaps in the denominator of A. Require known K and
rank K of G. Choose a nonsingular K by K block and keep the original
row and column marginal probabilities u and v on these symbols,
with u a column and v a row. A gap check and a role check can use
separate representative samples. No rate claim if these laws differ.

### Binary primary test

For a random retained start, check its true role R in {0,1} and keep
its mark X. Let b_x = Pr(X=x,R=1). Test the identity

    f = v A⁻¹ / (v A⁻¹ u)       π₁ = f b

where π is the stationary distribution at **all true starts**.
Set f to zero outside selected rows. Combine this scalar with the
identified second eigenvalue λ of P to obtain 2π₁(1−π₁)(1−λ).
Explain when an unweighted proportion would suffice and construct
an observational equivalence when it fails. Minimality means one
additional scalar moment can suffice and zero need not, given the
stated input tables. No claim about the minimal number of checked
events or communication complexity.

Use P with rows (3/4,1/4) and (1/2,1/2), retention given current role
(1/3,2/3). Given retention the binary mark is correct with probability
p = 5/8. Thus F and each D_x are P times the corresponding diagonal
probabilities. Also use p = 3/4, 9/16, and 1/2 as controls, abstaining
if rank fails. For the primary p transform each step matrix T to
S⁻¹ T S using S with diagonal 49/50 and off-diagonal 1/50. Check
stochasticity of the sum, positivity, equality of all unanchored
observations and of the unlinked retained role fraction, and a
different true fraction changing. Test whether any f is negative.

### What if the checked role is wrong?

Keep the same observed b, now for an imperfect binary answer, and
allow total disagreement with R on at most 1/100 of retained starts.
No restrictions on dependence of this error on the current mark.
Use this and 1/200 as separate scenarios for all informative binary
cases. Neither error rate is a field estimate. Treat the ordinary
mark and adjacency tables as exact.

Bound π₁ by transferring up to the allowed mass between the two
answer columns **within** each mark. Optimize the linear form by
using the largest improving absolute weights first, never more than
the available mass. Clip to [0,1] and any constraints on π from λ.
Map the interval to the switching fraction, checking 1/2 as well as
endpoints. Seek witnesses for all reported extrema. Replace the
columns of joint mark/role probabilities by the proposed split
and use the induced change of basis on every step matrix. Verify
nonnegativity, the complete unanchored law and a coupling attaining
the observed answers within the allowed error. Call bounds sharp
only with valid witnesses. Try to prove local sharpness for every
strictly positive two-state model with exactly two marks and full
rank, around truthful answers. A negative transformed entry defeats
the proposed witness. A failed witness is inconclusive about sharpness.

### Multiple roles and an unknown binary response law

A separate design retains both marks and a single binary response
about the **earlier** role only on truly adjacent gaps. Its unknown
success probability c_i for role i must be constant conditional on
that role and the two marks in this stratum. Let T be the joint table
of these pairs, adjacency and response one, keeping the denominator
of A. Predict recovery of the true transition flows up to permutation
if all c_i differ. Use diagonalization as in
[Bonhomme, Jochmans and Robin](https://doi.org/10.1214/15-AOS1376).
Identify what remains for equal c_i. Also check full true labels
linked solely to X, and distinguish them from one binary response
linked solely to X. Binary minimality here concerns the number of
response values, given the specific population tables.

Take K = 3, P with rows (6,3,1), (1,6,3), (2,2,6) divided by 10.
Retain with probability 1/2 and report the current role with probability
1/2, each other with 1/4. Use c = (1/4,1/2,3/4). Use the same c for
a separate one-sided test of responses on random retained starts.
Try S equal to identity except row 2 set to (1/100,49/50,1/100),
numbering rows from 1. This preserves c as a column. Check if
one-sided answers can agree while switching differs.

Next set c = (1/4,1/4,3/4). Use S equal to identity except entries
S₁₂ = π₂/20 and S₂₁ = π₁/20 with corresponding diagonal reductions.
Check whether true and retained role proportions, unanchored words,
response tables and flows between the two distinguishable groups
agree while total role switching differs. Require admissible matrices.
For both tests check true-step words through length four and prove
any all-length claim algebraically.

### Current-role recording control

Revisit #4005 with K current roles, full-rank emission and invertible
retained chain Q. Check whether adjacency linked to the preceding
mark still suffices without a role check, using its recovery formula
with h the adjacency probabilities given retained roles. Verify on
the original binary and three-role inputs. As a no-adjacency control
fix binary Q with diagonal 3/4 and the same conditional mark accuracy
5/8. Try common retention 1/2 or 3/4, inverting for P as in #4005.
Check agreement of the retained process even with every retained role
known. The rival explanation is a different law of missed starts.

## Checks and reporting

Use exact fractions throughout. Build forward observations from each
mechanism and check the proposed reconstructions against direct
stationary frequencies. A wrong recovered probability on an admissible
full-rank law rejects the corresponding identity. Preserve failures
and any exceptions. The replay will run from the root with Python
3.12 using `python3 -I experiments/role-check/check.py` and no external
data. Ask for a second derivation or independent arithmetic check.
