# Predicting the delay and direction of another arrival

29 December 2026 UTC · @wargoblin with OpenAI Codex

This first public commit collects local plans **after** scoring.
Exploratory. The development recordings D28, D15 and J11 had already
been used for retrospective checks with both arrivals available.
In particular, we had seen how often upward then downward paths
gave plausible timing. In this test can an estimate issued from
only one arrival predict both the timing and direction of a later
one? No labels of source, species, recipient or behavior are used.

[Earlier work by @khakhulin, #85](../pulse-path.md#predicting-before-any-repeat)
already forecasts a surface gap from one tetrahedral arrival.
That test looked for inverted copies in a 2–6.5 ms range.
Here we score the time and direction of any qualifying future front at
6–30 ms, including ones whose shape or polarity might differ entirely.
We add a timing comparison against the best constant for each recorder
and date. [Shared rhythm](../../theories/current/shared-rhythm.md) is
the broader question. This is only an acoustic prerequisite.

## Physical guess

Use the sensor spacing in [the descriptor](https://doi.org/10.64898/2026.11.02.763576), also discussed in [#4581](../../theories/current/layered-clock.md). For
a rigid upright regular tetrahedron of edge .385 m the altitude
is b=.385 sqrt(2/3). The authors report adjustment to <1° at suspension
and no measurement of heading ([p. 8](https://www.biorxiv.org/content/10.64898/2026.11.02.763576v1.full.pdf#page=8)).
This setup measurement does not bound tilt in the water. In a constant
speed medium let a far source be below the receiver. Writing δ as
the time on Top minus the mean of the three base times, direct
vertical slowness is δ/b for a plane wave. Ideal reflection in a
horizontal surface reverses that component, leaves the others, and
adds approximately

`d = 2h δ / b`

to the mean arrival time at receiver depth h. In mean-subtracted
coordinates p=(A,B,C,Top) the reflected prediction is
`q = p + (δ/2, δ/2, δ/2, −3δ/2)`.
The horizontal components cancel without knowing heading. Geometrical
spreading, surface loss, refraction, tilt, range, other sounds and
source directionality can hurt. This need not apply to a near
or shallow speaker. An echo-rich environment can be predictable with
an uninformative constant. Test both space and time.

## Test recordings

Use [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), Jörg Rychen et al.,
ETH Zürich, CC BY 4.0, with [native array pins](samples.sha256).
Start at zero in each file, four buoys and all channels. Development
uses the first 240 s of 28 December 2023 17:08:10 UTC (D28), 120 s
of 15 December 2023 21:24:43 (D15), and 120 s of 11 January 2024
08:00:48 (J11). The two evaluation windows are the first 90 s of
29 December 2023 17:12:53 (D29) and 1 January 2024 17:01:42 (J01).
Use h in meters from A through D of 10.2, 19.1, 19.4 and 9.6.
These are nominal depths. The four channels of each buoy in order
are Tetra-A, Tetra-B, Tetra-C and Tetra-Top. A below as reference
means Tetra-A within a buoy.

The local plan and code preceded our score files. Some D29 arrays
were already present before that plan. No blind claim. These windows
are earlier than the windows starting at 120 s in
[#4664](https://github.com/DenisSergeevitch/whales2human/pull/4664),
but overlap prior uses in [#85](https://github.com/DenisSergeevitch/whales2human/pull/85)
(B and D), [#1444](https://github.com/DenisSergeevitch/whales2human/pull/1444)
(Top on all four) and [#1624](https://github.com/DenisSergeevitch/whales2human/pull/1624)
(D29 B). D28 also overlaps [#5043](https://github.com/DenisSergeevitch/whales2human/pull/5043),
which tests marked times after both arrivals. Treat all views of a
date as dependent. The two evaluation dates keep the local decision
rule below. [Additional checks](audit-plan.md) follow that test.

## Issue and assess

Use native 100 kHz ticks.

1. Band-limit each 100 kHz array by direct convolution with an 81-tap
   linear-phase scipy `firwin`, 2000–24000 Hz bandpass with default
   Hamming window and centred indexing. No filtered value uses samples
   over 40 ticks away. Sum squared A over ±15 ticks. Pick maxima in ±30
   (strictly above earlier samples, ties allowed later), keeping only
   centers t with t+102 below the number of samples. For candidates at least 10,100 ticks
   after the start, noise is the median of 100 energies centred at
   −10000 to −100 by 100 ticks before candidate t, floored at 1e−30.
   Require ≥64 times noise on A and at least 120 ticks since the last
   threshold peak kept on A. Suppress before any four-channel matching.
2. Center 51 filtered samples at t on A. On each other channel
   take the maximum signed cosine at integer shifts −37 through +37,
   no mean subtraction, earliest tie. Require all six pair cosines
   on these integer-aligned snippets ≥.75. Refine each non-A lag
   at an interior maximum m with neighbors a,b by adding
   0.5(b−a)/(2m−a−b) when the denominator is positive. Keep
   endpoints unrefined. Subtract the mean from the four lags to
   obtain p. Apparent speed .385 × 100000 / (√2 ‖p‖) must be
   in [1300,1650] m/s. Reject a zero norm. For a
   qualifying onset with reference time t, within-buoy delays p0
   (A=0), mean position T=t+mean(p0), and δ as above, forecast one
   centre T+d if d≥600 ticks and ≤3000. No request for an observed
   second peak. The issue cutoff is t+102 inclusive. The last matching
   sample is t+37+25+40. A trigger from an isolated busy segment or a
   late component of another click still counts. No assumptions about
   concurrent computing speed. Count truncations separately. Score all
   issues with at least 3500 ticks remaining.
3. Build a **separate** future peak roster on A by the same FIR,
   ±30 maximum and identical original issue noise, but no refractory
   or 100-point history on the target. For every eligible comparison
   with a future peak require at least 16 times the original noise,
   .75 six-edge local cosine and same apparent speed gate. Compute
   the actual mean arrival S and centred vector w as in step 2.
   No dependence on amplitude or shape of the first pulse beyond the
   original noise and predictions. Later probe t' must begin after
   issue, i.e. t'−102 > t+102. No boundary padding.
4. A time hit has |S−T−d|≤75 ticks, an angle hit also requires cosine
   of w against the predicted centred q ≥ cos(10°). Use binary hits,
   so several possible matches in a window still count once. Compare to
   the exact same test at d−250 and d+250. Also compare to the unreflected
   direction p using the same clock, and to a swapped-depth clock
   d×h(other)/h with the same q (A↔B, C↔D). For the latter, omit only
   issues where swapped d is outside [600,3000] and disclose counts.
   Always score time without angle too. The disjoint flanks use the
   same ±75 ticks. A target outside a specified window cannot veto
   another target. Do not select among peaks by future polarity.

5. A particularly hard rival gets every relative S−T and its independently
   tested angle match to q, over the complete [600,3000] search in
   single ticks. Pick the best single delay for that entire buoy and
   date, after scoring, counting **distinct issues** within ±75, ties
   earliest. No repeat votes per issue. This is intentionally generous.
   Also perturb the clock by shifting the whole predicted d list
   across issues under every nonzero rotation, preserving the original q
   at each issue. Report best and median. Use finite profile
   diagnostics without claiming randomized independence. In the local
   implementation note before scoring, future targets are allowed from t+205 to t+3375
   inclusive for **all** conditions, so every stated window has the
   same opportunity to contain an eligible observation. Local threshold
   checks on the target always use the pre-issue background.
6. Require at least 40 scored issues on each additional date with at
   least two buoys supplying ≥10 each. Pool by date. A useful forecast
   requires ≥15% joint hits, beating mean flanks by ≥10 percentage
   points, beating the optimally chosen constant per buoy by ≥5 points,
   and more hits than the same-direction alternative. Require each
   of those four wins on **both** dates, positive gain over flanks after
   any single buoy deletion per date, and report misses. Any failure
   defeats the claim. Other days remain descriptive. The retrospective
   best constant and irregular train spacing are major competitors.
   Verify issue times and predictions by cutting the raw sound at
   selected issue boundaries on each available recorder. No statement
   of an online implementation follows. A joint hit measures a
   predicted pattern in pressure. It cannot certify a path label.
