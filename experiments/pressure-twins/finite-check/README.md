# Referee note: explicit finite observation horizon

The proposed 34L tail bound is valid for positive ranges. The signs and exact monopole amplitudes improve the universal bound to **6L** under the same assumptions and with the same X. This is a conservative sufficient observation horizon, without a claim that it is optimal.

Take the three unit point monopoles with hypothesis coefficients +1, −1, −1; source and receiver depths strictly inside (0,L); common nonzero causal waveform with infimum of support 0; 0<R_i≤P and τ_i∈[τ_min,τ_max]. The medium and mixed boundaries are those of the [all-time converse](../converse.md). Put A=c(τ_max−τ_min) and X=A+P+P²/(2L). If pressures agree from τ_min until any time strictly after

\[
T_* = \tau_{\max}+\frac{\sqrt{P^2+(X+6L)^2}}{c},
\]

then all three ranges and onsets coincide, H=2L/3, and the original depths satisfy the converse's classified family. No zero-range, boundary-source, detectable-amplitude, finite-precision or finite-noise extension is claimed.

## Timing and weight facts

In the notation of the all-time proof, group sources of common (R,τ) and fold the signed image measure about H. A nonzero folded phase gives radial distances x in one congruence class modulo 2L with alternating nonzero integer weights. Let a source-group event at x>X coincide with another group at distance y. Write r=√(R²+x²), s=√(S²+y²), δ=c(σ−τ). Then r−s=δ and y≥x−A−P>P²/(2L). Both \(\phi_R(x)=r-x\) and \(\phi_S(y)=s-y\) lie strictly between 0 and L, because \(\phi_R(x)=R²/(r+x)<P²/(2x)\) and likewise for y. Thus

\[
y-x=-\delta+\phi_R(x)-\phi_S(y)\in(-\delta-L,-\delta+L).
\]

For fixed phases this open interval of length 2L admits at most one phase-index difference, hence one fixed value d=y−x. The coincidence equation is √(R²+x²)−√(S²+(x+d)²)=δ. Its derivative vanishes only when (S−R)x=Rd, since both distances are positive. Except for R=S and d=0 it has at most one stationary point, so there are at most two solutions. In the exceptional case the equation holds only when δ=0, identical group excluded. This proves the proposed bound: at most two other monopoles, four phases each and two coincidences per phase, so among 17 samples of one nonzero phase in (X,X+34L] at least one is unmasked.

When onsets agree and ranges differ, coincidence gives d(2x+d)=R²−S². The sign of d is fixed by the ranges and |d|<L. Each d gives at most one x. The phases of every folded group are symmetric under negation modulo 2L. Therefore for two groups of k and l nonzero phases there are at most kl/2 possible coincident phase pairs involving x or y in the late region: negating both phases exchanges the signs of the unique representative d in (−L,L). Self-opposite pairs cannot contribute at nonzero d strictly inside that interval. This is an upper bound on distinct collision times, including collisions just outside the chosen interval at the other group.

A single source at z has folded phases, with signed coefficients in the x coordinate,

\[
 x=\pm(z-H)+2nL:\quad (+1)(-1)^n,\qquad
 x=\pm(z+H)+2nL:\quad (-1)(-1)^n,
\]

multiplied by its hypothesis sign. The two phase families cannot coincide modulo 2L because 0<z,H<L. The positive family coincides with itself only for z=H, giving magnitude 2 on phase 0. The negative family coincides with itself only for z+H=L, cancelling by the odd shift. Thus for x>0 every source weight has magnitude 1 or 2; magnitude 2 occurs only at z=H on phase 0. Every singleton has a unit-weight phase except z=H=L/2, in which case only the magnitude-2 phase remains. Without a receiver-depth source, the nonzero phase count is either four (generic) or two (z+H=L). At any given tested distance a singleton contributes at most one such signed folded coefficient. Coefficients and signs refer to the exact image model, with amplitude equal to the coefficient divided by r.

## Improved bound: three whole antiperiods

Discard any identically zero folded group. If there is a remaining group we exhibit an uncancelled image impulse with x in (X,X+6L] in one of the groups. There are exactly three samples of each nonzero phase in this half-open interval.

**One or two nonzero groups.** With only one, take any phase. With two, the larger source group has two monopoles and the other one, since singleton folds are nonzero and there are only three sources in total. Choose the group of two. If onsets differ, fix one nonzero phase of magnitude m and write b for the magnitude of the singleton coefficient. Cancellation requires m/r=b/s, where b is either 1 or 2 and r−s=δ≠0. For each b there is at most one positive r (and hence one x); b=m cannot work. There are at most two cancellations of that phase. If onsets agree, choose all k nonzero phases of the larger group. By the equal-onset count the other group (l≤4) can coincide at most kl/2≤2k times, fewer than the 3k arrivals of this group.

**Three singleton groups, onsets not all equal.** Choose a latest-onset source. At its late event r≥x>X≥A, every earlier competitor has r<s≤r+A<2r. A single earlier-onset competitor cannot cancel a coefficient of magnitude m∈{1,2}: the necessary ratio s/r=b/m for b∈{1,2} has no value strictly between 1 and 2. If exactly one other source shares the latest onset, every cancellation must include that source; the equal-onset collision bound on the chosen group's k phases gives at most 2k such arrivals, insufficient for 3k arrivals.

If both other onsets are strictly earlier, any cancellation must include both. Choose a magnitude-1 phase of the latest source if available. After dividing out its sign, its amplitude is +1/r. When both competitors have magnitude 1, each reciprocal lies strictly between 1/(2r) and 1/r; equal signs overwhelm +1/r or augment it, opposite signs have too small a difference. When both competitors have magnitude 2, each contribution magnitude lies strictly between 1/r and 2/r; again neither sum nor difference cancels. The only possible weights and signs are −2/s and +1/u, with

\[
\frac{2}{s}=\frac1r+\frac1u,\qquad s=\frac{2ru}{r+u}.
\]

Since r<u, r<s<u. The magnitude-2 source therefore has the unique intermediate onset (if the two earlier onsets tie, this is impossible). It can supply that weight only at depth H and on its phase 0. This fixed phase coincides with the chosen phase at most twice. If the latest source has no unit-weight phase, then H=z=L/2 and its only phase has magnitude 2. Both earlier coefficients of magnitude 1 sum to less than 2/r; two of magnitude 2 sum to more than 2/r or have difference less than 1/r. Thus a cancellation needs exactly one magnitude-2 and one magnitude-1 competitor. At H=L/2 a source at H has only the magnitude-2 phase and any other depth has only magnitude-1 phases. Only a fixed one of the competitors can supply magnitude 2; again at most two collisions with that phase. Three tested samples suffice in both cases.

**Three singleton groups, all onsets equal.** Ranges must now be distinct. If a source is at H, choose its magnitude-2 phase 0. A two-source cancellation would require another magnitude-2 source also on phase 0, forcing d=0 because |d|<L, impossible for distinct ranges. A three-source cancellation requires both other weights to have magnitude 1 and the opposite sign. Each competitor has at most four magnitude-1 phases, symmetric under negation, and at most two can coincide with phase 0 at the prescribed sign of d. So there are at most two cancellations of this phase.

Otherwise all weights have magnitude 1 and a collision of three sources cannot vanish (the three signed coefficients sum to an odd integer). Any cancellation consists of exactly two opposite weights. Choose the late samples of **all** three sources. Let k_i∈{2,4} be their nonzero phase counts. For a pair of sources there are at most k_i k_j/2 collision times by phase negation, hence at most twice this many canceled selected samples, since each pair coincidence uses at most two selected samples. There is also a sharper signed phase-difference count. Write each phase as ε_i z_i+η_i H+2nL, where ε_i,η_i=±1 and its coefficient is the source hypothesis sign times −ε_iη_i(−1)^n. The difference classes of a pair are

\[
\epsilon_j z_j-\epsilon_i z_i+(\eta_j-\eta_i)H\pmod{2L}.
\]

There are at most twelve classes (four choices of ε and three of η difference). They come in opposite pairs; at most six admit the required nonzero sign of d with |d|<L. Each such d fixes at most one collision. For the pair with the **same hypothesis sign** (the two negative monopoles), the cases η_i=η_j and ε_i=ε_j cannot cancel: d=ε_i(z_j−z_i) is already in (−L,L), forcing equal period indices and equal coefficient signs. Of the remaining difference classes, η_i=η_j with opposite ε gives at most one d of the required sign and η_i≠η_j gives at most four. The same-sign source pair therefore has at most five canceling collisions.

If all k_i=4, the three pairwise cancellation bounds total at most 6+6+5=17. This can hide at most 34 samples, fewer than the 36 tested. If the sorted k counts are (2,4,4), the bounds are at most 4+4+6=14 pair cancellations, fewer than needed to hide 30 samples. For (2,2,4) the bounds total 2+4+4=10, insufficient for 24 samples; and for (2,2,2) they total 2+2+2=6, insufficient for 18 samples. Overcounting simultaneous pair events can only weaken these upper bounds. Thus at least one of the selected points is unmasked in this final case too.

## From impulses to the recorded pressure

The unmasked impulse above arrives at a time ≤T_*. If any group fold were nonzero, the combined signed impulse measure would therefore contain a nonzero atom at or before T_*. All arrival times are bounded below by τ_min and the impulse measure is locally finite. Choose its earliest nonzero atom t₀. Since the common waveform's infimum of support is 0, its convolution has a nonzero distributional restriction arbitrarily close to t₀, before the next nonzero atom can contribute. Any observation that ends strictly after T_* detects a difference in exact pressure. This reasoning requires no positive lower bound on the pulse amplitude, pulse duration or time between the first two surviving atoms; the strict horizon and exact equality are essential. If no folded group is nonzero, the orbit count/sign classification of the all-time converse applies directly. The finite bound concerns an ideal field and an exact waveform, not resolvability of its arrivals, propagation loss at long ranges or an experiment with acoustic noise.

## A smaller starting threshold

The starting threshold X supplied in the question can itself be shortened. Set

\[
B=\max\{0,(P^2-L^2)/(2L)\},\qquad X'=A+\sqrt{P^2+B^2}.
\]

For x>X', coincidence gives s≥x−A>√(P²+B²), hence y>B. Also x>B and r>A. For any positive horizontal range at most P and distance v>B, the inequality √(P²+v²)−v<L follows exactly from P²<2Lv+L². Thus both radial corrections remain strictly below L and all calculations above go through with X' in place of X. Since B≤P²/(2L), X'<X for the stated positive P,L. A still shorter conservative horizon is therefore

\[
\tau_{\max}+\frac{\sqrt{P^2+(X'+6L)^2}}{c},
\]

again with a strictly later end of observation. The simpler proposed X is sufficient too.

## Finite sanity checks

```sh
python -B check.py
```

The standard-library check verifies the signed phase classification at 1,070 integer depth/receiver combinations, and the same-/opposite-hypothesis-sign equal-onset phase-difference bounds on 105,976 cases. It then uses exact radical-time keys and rational folded amplitudes to test the shortened threshold X' on 6,000 seeded integer configurations and 15 explicitly classified equalities. All checks pass. The integer-onset sample is limited (irrational propagation lengths seldom coincide for different integer onsets), so the arbitrary-real finite-horizon conclusion follows from the proof, not this grid. See [results](results.txt).
