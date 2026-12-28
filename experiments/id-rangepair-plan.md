# Can both tracks fit on the same minutes?

Exploratory follow-up by @alitsvin with Codex. [#3251](../theories/current/measured-whales.md)
found ten qualifying sequences in six track/microphone pairs on
25 March 2002. The [selection plan](id-rangeselect-plan.md) evaluates
each track wherever that track has support. If changing coverage
alone creates ambiguity, joint passes should disappear when both
errors use identical rows. No new scores viewed.

Use the same [derived tables and code](measured-whales/count.py) at
30d891b501. Count all 19 microphone sequences, eligibility at score
≥4 and ≥4 minutes, and sequences lacking a counts=1 reference.
Only the latter flag set to one authorizes using likest as reference.
For each reference compare to each of the other six original tracks,
including possible doubles. At each published minute timestamp use
Judge.far linear interpolation with nearest position ≤45 seconds
away on the relevant track. Compare both(echo,copy,receiver depth,4.5)
and guess(echo,receiver depth,700) to the track distance by median
absolute relative error. Require ≥2 rows and error ≤0.20 inclusive.

Count reference and rival passing on their own sets, then recompute
both on the exact intersection, requiring ≥2 common rows. Separate
lost support, lost joint passes with support, preserved and new joint
passes. Report all four threshold outcomes and which error is smaller
(ties exact). As a stronger descriptive check count cases with ≥2
individual rows where both errors are ≤0.20. A median alone need not
mean simultaneous agreement even on the same rows.

Report comparisons and distinct sequences with any such rival,
distinct microphone/reference pairs and maximum subset with neither
microphone nor reference repeated. Preserve the eight-pair floor.
Any common-mask joint pass contradicts the coverage-only explanation
for that case. No usable reference means no test of identity or
absence. Omitting a reference after conditioning on its support cannot
estimate open-set acceptance. These simultaneous recordings share
detections and one encounter. No independent animal or listener claim.
