# Did the association already exist?

The [primary plan](missed-beat-plan.md) stays fixed. On development,
B missed on 27/63 alerts and 33/218 quiet forecasts. The equal-date
gain .001716 fell below .005, turned negative without sw061b and
lost to reallocating alerts within date. Removing all disputed sets
left .006853 saved but also removed one date. Before scoring later
dates, run these diagnostics.

- Pair each scored B interval with its predecessor. Using the same
  75–125% rule, did B's prior interval already miss before A started?
  Within dates with both alert states, compare alert minus quiet miss
  rates before and after. Report their difference, averaging dates
  equally. The prior interval sets the decision clock and truncation.
  This backward check has different selection pressure from the target.
- Repeat dropping each development date from **training too**, then
  refit excluding all disputed sets from training and testing. Finally
  audit the intersection of clean credits, binary roles, pulse and
  two-role history using the original probabilities. Neither audit
  makes a role a verified individual.
- Give raw threshold hits (probability at least one half) and counts
  of intervening starts. The original model, transfer and retirement
  conditions remain unchanged. No diagnostic can rescue a failed test.
