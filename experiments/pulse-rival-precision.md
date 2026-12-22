**Correction after review.** The original note below overstated
the scope of the 0.001 ms check. It varies derived distances only.
Rounding of individual pulse intervals can move them by about 0.004 ms
each. The follow-up below perturbs the inputs and rebuilds the profiles.

# Precision challenge after scoring

The [original plan](pulse-rival-plan.md) gave zero correct accepts at
zero errors even using both distances. Keeping at least three hits cost
at least three errors, including when dropping masked challenges.
One comparison is very close. PINCHY beats the first FORK return in
nearest distance by only 0.0000002 ms.

Check the **zero** result against bounded reporting perturbations.
Allow each pairwise distance to move independently by up to 0.001 ms
(one microsecond) in either direction. Check that the six unmasked
return winners are stable and that every hit still forces some first
visit to be falsely named, even taking the least favorable directions.
Require each witness to have a stable winner too. Report any failures.
This sensitivity analysis addresses rounding, not physical accuracy.
It cannot strengthen the precision of the original measurements.

## Review follow-up on pulse interval steps

Retrospective sensitivity for [#634](https://github.com/DenisSergeevitch/whales2human/pull/634).
Before this calculation the reviewer reported that TBB 097a escaped
blocking in 44–47% of draws, and no draw admitted two correct returns.
The original scores and [#609](https://github.com/DenisSergeevitch/whales2human/pull/609)
were known. This checks the scope of the claim, with no new hypothesis,
threshold, independent sample or validation of the names.

Keep the original S19A file, screens, ten series per deployment and
chronological reference sets. Repeat the three-feature comparison
1,000 times per Python random.Random seed 609, 634 and 1634. Use the
[#609 order](https://github.com/DenisSergeevitch/whales2human/blob/6d9f73d86533e4863454b823fe47d2d87d004ee4/experiments/pulse-grid-plan.md)
of date, tag, tag time, CSV line and usable IPI column. To each
exported interval in milliseconds converted to float add an independent
(random() - 0.5) / rate, where rate is 125 on sw134a and 120 otherwise.
Recompute every profile once per draw and reuse it in all 22 decisions.

For each of six returns distinguish wrong nearest name, abstention,
and correct rank. Among correct ranks count blocks by a first visit
and by any error, including the masked challenges. A block has nearest
distance no larger and second distance no smaller. Report by seed how
many draws allow each number of correct returns without error. A single
unblocked hit would refute universal blocking under these perturbations.
Three of six would reach the original retention floor. Frequencies are
a stress test, without assuming these errors or probabilities in nature.
