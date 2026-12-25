# T02 · Does a late entrance delay the next click?

@ignatnikitenko with Codex. Exploratory extension of [T-11](../theories/failed/overlap.md)
and [T02](../theories/current/shared-rhythm.md). Reviewed prior reports including
W03, #491, #328, #1186, open PRs including #1253, S01 header, roles and first
row. No new encounters or reservations. No fitting. Use only Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues) development views in date order
2014-04-16/24/29 and 2015-03-02/19/26/31 (106a 114b 119a 061b 078a 085a 090a).
Bind all other views, S06 and S19A to their dates and omit them, partial dates
and spent later dates. No claim about individual whales or causal order.

Within REC at B's second marked click, take a unique other positive role A
starting strictly inside B's first gap (positive B role required). A late
entrance might leave less preparation time. Forecast B's third click after
its first gap repeated plus 5 ms for second-half entry, minus 5 ms for first
(tie early). Compare with repeating that gap alone in these same overlaps.
Report missing third marks by half separately. Shared tempo and more room for
entries in long gaps could mimic adjustment. Rotate early/late signs forward
one case cyclically within REC in B onset order, preserving B and context.
Also omit entries within 5 ms of either endpoint or midpoint for ambiguity.
Check whether halves already differ in B's first gap.

Run python3 -I experiments/entry_half.py ../s01.csv after digest check.
Print source lines and errors for all cases. Require 30 continuations across
four dates else inconclusive. Require ≥1 ms equal-date absolute error reduction,
beating rotation, positive gain dropping any date and after ambiguity removal.
Otherwise retire this correction. Independently recount by scanning A starts.
