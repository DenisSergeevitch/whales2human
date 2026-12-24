# Do the depth and pitch records permit the same geometry?

Post hoc after [the separate reception check](arrival-time-boundary.md#separate-sound-production-and-reception). The acoustic examples use two sources extending in opposite directions from the receivers. They hold positions fixed for many seconds. [Jacobs et al., S06](../SOURCES.md#s06-depth-and-posture), Mendeley v2, CC BY 4.0, includes 10 Hz pressure and pitch in these excerpts. Two independent reads already found both tags descending. At the shortest pair the recorded pitch angles are about −87.33° and −75.19°. The static construction did not incorporate that evidence. It must remain an acoustic sensitivity check.

A second Codex analyst proposed the single-recorder depth bound below and saw its preliminary results. They include a positive lower bound at 15 m source offsets and axis errors of 15° under a particular moving envelope. This plan records the adoption of that check before my implementation, and a new joint two-tag misalignment test before computing its results. No measured body length, tag location, attachment, stable anatomy or guaranteed sensor precision is assumed. The bounds rely on the caller credits and direct paths.

## Records and assumptions

Read only numeric pressure, pitch and sampling rate from the two 091 [pinned deployments](depth-credit.sha256), and the S19A columns in the original plan. Use the preceding sample at each first X arrival mark (lines 2675, 2745), following the unshifted coda recommendation in [#488](../theories/current/coda-clock.md). Check finite coverage through both local excerpt pairs, earlier five-second depth slopes and the +11.27 s on A or −11.27 s on B legacy alternatives. The latter are time sensitivities. The discontinuity identified in the search-click comparison does not imply a coda correction.

Treat the pressure sensor as a reference. Let the X source be a metres forward from its sensor when emitting, Y's source b metres forward when emitting, and its reception point f metres forward at the instant X reaches recorder B. A common angular allowance α covers disagreement of the actual vectors with sampled pitch, including mounting, flexion and elapsed time. Leave horizontal azimuth free. Use a=3,5,7.5,10,15 m with b=15 m, f=15 or 12 m. These are geometric probes, not estimates of animal dimensions. Smaller b and shorter f weaken the delay available to erase a positive margin. Show the implications, including loss of a certificate. No biological range is declared.

## Moving envelope

Use [the original](arrival-time-plan.md) speed floor 1400 m/s, motion limit 15 m/s for all points, ±100 ppm rate and ±5 ms per mark. Show ideal sensor mapping, then ±0.5 m per pressure, hydrophone within 0.2 m of each pressure sensor, then additionally ±0.1 s alignment error per trace. Include the actual time from the two preceding floor samples, mark uncertainty, rate and travel to tag A when bounding the minimum depth Z of X's source relative to B's pressure point at X's arrival there on the hydrophone. Check 0°, 5°, 10°, 15°, 20°, 25° and the break-even angle, distinguishing failure of a lower bound from a reversal.

For Y's reception vector with horizontal length H and downward component V, maximize the excess X-to-reception distance over X-to-B distance for unknown horizontal displacement. Use an upper bound hypot(H, max(V−2 max(Z,0),0)) plus B hydrophone offset. Subtract the corresponding delay and the greatest Y-to-tag delay from the low recorded B gap. Independently check against the analyst's candidate calculations.

## Joint static challenge

In a separate instantaneous model, keep the nominal depths exactly, hydrophones at pressure points, fixed 1500 m/s propagation and unit clocks. Treat only the two close trains, preserving all their ranks. Require a positive time margin in one set of emission times and a nonpositive one in an alternative, at the same sensor and source locations and clock offset. Use ±5 ms per mark. Keep the two Y vectors collinear. Test the 15 m source offsets with f=15 and 12 m, then smaller a values above.

Bound the horizontal separation by combining both onset gaps. If X has not arrived before Y emits, the excess distance F to Y's reception point over X to B must be at least c times the lowest possible B gap minus b. The measured A gap minus B gap bounds the sum of the two cross paths less a+b. A triangle inequality then bounds the X-to-B distance even without a position fix. Use that cap and the measured pitch to find an angular tolerance below which no such construction can fit. Seek upper witnesses separately by putting the source vectors in opposite horizontal directions, tilted as far from downward as allowed, and scanning horizontal range. Verify every synthetic arrival and both time margins. This snapshot can challenge a timing inference under misalignment, without verifying a whale's actual orientation or a full moving trajectory. An unsuccessful search is inconclusive.

## Additional conditional check before replay

The same analyst proposed relaxing a minimum source distance to b−a ≤ 5 m, with a,b in [0,15] and f ≤ 15 m, and reported preliminary positive margins at 15° in a nearest-sample sensitivity. Add this check and the 3 m variant. For ±0.1 s trace alignment, each nearest tick is among the three ticks centred on the floor tick. Allow the worst pressure in each triplet and 0.05 s in recorded units on each side for travel from the tick to the true mark. Keep α relative to the original sampled pitch. Also give the worst triplet pitch variant. Neither comparative distance restriction is measured.

Before scoring, include two proposed tightenings of the static triangle cap. For fixed source and recorder positions, intersect timing bounds across all ranks separately for X and Y. Further bound the X to B distance using the squared distance to a point at fraction f/b along B to Y. Report both the basic triangle and tightened thresholds. Use a horizontal range grid of 0.01 m, angle steps of 0.1°, and require both strictly opposite margins.

## A meaningful margin on each side

The first grid search found reversals for every planned geometry. The first examples encountered are only 0.000015–0.000171 ms past coincidence on the adverse side. This motivates a second, post hoc test. Require at least half a millisecond on **each** side, the adverse margin in the acoustic example, and identical intervals within each train in the two fits. Retain the same static positions, two trains, two clocks, 20 marks and ±5 ms per mark. Compare the lower angles and first successful grid points for each a and f with b held at 15 m. Do not treat either resolution as an estimate of perception.

## Size context after the angle search

[The project's literature review](../discoveries/published.md) summarizes pulse-based body size estimates in breeding areas from [Marcoux et al.](https://doi.org/10.1139/z06-035). For context only, show an 11 m cap on both Y offsets plus 0.2 m from pressure sensor to hydrophone. Also solve the receiver-only necessary sum of the two offsets for a reversal, with and without a 3 m difference. Do not assign a body length to either wearer, convert an individual pulse to size or treat that literature as a calibration.
