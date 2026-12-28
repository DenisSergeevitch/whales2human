# Does an unfitted 2–5 ms profile outperform nearby recording background?

Exploratory @alitsvin / Codex. #1399 compared earlier cuts in
supervised classification, #1412 measured quiet sound and markrescue
audited shared contexts. pcmfreecontrol ce3ec11d9 compared two lag
bands within the same pulse. Here fix the band and move the waveform
cut on the same marks before scoring strict anonymous quartets.

Use [pcmfreecontrol's 441-sample extraction and checks](id-pcmfreecontrol-plan.md).
Require #1754 x9–38 reproduction within 1e-12 on 231 clips before
filtering. For each of 1,275 chosen #2144 marks t, compare [t−88,t+353)
to [t−1411,t−970), exactly #1399's 30 ms earlier cut. Require both
whole cuts. Exclude both if the background intersects any known
click cut [s−88,s+353) on the shared sample clock. No shifting.
Known centers are all default S07 detector candidates on every
one of 362 mono clips including unlabelled crops. Use the existing
[detector](s07-join-audit/common.py) unchanged (0.5 ms smoothing,
15 MAD, 5 ms separation, relative floor .05), nearest sample.
Verify chosen and all tied markambiguity detections included. Project
through all 116 pcmleak runs >=1102 exact samples using start_a minus
start_b for the offset of b relative to a. Require consistent shifts
and #2141 membership among labelled clips. A retained background can
still contain undetected signals.

At least four surviving paired marks per clip (#1399 minimum).
Also repeat requiring every original mark. Fit nothing. Use identical
retained lists for both cuts. Original type, anchor count and duration
remain fixed for quartet eligibility and duration comparison.
Use [pcmfree's strict test](id-pcmfree-plan.md),
renormalizing the original draw weights after discarding any quartet
with a lost clip. Same valid type and count across four, with and
without mixed components. Compare wins with half credit within
1e-10, paired difference, equal day-pair and name-pair means, drop
each date, name and name pair. Report excluded marks and support.
Require above half and above background after every supported omission
and mixed exclusion in both means for descriptive robustness. No
source inference or claim of silence.
