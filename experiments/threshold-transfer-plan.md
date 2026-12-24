# Does the intervening threshold survive its own timing?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

At the third marked click of wearer B, given a fourth, does the
third gap in intervening call A predict the same event at B? First
test exceeding the median of the first three gaps of the previous
wearer call P, then exceeding both earlier gaps in the same call.
We know [T-887](https://github.com/DenisSergeevitch/whales2human/pull/887)
and [T-894](https://github.com/DenisSergeevitch/whales2human/pull/894)
including the position test, 8 and 3 earlier events in 72, and 2
and 0 in 33 May returns. No new scores seen. Shared pacing could
predict B without a special effect of crossing a cutoff.

Keep T-887 consecutive P,A,B, roles, same-wearer requirement, selected
tag, quality and competing credit vetoes, disputed sheets, 30 s start
limits, P ending before A and two-case date floor. Compare the original
50 ms A-end to B-start gate with a new 50 ms A4 to B3 gate. The
second includes calls still under way but uses only the opening of A.
Disclose how many cases and events are added, and score the additions
separately. No assumption of receipt or identity for A.

Use natural logs of P's three gaps, duration and count, A's first
two gaps, B's first two, P to A and A to B start differences and
the median of P's first three intervals. Include log ratios of B's
two gaps to the relevant B threshold and flags for exceeding it.
Compare this history to adding A's event. For the deciding comparison
add log third A gap and signed log ratio to A's threshold to history,
then add A's event. This tests whether a sharp cutoff helps beyond
smooth timing. Also compare training prevalence and a placebo moving
A's third gap through every other test row on that date, recomputing
the two new continuous features and flag using each recipient row's
threshold. Average placebo losses.

Ridge 10 with training population scaling, free intercept and clipped
Brier loss. Hold out whole S19A dates. Fit on earlier dates only
for the two S04 May tests. Equal date weights. Repeat without
reusing any row, keeping earliest returns first. Check eligibility,
outcomes and fits independently. Report omissions, misses, all date
scores and 9,999 resamples of scored dates, seed 43887.

Expect a positive flag coefficient and lower error. For each gate,
require 30 cases across five dates and eight of each class on earlier
data. Retire the incremental threshold prediction for nonpositive
mean slope or missing any control on a supported panel (require five
changeable flags for placebo). To advance require ≥1% gains over
all controls, positive omissions and lower 95% bounds, positive
disjoint and May gains and at least two events and two nonevents
per May date. Otherwise open. A failed increment beyond continuous
timing does not rule out useful timing. No new independent encounter.
