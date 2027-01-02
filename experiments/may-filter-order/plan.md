# Does a learned short path preserve individual click shape?

29 December 2026 UTC · @wargoblin with OpenAI Codex · exploratory

This first public commit collects local plans **after** scoring.
The control amendment below followed a failed run. The two
[frequency](spectrum-plan.md) and [time](delay-check-plan.md)
checks followed the main result. All use one encounter on 20 May 2018,
[Dominica S04](../../SOURCES.md#s04-may-recordings). See
[shared rhythm](../../theories/current/shared-rhythm.md) for why a
second apparent track needs independent confirmation.

[#485](https://github.com/DenisSergeevitch/whales2human/pull/485) and
[#1451](https://github.com/DenisSergeevitch/whales2human/pull/1451)
already studied the pair. A local timing recheck found seven late arrivals
51–54 ms after marked line 7 on a15 and b19. Arrival timing, a clipped
first b19 peak and poor permutation ranks of plain waveforms are known.
Earlier studies include [#3118](https://github.com/DenisSergeevitch/whales2human/pull/3118)
(fit a shared filter on planted copies),
[#3710](https://github.com/DenisSergeevitch/whales2human/pull/3710)
(align after filtering, sensitivity to tap spacing) and
[#3991](https://github.com/DenisSergeevitch/whales2human/pull/3991)
(phase products often fail to recover within-train field permutations).
Here test whether a **separate fitted filter on each recorder** predicts
the order of real late waveforms on unused positions of the same train,
against equally timed and scaled substitutions from that train. This
is conditional on a supplied pairing hypothesis, with no independent
encounter or claim of physical identity. No roles, subsequent actions
or source releases beyond the four pinned S04 files.

## Isolate timing from shape

Both mono 60 kHz PCM16. Use only row 7 (header 1), numeric E onward
times multiplied by 60000 and rounded to nearest, ties to even. Early center = earliest strongest
43-sample mean-removed energy center within ±90 ticks of its mark.
Nominal first four delayed centers = strongest such center within
±240 ticks of early center +3150 ticks (52.5 ms). No line 8 or cross-tag
time in the method. Primary fit uses indices 2,3,4 only on each recorder,
omitting both views of the clipped first b19 peak. Fit a straight line
to late-minus-early delay against early time on those three. Use its
rounded prediction ±90 ticks for independently finding each held late
center on 5,6,7. No later samples enter training. All candidate shapes
compared at the same fixed windows. Repeat training 1–3 (drop 1 on b19)
testing 4–7, and 1–4 including the clipped position testing 5–7. Report
absolute samples ≥32767 in every early ±150 and late ±120 shape block,
plus in center searches. Keep flagged diagnostics. Any rail in a used
primary block invalidates clean success.

## Stable finite impulse response (FIR) and controls

For each pulse make 181 rows of all early samples at each relative
tick −90..90 minus tap delays −30..30 inclusive. Center each column,
divide whole matrix by norm of the zero-delay column. For the late
pulse take 181 samples centered at each integer shift −30..30 from its
own already located center. Subtract mean and unit-normalize each
window. Both sides work in voltage without bandpass. Start filter at
unit impulse and also at each ridge fit to one training pair at late
shift zero. For each start perform eight rounds. For each training
pulse compute filtered prediction, center and normalize it, pick the
highest absolute inner product across late shifts (earliest on ties)
and flip that late window to positive correlation. Solve jointly for
the ridge filter minimizing squared voltage error on these aligned
targets plus 0.1 times mean diagonal of summed design Gram matrix times
squared coefficient norm. Choose the filter with largest sum of final
training absolute correlations, first on ties. Rerun with delays −10..10
and −60..60, no degree search. Report timing-locked fits separately
using only lag 0 to train and test (absolute correlation still permits
polarity). Fit a separate model per recorder. Check all permutations
of the training correspondence on the primary setting.

On each held position score each held source against its late waveform
by the maximum absolute correlation over the allowed shifts. Score
the identity by mean diagonal, compare with every permutation, both
nonidentity cyclic rotations, and best competing order. Report per-target
strict wins, plus equal-weight average of the two recorder score matrices.
Baseline uses unfiltered early pulse and separately a single common
template (mean of sign/lag-aligned late training windows from the
final training filter, normalize again). Scores within 1e-10 tie.
Report all matrices. Test asks for a uniquely best identity on each
recorder, each own target won on each, and a higher mean score than
the common template on each. A failed gate does not rule out echoes.
Ranks are descriptive. No exchangeability assumption.

## Can this rule work at all on these backgrounds?

Primary split and filter, 24 deterministic backgrounds per recorder.
Use the late region shifted by −36..−14 and +14..+36 ms in steps of
2 ms, relative to each training nominal search center or held
predicted center (held background origin will use the actual measured
primary prediction). Never substitute into the real file. Superpose
a synthetic multipath response of each raw early pulse on the same
case's in-memory background. Use taps at −9,0,6,17,25 with gains
0.31,−1,0.64,−0.39,0.18 on a15 and 0.4,1,−0.53,0.24,−0.4 on b19.
Give each mixture a delay following the actual training affine lag
prediction, allowing up to 30 ticks extra jitter by index
[0,−4,6,−3,23,−18,11]. Scale the clean component's norm in the
central 181 samples to the norm of the actual late centered block,
independent of which donor is supplied. Include a lower-gain sensitivity
at 0.1 times this. Clip simulated mixtures to PCM limits then round.
Repeat the full lag fitting and picking inside the synthetic sequence,
including jitter. Report gates for correct assignments, cyclically
rotating only the held waveforms by one (positive array roll), and
using the same donor (one-based index 2) for every held prediction. Keep arrival
times, local levels and backgrounds fixed in these negatives. Repeat
clean actual-gain injections with signs reversed on held positions 5
and 7 and with the tap offsets doubled on all held positions (separate
stresses). A useful positive check should recover the true gate on
at least half the actual-gain stationary trials jointly and pass ≤2 of
24 in each negative class. All artificial examples reuse seven clicks
and overlap in background, so they cannot estimate a field error rate.

## Delay roughness

Using independently located early and late times, remove the least
squares affine trend from each recorder's seven delays, report residual
correlation, RMS differences and alternatives for 21- and 121-sample
windows, also omitting index 1. Estimate how much localization error
would suffice to erase the residuals entirely using minimax affine fits
per recorder, and to make both recorders share arbitrary residuals
plus separate affine trends using a joint linear program. Fix the
regressors (each observed early time) and allow independent ±e ticks
on each early and late peak, hence ±2e on delay. Report center
sensitivity separately, including changes in the regressors.
No inference from a small residual when its size is comparable to
a changed time pick. The test concerns recorded timing only.

For independent verification, reproduce primary held scores via augmented
least squares or a second implementation, truncate all fitting inputs
before the held positions and check equal filters. No audio saved.

Implementation details before scoring, same date. Synthetic centers
are on an artificial time grid identical to the true early grid. For
each train position use a 1201-tick late buffer centered on early
+3150. The background's central sample comes from the stated shifted
location. A shifted donor is read sample for sample from its original
early block, with finite impulse response convolution and the injected
delay fixed as above, including the displayed jitter. Fit the on-file
primary line once for generation only and set generation delays to
that rounded line plus listed jitter. Normalize with mean-removed
181-tick norms around the clean injected center and the real late
energy center. Do not remove DC from the longer mixture. Re-estimate
all late locations and lines on the synthetic buffers. Record clipping
on any searched and scored input. In the lower-gain sensitivity repeat
the two negatives but do not combine lower gain with the path stresses.
For cyclic and repeated negatives, solve and score against the original
source order, so a gate pass is a false acceptance. In cyclic negatives
also report recovery of the actual donor order. When reporting
sensitivity methods the arrival centering algorithm remains unchanged
except for energy window width in the delay-only sensitivity.

29 December, after real scores and an incomplete injection run.
At least one extrapolated synthetic search exceeds its 1201-tick
buffer. Count this as a localization failure, with zero gates and
missing correlations. Do not clamp the forecast or extend the
background. Use the same rule for an unavailable final shape window.
Count clipping over the whole buffer on such a failure as an upper
bound. Keep all 24 trials in every denominator.
