# Implementation notes before scoring

2026-12-26. The frozen plan keeps the magnitude of each signed cue fixed during the matched rotation. An exactly zero shape has no sign to rotate, so it stays fixed and takes no slot in the rotation. Mixed-sign coverage requires both positive and negative shapes. A 1e-12 gain tolerance treats floating-point ties at the observed statistic as ties in the upper tail.

The same pair is scored only once per panel. The alternate-tag panel is descriptive and its recordings can overlap the primary panel. The private replay lists source locators, exclusions and individual predictions for the primary, wider and timing-check comparisons.

2026-12-26. The first run stopped during case export because the permutation count was a NumPy integer. Convert the comparison to a Python integer before accumulating; the scores and comparison are unchanged.

2026-12-26. The case export also needed native Python integers for the per-case win, tie and loss counts. The final rerun exported successfully without changes to the registered comparison.
