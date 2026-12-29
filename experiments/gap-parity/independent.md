# All lengths checked by finite-dimensional closure

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

This exact internal check of the two-level example in the
[parity experiment](plan.md) sums every possible missed count
and allows arbitrary numbers of retained marks. It tests the
**number of parity answers**. The different [length bound](length.md)
uses unrestricted hidden variation within levels.

Use the basis (1,1)ᵀ, (1,−1)ᵀ and the following parameters for
j = −3,…,3 with η = 1/60,

    Q = diag(1,−1/2),     C = [ a   jη ],     a = 3/7,
                              [ jη   d ]      d = 1/2 + η²/(2+2a).

In physical coordinates R = 2C(I+C)⁻¹, F = I−R, D = RQ.
Given retention the mark reports the **next** state, with
independent symmetric error ε. Use ε = 0 and 1/4 separately.
Thus Dₓ is D with column x multiplied by 1−ε and its other
column by ε. The physical entries of F and D are positive.
For ε = 0 each Dₓ has a zero column, while for ε = 1/4 both
are strictly positive. The signed difference between the two
mixtures is given by the weights in increasing j,

    (−1, 6, −15, 20, −15, 6, −1) / 32.

Positive entries and absolute values of negative entries each
sum to one. The second eigenvalues by absolute index are
−14/108007, 14/107993, 98/107951 and 238/107881. One population
has both signs, the other only positive values. The respective
covariances for ε = 0 and 1/4 are −1/8 and −1/32 throughout.

## A separate first-return calculation

Construct four transient states (running parity, physical state).
A miss changes parity and moves from i to k with weight Fᵢₖ.
A retained mark x absorbs into the outcome (x, current parity, k)
with weight (Dₓ)ᵢₖ. Solve the four simultaneous first-step equations
with eight terminal columns by rational elimination. The transient
matrix has maximum row sum below one. This includes arbitrarily
many misses. Start each gap at parity zero. For an unchecked gap
sum the two parity outcomes. This also supplies the initial mark
operators. Verify their sum is Q and the initial row (1/2,1/2)
is stationary in retained time.

## All finite marked words

Use 14 coordinates, two hidden states for each of the seven j
values. Concatenate the stationary rows multiplied by their signed
weights. A token is one observed mark with either no question at
its preceding gap or a specified even or odd answer. Apply its
two-state transfer separately in every block. The sum of the
resulting coordinates after a word is its probability difference.

Start with both possible initial marks, unchecked. Close their row
span under both unchecked extensions. After each closure extend
by all four checked tokens, then close again under both unchecked
extensions. Rational row reduction discards dependent vectors.
A new independent row always raises the rank in dimension 14.
Linearity gives by induction that the kth space is exactly the
span of rows with k checked interior gaps at every finite length.

At k = 0,…,6 the ranks are 2, 4, 6, 8, 10, 12 and 14 in both
error models. The coordinate sums vanish on every basis vector
through five checks. Thus even a rule reading the whole word before
choosing its next question cannot separate the mixtures with five
answers. Fix its random seed and read each consistent transcript
as one marked word with specified answers at its visited gaps.

At six checks, seven zero marks with all answers even have
probability differences −1/1087163596800000 for ε = 0 and
29/69578470195200000 for ε = 1/4. In the first case the conditional
probability of that entire event in a regime is

    (1/2) [ ((Q + CQ)/2)₀₀ ]⁶

in physical coordinates. The quantity in brackets is affine in
jη with slope 1/8. Summation gives −45η⁶/(4·8⁶), agreeing with
the independent calculation. This witness distinguishes just this
pair. Other pairs require longer windows.

Run `python3 -I -B independent.py` here with Python 3.12. Compare
[code](independent.py) and [output](independent.txt). No field
data or external packages.
