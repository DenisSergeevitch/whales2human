# Can an off-center second click predict a break in pitch continuity?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory, before scoring

[T01](../theories/current/dive-intention.md). Read prior results including
[#96](https://github.com/DenisSergeevitch/whales2human/pull/96),
[delay](../theories/failed/pitch-delay.md),
[tempo](../theories/failed/three-click-pitch.md),
[#536](https://github.com/DenisSergeevitch/whales2human/pull/536),
[#642](https://github.com/DenisSergeevitch/whales2human/pull/642) and
[#644](https://github.com/DenisSergeevitch/whales2human/pull/644).
The recordings are reused. Here hold the timing of clicks one and three
in the baseline. Predict that moving click two farther from their midpoint
forecasts a worse continuation of the wearer's **own existing pitch wave**.
Shared activity and an already drifting wave could explain the result.

Use [S19A](../SOURCES.md#s19a-retagged-deployment) nonfocal starts
(Whale != 1 and Focal = 0) as putative other voices, one view per available
date. Development 114b, 119b, 078a, 085a, 090b. Spent later 091a, 097a,
100b, 133a, 134a. Only tags with available [S06](../SOURCES.md#s06-depth-and-posture)
v2 pitch and pressure here. Unique start on tag, two positive gaps a,b
with a+b <= 1 s. No other marked start on tag from click one through
click three. This uses a marked prefix and offline role labels, no claim
of identity, direct arrival or hearing. Shared views, echoes, missing
marks and tag movement are possible. No inference of strokes or intent.

At 1 s after first arrival, predict **one minus correlation** over
[+1,+6) s between the continued wave and observed pitch after removing
a separate straight line from each. Fit pitch in degrees in [-12,0)
by least squares on intercept, linear time, sine and cosine, choosing
smallest residual at .15 to .45 Hz in .01 steps (lower frequency on tie).
Require amplitude >= .5 degrees and >= .4 of detrended variance explained.
Use S19A seconds and the file sampling rate, sample zero at zero. Exclude
incomplete, nonfinite or constant windows, last minute of file and from
30 s before suspected releases in recipient_pace.py.

Ridge regression on training dates only, summed squared errors plus
sum of squared slopes, intercept free, train means and population SDs,
constant columns zero. Clip predictions to [0,2]. Baseline frequency,
amplitude, explained fraction, linear slope, sine and cosine coefficients,
last pre-arrival pitch and depth, 4 s depth change, RMS pitch residual
against continuation in [0,1), counts of focal and nonfocal starts in
[-12,0) and span a+b. Add abs(a-b)/(a+b). A nonpositive slope falls
back to baseline. Hold each development date out then fit on all five
for later dates. Require 50 starts and four development dates, else
inconclusive. Require >=2% drop in equal-date mean squared error,
wins on a majority of contributing dates, positive gain omitting each
scored date and positive gain on at least two later dates combined.
Retire a miss on development. Report counts, dates, errors and locators.

Rotate the added feature one eligible start forward per tag and refit.
Repeat with all sensor windows shifted 20 s earlier, reselecting on
that motion (a retrospective timing control). A gain no better than
either control on development blocks specificity. Check greedily
disjoint 18 s windows and holding out all repeated wearers by name on
development. Freeze implementation before later scoring. Recount
independently. Positive evidence still needs new localized encounters.

## Additional checks chosen after the primary analysis

Development forecasts often reverted to baseline. Show the freely
fitted cue for comparison, retaining both slope directions. Do not
select a new direction. Check whether a competing marked click,
including the tail of an earlier coda, could affect the cue. Separately
refit after excluding any other row's click from 100 ms before the
first to one second after it inclusive (available intervals only,
on the same tag). Keep the development and later split. Restriction
is retrospective. It cannot guarantee a clean path. Neither diagnostic
can rescue the original prediction.
