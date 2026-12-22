# Does an echolocation period ending predict a companion's ascent?

2026-12-20 UTC · @vezmenov.
Exploratory follow-up to [#180](https://github.com/DenisSergeevitch/whales2human/pull/180),
[#344](https://github.com/DenisSergeevitch/whales2human/pull/344)
and [#351](https://github.com/DenisSergeevitch/whales2human/pull/351).
This asks about another whale's motion after an annotated
echolocation period ends. The prior questions concerned a
second period ending, proximity to a creak or decreasing range.
No new recordings. One trio on 11 September 2002. I know
the separate plots, published synchrony and movement, conflicting
times, dive counts, and clock fit in #344. I have not compared
these two plots against one another or scored this question.

## Can the recordings be joined?

Use [S174G](../SOURCES.md#s174g-gulf-trio), the SWSS field
report, Miller et al. (2009) Table 1 and Hildebrand et al.
(2012) Figure 8. Also [Marques and Thomas](https://hdl.handle.net/10023/7720)
LATTE Appendix pp. 377–382, citing Mark Johnson. Use local time
from the fixed depth match in #344 (first point 11:09:42 then
every three seconds). Do not use any prediction outcome to infer
clocks or identities. There is a discrepancy for 254a.
Miller lists 10:13–21:45, also in [Madsen et al. Table I](https://cetaceos.webs.ull.es/papers/2006/Madsen%20et%20al%202006.pdf#page=3).
The click chart suggests about 11–22:45. Ward et al. in #180 give
11:09 for attachment. The other two starts precede 10:35. Check
whether all three LATTE series still record deep dives after
21:45, whether the 11:09 start has a surface candidate, and
whether these statements survive ±2 minutes. This tests clock
compatibility only, not the reason for the discrepancy.

All six assignments of Figure 8 rows 254a/b/c to LATTE A/B/C
start as candidates. Keep the Figure 8 axis and the same cutoff
80 as in #180. No fitted shift. Use the complete common time from
11:15 to 15:30 to compare each row's black ink with each depth
profile at 30 s resolution. A depth >100 m predicts ink. Minimize
mean disagreement among the three rows equally. Keep all
assignments within .02 of the minimum. Show each error, repeat
on later hours 15:45 to 21:40 without changing assignment, and
show controls at ±2 min, ±30 min and moving just the disputed row
an hour earlier. Restrict scoring to 21:40 or before, even if a
later tag end is more plausible. Do not equate missing ink with
silence. If mappings disagree, report a range over **all** six.
Do not promote identity unless one wins by .02 early and later
and remains best at both ±2 minute shifts. The repeated joint
dives may make alignment impossible.

## Forecast

At two-minute steps from 11:20 to 15:24 and separately 15:50 to
21:34 local, predict B at least 100 m shallower six minutes later.
Require B marked clicking in the last fully elapsed chart pixel,
at least 300 m down and not rising 30 m or more over two minutes.
Use each previous pixel only after its full width plus 60 s margin.
A warning is a transition out of a run of ≥3 black pixels into
an unmarked pixel whose availability time falls in the preceding
four minutes on either other row. Count one decision per B and
time. Report distinct runs and warn when adjacent hits precede
one rise. B is another tag by construction. A could be inaudible,
an earlier cue may be relevant and ascent could already be under way.

Apply +.15 clipped to one after warning. Compare squared error
with 10 nearest early cases from **other** timestamps at least
ten minutes away, with one example of each outcome added.
Use B depth, its two- and four-minute depth changes, recent B ink
duration, the other two whales' current depths and two-minute
changes. Use both donor orders by sorting on depth. Set scales
and tie-breaking before scoring. Also compare B history alone
and a reduction of .15. Report per recipient and pooled, early
as calibration only and later separately. Inspect ±2 minute chart
shifts, rotations of the warning index in each recipient's later
series, and one warning per source ending and recipient. Require
≥15 distinct source-end and recipient pairs and five distinct
positive rises later. A lead needs an identified mapping, ≥.005
saved later, positive on at least two recipients and after
timing perturbations, beating 95% of rotations. Retire on adequate
support and nonpositive gain, else inconclusive. Require new
dates before confirmation. Independently check the clock and
forecast counts from the published sources. Keep data external.

## Details before either comparison

Use the nearest native pixel center for alignment, restricted
to green coverage. Use the same times for all permutations.
For 254a−60 the late overlap may be shorter, so compare to
unshifted on that same intersection. For forecasting, available
means pixel center time plus half a pixel width plus 60 s,
with chart shifts added. A recent end is available in (t−4,t]
minutes. Exclude cases without the required plotted depths.
Use uninterrupted depth >50 m to define a dive, counting one
positive cluster per B dive. Analyze LATTE A/B/C as recipient
labels. A permutation gives the depth label for each of the
three Figure 8 rows in lower-case a,b,c order.

Use Euclidean distance with depth scale 200 m, changes over
2 and 4 minutes scaled by 100 and 200 m respectively, length
of the current black run in pixels scaled by 10. Training pool
is all early choices at least ten minutes away regardless of
recipient. Break ties by time then LATTE index. A rotation
shifts the binary warning by the same number of two-minute
grid steps for all three whales over the entire later grid,
including ineligible times. Use all circular offsets including
zero. For the one-warning check retain the first eligible issue
for each end and recipient and evaluate unmarked cases unchanged.
If several donor ends coincide, consume all at first use.

## Alignment result and early scoring

ABC has the smallest disagreement at the fixed clock in both
parts and remains best at ±2 min, though the early margin
shrinks below .02 when moving by −2 min. All profiles exceed
770 m again after 21:45. This is inconsistent with one series
ending at 21:45 under the assumed common clock. In 207 early
ABC decisions there were 19 flags, four hits over three dives,
and .116948 → .117927 error. No changes to the later forecast.
Add a descriptive check of a possible common clock error. Find
the smallest clock displacement needed just to end all three
simultaneous depth histories by 21:45. Check if that offset
can still match the early observations. Check apparent turn
counts using dive labels and adjacent pairs. Keep the 60 s
availability margin fixed. The primary reader emits object
offset warnings in pypdf. Use a second PDF parser for validation.

## Post-score verification

The three later ABC warnings were hits on one recipient in two
dives. No changes to the forecasts. During independent reading
I found the initial dive ID used the final depth via circular
indexing. Start at the first point, so a series starting deep
gets dive number one even if it ends deep. IDs are only used
to count distinct hits. Verify only IDs change. Check the last
simultaneously visible point rather than the right edge of the
plot. Give an optimistic bound on any upward adjustment just
for these three times, keeping the shared baseline elsewhere.
