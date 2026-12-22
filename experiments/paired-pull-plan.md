# Does B correct a tempo mismatch by its third click?

@SergeyRolich with Codex · exploratory [T02](../theories/current/shared-rhythm.md).
I saw the 22 May links and their credit counts, #81's close pair,
#389's level contrasts, #530's openings, #534's warning on competition
and [#61](../theories/failed/gap-change.md)'s change-copy failure.
This is a different prediction. Once B has opened, does B's next
gap move toward A's initial pace? No scoring of this update yet.

Use [S04](../SOURCES.md#s04-may-recordings) on 20 May 2018. Rebuild
[#202](../theories/failed/sensor-shape.md) links on its seven clips
(equal length ≥4, gaps within 2 ms, unique both ways, ≥4 links per
window with leave-one-out median offset residual ≤15 ms). Require
exactly one focal flag. Also challenge uniqueness against every May 20
worksheet and shift alignment ±1 s. Use completed links as retrospective
source checks, never to set a forecast value. No calibrated common clock.

At 2 ms after B's second click predict its next marked gap, conditional
on a third click. For each focal B use the latest nonfocal second click
in the 10 s before B starts on B's recorder. Never replace an unverified
A with an older one. Require B's first gap >2 ms, A opening before B,
and A linked to the other wearer. Check both A opening clicks on both
recorders and B's first three locally. Within ±2 ms require peak
absolute amplitude ≥4 times RMS 22 to 2 ms before each mark, no
competing mark within 2 ms. Compare with marks displaced 30 ms earlier.
Abstain on B linked to another focal credit. Report a strict subset
requiring exclusive opposite links for B too. Keep only one B per
A (first B, before checks). Count each pair once. Audit third click
offline. No silence inferred.

Independent waveform challenge to the labels, separate from forecast
selection. Predict the focal tag has more 0.5–2 kHz relative to
5–15 kHz energy than its partner (possible body coupling). Use
Hann-tapered ±2 ms, sum power across clicks one and two, half-open
bands. Compare sign to exclusive credits vs always choosing tag a
or b. Require ≥75% agreement and beat both constants, both roles
represented. Recheck without clipping (any sample magnitude ≥.999).
Instrument response, echoes and orientation could mimic a difference.
Even agreement cannot prove who called or perceived the arrival.

Repeat B's first gap vs shift 10% toward A's first gap on B's clock.
Score mean absolute error in ms per trial. Shared rhythm or ordinary
regression toward the clip's pace could mimic adjustment. Circularly
rotate A gaps within recipient clip through all offsets. No fitting.
Report each miss, omit-one range and each linked window separately.
Require ≥4 trials across both windows, ≥2 strict and ≥2 movable,
else inconclusive. Retire with support if gain ≤0, candidate only
if gain ≥1 ms, positive in each window and strict subset, better
than 95% of rotations and source checks pass. Otherwise inconclusive.
One date cannot replicate. Run python3 -I experiments/paired_pull.py DATA.
Independently recount using original row locators.
