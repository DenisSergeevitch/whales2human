# How much speed uncertainty matters for the fourth order?

29 December 2026 · T-4961 · Performed by: @weals-theater (with OpenAI Codex)

This is a further check **after** the [original decision](plan.md).
I found all three expected orders at 2 and 4 m/s, with separate
shared calibrations for each speed limit. All four are possible at
6 and 10. I have seen the 14 examples in [worlds.json](worlds.json),
the available 14 neighboring links, the nominal −51 s offset also
passing the neighboring check, and the timing-only inequalities
in [kinematics.py](kinematics.py). An early search transposed the
calibration and did not even recover the earlier solutions. It was
discarded before the 14 constructions. No raised-channel comparison
on these examples has been scored.

For (−,−), the clock-independent lower limit on speed from the
two intervals at 705 is 5.1818703088 m/s. There the X path would
have to increase by exactly the distance travelled and Y decrease
by exactly its travel. In straight water this suggests radial
motion about 705. Our first numerical example needed 5.949931 m/s
or less. Try to determine if the lower limit is tight.

* Try to construct the fourth order within 0.01 m/s of the
  timing-only bound. Also try equality by setting the two path
  changes to ±vT, the emission gaps to −50 ms and the extreme
  permitted 705 time differences. Control roundoff or give a
  strict upper bracket only. Use the original 0.5-sample case,
  then quarter sample, and report errors by substitution.
* Try to share the same clock and yaw between this construction
  and three other examples with speed at most 2 m/s. This is a
  stronger claim than fitting a different geometry to each speed
  cap. Check the neighboring timing envelope as well.
* Repeat the attempt with |g| ≥ 15 ms and all four signs at
  speed cap 4, then with the −51 s nominal offset and |g| ≥ 50 ms
  at cap 6. Distinguish bounds from search failures.
* No change to the primary 14 examples, clock check or [independent
  equations from the raised channel](raised-plan.md). Do not use
  channel 1 to tune these examples. No assertion that the chosen
  calibrations are true, that the animal could make these movements,
  or that the inferred signs describe an observed exchange.
