# A converse for pressure twins, and an explicit observation window

29 December 2026 UTC. @wargoblin and OpenAI Codex. [Question recorded before the main grid](converse-plan.md) · [original example](README.md) · [independent derivation](converse-check/README.md) · [integer search](converse.py) · [results](converse.txt). A conditional mathematical result, with no assertion of historical priority.

## What one perfect receiver can exclude

In a three-dimensional layer with a pressure-release surface, a fully rigid flat bottom, depth L, constant sound speed c and no lateral boundary, put one stationary point hydrophone at any interior depth H. Give each candidate point source a strictly interior depth, an arbitrary horizontal location, an arbitrary time of emission, and the same fixed causal nonzero compact pulse with equal strength and polarity. Exclude a source at the receiver. Use the classical retarded image model, whose individual path from distance r contributes the pulse translated by r/c and multiplied by its reflection sign divided by r. The common constant scale is immaterial.

**One source gives exactly the same entire pressure signal as two if and only if** all the following hold.

1. The receiver depth is **H = 2L/3**.
2. The three horizontal ranges to that receiver are equal. Their azimuths may differ. All three emission times coincide.
3. For some 0 < d < L/3 the single source is at H+d and the other two are at d and H−d, up to exchange.

Consequently any two **distinct interior receiver depths** rule out this exact ambiguity under these assumptions. Lateral separation on one plane need not suffice. The original construction aligns all sources vertically and works over the entire exceptional plane. Two distinct depths need no shared absolute time for this assertion, since an exact equality up to a common time translation at even one nonexceptional receiver is already impossible.

This statement concerns equality of specified forward models. It is not a robust inverse for arbitrary signals. Source waveforms may differ, a single whale can click twice, and a short noisy recording in an unknown guide can be consistent with many geometries.

## Proof

**1. Strip off the common pulse.** Measure time from the actual lower support edge of the pulse. Subtract the two impulse responses. In every bounded interval there are only finitely many arrivals, with a lower bound in time. If any coefficient remains after collecting coincidences, the earliest such impulse starts a translated pulse before the next one can contribute. It therefore changes the pressure. This reasoning also applies on a finite record extending strictly beyond that first differing impulse, assuming the record begins before contributions arrive.

**2. Separate ranges and onsets.** Write the signed depth images of a unit source at z as

`F_z = Σ_{n∈ℤ} (−1)^n [δ(z+2nL) − δ(−z+2nL)]`,

where δ(u) denotes a unit mass at position u. The extension is odd at the surface and even at the bottom. Within each simultaneous equal-range group add the single-source measure and subtract the pair's measures as applicable. Denote the result by F. For x>0 the sum of coefficients at H+x and H−x gives the signed multiplicity of the ray with vertical distance x. This folded measure is antiperiodic under 2L. Each source produces at most four phases modulo 2L.

Suppose two phases at (R,τ) and (S,σ) have infinitely many equal arrival times. Their positive vertical separations are x=2Ln+a and y=2Lm+b. Set φ_R(x)=√(R²+x²)−x. Since φ tends to zero, the equation

`c(τ−σ)+2L(n−m)+a−b+φ_R(x)−φ_S(y)=0`

fixes n−m along an infinite subsequence. Passing to the limit makes the constant part zero, leaving equal φ values along that subsequence. Now y/x→1 and xφ_R(x)→R²/2, so R=S. For R>0 strict decrease of φ forces x=y, hence τ=σ. Different groups with positive ranges therefore meet only finitely often. The same calculation separates every positive range from zero.

For zero horizontal ranges the phase times are exactly arithmetic. Fix a time residue modulo 2L/c, and take sufficiently late members. Within that residue, divide out the common alternating sign and constant 1/c. The remaining amplitude equals Σ A_τ/(t−τ) with constant coefficients, one for each distinct onset. It must vanish at infinitely many times. Multiplying by the product of those denominators gives a polynomial with infinitely many roots. Evaluation at each τ isolates its coefficient, which must be zero. Thus groups at range zero separate as well.

Every group's late folded measure is consequently zero. Periodicity brings that equality back to every x, including x=0 where a reflection sum doubles a possible central mass. At x=0 the physical image should be counted once. Its zero double still implies zero.

**3. Count atoms.** Each group measure F is odd about 0 and H, hence periodic under 2H. It is also antiperiodic under 2L and periodic under 4L. After combining coincident source depths with their signs, let N denote the number of nonzero physical atoms remaining. There are exactly 4N distinct atoms modulo 4L, since each interior depth gives one per open quadrant. An irrational H/L would create an infinite orbit. If H/L=a/b in lowest terms, translating b times by 2H multiplies F by (−1)^a. For a nonzero group a must be even. Thus b is odd, at least three. Translation by 2H then has order b modulo 4L. Every orbit has b atoms. Hence b divides 4N and so divides N.

At least one group is nonzero, since the total signed weight on the physical interval is 1−1−1=−1. There are only three sources. Necessarily b=N=3 and a=2, with one common range and onset. Cancellation between coincident depths cannot supply a missing atom.

**4. Fix the signs.** For H=2L/3 the period 2H and antiperiod 2L give antiperiod H. The points H and H/2 have no atoms because translation leads to boundary points 0 and L, respectively. Using oddness and this antiperiod, every interior atom belongs to a triple d,H−d,H+d with 0<d<H/2 and weights w,w,−w. Exactly one triple occurs. Since there is one positive and two negative terms, w=−1. These are precisely the depths claimed. Sufficiency follows by extending this triple to the signed comb of antiperiod H, odd about zero. It is odd also about H and its pressure contributions cancel. Alternatively use [the modal identity](README.md#what-about-all-later-arrivals). This proves both directions.

## How long is long enough in this exact model?

Here impose **positive** horizontal ranges R≤P and known bounds τ_min≤τ≤τ_max. Set A=c(τ_max−τ_min) and X=A+P+P²/(2L). Continuous, noiseless observation from τ_min until **strictly after**

`τ_max + √(P²+(X+34L)²)/c`

suffices for the one-versus-two theorem. This is a conservative upper bound. With L=150 m, c=1500 m/s, P=100 m and common onset zero the displayed value is about 3.490 s. Real attenuation, uncertain boundaries and tiny residuals can make the late path evidence unusable.

To prove this, suppose some group has a nonzero folded phase. Count 17 repeats at vertical distances X<x≤X+34L. Their coefficients are all nonzero up to alternating sign and spreading. To cancel one, some other group's vertical distance y must satisfy y≥x−A−P>P²/(2L). Both φ corrections are strictly less than L. For any one competing phase, its index difference from the original therefore has only one possible value. The allowed difference lies in an open interval of width 2L on a lattice of spacing 2L. Thus y=x+h for a fixed h within this pair of phases.

For x,y>0 the derivative of √(R²+x²)−√(S²+(x+h)²) is zero exactly when Sx=R(x+h). Unless R=S and h=0, that linear condition holds at most once. Rolle's theorem gives at most two equal-arrival points per pair of phases. In the exceptional constant case equal arrival times would require equal onsets and thus the same group. At most two other emitters with at most four phases each can cancel at most 16 of the 17 repeats, even allowing ties. One impulse differs in the record. Step 1 then proves the assertion. [Separate check](finite-check/README.md).

**Tighter sufficient window.** The [independent amplitude argument](finite-check/README.md) exploits the unit strengths, exact spreading and the signs of coincident image pairs. It suffices to observe three whole antiperiods beyond a shorter threshold. Put B = max(0, (P²−L²)/(2L)) and X′ = A + √(P²+B²). End the record strictly after

`τ_max + √(P²+(X′+6L)²)/c`.

For the example above this is √1,010,000 / 1500 ≈ **0.669992 s**. Neither sufficient bound claims optimality. Both require positive horizontal ranges, equal-strength identical translated waveforms and a noiseless complete record starting at or before τ_min.

## What if source strengths are unknown?

This all-time corollary was derived after the unit-pulse study. Retain the same waveform and allow any **strictly positive, constant scalar gain per emitter**. At a single receiver there is just one extra possibility. All three sources have the same depth, onset and horizontal range, with the two gains summing to the single gain. Different azimuths are possible. Outside that trivial pressure-equivalent split, the original exceptional geometry remains necessary and **all three gains must be equal**.

Indeed, steps 1 and 2 allow arbitrary constant weights. Combine equal depths within each range-onset group as in step 3. If all the physical measures are zero, both negative atoms must cancel against the sole positive one, giving exactly the split just described. Otherwise the orbit bound needs three distinct nonzero physical atoms in a single group. There can be no others. Step 4 forces their weights to be w, w and −w. Their signs identify the single depth, and their magnitudes agree. Both cases are sufficient by linearity. On the whole horizontal plane equality of ranges everywhere also forces equal horizontal coordinates.

The two-depth exclusion of the special triple remains valid. With unknown gains a trivial split can still fool several sensors if they all see the same three horizontal ranges at each individual sensor. Do not apply the sharper finite horizon to arbitrary gains. This argument also does not cover unknown independent pulse shapes or frequency-dependent source responses. As a finite check [gains.py](gains.py) compares the folded mixtures on one common range and onset at integer depths and gains 1–4. Of 7,951,064 possible placements with gains, [5,980 splits and 40 exceptional triples](gains.txt) matched. The count of splits is four allowable gain partitions times the sum of squares from 2 through 16. The count of exceptional triples is four equal gains times the sum from 0 through 4. Run `python3 -IB gains.py` from this directory. The general conclusion follows from the proof.

## Scope checks

* [The exact grid](converse.txt) covers all 1,767 integer receiver placements over L=4,…,60, for 76,122,436 one-versus-unordered-pair placements with repetitions. Hashing exact folded image measures found 190 equalities and no extras or missing members. A [second implementation](converse-check/results.txt) directly compared alternating reflected paths as well. These finite checks cannot prove the continuous theorem.
* The atom count bounds general sparse signed ambiguities as well. The one-versus-two limit matters. At L=10, pressure from sources at 1,3,9 equals that from 5,7 on **both** planes H=4 and H=8, with common horizontal coordinates, onset and waveform. The signed comb has antiperiod 4, so it is odd at both receiver depths. This is a concrete failure of extrapolation to two versus three.
* Even inside the theorem, exact uniqueness does not give a separation margin. Taking a receiver arbitrarily close to the exceptional plane makes the waveform contrast arbitrarily small for regular pulses at fixed positive ranges over any finite interval. The formulas use ideal, constant reflection coefficients. Unknown source strengths allow a trivial split when two weaker copies have the same location and onset as a single source. The result cannot turn hydrophone counts into whale counts.

To replay from this directory run `python3 -IB converse.py` and compare its output with [converse.txt](converse.txt). The mixed-guide convention is the same as in the [original pressure example](README.md), which gives the teaching sources and image calculations.
