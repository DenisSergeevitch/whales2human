# Can the individual clicks still allow opposite travel budgets?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Additional exploratory calculation for T-4247.** Preserve the
[first plan](plan.md), sample,
lag formula, point catalogue, classifications and exploratory
status. The summaries aggregate up to seven previous clicks per
track, with three medians that need not come from the same
click. An important alternative is that one of two representative
source positions fails as soon as the individual clicks and
receiver motion are used.

Before this extension we found travel times on both sides
of 4 s at the 2.5 ms summary tolerance in 51 of 140 accepted
windows. Eleven were certified under that model. We selected 47
of those 51 together by the fixed-A conflict rule.
These results used only the summary medians and the T positions.
No new history tests have been scored. I predict at least one of
the original 51 still admits both travel choices using all these
individual marks at τ = 1 ms. Missing coverage cannot support
this prediction. Failure to find a pair defeats the search
forecast, leaving open other trajectories or unsearched positions.

## Question

For a fixed source representing a track, can *every* one of
the last six or seven complete rows used by the summary be
explained by an independent emission at that same point?
Require the same A for both timing scenarios and a choice of two
B positions on opposite sides of the 4 s rule. The two locations
of B belong to alternative histories, never to the same history.
We ask if the measured delays alone select one travel class
under this stronger model. No claim about slower movement, the
endpoints of the actual outcome window or physiological reaction.

## Positions

Reuse the [seven authenticated navigation arrays](https://github.com/weals-theater/whales2human/blob/12cca36d94ad3367bfb18b49af15e724fda3eb35/experiments/arrival-order/plan.md#fixed-sample-and-inputs)
used by [T-4242](https://github.com/DenisSergeevitch/whales2human/pull/4242).
For each window verify availability first and report missing files
separately. Use only these seven pinned arrays. An otherwise
eligible file absent from this set is out of scope.
Check the arrays against all relevant T-1469 buoy
snapshots at T. Never transfer geometry to another file. For
each receiver on each qualified click sample the local position
at the segment start plus nearest integer second to t_rel_s plus
tau_ms/1000 on that receiver, ties even. Preserve all three
coordinates as the shortest round-trip decimal strings of the
float64 values. The uncertainty from sampling and receiver motion
between these instants and true arrival is not calibrated.
Use these points as a hypothetical local geometry. The summary
test still uses the buoy positions at T. No exported coordinates,
field timestamps, individual cases or signal examples.

## Additional witness requirement

From the same catalogue of points with median delay norm error
≤ 2.5 ms, filter each proposed location X by the full history.
For a click j let t_ji be the observed arrival at station i from
the same time formula. Let

    U_ji = c t_ji − |X − P_ji|.

For direct paths and an unknown emission time s_j, each U_ji
should equal c s_j up to tolerance c times τ, where c = 1,469.1 m/s.
Use τ = 1 ms per receiver and repeat at 0.5 and 3 ms. Include a
location only if each intersection of the four emission-time
intervals has nonempty interior and the intervals admit strictly
increasing emission times in reference order. For integer interval
checks floor distances at 10⁻¹⁸ m, add one unit to enclose the
upper end and use the inner intervals for certification.
A prefix maximum of lower endpoints strictly below each current
upper endpoint suffices. Choose the latest prefix lower bound plus
j times a common positive increment, numbering clicks from one.
Set the increment
to the smallest slack after taking prefix maxima divided by one
more than the number of clicks. Prove the claim and verify constructed
choices for each successful timing comparison.

Reapply the first plan's A choice and two-sided B test to the
filtered catalogues. Keep this result separate from the primary
count. Missing examples are not evidence of impossibility.
Report counts of the original 51 retained, number of eligible
and ambiguous windows at each tolerance,
dates, concentration, deletion ranges and simultaneous choices
at each T. Repeat on the accepted subset with both solver estimates
within 0.01 s and below or equal to 3.5 s. Consider whether any
examples remain with L ≤ 3.5 and L > 4.5 in the 1 ms histories.

Test fixed artificial histories, a height- or position-dependent
mismatch on one receiver and an inconsistent emission order.
The data do not establish that the same animal or species
generated a track, that a stationary model is true, or that
the representative signal at T was ever emitted.
