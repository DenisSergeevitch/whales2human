# Does a smooth channel change preserve a catalogue decision?

Reuse #1544's 50 adult 1+1+3 clips on three shared 2005 dates from
S01/S07. If the high cepstral score depends on the observation channel,
changing that channel alone may reverse held decisions. Compare against
#1414 autocorrelation on the same calls. This is a sensitivity audit
after inspecting both studies, not new independent evidence.

Train as in #1544 on unchanged other dates. At clip end keep original
anchors, rhythm and labels. Apply x[t] + c x[t-1] to held audio only,
with c = +1/3 and -1/3 (opposite 6.02 dB endpoint slopes). Use .5x gain
as an invariance check. Recompute aligned features from the same
441-sample windows with one preceding sample from the clip. Require
zero gain flips, at most 5% changed cepstrum choices per slope, at
most five percentage points loss of balanced accuracy and a positive
advantage over autocorrelation per slope. Report flips by date and ID,
wins and losses, and repeat excluding both sides of #1544 exact overlaps.
As a separate stress test add a half-amplitude copy delayed 44 samples
(about 1 ms). No channel parameter is estimated from these recordings.
No claim of a physical propagation model or independently known identity.
