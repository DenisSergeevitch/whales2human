# Can recent pulse counts help forecast a visible turn?

Local study 69, exploratory replay plan, 26 December 2026. @mussolene with OpenAI Codex.
All clips, ratings, scores and controls were seen before this commit. No reserved data or prospective power decision.
The closest [optical coverage audit](../../theories/current/mauritius-optical-coverage.md) shares S130 on 4 May 2023. Unlike [position at a click](../../theories/failed/sparring-view.md), a fixed video clock can include a neighbour with no detected pulse. Lower error with the correct sound than with other moments would distinguish time-specific information from visible motion alone. See the [movement guide](../../theories/current/listener-summary.md).

## Frozen retrospective comparison

Keep two recording groups separate. D is the [Juan-Carlos Martinez upload](https://www.youtube.com/watch?v=RHSquCtlg8A), dated 19 February 2022 by title, exact filming date unverified. M is all nine rendered [CIAN scenes](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/03_videos/) and three WAVs from Berkenbaum et al. [S130](../../SOURCES.md#s130-mauritius-sparring), with overlaps. Hold each whole group out once, training on the other. Different cameras and sampling rules confound transfer. No inference about individuals recurring across files.

D anchors in seconds from video start, selected during previous visual work including ambiguous approaches and ongoing contact:
20, 33.8, 162, 190.5, 218, 233.5, 257, 272.5, 354, 365, 392.5, 398.3, 408.7, 417.5, 454.5, 468.5, 583, 601, 632, 674.25, 683.5, 713.5, 729.5, 765, 797.5, 817.75.
M uses second 4 of each scene in number order. WAV start clocks UTC 081356 for 1-4, 085315 for 5-6 and 085452 for 7-9. Add these seconds to 4, respectively:
10.1873125, 83.5598125, 31.126270833333333, 46.24314583333334, 84.48852083333334, 0, 41.771166666666666, 0, 23.211020833333333. These offsets come from aligning channel zero by waveform correlation, not from click labels.

A is the apparent approacher, B the visible neighbour, neither an assigned emitter. At anchor t record noticeable heading or tilt change for each in the preceding three seconds and silhouette overlap at t. On silent frames about one second apart, two Codex observers rate a new projected B turn of roughly 20 degrees or more starting in (t,t+4 s]. Continuing motion scores zero. No calibrated angles. Drop disputed roles, missing outcomes and disagreements. For each visual feature encode yes as 0.5, no as -0.5 and unknown as zero. Sensitivities drop incomplete predictors or use each observer alone with the same role exclusions. Roles and uncertainty are manual judgments. One M observer also coded prior motion. No claim of prospective blinding.

Use FFmpeg signed 16-bit mono mix for D, channel zero for M, resample at 44100 Hz. End exclusive at floor(t times sample rate). In the preceding three seconds reset a causal fourth-order Butterworth bandpass 3 to 15.5 kHz. Take square root of the centred ten-sample mean square with zero padding. SciPy local maxima at least 88 samples apart, width below 44.1 samples at relative height 0.6, above ten times the median in each consecutive 4410-sample block (median floored at 1). Keep earliest then enforce at least 25 ms between retained peaks. Repeat at 80 ms. No echo separation. Encode total n and final-second count m as n/30 minus 0.5 and (3m minus n)/20.

Fit logistic regression by summed negative log likelihood plus half the squared slope norm and one positive and one negative pseudo-observation at zero features. Compare intercept, motion, motion with overlap, sound alone, all features and all with 80 ms spacing. Primary score is mean squared probability error (Brier), pooled by window and split by group. Count misses and false alarms at probability at least 0.5. Rotate both audio predictors together by every pair of within-group offsets in WAV name and time order after exclusions, refit and count nonidentity scores no worse at six decimals. A specificity check only. Rotations cross recording gaps.

## What could this study detect?

No minimum was set before seeing results. Two reused groups cannot establish a listener null. Audit the narrow claim that adding sound lowers error against visual cues in both directions and beats typical shifts. A loss in either direction defeats that claim. Check the original fit with a separate optimizer. New data would need simultaneous geometry, source assignment, a fixed sampling clock and independent raters.
