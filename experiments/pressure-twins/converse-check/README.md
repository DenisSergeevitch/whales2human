# Referee note: exact converse for one receiver in the mixed-boundary guide

The all-time identity in the [adjacent pressure example](../README.md) has the proposed converse, under the stated three-dimensional point-monopole model, even with separate unknown emission times and horizontal positions. The proof uses the entire retarded pressure field at one hydrophone and its known receiver depth; it supplies no identifiability result for a short record or a different boundary model.

## Statement

Let the homogeneous layer be 0<z<L, infinite horizontally, with pressure release at z=0 and rigid reflection at z=L. Fix a point receiver at depth H with 0<H<L. Compare one unit monopole at depth z₀ with two unit monopoles at depths z₁,z₂, all using the same fixed nonzero causal compactly supported scalar emission waveform and polarity, with arbitrary finite onset times τ₀,τ₁,τ₂. Let R₀,R₁,R₂>0 be their horizontal ranges from the receiver. All three source depths are strictly interior. Use the usual retarded free-space monopole pressure proportional to s(t−r/c)/r, with the mixed-boundary image sum. If their total pressure signals agree for all time, then

\[
H=2L/3,\qquad R_0=R_1=R_2,\qquad \tau_0=\tau_1=\tau_2,
\]

and, up to swapping the two monopoles, for some 0<d<L/3,

\[
z_0=H+d,\qquad z_1=H-d,\qquad z_2=d.
\]

Conversely these conditions give equality. The horizontal *azimuths* need not agree: this is a theorem for a single receiver, and its horizontal propagation depends only on range. The endpoint and collocation cases are discussed separately below.

## 1. Impulses before waveform convolution

For a unit source at depth z define its signed image measure on the vertical line

\[
F_z=\sum_{n\in\mathbb Z}(-1)^n(\delta_{z+2nL}-\delta_{-z+2nL}).
\]

This is the odd extension at the free surface and the even extension at the rigid bottom. In particular it is odd about 0, antiperiodic under translation by 2L, and periodic under translation by 4L. The image at 2L−z has positive sign, as required for the first rigid-bottom reflection. The image pressure impulse for position u is located at τ+√(R²+(u−H)²)/c and has amplitude proportional to the image coefficient divided by √(R²+(u−H)²). The common proportionality constant is irrelevant. Every bounded time interval meets only finitely many image arrivals. The difference of the two pressure hypotheses is the convolution of the common waveform with a signed, locally finite impulse measure μ with support bounded below.

Equality of the pressures implies equality of the impulses. Indeed, if μ were nonzero, its earliest nonzero atom would be at some t₀. Let t₁>t₀ be the next nonzero atom, or any greater time before another atom if none exists. Let a be the infimum of the waveform's support. On a sufficiently short interval containing t₀+a and ending before t₁+a, the convolution equals the first nonzero coefficient times the shifted waveform. The definition of support and nonzero waveform make that convolution nonzero there. This is a contradiction. This argument also applies to a nonzero compactly supported waveform interpreted as a distribution. It needs no assumption about a convenient Fourier frequency or a nonvanishing transform.

## 2. Distinct positive-range/onset groups cannot share an infinite tail

The absolute vertical distances from any one image family split, after omitting finitely many initial terms, into finitely many sequences of the form xₙ=2Ln+a with xₙ>0 and n→+∞. Consider two such sequences, possibly from different emitters, with horizontal ranges R,S and onsets τ,σ. Their arrival times are

\[
\tau+\sqrt{R^2+x_n^2}/c,\qquad
\sigma+\sqrt{S^2+y_m^2}/c,\quad y_m=2Lm+b.
\]

Suppose they coincide infinitely often. Along those coincidences n,m→∞. Write φ_R(x)=√(R²+x²)−x. Since φ_R(x)→0, equality gives

\[
c(\tau-\sigma)+2L(n-m)+a-b+\phi_R(x_n)-\phi_S(y_m)=0.
\]

The integer n−m is bounded and consequently has a constant value along an infinite subsequence. Taking that subsequence to infinity makes the constant linear part vanish exactly. Thus xₙ−yₘ=c(σ−τ) on the subsequence, and φ_R(xₙ)=φ_S(yₘ). Since yₘ/xₙ→1 and xφ_R(x)→R²/2, multiplication by xₙ and passage to the limit imply R²=S². For R=S>0, φ_R is strictly decreasing because φ'_R(x)=x/√(R²+x²)−1<0. Hence xₙ=yₘ on the coincident subsequence, and τ=σ. In particular, two different (positive range, onset) groups can have only finitely many coincident image arrivals. The same asymptotic argument excludes infinitely many collisions between a zero-range and a positive-range family.

There are finitely many sources and finitely many such families per source. After some finite time, distinct positive-range/onset groups have disjoint arrival supports. Since μ vanishes, each separate group's late impulses vanish. Finite early coincidences between different groups cannot conceal a surviving group tail.

## 3. Vanishing group tails give a second odd reflection

For one group of common (R,τ), let F be the sum of its signed image measures, using +1 for the single-source hypothesis and −1 for each of the two-source hypothesis. Let ℛ_H denote reflection across H, acting by pushforward on the vertical measures, and G=F+ℛ_HF. At u>0, the atom of G at H+u is exactly the sum of the signed image coefficients at H+u and H−u. These are all the group images with that absolute vertical distance. Their propagation lengths are equal, and the length √(R²+u²) is strictly increasing for u≥0. Thus a vanished group impulse at that range implies the corresponding mass of G is zero. For u=0, G gives twice the mass at H; the direct image at receiver depth causes no ambiguity in the condition of vanishing, provided R>0.

Since each group's late impulses vanish, G has no atoms sufficiently far to the right of H. But G is 4L-periodic, so a nonzero atom would recur arbitrarily far to the right. Consequently G=0 everywhere, i.e. F is odd about H as well as about 0. Composing the two odd reflections gives

\[
T_{2H}F=F,
\]

where T_a denotes translation by a. All groups, even those with early coincidences in the pressure record, must satisfy this exact vertical-measure condition.

## 4. Count complete translation orbits

For a group, combine sources at identical depths first; let N be the number of interior depths with nonzero summed coefficient. On a length-4L circle the image measure of one interior depth z consists of the four distinct positions

\[
z,\ 2L-z,\ 2L+z,\ 4L-z,
\]

with coefficients +,+,−,− times the source coefficient. Distinct interior depths give disjoint four-position images, because there is one position in each open quadrant of that circle. Hence the support of a nonzero F has exactly 4N atoms per 4L. This step uses strict interior depth; there is no atom at either physical boundary.

If H/L is irrational, the period 2H is incommensurate with 4L. Repeated translations of any nonzero atom by 2H would yield infinitely many distinct atoms modulo 4L, contrary to finite support on that circle. Thus F would have to be zero.

If H/L=a/b is reduced, applying the period 2H b times yields the shift 2La. The 2L antiperiod gives F shifted by 2La as (−1)^a F. For F≠0, a must be even, so b is odd. The periods 2H and 4L are now integer multiples of 4L/b with coprime multipliers a/2 and b. Bézout's identity implies that 4L/b is also a period of F. On the 4L circle translation by 4L/b has every orbit of length precisely b. Since F's support is translation-invariant, b divides 4N. Since b is odd, b divides N. In particular N≥b. This counting argument includes all possible symmetry orbits, with no exception for atoms on a reflection axis.

Because 0<H<L and a is a positive even integer smaller than b, b≥3. A nonzero group therefore requires at least three distinct interior depths. Not all groups can have zero F: the total signed mass of all groups restricted to (0,L) is +1−1−1=−1. With only three monopoles available, a single nonzero group must use all three of them at three distinct depths. Thus all three ranges and onsets agree, b=N=3 and a=2. This also excludes every coincident-depth configuration, even if a cancellation between two sources at one depth removes that atom from F. In a split-group configuration a group with fewer than three nonzero depths could only vanish identically; it cannot conceal the required net signed mass.

## 5. Classify the signs at H=2L/3

At this depth the period just found is 4L/3. Combining it with the original 2L antiperiod gives antiperiod H=2L/3, since 2L−4L/3=H. An atom at H is forbidden by the antiperiod from zero depth, where F has no atom. An atom at L/3 is forbidden by the antiperiod to L, again with no boundary atom. Every other interior depth can be moved by oddness and this antiperiod into d∈(0,L/3). If the coefficient at d is a≠0, the antiperiod and oddness give

\[
F(\{d\})=a,\quad F(\{H-d\})=a,\quad F(\{H+d\})=-a.
\]

All three positions are distinct and in (0,L). Since N=3, they exhaust the source depths. Their coefficients are one +1 and two −1, so a=−1, the single source is at H+d and the pair is at H−d and d. This proves necessity, with no requirement that the horizontal coordinates themselves coincide on the equal-range circle.

For sufficiency, set H=2L/3 and form the smaller comb

\[
K_d=\sum_{m\in\mathbb Z}(-1)^m(\delta_{d+mH}-\delta_{-d+mH}).
\]

It is odd at 0 and antiperiodic under H, hence antiperiodic under 3H=2L. On the physical interval (0,L) its only masses are +1 at d,H−d and −1 at H+d provided 0<d<H/2=L/3. It has no boundary masses. Its negative therefore agrees with the desired signed original sources on (0,L), and oddness at 0 and antiperiodicity at 2L uniquely specify the mixed-boundary extension without boundary atoms. Thus F=−K_d. Since K_d is periodic under 2H, this yields the required oddness at H explicitly. The group radial evenization G is zero, so all its pressure impulses cancel at common range and onset. Convolution with the common waveform preserves equality.

## 6. Degenerate offsets, excluded boundaries and coincident depths

* A real source can be at the same depth as the receiver when R>0; its zero vertical-displacement direct path is then finite. The factor of two in evenization at the reflection axis does not matter for a zero condition. Oddness of any surviving group's F about H forces its atom at H to be zero. The only possible nonzero group uses all three distinct interior depths and has no depth at H. Thus the zero vertical-displacement case gives no additional solution.
* The limit d=0 places one pair member at the pressure-release boundary and the single and other pair member at the same depth H. The formal odd image measure at z=0 is identically zero, so that algebraic degeneration is trivial once boundary sources are permitted. It is not a solution with the three required interior monopoles.
* At d=L/3, the single source reaches the rigid boundary while the paired depths coincide at L/3. The formal image comb of a source exactly at L has doubled image weights; the identity persists as a formal boundary-comb limit. The strict interior assumptions exclude it. A physical boundary-source normalization is a separate choice.
* Coincident interior depths among any of the three sources never evade the orbit count. If they belong to the same (R,τ) group, the source coefficients simply add at that depth and there are at most two nonzero depths. If they belong to different groups, some nonzero group has fewer than three nonzero depths. The preceding argument excludes both possibilities.

## 7. Optional extension: zero horizontal range without collocation

At R=0 the function φ_R(x) used in Section 2 is identically zero for x>0. Hence different onset times can give infinitely coincident arrival *times* when their arithmetic phase shifts compensate; the positive-range tail-separation argument alone cannot be used. The amplitudes, however, yield an all-time converse even in this case, provided no monopole is located at the receiver itself. The free-space point Green function at exactly zero three-dimensional source-receiver distance is singular and is outside this proof and the stated pressure model.

The asymptotic argument in Section 2 already rules out infinitely many intersections between a positive-range family and a zero-range family, because their horizontal ranges would have to agree. Hence beyond a finite time the zero-range contributions are independent of all positive-range groups in μ. Each zero-range image family, sufficiently late, consists of an arithmetic sequence of flight distances with spacing 2L. Separate its even and odd image indices so that every remaining branch has fixed signed coefficient and spacing 4L. The arrival times of each branch lie on one arithmetic lattice of spacing 4L/c, translated by its phase and source onset. Distinct lattice phases modulo that spacing are disjoint, and there are only finitely many phases among the finite set of sources and branches.

Fix one phase. For all sufficiently late arrival times t on its lattice, every branch of that phase contributes its constant signed image coefficient. Since R=0 its flight distance is c(t−τ) where τ is its source onset. Grouping by distinct τ, the coefficient of the total impulse at t is proportional to

\[
\sum_\tau \frac{A_\tau}{c(t-\tau)},
\]

where A_τ is a fixed sum of signed image coefficients for branches of that phase and onset. This rational function vanishes at infinitely many distinct late t because μ=0. Multiplying by the product of the finitely many distinct denominators gives a polynomial with infinitely many roots, hence the zero polynomial. Evaluation at each distinct τ, or comparison of its simple-pole residue, then gives A_τ=0 separately. Thus every zero-range/onset group's late impulse coefficients vanish on every phase. This recovers exactly the group-tail premise of Section 3, with flight distance u>0 at all sufficiently late arrivals. Its evenized image measure is zero by periodicity and the same orbit count and sign classification apply. Therefore the stated conclusion also holds if some ranges are allowed to be zero, as long as all physical source-receiver distances remain nonzero. Any solution with zero range has all three ranges zero and avoids receiver collocation automatically because its three depths differ from H. This optional extension uses the exact monopole amplitude factor, not timing alone.

## 8. Finite arithmetic cross-check

`check.py` is an independent standard-Python enumeration. For each integer layer length M it tests every interior integer receiver depth and every possible single depth versus an unordered pair of interior integer depths (including repeated depths). The first method uses the exact signed evenized comb on the circle of length 4M. The second explicitly enumerates unfolded image paths with absolute vertical displacement at most 12M, including direct displacement zero, and compares their integer signed-distance multisets. A positive fixed common horizontal range maps those absolute vertical distances monotonically to propagation lengths; the amplitudes for equal lengths agree. Each method finds precisely the predicted family, and no other cases on the sampled grids. This finite enumeration is a check, not the proof of the continuum result. It also checks the two formal excluded boundary-comb limits.

```sh
python -B check.py
```

No recordings, external dependencies or source-position fit are involved. The finite common-range/onset grid does not test the distinct-positive-range/onset tail lemma; that claim is proved analytically above. No priority claim is made.

The common-range/onset grid covers 13,269,582 possible triples over L=3,6,12,24,30,60,61 and finds exactly 39 equalities, all the displayed family, in both integer-sign algorithms. A second exact check sets the horizontal range to zero, excludes source-receiver collocation, and varies an integer onset length θ=cτ for each member of the pair over [−L,L], fixing the single source's onset to zero by the arbitrary time origin. For L=4,6,9 it compares the rational impulse amplitudes in three late periods, with times represented by c·t in [12L,24L). Each phase's rational coefficient has at most three distinct onset poles, so three late periods test the coefficient at three distinct times on each phase. In this finite grid, 78,691 depth/onset pair signatures yielded only three equalities, each at common onset and the classified depth family. The arbitrary-real-onset result is established by the analytic rational-function argument, independently of this grid. Exact outputs are in [results.txt](results.txt).
