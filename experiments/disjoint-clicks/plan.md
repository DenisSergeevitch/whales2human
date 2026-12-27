# Can the same three pulse levels be recovered click by click?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory audit

Closest result [#3290](https://github.com/DenisSergeevitch/whales2human/pull/3290)
found six incompatible triples of series in the second conversation, all
using 2184/2471. On the same two recordings of 31 March 2015 we ask
whether **distinct** clicks give three ordered levels on both tags repeatedly,
or whether the medians borrow support from different clicks. We also
examine the competing two-source reading of the two short passages in
[#3264](https://github.com/DenisSergeevitch/whales2human/pull/3264).

All observations are spent. Before this plan we knew the parent results.
Exploratory agents looked at lags, individual agreement, threshold sweeps,
comparisons of pairs and splits into halves. A 0.10 ms click agreement
screen keeps all five target clicks but leaves only two and one in two
comparison series. One extra tick can change a median-based answer.
Lags appear to separate alternating calls in the second quartet. One
all-five-click triple kept its median contrasts in both halves for 616
of 1000 splits. Those are post hoc. The new joint test below is a sensitivity
analysis, with no new date, biological replication, forecast, listener or
stage claim. We cannot identify emitters from labels, assume tags stayed
attached or rule out echoes. No holdout, training or interpretation of silence.

## Reconstruct

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag et al.
using Dominica Sperm Whale Project recordings) and @lemonleks'
[#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
links at 986269cf39559b823b2d07670f07982158bcd7b7. See the
[parent inputs](https://github.com/weals-theater/whales2human/blob/e961bf30664cc82669030edb0c6ca6b5d55dd973/experiments/four-sources/README.md).
Line 1 is the header. Use just sw090a/b, oriented a then b.
Keep S19A links whose endpoints each occur once in that tag-pair list.
Group endpoints by Tag, REC and Bout matching lines 2092/2377 and
2173/2460 respectively. Quartets are those lines through +3 on both.
Skip unmatched series. Use TsTo seconds plus successive positive ICIs,
through nClicks or before the first missing or invalid gap. Match clicks
whose elapsed times since their own series start differ by at most 1 ms.
Require uniqueness both ways before rejecting either member within 1 ms
inclusive of any other series on its recorder (whole deployment).
No correction for absolute clock offset. Within each series retain order.

Replicate #3290. Use finite IPIs in ms above 2.72 excluding 65535,
round half up to nearest 1/120 ms tick. Require three values for a median
per side separately. Two series must differ in group if their medians
differ by >12 ticks in the same direction on both tags, or the intervals
from first to last aligned, collision-free click overlap for positive
duration on both tags. Missing medians give no spacing constraint.
Report whether a two-coloring exists (also with the original four positions
fixed to each possible two-group pattern with first position A). List all
triangles. Freeze time overlaps for all IPI variants. A time constraint
assumes correct segmentation and distinct overlapping series.

## Joint test before computing path counts

Keep a click if both IPIs pass and the two readings differ by at most
12 ticks, moving #3290's 0.10 ms agreement check from median to click.
Also run without that agreement gate (still require both readings)
and at 13 ticks for the known one-tick sensitivity. Repeat the median
check above on the same retained pairs. Also print two-color feasibility
at integer limits 0 through 24 to expose nonmonotonicity.

Primary question: is **any** of #3290's six triples supported by three
disjoint ordered comparisons at the 12-tick gate, and does it also pass
without the gate? Three is #3290's minimum click count, not a biological
cutoff. For every ordering X, Y, Z of three distinct series choose one click
pair from each such that Y exceeds X and Z exceeds Y by strictly more than
12 ticks on **each** tag. Repeat with the same series in the same roles,
moving strictly forward in each list. Maximize the number of repetitions,
capped at three. This allows skipping unhelpful clicks and assumes no
one-to-one relation of positions across series. The ordering only prevents
reuse and reversal. Also report the maximum with 2184 as middle, and
how many triples in each bout pass with or without requiring 2184.
Do not promote a new triple found in this search to confirmation.
Separate insufficient eligible clicks (<3 in any series)
from eligible triples lacking the pattern. Show failing cases. A pass
would support repeated separation of the observations, not distinct whales.
If the primary answer is no, retire a robust three-level reading under
this test. No rescue by changing limits.

Control for spurious separation within one series: count series where
three different clicks in any order give even one such low/mid/high
comparison (assume correct attribution of the series). As a reference for
two levels, use the analogous two-series ordered test in either direction,
reporting repeated contrasts for overlapping pairs vs all other pairs,
including eligible denominators. These are dependent comparisons, not
labeled positives or independent trials. Report discrete sensitivity, no
p-values. Check the main counts by a separate implementation.

## Local timing, descriptive only

For each original quartet, using matched clicks before IPI filtering,
take lag = t_b minus t_a in ms. For each of the three ways to divide four
series into two pairs compute min lag of one pair minus max lag of the
other across **all** their clicks, taking the better orientation. A positive
gap separates two bands locally. Abstain if any series is empty.
As a local comparison count positive separations for each pairing in all
other runs of four consecutive linked series in the same bout, ordered by
first start on a, requiring consecutive source lines in both lists and
no target quartet member. Repeat after changing only the collision
radius to 10 ms. These clips were selected previously. No absolute
lag, constant drift, path or wearer interpretation. See
[#3277](https://github.com/DenisSergeevitch/whales2human/pull/3277).
Report disagreements. A third whale would need independent localization
of the candidate and both references, including direct-path checks.
