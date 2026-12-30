# Independent mixed-guide check

29 December 2026. Locked [rigid boundary plan](../rigid-plan.md). The proposed all-time equality holds. The proof below also gives an exact residual for a partial constant bottom-reflection coefficient, and an extension to a family of source locations. No claims about real whale geometry or the prevalence of false classifications follow.

## Independent modal proof

Let depth range from 0 to L with zero surface pressure and zero normal pressure derivative at the rigid floor. Vertical basis functions are sin(k_n z), k_n=(n+1/2)π/L. The horizontal propagation/time factor of each mode is shared between hypotheses because all source horizontal locations, sound speed and causal waveforms are identical. Its coefficient in the single-minus-pair difference is proportional to

```
sin(k_n H) [sin(k_n(H+d)) - sin(k_n(H-d)) - sin(k_n d)]
= sin(k_n H) sin(k_n d) [2 cos(k_n H)-1].
```

For H=2L/3, k_n H=(2n+1)π/3. In modes with cosine 1/2 the source coefficient vanishes; in the remaining modes cosine is −1 and the receiver sine vanishes. Hence every modal difference is zero. This proves identical pressure on the entire plane at every causal time, including evanescent modes. The identity works for any 0<d<L/3, so all source locations lie inside the guide and the two sources remain distinct. All have equal polarity. Any causal pulse shared by the hypotheses gives the same equality.

## Independent unfolded-image proof and partial gain

Write g(u)=s(t−sqrt(r²+u²)/c)/sqrt(r²+u²), an even function of u. Use depth tiles of width L: the image in tile n has depth nL+z for even n, (n+1)L−z for odd n. There are |n| reflections. For n>0 the first is at the floor, so the floor count is ceil(n/2); for n<0 the first is at the surface and floor count is floor(|n|/2). Multiply each by b for every floor bounce and −1 for every surface bounce. In the pair, multiply the d-source by an additional b. Group the image polynomials by absolute vertical separation.

To derive the full residual analytically, let a=H+z. The direct-source orbit at vertical separation u contributes D(u)=Σ_{m∈Z}(−b)^|m| g(u+2Lm). The mirror orbit for 0<a<2L is

```
M(a) = Σ_{n≥0} (−b)^n [−g(a+2Ln) + b g(2L−a+2Ln)].
```

The direct orbit of the unit emitter at H+d and unit pair member at H−d cancel in the difference because D is even. The remaining contribution is M(2H+d)−M(2H−d)−bD(H−d)−bM(H+d). Since H=2L/3, the complementary arguments satisfy (2H−d)+(H+d)=2L and (2H+d)+(H−d)=2L. Substitution yields

```
E−P = (1−b²) Σ_{n≥0} (−b)^n [g(2H−d+2Ln) − g(2H+d+2Ln)].
```

For the proposed dimensions this is `(1−b²) Σ (−b)^n [g(160+300n)−g(240+300n)]`. At any finite time causality permits only finitely many contributing images. Thus b=1 gives exact all-time equality independently of the numerical truncation. For 0≤b<1 the first nonzero residual coefficient, at separation 160 m, is 1−b², and the next at 240 m is its negative. The subsequent pairs are 300 m apart and multiply by −b. At b=0 the second physical emitter has zero amplitude, so that endpoint is a one-versus-one control. For b>0 both emitters are active and have positive polarity. A constant real b is a phenomenological reflection law, not generally a physical water/seabed impedance boundary independent of angle and frequency.

## Numerical independent verification

Run in the existing environment:

```sh
python3 -IB check.py \
  --out "$TMP/rigid"
```

The script enumerates signed tile-polynomials exactly using rational b, out to all vertical separations ≤15,000 m, which covers all arrivals through 10 s. It finds 300 distinct distance slots, of which 100 have nonzero symbolic residual polynomials, exactly matching the closed form. At b=1 every difference coefficient is exactly zero. The 17-channel waveforms at 96 kHz use the tapered causal 2-ms 6-kHz pulse, a center at 89.124411694 m and the radius-5 m ring. Difference evaluation by separate grouped images and by the closed residual formula agrees within 7.11e−17 relative to peak. Ruff formatting and lint checks pass. [Numerical results](results.json).

The center's direct and second-path arrivals are 65.1260684 and 71.6260684 ms, exactly 6.5 ms apart. The first possible residual arrival is 122.0986136 ms at center and 120.5117175 ms on the nearest ring sensor. The next center residual arrives at 170.6759903 ms.

| Bottom b | Relative peak difference 0–80 ms | 0–100 ms | 0–160 ms | 0–250 ms |
|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | .517490532 | .517490532 |
| .3 | 0 | 0 | .470916384 | .470916384 |
| .7 | 0 | 0 | .263920171 | .263920171 |
| .9 | 0 | 0 | .098323201 | .098323201 |
| .99 | 0 | 0 | .010298062 | .010298062 |
| 1 | 0 | 0 | 0 | 0 |

All pressure differences are scaled by the global single-hypothesis peak. The exact zero in shorter windows for b<1 is due to the earliest causal unmatched path, not sampling coincidence.

## Breaking the degeneracy

At the displaced center H+h, for 0<h<40, the single's first two path heights are 40−h,60−h and the pair's are 40+h,60+h. Both are positive. Their gap difference (pair minus single) and first-arrival contrast are:

| h (m) | E gap (µs) | P gap (µs) | Gap contrast (µs) | First-arrival contrast (µs) |
|---:|---:|---:|---:|---:|
| .1 | 6490.060038 | 6509.925859 | 19.865820 | 54.594943 |
| 1 | 6399.964973 | 6598.624774 | 198.659801 | 545.925863 |

In the full waveform the corresponding normalized difference peaks are 1.810423692 and 1.247869533. For exact fixed geometry and ±1 sample independent bounded pick errors per mark, two difference-of-two-picks predictions are disjoint only if the contrast exceeds 4 samples. The h at equality from numerical bisection is approximately 0.458/1.258 m (first-arrival / gap) at 16 kHz, .0763/.2097 m at 96 kHz, .0286/.0787 m at 256 kHz. A synchronized first-arrival comparison is especially sensitive; a within-channel gap difference cancels an unknown channel clock offset. These are separability bounds for the stated fixed hypotheses, not for refitted unknown geometry or wave propagation. A pressure array confined to H, regardless of horizontal aperture, cannot resolve the exact b=1 equality by pressure alone.

A normal particle-velocity measurement is another theoretically independent observation. The pressure normal derivative contains the modal coefficient `k_n cos(k_n H) sin(k_n d) [2 cos(k_n H)−1]`. It survives for n≡1 (mod 3), where the pressure receiver is on a node. For example n=1 and d=40 m gives nonzero sin(k_n d). Thus vertical velocity distinguishes the two fields in general while the tangential derivative of pressure on H also agrees. A vertically separated receiver or collocated vector sensor would supply information absent from the shared pressure plane. Real attenuation, nonplanar boundaries, unequal or asynchronous source waveforms, and receiver/source motion can all break exact equality; the construction does not quantify how often these conditions occur at sea.
