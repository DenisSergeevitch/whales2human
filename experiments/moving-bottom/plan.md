# Can motion make a seabed bounce look like a stable pulse spacing?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory independent challenge to @rskvazh's [T-3412](https://github.com/DenisSergeevitch/whales2human/pull/3412).
The [existing static inversion](https://github.com/rskvazh/whales2human/blob/90d024d76f7b3b361cedeeb68627d0bda4b1a15f/experiments/dual-viewpoint-ipi/posthoc.py)
uses one position to compare direct and surface-reflected pulse
spacing. But its readings deliberately come from **different temporal
halves**. On the same tracks, would motion between them permit a
near-receiver seabed bounce on each path to generate the apparent
agreement? An animal-internal spacing need not change with grazing
angle. An extra bounce off a flat seabed has to obey two different
image geometries. We test minimum travel and seek explicit moving
counterexamples. No caller identity, listener, absence or progress
claim.

## Input and case selection

Use only the [derived table](https://github.com/rskvazh/whales2human/blob/90d024d76f7b3b361cedeeb68627d0bda4b1a15f/experiments/dual-viewpoint-ipi/full-tracks.tsv)
`full-tracks.tsv`, SHA-256
`c9de617e962a17c4b174c9cfe163bdad75b2c933015898aa141038c65cc31c46`.
Credit SIO MBARC, Duke, NOAA NCEI and collaborators as in
[the ledger](https://github.com/rskvazh/whales2human/blob/90d024d76f7b3b361cedeeb68627d0bda4b1a15f/SOURCES.md#s-mbarc-onslow-mbarc-onslow-bay-raw-audio).
Use T-3412 identifiers S-MBARC-ONSLOW (2011–12), S-MBARC-PS (2006–12)
and S-MBARC-SOCAL (2006–09). This is a replay of **all** listed
waves, with all days, simultaneous views and repeated files already
used. No new animals, audio, fitting or independent split. No listed
fault for these IDs in the current [register](../../tools/known-faults.md).
Checked [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No new data request. We saw the parent results, review examples,
field definitions, extraction and scoring methods and digest, no
moving-model counts. The parent selected additional files after
initial waves. A date can cross midnight and an animal can recur.

Reproduce the [selection](https://github.com/rskvazh/whales2human/blob/90d024d76f7b3b361cedeeb68627d0bda4b1a15f/experiments/dual-viewpoint-ipi/score.py).
Per track (first line 2), D1–E2 and E1–D2 are direct–echo in
opposite chronological halves. Choose the orientation with larger
minimum printed primary q, ties D1–E2. Missing spacing or quality
disqualifies that orientation. Require the minimum >=2 and a spacing
difference <=0.15 ms in printed units. Confirm 129/154 Atlantic and
43/50 Pacific. Report exclusions, unique files, date_utc, iso_week,
deployments and line locators. The analysis unit is a matched track,
not an identified whale. No resampling of dependent tracks as
independent animals.

## Physical scenario

Use the original flat horizontal sea surface and floor, static
receiver at depth H = z_h_m, height h = h_bot_m (20 m), constant
sound speed c = 1,500 m/s, one point source with horizontal range
r >= 0, depth 0 to H and speed <= V = 10 m/s. No acceleration
limit. All times from one 200 kHz receiver. Assume one direct and
one surface arrival per emission, each followed by its corresponding
bottom bounce. Direct path length D, surface E and their bottom
partners use vertical distances H−z, H+z, H+2h−z and H+2h+z.
The alleged within-click spacings are the extra distances divided
by c. Each reported spacing is allowed to represent **any** position
during the track to within 0.25 ms (share the parent's 0.50 ms shift
budget equally). Do not require a common time. A cepstral peak is
not guaranteed to describe a single path, so the inference is
conditional. Allow T = dur_s + 0.01 seconds from first to last
direct arrival, including rounding and a small margin. Track travel
cannot exceed L = VT/(1−V/c). This assumes no unaccounted recording
gap. The [processing](https://github.com/rskvazh/whales2human/blob/90d024d76f7b3b361cedeeb68627d0bda4b1a15f/experiments/dual-viewpoint-ipi/pipeline.py)
admits sector timing discrepancies up to two seconds. Also report a
joint stress scenario V = 20, 0.50 ms per spacing, T = dur_s + 2.01.
Neither is a calibrated error bound.

Use two distinct information levels. In both, let m be dt_med_ms,
w the peak-to-peak range dt_drift_ms of the five-point median
filtered delay, and allow 1 ms for the delay. This exceeds the
parent's 0.7 ms roughness cutoff but does not guarantee true errors.

1. **Median only.** Require at least one position anywhere on the
   track with true surface delay >= m−1 ms. This puts no direct
   constraint on the surface delay at either pulse measurement.
2. **Both readings in range.** Additionally require true surface
   delay >= max(0,m−w−1) ms at each representative position.
   This is an explicit scenario. The smoothed range cannot bound
   all individual lags. Report this second count separately.

## Bound fixed before scoring

Convert all millisecond lags to metres by multiplying by 1.5.
Let a be the direct spacing minus its allowance, b the echo
spacing plus its allowance, S the applicable surface delay floor,
U=H+h. For extra distance d and half the image separation R, set
p(d,R)=d/sqrt(4R²−d²). Write A=p(a,h), B=p(b,h), P=p(S,H),
u=sqrt(1+A²), v=sqrt(1+B²). If any argument falls outside
0 <= d < 2R, abstain and count it against exclusion.

A measured path difference d places the axial distance from the
image midpoint at G(d,R,r)=sqrt((d/2)² + (p(d,R)r)²).
At the median witness range X, z >= PX. For the direct and echo
readings at possibly different locations use the facts that
z+G(a,h,r) <= U and G(b,h,r)−z >= U, respectively. These two
functions change by at most u and v times distance moved.
Use G(a,h,X) >= AX and G(b,h,X) <= BX+b/2.

- Median only. X <= (U+uL)/(A+P) from direct. Echo requires
  U <= b/2 + max(0,B−P)(U+uL)/(A+P) + vL. If this fails,
  rule out the moving model.
- Both readings in range. Use its weaker floor in P here. At the
  direct position r <= U/(A+P). At the echo position
  (B−P)r >= U−b/2. Rule out if B<=P or if the necessary trip
  (U−b/2)/(B−P) − U/(A+P) exceeds L. Count the union with
  median-only exclusions. Also give the zero-travel comparison.

Leave differences within 0.000001 m of a rejecting boundary
undecided. Verify by independent inversion or interval inequalities
and planted tracks. No inability to reject will be counted as a fit.

## Constructive countercheck

For each matched track try both signs for the change between
surface delays m−w/2 and m+w/2 ms at the two endpoints. Use exact
printed spacings on their assigned halves. At the direct endpoint
solve G(surface,H,r)+G(direct,h,r)=U. At the echo endpoint solve
G(echo,h,r)−G(surface,H,r)=U. Discard nonexistent solutions, any
surface delay outside (0,2H) in metres or depths outside [0,H].
Use a common horizontal ray. Move both r and surface delay linearly
in a position parameter f from 0 to 1, with z=G(surface,H,r).
Require depth <= H throughout, conservatively checked at the
combination of largest radius and largest delay.

Use n=n_pairs evenly spaced emission times. Choose emission span
dur_s minus the change in direct distance divided by c. Require a
positive span. Hold the first and last k=floor(n/4)+1 emissions at
the endpoints. Between them move linearly in f over the fraction
(n−2k+1)/(n−1) of the span. This implies the requested median and
five-point-filtered range with at least three values per endpoint.
For absolute changes dr,dS, bound the travel per unit f by

```
sqrt(dr² + (dS/2 + p(Smax,H) dr +
            rmax dS 4H²/(4H²-Smax²)^(3/2))²).
```

Accept a witness only if this divided by travel time is <= the
speed cap minus 0.000001 m/s and forward path recomputation agrees
to 0.000001 ms. Counts at both caps. These witnesses reproduce
representative delays, printed duration, count, delay median and
smoothed range. They need not reproduce the complete click times,
quality, filter output or waveform. A failed search is inconclusive.

## Decision and replay

Predict that the median-only test rules out this mechanism for at
least 75% of matched tracks in **each** ocean, also leaving out
each iso_week and each deployment separately. Use the parent's
75% as a comparison benchmark, not a significance threshold or
a proxy for biological success. A lower fraction retires the
prediction. Empty groups are unsupported. Report equal-week
fractions, deletion ranges, stress results, and examples including
any counterexample. Keep the stronger conditional test separate.
Reproduce with `python3 -I experiments/moving-bottom/score.py FILE`.
A fresh test needs synchronous direct, surface and bottom arrival
picks at known geometry with source movement and time-resolved
pulse estimates. Stable pulse spacing on such a path could support
a within-click origin without assigning a caller.
