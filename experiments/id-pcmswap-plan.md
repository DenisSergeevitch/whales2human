# Does an anonymous two-by-two assignment retain a cross-date interaction?

Exploratory @alitsvin / Codex. #1754 compared one query to labelled
galleries. Blindwithin assigned two bundles using frozen named-class
posteriors on one day. pcmalignment found weak within-day gains for
#2503. Here neither day supplies training rows. Both sides supply
individual anonymous clips. Additive query and reference terms
cancel in the assignment sum. No identification, rejection,
behavioral forecast or emitter claim.

Use #1754's 231 S07 crops joined to S01, #2141 components and #2144
local anchor samples. Enumerate the nine 2005 dates in [pcmnext](id-pcmnext-plan.md).
Before scoring, counts show eight distinct A<B date pairs with two
or more shared names. Only February 3 to 7 and February 3 to 17
permit the #2221 pre-A verifier. Use this chronology first and
separately hold both dates out while training on every other date
(including future days) as an explicitly retrospective extension.
Require both cross-day classes. Same #2221 verifier, weights and
fit constants as pcmnext. Dates A and B never enter scaling or
training. Use labels on those dates only to construct and evaluate
diagnostic quartets. The same names may occur on training dates.

For each unordered shared name pair i,j take all choices of one clip
of each name per day with distinct original components within each
day. Uniformly weight ordered pairs of eligible components (i then j)
within each day and then uniformly draw clips of the respective name
within each component. Score the two correct cross-day logit links
minus the two crossed links. Positive wins, negative loses, absolute
contrast <=1e-10 half credit. Baseline uses negative absolute
difference in duration (last minus first anchor, integer samples).
No cutoffs learned. Record ties and mean credit for one random draw
per cell. Average date pairs within each name pair then names equally.
Also average names within each date pair then date pairs equally.

Repeat excluding mixed original components from A and B, refits
unchanged. Report unavailable cells. Recompute totals excluding
each evaluation date or each name pair, keeping all other fits fixed.
Require above-half credit and advantage over duration under both
averages and after every supported omission and mixed exclusion for
descriptive robustness. Flag loss of any pair or date support and
shared days. No p-values from reused draws.
