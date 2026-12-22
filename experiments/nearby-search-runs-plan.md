# Do the 452 matches actually bracket the disputed dive?

Exploratory measurement check after [#892](https://github.com/DenisSergeevitch/whales2human/pull/892).
We know the orders and [@lazarevtill's #429](https://github.com/DenisSergeevitch/whales2human/pull/429)
whole-day offsets and count, the pressure comparisons in [#488](https://github.com/DenisSergeevitch/whales2human/pull/488)
and the Norway deletion result in [#507](https://github.com/DenisSergeevitch/whales2human/pull/507).
We have not scored where those matches occur relative to this crossing.

## Primary question

At the 091a/b returns 141498 and 124069 on 1 April 2015, the first 30 m
samples fall at 15050.6 and 13050.0 s on their own clocks. The order can
flip between coda and search-click alignments. Are there at least two
separate stretches of matching search clicks on **each** side within one
hour of both crossings, all supporting the search-click alignment? The rival
is many overlapping windows from a different portion of the deployment.
Two per side lets one stretch be lost without losing the bracket.

This is retrospective at the end of the recordings. No behavioral forecast,
caller, recipient or acoustic transmission is assigned. No fitting or independent
holdout. The pressure event is fixed from #892. Recheck both hits in S06 v2 at
10 Hz from those shallow returns. Use the S429C table of Marques et al.
(SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2)
and the [#429 procedure at 8e939249](https://github.com/DenisSergeevitch/whales2human/blob/8e939249123f0511d1205b98a77322cfd96ae367/experiments/next_click_after.py#L20-L43).
The [#892 script](https://github.com/weals-theater/whales2human/blob/fa28146d975965c033ece2f5b319bd3cabb548d9/experiments/own_return_clock.py)
and its pinned manifest identify the pressure files.

## Checks fixed before tabulation

- Sort unique times on each tag. Keep nine consecutive clicks with each gap
  strictly between 0.2 and 3 s and population SD above 4 ms. Match each A
  window to the B window with smallest maximum gap discrepancy below 4 ms.
  Reproduce #429's largest half-open 4 s lag band, using the earliest start
  on ties. Report how many windows share clicks and how many stretches
  remain. Link windows transitively if their closed time spans overlap or
  come within 60 s on **either** recorder. Also report overlap alone.
- Compare the known 2011.470 s A-minus-B alignment with 2000.202 s and
  120 decoys at ±30, ±60, …, ±1800 s around 2011.470. For each keep all
  run starts within ±2 s inclusive of that alignment. Use identical windows
  and grouping. Count a stretch for a side if it contains a complete window
  on that side and within 3600 s on both tags. Do not credit a stretch
  reaching across the crossing on either tag on either side. Report nearest
  lag support and gaps even if the hour fails.
- Require two such stretches before and two after on the search clock,
  strictly beating the coda clock and **every** decoy on the smaller count
  of the two sides. Each qualifying search window must still give A first
  (A minus B ≥2000.700 s) after subtracting 1 s combined timing error plus
  50 ppm times the larger absolute distance of either start to its crossing.
  These are stress assumptions, not known bounds on propagation or clock
  drift. Report spare margin when available. Failure on coverage retires
  the local support prediction and leaves the true order open.
- Repeat the coverage comparison with recorder roles reversed, with 20 and
  120 s linking and with half-hour and two-hour windows, keeping the original
  test primary. Summarize the whole-day band and its concentration on 090
  and 119 as checks where #429 reported close clock agreement. Use one
  deployment per date, never treat overlapping runs as independent timing
  measurements. No new physical claim from the control dates or sensitivities.

## Clarification before the primary implementation ran

A separate verifier caught a missing preprocessing detail in my prose. The
[entry point](https://github.com/DenisSergeevitch/whales2human/blob/8e939249123f0511d1205b98a77322cfd96ae367/experiments/next_click_after.py)
also applies usual() before making windows. To reproduce the 452 keep that
step for the #429 comparison. From the original sorted unique times remove
both endpoints of every gap ≤0.2 s in one pass. Also run the literal version
on unfiltered unique times. Preserve both sets of results. The two-per-side
criterion, lags, controls and pressure event are unchanged. No local scores
were available to the primary analyst at clarification.
