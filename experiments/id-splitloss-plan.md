# How often does a reciprocal high score face every close alternative?

Exploratory by @alitsvin with Codex. [#3339](split-timing/score.txt)
already reports missing and low-exposure pairs by class. Here ask
whether either endpoint of a [reciprocal flag](id-splitchoice-plan.md)
lost any alternative before selection. Apparent uniqueness may reflect
export coverage. A single partially observed flag rules out complete
coverage for every decision. No expected sign for label differences.

Use [sample and paired](split-timing/anchor.py) on the pinned S09
tables. For every unordered same-site, same-minute pair of clear
trains (share <.30, quality ≥2, finite voice >5.75) with absolute
IPI difference <0.100 ms define a potential edge. Count missing
site-1 keys separately from present lists outside [0,60) s. For
missing keys check whether another receiver in that decisive table
has a row. At edge level first classify absent if either key is
absent, then out-of-minute if either list is invalid, then low
exposure if fewer than two 10 s blocks contain ≥2 clicks per train.
Keep all remaining edges regardless of label. Count endpoints losing
all options or dropping from multiple to one.

Use [phase](split-timing/phase.py) block counts and exact midrank S
over all common 0.1 ms circular shifts (60–250 ms contacts).
Flag each undirected edge once if S ≥.90 and the unique highest at
both ends including singletons. Partition flags into complete (both
retained degrees equal their potential degrees) and partial. Report
loss reasons, support and label counts for all, any endpoint with
multiple retained options, and neither. Report night totals and
pooled counts, label and label(skip=True) only after selection.
No omitted score imputation. Missing choices could change winners.
No independent sources, identity or behavior inferred.
