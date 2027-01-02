# Exact checks for a stationary source and two depth tracks

## Reproduction

Supply a local directory DATA containing the hash-checked S19A CSV
under S19A/, pairs.csv from #3074 and the two version 2 S06 pressure
files under S06/. Use ordinary Python with assertions enabled.
The checks use no optimization. The reference environment here
was Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0.

```sh
sha256sum -c witnesses.sha256
python -B verify.py DATA *.json
python -B test_motion.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B search.py DATA NEW_EMPTY_DIRECTORY
```

The last command is optional. Other solver versions may find different
witnesses. Every stored answer has a direct check independent of the
search. In a fresh local run all eight files reproduced byte for byte.

## Encoding

The two receivers have opposite constant azimuths. Their horizontal
positions are (+ρ_A,0) and (−ρ_B,0), and the source is at (0,0,s).
Depth is positive downwards. A different fixed azimuth difference
would leave all distances to the emitter unchanged. No independent
measurement of the horizontal separation is imposed.

Pairs follow increasing A line and original ordinal. For each tag
separately, interpolate radius_um linearly in the tag's own *time*
order, holding the endpoint value constant on the two tails.
Lengths ending in _um are integer micrometers. Under fixed pressure
use max(1, round(1000 p)) mm at each pressure sample, rounding exact
binary64 p with ties to even. Under free pressure add depth_adjust_um
to round(10⁶ p) in micrometers. The first sample is at index
floor((min t−µ)/100) and the last at ceil((max t+µ)/100), t in ms.
Interpolate true depth linearly at every intermediate time.
No S06 readings are distributed here.

ray is 0 for a direct arrival and 1 for one reflection. Each entry
of emission_nm is the speed of sound times emission time, scaled
to integer nanometers. The two receiver clocks satisfy b_A=0 and
b_B equal to the midpoint of the minimum and maximum observed B−A
in the selected conversation. Subtract b from the tag time to get
physical time. Every pair has a distinct emission time.

## Why the check suffices

The union of nominal mark times and pressure knots partitions each
receiver trajectory into straight segments. Squared speed is constant
on each interior and has an exact rational upper bound V². A speed
jump at a knot is allowed. For either ray the distance to the source
or its image changes by at most V times the elapsed time. Thus

    F(t) = C(t−b) − √(ρ(t)² + (s+h z(t))²)

increases by at least C−V per ms. Here h is −1 for a direct arrival
and +1 for a reflected one. Comparing F to emission pathlength u
amounts to comparing C(t−b)−u with the square root. First check
its sign, then compare squares exactly. Strict comparisons at both
ends t±µ certify one physical arrival between them. Bisection gives
a rational enclosure narrower than 10⁻⁶ ms. Its endpoints bound
the actual travel distance by C(t−b)−u. The midpoint estimates
receiver position with spatial error at most V·10⁻⁶/2 mm.
Pass a list as positions to certify() for the mark ID, tag ID, both
time bounds and midpoint radius and depth in mm. These positions
can be recovered locally without distributing depth measurements.

## Candidate generation

The numerical search uses metres internally and a common scale R
with s=κR. Write λ=√(1−κ²). At radius λR+x the first-order range
is R+λx+hκz. Optimize scaled variables for λx and κz. Two independent
binary signs per pair select the signed depth terms with linear
inequalities. Inner chords of the unit circle bound the allowable
horizontal speed scale. Keep vertical speed at most 2 m/s and horizontal
speed below √(V²−4). This split only guides search. The exact check
uses total speed. First and last adjacent knots around each mark
are optimization variables. The full pressure sequence is recovered
using forward and backward Lipschitz envelopes with successive
knot movement at most 200 mm.

For the six easier searches minimize a bound on absolute lag residual
in metres plus 10⁻⁴ times a bound on scaled radial excursions and
10⁻⁶ per reflected arrival, to guide the solver. The second
conversation with free pressure initially hit a 15 s optimization
limit while already returning feasible points. The final search for
its two free settings uses pure feasibility with scaled excursions
at most 8 m, κ at most .85 and residual at most half the nominal
target 2(C−V)µ. All eight final solves completed without a timeout.
No claim of optimization of depth, lag, number of rays or spacing
is made. The reported witnesses all use R=1000 m. The exact finite
range checks accept these directly, without a far-field assumption.

The result tests a physical timing explanation on selected pairs.
It assumes a flat fixed surface, no acceleration or intensity
constraint, arbitrary missed rays, different geometries in the two
conversations and no minimum gap. It gives no independent evidence
that this was the actual geometry or that the emitter was alone.
