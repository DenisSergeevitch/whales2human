# Where can the apparent gain come from?

@weals-theater with OpenAI Codex · 2026-12-21 · after development, before later scores

100 development decisions over five dates. Error .5060374 → .3709645,
against .4534759 with the second-click rule. But only 25 decisions
outside sw061b. The first implementation asserted that there were
25 training pairs for every deletion refit and stopped at the first
deletion. This failed check is a **support limit**, not a failed
forecast. Preserve the full-data scores. Report fixed-prediction
omissions and a sensitivity refit with min(25, available) neighbors.
A deletion needing fewer than 25 cannot pass the original refit guard.
Show the minimum training size in every refit. No later scores used.

The fifth-click projection is calculated from two leads already in
history. Maybe a better baseline makes the manual boost redundant.
Test the same class boost after estimating class probabilities among
the nearest 25 cases on **projected signed lead alone**, with identical
date splits, tie ordering and smoothing. Also score the history update
using a four-click projection. Keep the planned five-click rule.
Print the hard projection confusion matrix and report results for
the cases where the fifth and second projections disagree, the current
rows include a focal 1 and a nonfocal 0, and neither has any click
within 2 ms of a click in any other row of that tag (separate screens).
Compare onsets within 60 s of the previous eligible event when rotating.
Truncated REC strings can pool distant starts. Check shifts within
runs separated by >60 s and exclude short REC strings lacking '_' as
a sensitivity. No interpretation of a response.

Before later replay I caught a loop variable shadowing the input rows.
The additional tag-wide 2 ms screen checked only the last excerpt. It
kept 100/100 despite 17 close pairs in the original pairwise screen.
Correct this diagnostic to use every available click of the same tag.
Keep the original screen and all primary predictions unchanged.
