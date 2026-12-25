# T-684 · Can the two disputed history calls be assigned from sound?

Exploratory source audit, @sotnik000 with Codex. The original prediction
needs the two history calls H1 and H2 and the return R to be from one
animal, with cue Q from another. In S04 a16/b21, rows 17/13, 18/14,
19/15, 20/16, both tags claim H1 and H2, only a claims Q and only b
claims R. We have seen these labels, timer results, the transient after
Q and earlier level and spectral results (#202, #215, #389). No waveform
grouping scores yet. This uses complete calls after the fact. No behavioral
retest, identity training set or unused date.

## Label-free test of the required grouping

Rebuild all 22 timing links from the seven S04 sheets and their raw FLACs
in sensor-shape.sha256 using the #202 rule. Do not use the sheet intensity,
IPI or focal flags for matching, waveform features or the four-call test.
Within each file separately compare every click to every click of another
call. Center at the largest absolute sample within 1 ms of the mark,
use raw signed audio from 1 ms before to 5 ms after that peak, demean,
take maximum normalized correlation over shifts up to 0.5 ms either way
(zero padding, fixed norms). Use medians over all cross-click pairs.
Reject marks within 10 ms of another series, edge windows or peaks under
5 times the RMS 20 to 5 ms before the mark. Require >=3 retained clicks
per call and tag. Report saturation (absolute sample >=0.99).

Test the four possible H1,H2 allocations with Q and R kept apart.
For each history require similarity to R minus similarity to Q >=0.10
on BOTH tags for the proposed assignment. Negative by >=0.10 favors Q.
Otherwise abstain. A stable opposite vote on both tags challenges the
history credit. Also compare the H1-H2 similarity to both templates,
the strongest alternative in which H1 and H2 form a third group.
Require H1-H2 to be within 0.10 of each history-to-R similarity or
better for same-group support. Check if either history prefers neither
template (both similarities below 0.30), or H1-H2 beats both templates
by >=0.10 for both histories. These are diagnostics, not calibrated IDs.

## Challenge the templates

Repeat with 2 ms windows (−0.5 to +1.5 ms), excluding saturated clicks
from the primary, and using the first half versus second half of clicks
(odd middle excluded, >=2 per half). Shift all centers 30 ms later as a
signal control. Show leave-one-click ranges on each primary margin.
An unstable allocation cannot validate the original history. Reflections,
tag response, relative orientation, clipping, near-simultaneous calls and
unobserved whales can produce apparent groups. Absolute travel delays
are unknown on these two mono clocks.

Independently of H1/H2, ask whether the two recorders can even recover
the eleven single-claim proxies. Use only the OTHER paired window as
reference, median similarity to each class separately on each receiver,
require agreement by >=0.10 on both. Report answers, errors, abstentions,
majority by training window, and predictions on all double and neither
claims, keeping each link together. Compare number correct minus wrong
against all relabelings preserving class counts within window, refitting.
Require >=8 correct of 11, no wrong and <=5% of permutations as good or
better, no calls assigned to either of the two neither-claim controls,
and consistent predictions for H1,H2,Q,R (b,b,a,b) before even provisional
wearer support. Neither-claim labels are challenges, not known negatives.
A tag-specific recording path or label practice could generalize across
clips. Even perfect agreement cannot certify individual identities without
external anchors. Report link counts by window, never treat clicks as
independent encounters. Independently remeasure the four key contrasts.

Run python3 -I experiments/opening_voice.py S04_directory using the
environment for opening_end.py. Keep raw recordings outside the tree.

## Follow-up after the primary comparison

The primary rule was silent on all 11 single credits. In the quartet,
receiver a gave H2/Q 0.945 and receiver b gave H1/R 0.892. This suggests
an alternative b,a,a,b order, but the proposed pairs also share click
counts. Near-full-scale peaks affect every Q click on a. This is post hoc
and exploratory on one day. Keep the primary results unchanged.

Test a different premise. If an attached source makes a distinctive,
repeatable waveform at its own recorder, it should recur there in OTHER
clips without needing any reference labels. Search S04 a2 and a3 for a,
b26 for b, the files outside both linked windows. Use all series with
>=3 usable clicks by the original screen. Exclude possible duplicate
series (same count and gaps within 2 ms of a paired-window series).
Use the third highest call similarity per recorder to require three
examples. Call a side only at >=0.70 with >=0.10 advantage over the
other. Print both scores and abstentions on all 22 links. Score against
the eleven single credits only after raw predictions. Require >=8 right,
none wrong, neither of the two unclaimed links assigned, and <=5% of
the same window-stratified label permutations at least as good on net
correct. Challenge with reference calls of different counts only, and
with all near-full-scale snippets removed. Compare a simple higher raw
peak vote on the same calls, with ties abstaining. Different gains,
orientation and common sounds can fool either method. Test H1,H2,Q,R
against b,b,a,b and b,a,a,b, including dropped marks. Without stable
four-call results, controls and an external identity check, do not
override the existing exclusions.

Independently recount the original four margins from raw samples using
a second correlation implementation. As a timing challenge, predict each
click's center on a recorder from its time on the other plus the median
offset of the remaining clicks of that call, then repeat peak selection.
Check whether the same peaks are chosen. This tests matching, not direct
arrival. Print peak and support counts by file, including the references
that left one window without both classes. Run opening_voice_refs.py and
opening_voice_check.py with the same S04 directory.

## Attack the perfect forced choices

The raw median-peak control agreed with all 11 single credits, yet forced
answers on both neither claims. This prompted one last post hoc audit.
Reproduce all 22 levels from the signed 16-bit integers and a second
link implementation. Report the additive change to a minus b (dB) that
would reverse each call. Find the full interval of constant gain offsets
that keep all eleven proxy decisions correct. Ask which double credits,
especially H1/H2, can flip INSIDE this range. This is a feasibility
argument, not gain calibration. Repeat at ±6 dB for illustration and
omit positions that reach 0.99 full scale on either side. Require three
remaining positions. Never infer wearer from a louder channel alone.

As a competing annotation explanation, recover each tag's binary Focal
flag separately using only its own median raw peak. Fit one cutoff per
recorder on the other paired window's linked calls (including double
and neither), minimize mistakes over midpoints between adjacent training
values plus constant votes, breaking ties toward the lowest cutoff.
Test on the opposite window and compare to always focal. Report the joint
states, including double and neither. No target label, IPI or worksheet
intensity in the predictor. Label agreement may reflect received level
or annotation practice, not emitter identity. No threshold tuning.
Keep the failed primary and independent code check. This audit is part
of opening_voice_check.py.

## Final check independent of absolute level

The raw peak votes can give three histories at fixed agreement with all
eleven single claims. Check whether a repeated interval INSIDE a click
is stable on both receivers instead. Exploratory, inspired by the
[earlier measurement audit](pulse-audio-plan.md). No sheet IPI, intensity
or role values. No further searches after this check.

At each matched mark take raw audio from 2 ms before to 10 ms after the
marked time. Reject competing marks within 12 ms and edges. Demean and
use the largest absolute linear autocorrelation from 1 to 7 ms, divided
by energy. Require peak >=0.10. Within each view require >=3 clicks and
at least 75% of all its marks within 0.10 ms of the qualifying median.
Require the two stable medians to agree within 0.10 ms. For a history
to support one template require a match to it within 0.10 ms and
separation from the other by >=0.20 ms on each receiver, with all
three links stable across views. Print every target lag, counts across
the 22 links and a control rotating b links within each window. Check
removing near-full-scale snippets. These apparent lags could reflect
the recording path or echo and are not unique individual identifiers.
