# Let both receivers move

27 December 2026, after the fixed-path results of #3796. Same [selection, timing, direct paths, speed limits and pressure tolerances](../attached-source/plan.md), same nominal posture lookup and both signs in [our plan](plan.md). Same spent date, no new caller label. Drop the example receiver tracks. At each credited emission prescribe the nominal five-metre vector relative to A. Test the necessary geometry even allowing unbounded source speed. A common yaw can be absorbed in the unknown horizontal axes.

Prediction: at least one sign still fails even at four metres minimum separation. Test floors 4 and 8.28 m separately. If no rejection, leave the question open. Repeat with fixed +x as positive control. For simultaneous r=B(a)−A(a) at nominal physical A time in seconds:

* At every one of the 226 direct pairs with physical nominal gap g=b−a, simultaneous separation is at least 1500 abs(g) − 1.5 − 5(abs(g)+0.001), by reverse triangle inequality and receiver motion. Carry all lower bounds to each credited mark at 10 m/s relative speed, taking the maximum with the floor. Upper limit 20 m.
* Constrain each depth at a by intersecting all retained pressure intervals ±(1+5 abs(sample time−a)) metres. Subtract the A interval from B. Require abs(norm(r−d)−(5+1500g)) ≤1.65 m, verifying 1.65 covers timing and motion first.
* Cover space with closed half-metre cubes centered at multiples of 0.5 m. Test center distances with half-diagonal slack and vertical limits with 0.25 m slack, adding 0.00001 m throughout. In time order keep a center if some surviving predecessor center lies within 10 times elapsed seconds plus a full diagonal and 0.00001 m. Restart after an empty set. Report local empty sets and additional transition failures separately. A surviving chain cannot certify continuous paths. No tuning to recover a failure.

Also check whether the proxy itself could respect the source motion bounds. This concerns the choice of direction model, not the attribution.
