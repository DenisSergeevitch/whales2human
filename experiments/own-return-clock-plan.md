# Did the earlier returner actually take less time?

Exploratory control for [#577](https://github.com/DenisSergeevitch/whales2human/pull/577)
following [@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/577#pullrequestreview-6441758345).
We already know the orders, the earlier-arrival scores (16/17 Norway, 15/17 Dominica at
10 m) and the threshold checks. The two elapsed intervals and the history comparison
below have not been scored here. There is no unused test set or fitting.

## Fixed sample

Use the Norway and native Dominica rows of [this exact revision](https://github.com/weals-theater/whales2human/commit/3d73b971fe6f353071a0b631e02c9fcc6dbecd5a).
Use its pins, baseline and endpoint restrictions, offsets, no reuse and history filters
(S148M, S160W, S06, S19A). No Gulf or minute-resampled Dominica. Report collections separately.
A and B are two tag wearers. Neither caller, listener nor audibility is identified.
This tests the non-acoustic clock behind the feeding comparison, with no new sound labels.

Return u is the first sample at or below 10 m depth after a complete excursion to at
least 100 m. At t = max(uA,uB) require both still sampled shallow. As in #577, score
only two known first crossings to at least 30 m within the next 15 minutes, with both
brackets starting at or after t and their order unambiguous. Keep exclusions visible.
The selected pairs already overlap in shallow time and both must cross. They cannot
estimate an unconditional departure rate.

## Primary diagnostic, retrospective

For each determined pair let E arrive earlier and L later. Report equal arrivals
separately. With h the first sampled crossing, R = h − u is each animal's own interval.
If a head start often suffices, in **at least half** the cases where hE < hL in each
collection, R_E >= R_L. The rival is that the earlier wearer generally takes less time
even on its own clock. Fewer than half in either collection defeats the joint sampled
prediction. Require at least ten earlier wins across three deployment groups per
collection or call the test underpowered. Print ties and all reversals. As a descriptive
control exchange R within pairs holding the arrival gap fixed. Count strict earlier
wins under either assignment. This algebra does not simulate biological trajectories.

Bound timing ambiguity assuming each crossing lies in its previous-to-current sample
bracket and no missed excursions. Arrival order is secure if the gap is at least L's
sampling period. A difference in R is secure at or above the sum of periods in magnitude.
Count unresolved signs against a robust majority. Show each date, delete each group,
repeat at 5 and 20 m, and shift Dominica's B offset by ±1 s at 10 m, rebuilding pairs.
Do not promote a sampled majority to a robust one if any of these checks loses it.
No event-level significance tests on repeated animals.

## Secondary comparison available at t

Use the immediately preceding qualifying individual return on the same deployment,
even if unpaired. Take D as time to its first sampled 30 m before the current return.
Require continuous valid depth from that return through that hit. No skipping back or
15-minute cap on historical durations. Abstain if either D is missing or either
u + D is at or before t. On common ordered pairs score A-first probability
sigmoid(((uB − uA) + (DB − DA)) / 300) in seconds against #577 arrival only (omit
the D term) and swapping the two D values within pair (reverse its sign, no reselection).
Report mean Brier loss and choices, with 0.5 a tie. Check also clipping each projected
time from below at t for all complete histories, including expired projections.
Keep a prior-duration gain only with eight or more eligible orders across three groups
in each archive, at least 0.01 lower loss than both controls in each, and positive gains
after dropping each group. Otherwise retire that rule or label sparse tests inconclusive.
Dominica clocks use whole recordings. These are replay comparisons on known data.
