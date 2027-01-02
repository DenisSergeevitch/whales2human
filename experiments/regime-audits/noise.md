# How many answers on the same gap if the checker makes mistakes?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Follow-up to [T-4245](README.md). Assume the [original experiment](sharp.md)
except that a check now reports a bit Y. Given the full hidden path, marks, regime and queried gaps,
assume independent answers with common unknown probabilities f and s of
saying "adjacent" on a nonadjacent and an adjacent gap respectively.
Require f < s. This model allows independent repetitions on a gap.
The statements concern exact probability laws.

**In the worst case one gap must allow three answers. Two suffice
and can be necessary for symmetric errors.** This remains true for
arbitrarily small positive error bounds. For r ≥ 2 the total budget
of 2r−1 answers per window and the shortest window of 6r+2 retained
marks at that budget both stay sharp. Calibration uses separate
windows. Shared omissions across all reviewers can defeat this method.

## Calibration on a random subset of windows

Reserve a positive fraction less than one for calibration. On a
uniform random internal gap ask for three answers. If the true
adjacency prevalence is p, the probability of j positive answers
out of j on this gap is mⱼ = (1−p) fʲ + p sʲ. Thus for 0 < p < 1,

    S = (m₃−m₁m₂)/(m₂−m₁²) = f+s,         P = Sm₁−m₂ = fs.

The ordered roots of x²−Sx+P identify f,s. With two groups having
different m₁, two answers per gap suffice since S = Δm₂/Δm₁.
Under symmetry f = 1−s = e < 1/2, just two answers suffice in
one group, since the disagreement rate is 2e(1−e).

On the other windows replace each requested true adjacency in the
signed products by (Y−f)/(s−f). Conditional expectations of products
are preserved. This needs independence even after conditioning
on the entire hidden record and marks. Alternatively invert the
channel on each fixed joint law. A small s−f can be costly.

If m₂ = m₁² then p is zero or one. Use ones for all answers. For p
equal to one that is correct. For p equal to zero, almost every regime
satisfies w(D₀+D₁)1 = 0 in the notation of the proof. Full support
of w would force both registration matrices to vanish. Otherwise w
is concentrated on one state, so wQ = w and 0 ≤ M ≤ Q imply
wM = (wM1)w. Then h = 0. No level is visible and using ones
(equivalent to R = I) still gives zero weights in the construction.

Three answers fit the budget since r ≥ 2. The original lower bounds
apply because an exact checker can simulate a fixed noisy channel
including repetitions by reusing the true answer on each gap.

## Why two answers on any number of gaps can fail

Choose a symmetric retained chain Q with diagonal (1+q)/2 and
off-diagonal (1−q)/2. At each true step independently choose to
stay and miss with probability 1−t or to transition by Q and
register the resulting state correctly with probability t. This
is transition-dependent registration. In particular every change
is recorded. The retained law has covariance h=q/4, the true chain
has second eigenvalue λ = 1−t(1−q). Conditional on this regime the
adjacency bits are independent Bernoulli(t), independent of the marks.

Take equal mixtures of q = −1/2 and −1/8 in both worlds. Within
each world use the same (t,f,s) for both levels.

* With (1/2,1/4,3/4) the two λ values are 1/4 and 7/16.
* With (9/13,1/8,2/3) they are −1/26 and 23/104.

Both give m₁ = 1/2 and m₂ = 5/16. This determines the full
exchangeable law of two answers on each gap. Even generating all
such pairs in advance gives the same joint observation law on every
length. Adaptive selection cannot separate the two worlds either.

The construction also works for any error bound 0 < d < 1/2.
Use q = −4/9 and −1/8, again equally weighted. For the two worlds
use z = 3/2 ± d/2, a = 9/13 and b = 6(1−d)/13. Set

    t = z²/(1+z²),     f = a−zb,     s = a+b/z.

Then f = d[9∓3(1−d)]/13 and 1−s = d(6±2)/(13z) lie strictly
between 0 and d. The same m₁ = a and m₂ = a²+b² occur in both.
But λ = (1+qz²)/(1+z²) changes sign at z = 3/2 for the first q
and remains positive for the second.

## Why one symmetric answer can fail

Use q = −1/2 and two equally weighted regimes. With symmetric error
e the observed positive rate y = e+(1−2e)t gives

    λ = (2−3y−e) / [2(1−2e)].

For 0 < E < 2/5 take y = 1/2 and 2/3−E/6. Compare e = E/4
with e = E, setting t = (y−e)/(1−2e) in each case. Both worlds
produce the same records with one answer per gap. The first λ is
1/4 in both, the second is positive in the first world and negative
in the second. The effect approaches zero along with E.

## Check

Run `python -BI noise.py` here and compare [the output](noise.txt).
See the [plan and timing](noise-plan.md). The [code](noise.py)
also checks the original example with gaps 1,3,5. Its signed
difference has every two-answer projection zero. At fixed marks
it therefore changes sign on flipping any one bit. Passing through
the channel multiplies this difference by (s−f)³. With 10% symmetric
error only 51.2% of the original total variation remains. These
are artificial laws. No field error rate or true sequence is inferred.
