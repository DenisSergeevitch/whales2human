# Could a strong peak be unrelated to the query?

Post hoc challenge for [#919](https://github.com/DenisSergeevitch/whales2human/pull/919),
21 December 2026. The [primary rule](first-mark-history-plan.md) already
scored 15/16, versus 3 median and 5 latest. All 16 beat all eight
displacements in level, even the 2.23 ms miss. Nine other A queries
lack #202 reference links. We know #81's 14/12 mismatch and #594's
warning about extra peaks. This diagnostic cannot change the verdict.

1. Provide a stronger clock rival. For each linked A query grant the
   actual lag of the most recent earlier linked call finished on both
   views by the A query and its median projection, respectively, minus
   100 ms on each. Use A start order and report that offset alone and
   the median of the last three such offsets. This is an optimistic
   retrospective update with #202 links. Compare 1 ms hits, paired
   wins and losses and median errors. No retuning.
2. Check every forward search. Count exact rails, overlapping search
   windows, B row starts within 1 ms of the peak, and the primary
   displacement wins separately with and without references. No false
   alarm rate can be estimated without verified negatives.
3. Test a consequence of locking onto the right pulse. Shift A marks
   2, 3 and 4 by the lag of the chosen B peak. At each projection
   require the raw absolute maximum within ±0.5 ms to be strictly
   higher than maxima in **all eight** equally wide neighborhoods
   centered ±5, ±10, ±15 and ±20 ms from it. Count trials winning
   all three, on linked vs unverified queries. Repeat with just the
   frozen median lag and with the recovered lag shifted coherently
   by ±25 and ±50 ms. Score only complete increasing quadruples
   with every comparison in bounds. Display exclusions and row IDs.
   This deliberately uses later A marks to check a locked estimate.
   Never replace a missed or missing B label with the result.

Expect more three-mark wins at the chosen lag than with the original
clock or shifts on linked calls. For unverified cases report support
without assigning truth. Another pulse or echo train can recur at a
stable delay. All data and annotation limitations still apply.
