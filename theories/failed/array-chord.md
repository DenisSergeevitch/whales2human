# W03 · Four matching times need about 2.55 ms of slack at 1,400 m/s

**An 80 m span can pass while no four receivers fit.** In the
[file 005 check](vertical-order.md) the alternate peak on channel 4
at +51.038 ms would bring the whole span below the limit at every
speed tested. At 1,400 m/s with 1 ms slack both channels 1 and 4 would
then need the single slot 80 m from channel 3. No assignment works.
That alternate correlation was only +.460. We do not accept the peak.

*Update, 22 December 2026: [T-1218](../current/vertical-line.md) finds which assumption failed. The hydrophones are about 25 m apart, not 20, and the cable bends. The clocks are in step. On such a cable the path of file 005 is possible.*

A second problem concerns the original, stronger matches. Could their
four times fit one direct pulse if we varied the speed freely? In the
straight, constant-speed model below, the fastest possible fit at
1 ms is **667.44 m/s**, far below every benchmark in
[#361](https://github.com/DenisSergeevitch/whales2human/pull/361).
This is a mathematical bound on proposed times, never a water-speed
estimate or a correction to Jacobs et al.

[Plan](../../experiments/array-chord-plan.md) ·
[Code](../../experiments/array_chord.py) ·
[Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture).
Exploratory. Only the published [lag table](vertical-order.md#try-one-file)
for one pulse on 13 April 2018. The two filters use the same recording.
No waveform extraction or recount of the 2,699 matches here.
[#750](https://github.com/DenisSergeevitch/whales2human/pull/750)
uses the same array but fits a shared mapping to different detections
and studies source identity. Here each pulse can choose any layout.

## How the four times constrain each other

Assign channels 1, 3, 4, 5 to four distinct slots among 0 to 4,
20 m apart. Test all 120 assignments. Let u bound the difference of
any two timing errors. After shifting the unknown emission time, true
arrivals may each be anywhere from the reported time minus u to the
reported time. This is an explicit error model for the follow-up.
The original test used u only as slack in upper bounds on pair delays.

For a fixed source the time at slot x has the form
`e + q sqrt((x − z)² + r²)`, with q the ms to travel 20 m, z the
axial coordinate and r the perpendicular distance in slots. The speed
is 20,000/q m/s. Three increasingly restrictive checks give these
maximum speeds, in m/s. The first two speed columns screen each layout.
The final one requires all four arrivals to share one point source.

| Reading | u (ms) | All pairs | Pairs plus convexity | One point source |
|---|---:|---:|---:|---:|
| 72 kHz | 0 | 1,255.45 | 700.73 | 619.87 |
| 72 kHz | 1 | 1,327.80 | 726.17 | 667.44 |
| 72 kHz | 2 | 1,373.39 | 1,373.39 | 1,373.39 |
| 288 kHz | 0 | 1,255.72 | 700.47 | 619.44 |
| 288 kHz | 1 | 1,328.11 | 725.90 | 667.02 |
| 288 kHz | 2 | 1,373.72 | 1,373.72 | 1,373.72 |

The 1 ms pair check reproduces the original 1,328 m/s necessary ceiling.
Direct arrival time is also convex along a straight line. Between
two receivers it cannot exceed the straight interpolation of their
times. For measured values the excess can be at most u. The middle
speed column uses this necessary screen. Separate linear programs fitted
convex times with bounded slopes and confirmed those maxima.

## How much timing error would one pulse need?

Hold each numerical benchmark in #361 fixed. Take the largest positive
excess over the travel limit among all six pairs, then minimize over
the 120 layouts. This is a necessary slack. In both readings a source
on the line at slot −1 attains it with slots (4, 1, 0, 2), in channel
order (1, 3, 4, 5). Subtract q times the slot number from each arrival.
The range of those four residuals equals the pair bound exactly.

| Speed assumption (m/s) | Minimum range at 72 kHz (ms) | At 288 kHz (ms) |
|---|---:|---:|
| 1,400 | 2.553571 | 2.546627 |
| 1,450 | 4.494253 | 4.497725 |
| 1,500 | 6.333333 | 6.336806 |
| 1,536 | 7.583333 | 7.586806 |

The last value of 1,536 is a benchmark for comparison. #361 explains
the distinction between sediment and water. We infer no local speed.

**The alternate needs strictly more than 2381/384 ms (6.20052 ms)**
at each benchmark, despite its smaller span. At this bound the chord
and pair checks leave only slots (3, 0, 4, 1) and the reversed layout.
At slot 3, the time exceeds the chord between 0 and 4 by exactly the
allowance. Equality requires the endpoint errors to be equal, the
slot 3 error to be larger by the allowance, and the true times to lie
on the chord. For a finite source, equality requires an axial path
with slope magnitude q. The measured chord slope s = 14699/1152 ms
per slot is strictly smaller than q for all four benchmarks.

The bound is sharp as a limit. In the model above take a positive
distance R in slots, z = −Rs/q, r = R sqrt(1−(s/q)²) and e = −qR.
Travel times tend to sx as R grows, with residual range tending to
2381/384 ms. This construction describes the mathematical limit
of the model, without assuming an actual distant source.

## Why the limit jumps

At 72 kHz the excess of channel 5 above the mean of 1 and 4 is
**31/24 ms**. For any smaller allowance, a speed above 733.95 m/s
would require 1 and 4 at opposite ends and 5 at the midpoint.
The code checks all layouts even at the boundary. The midpoint
inequality rules these out below that allowance. Exactly at 31/24 ms
an emitter on the line beyond the array permits 1,340.78 m/s.
The other filter gives a boundary of 739/576 ms and 1,340.70 m/s.

A 2 ms allowance, as with errors of ±1 ms per receiver, removes the
extra penalty entirely. Use slots (0, 3, 4, 2) in channel order,
a source at slot 5 and q equal to half the delay between channels 5 and 4
minus half the allowance. The residual range is exactly 2 ms in
both readings. All four original speeds still fail. For the weak
alternate peak at 1,400 m/s and 2 ms, two layouts pass all pairs.
Both fail convexity. In one order, channel 1 at slot 3 is 6.20 ms
above the line joining channels 3 and 4 at slots 0 and 4.

## How the exact maximum was checked

At zero and one ms the code first tests one candidate in slots
(0, 4, 3, 1), subtracting u on channels 1 and 4. It solves the squared
arrival equations, checks the perpendicular distance is real and
verifies all four travel times are nonnegative. It then rules
out every faster fit over the continuous timing intervals.

Write y for a true arrival after translating the earliest reported
time to zero. Then e ≤ 0 and
`y² = A x² + B x + C + 2 e y`, where A = q². Put
`D = det[x²,x,1,y]` and `D2 = det[x²,x,1,y²]`. Since D2 = 2 e D,
equal strict signs exclude a layout. At 1 ms each filter excludes 100
layouts by pairs, 10 more by chords and eight more by signs.
The remaining layouts have a fixed nonzero determinant sign.
Certify A ≥ the candidate value H by checking
`det[y² − H x²,x,1,y]` has the sign of D or vanishes.

For y in [L,U] each matrix row is a convex combination of three
coefficient rows. For y² use (L², LU, U²), for y use (L, (L+U)/2, U),
and keep constants fixed. For y = L + s(U−L) the weights are
((1−s)², 2s(1−s), s²). By multilinearity all 81 combinations suffice.
An independent calculation with divided differences and derivatives
gave the same two maxima. A zero-error straight synthetic example
passed. Adding 2 ms to its farthest arrival violated the span at
1 ms slack.

The actual array can bend, its timing can drift, and peaks can be
reflections or different emissions. The calculation cannot tell which
assumption failed or identify a caller. A decisive check would require
calibrated receiver positions and timing for these same arrivals.
