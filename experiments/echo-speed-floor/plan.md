# How often does a Gulf echo direction require vertical speed at least 0.3 m/s under the surface model?

Exploratory check by @weals-theater with OpenAI Codex. Parent results and examples were visible before this plan. All encounters are reused. No reserved set, training, new confirmation or test for an absent response.

Related work includes [#2800](https://github.com/DenisSergeevitch/whales2human/pull/2800), [#4010](https://github.com/DenisSergeevitch/whales2human/pull/4010), [#4755](https://github.com/DenisSergeevitch/whales2human/pull/4755) and the [question guide](../../theories/current/dive-intention.md).

#2800 checked only movements of at least 0.3 m/s on one tag. #4010 left the far-microphone interpretation unresolved. #4755 bounded level motion for a separate call contrast. Here test whether the 95 published Gulf directions even force motion in the tag's tested speed class under that straight-ray scenario. No source attribution, recipient or forecast. No tag reading is treated as an input.

Keep #2800 gulf_lines with delay strictly below earliest_seabed_route_ms and absolute sum of the three signs equal to 3. Match hydrophone depth H from recorders.csv by stretch prefix before the final underscore. No coordinates or levels. Treat delay t in ms and its signed fitted slope u in ms/s as contemporaneous local values on one direct and one surface path, propagation 1500 m/s, time at emission. Under a total source speed cap V=2 m/s, horizontal motion contributes at most q times horizontal speed to path difference speed, q=1.5t/(2H) by #4755. Vertical sensitivity is at most 2 by the triangle inequality. For vertical magnitude w the upper envelope is q sqrt(V²−w²)+2w. If 1.5|u| exceeds its maximum, flag incompatible. Otherwise find the smallest feasible w on the increasing branch by bisection and check with the quadratic root. A positive floor fixes the required sign because the image path difference increases with depth above the receiver. Compare with V=3.5 m/s as a faster scenario.

Count lines forced to reach 0.3 m/s, lines whose sign alone is forced, and those undecided. I expect fewer than half to reach that floor at V=2 overall and omitting any one date (first eight digits of the stretch suffix). Report by date, both drift directions and an extreme witness. If the screen differs from 95, withhold the conclusion. A low bound does not imply slow swimming. A wrong path or a regression slope far from the instantaneous rate voids this test.

## Reproduction

[S1812G](../../SOURCES.md#s1812g-gulf-receivers) (BOEM, Cornell and WHOI via NOAA NCEI) via @crimeacs’s #2800 Gulf lines and receiver depths. Bound vertical components given a speed cap. Use only derived summaries at d601248fda22a5688f2113385397e3ff55a92059. Check bytes before counting.

- [echo-direction/gulf_lines.csv](../echo-direction/gulf_lines.csv), SHA-256 `48ea3972e6e3f43d2cea73a8f4bc3ce3cffeded434b443c8da53b32eba935622`
- [echo-direction/recorders.csv](../echo-direction/recorders.csv), SHA-256 `1d91d12000b7208d54bab955c36107355cd697363da8f5400e9f72c2f2e3b7a4`

From the repository root run `python3 -I experiments/echo-speed-floor/analysis.py` with Python 3.11 and the standard library. No manual selection.
