# T-746 · Which missing feeding marks changed the ranking?

@TeaOwl with Codex · 26 December 2026 · exploratory correction to
[#746](https://github.com/DenisSergeevitch/whales2human/pull/746).
We already know the [audit by @sergey-nechaev](buzz-marks/README.md)
reports 47.9% filled and 50.6% dropped, with matching ceilings of
51.7% and 51.9%. Our 43.01% upper limit needs correction. No fresh
animal or outcome. The new question is whether changing A's cue
or changing the matching variable on B accounts for the difference.

Keep the [original plan](buzz-recency-746-plan.md) in full, including
the forecast at B's minute boundary, 60 s outcome, phases, match order,
controls, four deployment groups and failure rule. Use S160W and
S164F as before, no model fitting. Neither a wearer mark nor a depth
change establishes that B heard A. Shared prey and dive phase can
explain a ranking. Use [S300F](../SOURCES.md#s300f-norwegian-depth-plots)
Appendix B, the pinned [#2964 reader](buzz-marks/plots.py) and its
[alignment rules](buzz-marks/plan.md). Fit pages against the 2019
table only, since no other year enters T-746. Require exactly 140
lost flags on 244a and 117 on 255b and 220 baseline flags combined
as in the audit, or investigate before scoring. Require one-to-one
ordering of table times with the original scorer. These are
retrospective corrections to annotation, without retuning clocks.

Run the unaltered scorer on the original, on flags restored in
memory where a covered minute shows a plotted start but the table
has zero, and on original flags with baseline false throughout
dives with ≥5 lost flags. Use the reader's 15 m dive rule. Change
only 244a and 255b. For each direction break down original, filled
and dropped match sets by recipient row pair. Count retained, lost
and added pairs and wins. The 244a and 255b tags occur in different
groups, so in each affected direction only one role changes. Split
the change in equal-group score into A-only and B-only substitutions
(fill A flags alone or B flags alone and recompute group denominators).
Expect larger absolute change when A changes. A tie or larger B change
defeats this expectation. Report any interaction from denominator changes.
No selection of repairs by performance.

For each direction maximize pair count then minimize and maximize
wins over those matchings as in #746. Pool directions before equal
group averaging. Independently check all greedy matches with decimal
times and all bounds with minimum-cost flow. Run plots.py read as
in #2964 then python -I experiments/recency_repair.py S160W PAGES.npz --rows.
Keep inputs and derived page arrays outside the repository.
