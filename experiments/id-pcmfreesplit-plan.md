# Does an anonymous quartet decision repeat across disjoint clicks?

Exploratory @alitsvin / Codex after pcmfree 20798006e and
pcmfreebackground 122889ec8. #1399 compared agreement of two
supervised odd/even name predictions. Splitagreement and bandagreement
tested track partitions. Here compare two unfitted **assignments of
the same four clips** against independence conditional on both
decision frequencies in that exact date and name pair.

Reproduce [pcmfree's strict quartet design](id-pcmfree-plan.md)
and [raw profile extraction](id-pcmfreecontrol-plan.md).
Primary all chosen #2144 marks. Separately use exactly the paired
marks from pcmfreebackground, at least four per clip. Sort retained
marks within clip and split one-based odd versus even positions.
Require at least two marks on both sides and no shared samples between
441-sample cuts across halves. Clip 342 has a 2-sample overlap and
is outside the strict quartet support. Rebuild mean autocorrelation
curves, bin maxima and centered cosine separately for each half and
the whole list. Keep only the same valid type and original mark count
across all four clips, conditioning original #2141 component and clip
weights as before, with and without mixed components. Reproduce
whole-list credits before interpreting halves.

Within each A,B and name pair, order both days by the two supplied
labels. Correct assignment is +1, crossed −1, absolute contrast
<=1e-10 is a tie. Issue only on matching nonzero signs. Compare
weighted agreement to P(odd+)P(even+) + P(odd−)P(even−) within cell.
Record both signs, ties, agreement, expected agreement, excess,
issued correct and wrong mass, withheld mass and conditional precision.
As a coverage control, take the same probability mass by highest
absolute whole-list contrast within each cell, proportional at
cutoff ties and half-credit for unresolved whole-list ties.

Average cell masses by equal date pairs and equal name pairs as in
pcmfree. Divide average hits by average issued mass for precision.
Omit each date and each name pair. Require positive excess and
better precision than matched volume under both weightings and all
supported omissions and mixed exclusions for descriptive robustness.
Same acoustic conditions, overlapping draws and few dates preclude
independent inference, verified source or behavior claims.
