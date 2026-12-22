# Can the gap change improve on holding still?

[Original plan](righting-plan.md). After scoring 344 trials we know
that the two ridge errors were 66.193 and 57.417 deg², compared with
56.146 for a constant-bank forecast. The two-gap change helped on all
six dates and lost to one of 499 rotations, but 314 trials belong
to one wearer and omitting sw119b reverses the gain. Keep all results
and the original failure against constant bank.

On the same rows, with no new thresholds or selection for the primary
test, check four rivals and limitations.

- Is the comparison just correcting an overfit model? Compare a
  minimal baseline using current bank and prior two-second righting,
  and the original baseline with ridge 100 instead of 10. For each,
  add the same cue and compare to persistence. Also report removal
  of each wearer's entire data and separate date and wearer weights.
- At fixed decision times, swap the previous gap with the preceding
  trial's previous gap within date (wrap once) and rebuild the
  nonlinear cue only. Keep both original log terms. This destroys
  the specific pairing, subject to repetitions.
- Keep no series twice by greedily retaining the first trial whose
  two worksheet rows have not been used. Refit the primary forecasts.
  Report errors by original start date and the single largest
  squared-error advantage and loss versus baseline.
- Check whether the tag wearer's own marked series had already started
  from one second before the current onset to the decision. Remove
  such trials, refit, and retain the missing-annotation caveat.
