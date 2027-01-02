# Can arbitrary row assignments rescue a reply?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Additional exploratory calculation for [#4242](https://github.com/DenisSergeevitch/whales2human/pull/4242).**
From the [first plan](plan.md) we have seen 47 directional vetoes
among 158 strict common-order cases with direct fits. Of these 33
also met the criterion allowing reflected paths, 45 survived a
range of speeds and four survived all receiver deletions under
the original assumptions. These counts preceded this follow-up.
No tests below have been scored. Keep the original result. No new
recordings or claims about a recipient.

## Why reassign?

[#68](../../theories/failed/s09-arrival-order.md) and
[#1462](../../theories/failed/s09-travel-bound.md) depend on which
pulse is which. At a receiver with two picks, one emission could
also have supplied both the direct and surface paths, hiding the
other emission completely. [#4006](https://github.com/DenisSergeevitch/whales2human/pull/4006)
and [#4103](https://github.com/DenisSergeevitch/whales2human/pull/4103)
allow missed paths for a single moving source. Here there may be
**two distinct sources**. The constraint is whether a signal
emitted at one point could have reached the other point before
its emission. That can fail even without a speed restriction on
how far apart the two sources can be.

## Rules and predictions

Use the first plan's inputs, split, sample, positions, uncertainty
construction and 32-bin test, including all 336 pairs. Keep the
original direct-fit screen as evidence that the broader model admits
a two-emission configuration at the baseline speed. Do not select
particular individual events. For the main follow-up only require
a common pair of emissions generating the observed eight marks.
Let either pulse be first. Permit any association at each receiver,
one direct and one surface path per pulse, any of these paths
missing. Require distinct observed arrivals, no extra pulses, bottom
paths, duplicate marks or false records. Treat two observations of
one pulse alone as a competing alternative.

**A sufficient exclusion under arbitrary assignment.** For each
receiver compute the smallest possible c times the absolute
observed lag, rounded down to mm. Keep only receivers where that
value exceeds twice the nominal depth plus twice the full per-mark
allowance W. Prove that if the observations are explained by a
response, these receivers must have two different emissions and
the earlier mark must come from the initiating pulse. Forget
all other stations. With at least two such stations, sort the
two times locally, then rerun the first plan's causal test on
the sorted arrivals with the surface relaxation. An incompatible
single pulse under this forced sorting or an excluded forward
direction rejects a response in this class. Separate the two reasons.
Other cases stay unresolved. This screen need not be sharp.

Apply this calculation at the original 1469.1 m/s, 2 m and 1 ms
and **jointly** across [1450,1500] m/s, 5 m and 3 ms, keeping
1 µs clock allowance in each. I predict at least one of the
original 47 is excluded with the joint allowances, with no row
associations assumed. Zero defeats this prediction. Also count
exclusions with any single receiver discarded under both versions.
This allows one arbitrary bad station only when the three
remaining stations satisfy every assumption. Report date and
unordered track-pair concentration and counts after removing one
date. Require direct fits for headline counts, and report earlier
order and direction rejections separately. Do not interpret a
failed veto as proof of feasibility.

**An attainable association counterexample.** Among all baseline
pairs with opposite strict observed local orders and a verified
two-location direct fit, test if the local times instead sorted
earlier to earlier, later to later admit a causal pair of direct
emissions. Here strict opposite orders require both a positive
lower lag and a negative upper lag on different stations under
the direct error intervals. For this test use all four stations,
the original speed and direct paths, exchanging sampled station
positions together with the times. Enumerate the first plan's
T-4006 direct proposals separately for each sorted row, in the same
order and with the same numerical bounds as the first plan.
Use any verified pair at separation strictly above 10 m/s times
the absolute emission delay and at most c times the nonnegative
emission delay. I predict at least one such pair. No hit defeats
this search prediction only. Record no individual association or
coordinates. Check independently by integer squared ranges.

Check the sorting test on artificial mixtures with arbitrary
per-station row swaps, reflected marks and missing direct paths
including two marks from the same pulse. Include exact equality
of emission delay and travel time and an explicit reversal
caused solely by misassociation. Do not claim that a real station
made this error.
