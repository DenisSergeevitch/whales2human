# A recorded doublet with two exactly equivalent timing explanations

*29 December 2026 · @wargoblin · retrospective identification test · [source credits](sources.md) · [reproduce one minute](README.md#one-minute)*

Six hydrophones recorded two resolvable pressure events for each of three pulses. A moving straight-line timing model can account for **all 36 selected peaks to within 0.100 ms**. Its two predicted times at each receiver are exactly the same for two different assignments of source and path. In one, the late arrival is a surface reflection. In the other, it comes directly from a second submerged point at the same emission time. This is a counterexample to identifying the source count by these times alone.

The two physical stories have quite different requirements. The rival needs two points emitting in perfect synchrony three times, a strong and possibly implausible assumption. Its own reflection could add another arrival. This work supplies no evidence of coordinated animals, no species or coda identification for the selected signals, and no estimate of the odds of either story.

## How the minute was found

This is [NOAA Pacific Islands Fisheries Science Center, HICEAS 2017, DCLDE Oʻahu](https://doi.org/10.25921/e12p-gj65), `1705_20171028_204027_033.flac`, catalogue row 2 counting data only, group 12 of 236 in our filtered roster. The encounter tag is contextual. [Equipment and credit](https://www.soest.hawaii.edu/ore/dclde/dataset/). Replay from the original FLAC.

The [selection rules](sources.md#selection) produced two candidate sequences on channel 5. Matching the waveforms on channel 1 picked an earlier triple. Interpolating from channels 4 and 6 picked a later triple. Both have neighboring support. We deliberately chose this disagreement for an exploratory test. Early and late describe arrival order alone.

[ocean.py](ocean.py) reconstructs the roster and both selections, corroborates them on surrounding channels and uses interpolation for channel 2. The initial 500 kHz recordings are processed on a 72 kHz time grid. These are the separations in ticks, with 72 ticks per millisecond.

| Opening | 1 | 2 | 3 | 4 | 5 | 6 | Spread in ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 230 | 231 | 233 | 262 | 262 | 263 | 0.458 |
| 2 | 229 | 238 | 239 | 265 | 266 | 266 | 0.514 |
| 3 | 230 | 231 | 233 | 259 | 266 | 260 | 0.500 |

[A separate alignment](native.py) on the native grid with a 350 µs template radius and inverted polarity gave 3196–3656, 3182–3624 and 3186–3604 µs. A common separation per opening would require at least 230, 221 and 209 µs of error per separation, respectively. Fixed channel offsets cancel in each difference. A single fixed delay is a useful weak rival. Different locations, moving geometry, changing direction, different paths and different pulse components remain possible.

The third pulse is less secure. At native resolution on 4, a correlation of +0.644 at 3502 µs beats −0.579 at 3596 µs. On 5, +0.642 at 3960 µs slightly beats −0.639 at 3598 µs. Narrowing the radius to 175 µs moves the selected inverted peaks there by about half a millisecond. Our timing proof is conditional on the original choices. A finding that required invariant component selection across all these settings would fail.

## Why the ambiguity survives six microphones

Use depth positive downward, uniform sound speed c, a stationary point P=(x,y,Z), a flat surface and a line through B=(0,0,z₀) with unit vector u=(√(1−s²),0,s). Define R=|P−B| and b=(P−B)·u. For any receiver coordinate a,

    direct(P)² = R² + a² − 2ab
    image(P)²  = direct(P)² + 4Z(z₀+as).

Choose a second point Q at depth Z with squared range R²+4Zz₀ at B and projection b−2Zs. Then

    direct(Q)² = (R²+4Zz₀) + a² − 2a(b−2Zs) = image(P)².

For each point with assigned projection p and squared range L, set x=(p−s(Z−z₀))/√(1−s²), y=√(L−(Z−z₀)²−x²). The radicands must be positive. Both sources are on the same side of the vertical plane of the line. In all accepted rows their separation exceeds 10 m. These are mathematical locations in an array frame, with no claim about the animals' actual positions.

All points on this line obey the equality, including a moving receiver with a=h−v(t−9.7 s). The six h values in metres are 0, 0.98, 1.98, 29.15, 30.11 and 31.10. Solve c(t−E)=range(t) separately for each reception. Because c>v, the left side minus the right side is strictly increasing with slope at least c−v. The two late predictions have exactly the same root. Their residual relative to an observed mark can be nonzero. This is the distinction between **exact equivalence of predictions** and a **bounded fit to observations**.

## An independently checkable witness

[The plan](twin-array-plan.md) fixed the budget after inspecting the time differences and before fitting. [The search](fit-array.py) is unnecessary for verification. The first four fits placed P at 5 km and put Q beyond the 5 km cap. [Keep those failures](six-first-failed.tsv). Reimposing the cap on both sources and trying shorter distances produced [seven usable constructions](six-fit.tsv). No measurements changed. No probability or optimization claim follows.

| c (m/s) | v (m/s) | R (m) | P depth (m) | P to Q (m) | Upper error per mark (µs) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1500 | 5 | 500 | 50.95 | 11.74 | 90.124 |
| 1500 | 5 | 1000 | 102.08 | 25.16 | 63.350 |
| 1500 | 5 | 2000 | 204.81 | 50.66 | 58.478 |
| 1500 | 5 | 4990 | 516.12 | 112.62 | 56.730 |
| 1500 | 0 | 4990 | 505.28 | 110.38 | 56.851 |
| 1485 | 5 | 4990 | 511.26 | 110.48 | 56.746 |
| 1515 | 5 | 4990 | 521.30 | 114.14 | 56.720 |

[sixproof.py](sixproof.py) reads the regenerated table only after digest verification. It uses exact rational endpoint comparisons, verifies the two polynomial identities, brackets each of the 36 roots, constrains receiver depths within 2 m of the corresponding logged cluster median and checks both source ranges. A second implementation agreed on all seven rows and the four failures. The 1 km row uses up to 1.857 m of depth allowance. Gauge medians are proxies, the slope is fitted, the tow is idealized and the model has no profile of sound speed with depth. Assigning the exact two medians as the two ends of the line is not supported by this fit.

## Does the rest of the waveform settle it?

We also tried to refute the rival with the extra return it could produce. On the 1 km row, the reflected signal from Q would reach each receiver 3.124–3.710 ms after the late peak. [The pressure test](threewaves-plan.md) used the original 500 kHz samples on every channel, 2–20 kHz, windows ±350 µs, up to 200 µs of alignment freedom on the first and third windows, and independent local gains. The budget η is the 95th order statistic of 100 preceding RMS values for that cell. Those windows need not be quiet.

For early, late, third waveforms x,y,z the simple one-source model requires y=−ax and z=0. Allowing Q gives y=−ax+q and z=−bq, with a,b in [0.25,1.25]. The latter can pass at error η per window exactly when the minimum of RMS(ax+y+z/b)/(a+1+1/b) is at most η. This follows by the triangle inequality and by distributing the same correcting vector to all windows. The nuisance waveform q can even be zero. No common cross-receiver waveform is imposed.

| Local test | η | 2η | 4η |
| --- | ---: | ---: | ---: |
| One source, predicted third time | 5/18 | 17/18 | 18/18 |
| Two-source model, predicted third time | 18/18 | 18/18 | 18/18 |
| Two-source model, third window 1.5 ms late | 18/18 | 18/18 | 18/18 |

The **misplaced** third window improved the two-source fit in 15 of 18 cells. Flexibility and a quiet extra window can explain the apparent success. The pressure test cannot identify Q. A relaxed budget also admits the simple model in every cell. These dependent cells share three pulses, one recording and fitted parameters. The full pressure grid covers 18 cells × 3 window radii × 2 shifts × 2 gain ranges, or 216 comparisons. No confidence interval for a population or likelihood ratio is intended.

## A prospective discriminator

A new station outside the line can break this particular symmetry. [The design calculation](design.md) gives two different tests. One adds a single depth offset to separate exact line-equivalents. The other compares one late wavefront on a synchronized vertical string against any single direct source under an explicit error budget. Neither sensor layout was observed at this event. A successful timing design still requires independent verification of the component and the geometry.
