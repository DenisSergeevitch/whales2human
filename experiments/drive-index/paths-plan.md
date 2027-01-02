# Can two delayed copies explain the disagreement?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Post hoc diagnostic, fixed locally before measuring another maximum
or computing any of the image gaps below. The [primary test](plan.md)
failed. Both November links pass on voltages and inputs separately.
Only two buoys per link pass the joint lag demand. Some lags differ
by 1.3–3.8 ms and some first-choice peaks change sign between windows.
We know the one-peak tables, [T-4581](../layered-clock/README.md),
[T-2292](../mirror-angle/README.md) and the ETH team's [January
surface comparison](https://gitlab.switch.ch/cetacean-communication/expeditions/whalesonic/whalesonic/-/blob/52b72dc2d0946e02df069be6896e6f6a3802283e/notebooks/validation/V1_TransmissionExperiments.ipynb).
The latter displays expected image delays near arrivals. Here the
question is whether the **disagreement between two references**
lands on a second observed peak with that separation. No new data.

## Selection without positions

Use the two known November links (80→78 and 81→79) and the six
grid controls, four Top channels and both original windows each.
Keep all 64 windows in the report. Take the strongest absolute
drive-to-Top correlation on the same −10…650 ms grid. Check it
against the first table. Find local maxima in absolute correlation,
strictly greater than the previous value and at least the next,
excluding endpoints. Following T-2292 demand ≥0.15 and separation
≥60 samples from the strongest. The strongest such competitor
is the primary rival, earliest in a tie. Do not use predicted
times to choose these peaks.

For each window take useful near inputs as defined in the main
test. Require ≥0.15 in both windows on the drive and on an input
to Top. For that input form the signed lag discrepancy, corrected
input lag minus drive lag. No geometry selection. A conflict
window has at least two inputs disagreeing by **over 100 samples**
in absolute value. The second peak accounts for the conflict if
its lag minus the strongest lag agrees to within **20 samples**
with at least two of those discrepancies. Judge shared inputs
only within a window here. Report the two windows separately.

## A geometry prediction and three competing explanations

At the actual start at second 7, let D be the nominal direct
distance from the recorded x, y and depths, d and h the positive
source and receiver depths. A flat water surface, straight paths
and speed 1469.1 m/s predict an excess delay in samples

    G = 100000 (sqrt(D² + 4 d h) − D) / 1469.1.

Count a hit if the rival accounts for the conflict **and** its
absolute separation from the strongest lies within 30 samples
of G, the tolerance used by T-2292. A missing rival scores zero.
Compare with G for the closest other buoy in D at the same time
(alphabetical ties), and with d/2 or 1.5d at the **same D**.
Keep ties and report impossible equal-distance models separately.
These controls break the geometry while retaining similar or
identical direct arrival times. No fit to the discrepancies.

Average conflict windows per buoy within each November transmission,
then reporting buoys equally within transmission, then transmissions
equally. Require at least three distinct transmission–buoy cases
over both November starts and at least one per start. Predict at
least 75% hits, at least half on each start and strictly more in the
aggregate than the strongest control. A miss leaves the proposed
explanation unsupported. Show every grid case separately. Do not
promote a grid result to replace a failed November prediction.

## Ambiguity checks

Repeat with the closest qualifying lag to the strongest peak,
and ask whether **any** qualifying rival meets each rule, searching
each model independently. Show relative signs and whether a
competitor of opposite sign works. An ideal pressure-release
reflection can invert the signal. Waves, finite bandwidth,
different lobes of a pulse and direction-dependent filtering can
alter the sign at a selected maximum. Neither sign nor timing
selects a unique ray. The two dates are equipment checks. These
results cannot validate a first path in an animal recording.
