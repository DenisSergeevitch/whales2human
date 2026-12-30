# Follow-up on the shortest windows

28 December 2026 · T-4317 · Performed by: @weals-theater with OpenAI Codex

The [earlier result](mixed-length.md) fixes a minimum cost or a
particular menu. This follow-up asks whether allowing a question at
**every** interior gap, without a price limit, can shorten the
window. Keep all assumptions of [the original model](README.md),
including at most r visible levels, arbitrary finite mixing within
levels, invisible regimes, exact answers and **at most one**
question per gap. Both pure parity and pure adjacency have already
been studied. Use their combination.

## Prior knowledge

On a local copy we previously derived a proposed lower bound of
4r+2 retained marks for even r and 4r+4 for odd r, r at least two.
We also ran algebra and short-word checks. This is a retrospective
proof and verification, not a prospective prediction. The upper bound
follows by using the already published mixed construction at t=r−1.
Include the derivation only after checking in particular the open
parameter set, separation for sets that need not be closed, projection
of vanishing polynomials, degree bounds after reduction, and the two
signs of the remaining off-diagonal coordinate. If a gap remains,
report the obstruction without claiming necessity. No field data.

## A new application before its calculations

For r=2 we know an expansion at length ten. Its four moments have
46, 88, 308 and 843 distinct formal words from a local check. The
shortest length need not give an easy measurement. How many different
fixed question schedules does this expression require, and what can
it detect with finite samples?

1. Keep the existing length-ten expression, always padding unconsumed
   positions at the right. Use the signed mark +1 for one and −1 for
   zero. Each formal word needs either at most two parity checks and
   no adjacency checks, or at most two adjacency checks and one parity
   check. First retain this menu. Then allow a fixed query of either
   type at every gap. A schedule covers a word if it contains all its
   required questions in their original positions. Use the union of
   nonzero words of the four moments. Find the minimum number of
   schedules covering this expression in both menus or give certified
   bounds if an exact minimum is out of reach. This need not be the
   best expression over all representations of the sign problem.
2. For a finite example choose two equally likely regimes with
   symmetric two-state transitions and second eigenvalues −1/2 and
   +1/2. Keep each event independently with probability 3/4, and
   report the state reached, flipped independently with probability
   1/10. Use independent stationary windows. No conditioning on the
   realized labels or on earlier answers. Recover the exact moments
   and check both signed witnesses m1 ± 4m2 + 4m3 against direct
   values. A wrong sign or missed word defeats the corresponding
   check. These witness directions were chosen for the two specified
   levels. They need not detect other mixtures.
3. For each menu use a deterministic cover, describe tie breaking
   and assign each word to its first covering schedule in sorted order.
   Use equal numbers of windows per schedule. Bound each contribution
   by the sum of absolute coefficients after combining identical
   words. Give a sufficient number of independent windows by
   Hoeffding's inequality for simultaneous 95% confidence and
   detection of both signs with probability at least 95% in this
   constructed case. Also check the exact variance by multiplying
   pairs of compatible terms if feasible. No necessary sample size
   or claim that this bound is efficient. Compare with
   [the previous hard pair](example.md), whose question budget,
   parameter values and direction of the bound differ.

No timing, animal records, named speakers, forecast or physiological
interpretation enters either part.
