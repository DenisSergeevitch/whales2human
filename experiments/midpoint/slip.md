# The same clock readings can allow a wait

**One change of assignment at the second station turns a 431.69 ms
exclusion into a possible wait of 25.85 ms.** Both calculations
use the same primary ticks and the same sound recordings. This is a
counterexample to inferring the order at the animal from timing and
approximate angles alone. The alternative fails a prespecified delay
filter. The original result under that filter remains unchanged.

[Three earlier-pair results](localpair.md#check-the-assignments-before-believing-an-exclusion)
· [Plan and prior knowledge](../sonar-midpoint-plan.md#attempts-to-invalidate-the-three-timing-examples)
· [Check the construction](slip.py)
· [Data and credit](../../SOURCES.md#s09-whalesonic)

## C1, at two recorders

Use the January 11, 2024 [WhaleSonic](../../SOURCES.md#s09-whalesonic)
file starting at 08:00:48 UTC, slice starting 6300 seconds in.
P is Rec-C, Q is Rec-B. Train letters refer to the two streams,
not recorder identities. We chose this example **after** finding
the three exclusions and checking alternative earlier pulses.

- B's last gaps at P are 540.54, 527.17 and 522.38 ms. The cue
  arrives 319.78 ms after B4. P's forecast shifts from 527.17
  to 532.7895 ms. B5 arrives at 505.72 ms. The adjustment adds
  5.6195 ms of error.
- The last completed half-second block for the companion search
  ends at 79.5 s. Only A1–3 and B1–3 are sought on Q. The
  [original screen](blind-plan.md) gives eight broad A and 12
  broad B alternatives. All 96 combinations place cue receipt
  at least 431.69 ms **after** B5 emission under the stated
  assignment and physical conditions.
- Keep an accepted A route and substitute three **later** Q
  arrivals for the earlier B marks, still within the prefix. The following are 100 kHz local sample numbers.

| Pulse | P | Q, top original | Q, alternative | Alternative Q−P, ms |
| --- | ---: | ---: | ---: | ---: |
| A1 | 7761585 | 7797723 | 7797723 | 361.38 |
| A2 | 7830956 | 7866724 | 7866724 | 357.68 |
| A3 | 7896404 | 7931765 | 7931765 | 353.61 |
| B1 | 7767468 | 7722575 | 7807397 | 399.29 |
| B2 | 7821522 | 7776630 | 7862251 | 407.29 |
| B3 | 7874239 | 7829349 | 7916610 | 423.71 |

The alternate B route has minimum absolute cross-station waveform
correlation 0.450 and median 0.535. Its three side-channel delays
in samples are (−14,−18,6), (−14,−18,6), (−14,−18,5).
Both trains pass the three-mark waveform and within-recorder
direction checks for **broad** eligibility. Their fitted directional
separations at P and Q are 36.27 and 22.00 samples. The change
in B travel delay is 22.80 ms/s, the largest residual 2.90 ms.
The locked screen allows only 12 ms/s and 1.5 ms. Also the new B
median falls below the strong correlation gate of 0.55. This
route was correctly rejected by that procedure.

## One exact construction

Set the station separation D to 665 m, the common sound speed
to 1440 m/s. Hold both stations and sources fixed. Use zero pick
error. All paths to P are direct. The path from the cue emitter
to the proposed recipient is also direct.

| Quantity | Source A | Source B |
| --- | ---: | ---: |
| Distance to P | 1500 m | 135 m |
| Distance to Q | 1975 m | 700 m |
| Extra path on the first three arrivals at Q, m | 45.3872, 40.0592, 34.1984 | 9.9776, 21.4976, 45.1424 |

To reconstruct the geometry put P at (0,0) and Q at (D,0).
For each source use its distances r and q to P and Q. Set
x = (D²+r²−q²)/(2D), and take opposite signs of √(r²−x²)
for the other coordinate. Each measured Q−P gap equals
(q−r+excess)/1440. The source separation is 1595.527730 m.
The angles at P and Q are 133.247° and 48.146°. They lie within
30° of every angle proxy in the check below, with only 3.32°
to spare at Q on the tight side.

All times below are relative to **B4 emission**. P registers
B4 after 93.75 ms. The possible cue receipt is at

    319.78 + (135 − 1500 + 1595.527730) × 1000 / 1440 = 479.868702 ms.

B5 emission is at 505.72 ms. Waiting is possible for **25.851298 ms**.
This is unused time in a chronology, not a measured sensory or
motor latency. The actual range, path and recipient are unknown.

The prediction was issued 445.3775 ms after **B4 reached P**.
That is 539.1275 ms after B4 emission in this example. Issuance
beats B5 **at P** by 60.3425 ms, yet comes **33.4075 ms after
B5 emission**. This is why we separately [audit the emission
clock](deadline.md). A successful recorder forecast can be late
for a behavioral prediction.

These paths fit a model with independent nonnegative excess up
to 50 m. At zero pick error a fixed reflection with constant
excess could not reproduce these changes at stationary sources.
No waveform amplitudes, echo mechanism, calibrated hydrophone
orientations, local sound-speed profile or species identification
follow from these distances. This example need not be the most
likely reconstruction. It refutes uniqueness under the stated
timing allowances.

## Which other alternatives failed?

The alternative links below are illustrative substitutions selected
during the investigation of the three hits, plus the earlier near
miss 383. All four use the same 08:00:48 file and the appropriate
prefix. We take exactly the recorded [ticks](slip.py). We keep
the other train's strongest earlier route. In 383 the original
direct-path calculation placed the cue 100.50 ms too late but
its 50 m lower bound already missed by 2.61 ms.

| Case | Offset, s | Substitution on Q | Delay rate, ms/s | Max residual, ms | Largest change of a single local lag, samples |
| --- | ---: | --- | ---: | ---: | ---: |
| 98 | 9900 | A, 9701269 9757869 9832055 | −13.03 | 33.18 | 53 |
| C1 | 6300 | B, 7807397 7862251 7916610 | 22.80 | 2.90 | 1 |
| C2 | 6300 | B, 14224895 14294994 14366851 | 25.22 | 2.61 | 1 |
| 383 | 6300 | B, 14598924 14647265 14695284 | 10.80 | 10.19 | 0 |

The timing comparison needs no angle. For an additional challenge,
give the construction the **exact smaller primary angle** used
in the earlier phase test. For a train with possible earlier
delays hᵢ = Qᵢ−Pᵢ set d, its direct range difference Q minus P,
to the midpoint of the extremes of c hᵢ. Apply any positive residual
to the Q path and the magnitude of any negative residual to P.
The maximum absolute residual must be ≤50 m. For differences x and
y for A and B, put B on the baseline at distance (D−y)/2 from P.
Put A at angle θ from that direction at range
(D²−x²)/(2(D cos θ + x)). Let all later primary paths be direct.
This yields positive waits in all four constructions.

| Case | D, m | P angle | Resulting Q angle | Max extra, m | Wait, ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 98 | 636 | 50.48° | 95.78° | 42.38 | 66.52 |
| C1 | 665 | 117.04° | 23.49° | 17.58 | 148.52 |
| C2 | 664 | 112.14° | 54.26° | 25.14 | 163.95 |
| 383 | 664 | 128.30° | 31.36° | 14.69 | 227.53 |

The [station check](slip.py) uses the three-dimensional released
tracks over seconds 96–101, 76–81, 140–146 and 144–149 respectively,
within each slice. Use seconds 98, 78, 143 and 146 as the reference
instants. The largest indicated movement from reference is under 0.369 m.
Rounding separation to metres costs at most another 0.403 m.
Static stations therefore fit well inside the assumed position
allowance on those processed tracks. This is a retrospective
consistency check. The original [processing](../../SOURCES.md#s09p-whalesonic-processing)
includes smoothing and cannot verify true positions that precisely.

### Requiring both direction screens

For each of the earlier three pulses the [independent waveform
search](blind-plan.md) gives a triple of Top-to-side delays.
Use zero for Top before the three delays, center the four
values and divide by their norm. A regular tetrahedron maps the
angle between two directions to the angle between these normalized
vectors. This is only a proxy under the failed calibration.
At each station require one geometric angle within 30° of
**all nine** earlier A-by-B angles. At P include the original
smaller A4/B4 angle as well. This symmetric stress is stricter
than the original one-sided reduction. It does not establish
a common array orientation or phase response.

The question here allows any stationary positions with the
specified D, c, zero pick error and 0 to H = 50 m excesses.
The earlier ticks are fixed. Only C1 admits the illustrated
two-angle construction. Here are independent reasons the other
three cannot satisfy **these** extra conditions while waiting.

1. **98.** The Q bounds would require at least 119.97° and at
   most 52.82°. The 53-tick jump on one axis is a severe warning
   even though the other axes are sufficient for a route.
2. **C2.** Let x, y be the two direct Q minus P range differences
   for A and B. The allowed intervals are from max(c hᵢ)−H to
   min(c hᵢ)+H on each train. Let g be P's observed A4 to B5
   gap, R the range from B to Q and θ the angle at Q. Waiting
   requires the source separation no greater than
   c g + H + range(P,A) − range(P,B). Projecting the separation
   onto the ray from Q to A therefore gives

       (1−cos θ) R ≤ c g + H + y − x.

   With θ ≥ 99.325° (rounded) even the most favorable x and y
   give R ≤ 563.971 m, while R ≥ (D+y)/2 ≥ 576.6256 m.
3. **383.** The same calculation gives R ≤ 651.162 m for its
   required angle ≥82.966°. At Q the cosine of B's bearing
   from the Q-to-P axis is

       [y + (D²−y²)/(2R)] / D.

   Using the upper range lowers this cosine. The resulting
   expression is concave in y, so take the smaller endpoint
   value. For A use x/D with x as small as allowed. The sum of
   these two maximum deviations is only 74.674°. It cannot cover
   the required angle.

All inequalities are evaluated before rounding. These exclusions
are specific to the chosen earlier pulses and stationary examples.
They do not reject other links, motion, rotation or different propagation.
For C1 two differently implemented checks agreed on the path lengths,
19 angle comparisons and 25.851298 ms of possible waiting time.
