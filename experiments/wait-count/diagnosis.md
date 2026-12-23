# What drives the opposite sign? Post-score audit

The [first score](https://github.com/IvanMihienko/whales2human/commit/a68a4af91a59a42d2191f70fc6e7e65664cf19b7)
failed the conditional test. At 600 ms, the count coefficient was **negative**
in every fold, against the stated prediction, yet the mean of daily losses
fell. The large gains on sparse dates, concentrated losses on March 2 and
39 missing outcomes motivate a diagnostic, not another hypothesis test.

Keep every prediction fixed. Show the difference between weighting dates
and weighting rows, the fraction of net date gain from days with only one
or two decisions, and the remaining dates' score. No refit or cutoff search.
Give the largest loss and gain by source lines. Report how many fixed
forecasts have another start before B or have B enter before A's annotated
last click, and how many have a competing click within 2 ms of a prefix
click on the same recorder. Count dates with within-day count variation.
These are retrospective flags, not new filters. Test no new direction here.
