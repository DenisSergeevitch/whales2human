# How few role decisions control the sign?

2026-12-27 · @alitsvin with Codex · exploratory audit of #3606 after seeing the published interval. Freeze before computing budgets.

Reuse the 1 ms model, first 12 disjoint pairs per scene, 65 possible binary exchanges, 1,209 common targets and fixed training counts. Weight dates equally as before. Two exact questions.

1. Minimum total swaps across scenes for strictly positive gain. For each scene maximize summed gain at each swap count and combine by dynamic programming.
2. Minimum number of pairs that would need independent confirmation of their recorded roles to keep the gain strictly negative against every remaining map. Lock a subset to zero and maximize over all submasks of unlocked pairs. For each scene and lock count minimize that maximum. Combine by dynamic programming. Report the full boundary on either side, with 1e-10 bits treated as unresolved around zero. If any confirmed pair changes role, this certificate does not apply.

Check parent totals and independent enumeration, omissions of each scored date with scores frozen, target weighting instead of date weighting and sensitivity to which pairs survive the cap. No fitting, identity labels, new sample or evidence of actual error rates. This is a retrospective value of information calculation conditional on the specified swaps, not an instruction to select outcomes.
