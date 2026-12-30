# Can a threshold follow the same donor to another host?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Post hoc check.** The host calculations have shown a single
reversal across positive levels at Blake and none at Virginia.
The Virginia panel has fewer donor recordings than hosts. I have
not yet counted reuse of the very same donor track across hosts
or compared results within those tracks. This supplement is fixed
locally before grouping by full donor key. It cannot change the
primary forecast.

The [source code](../turn-to-starter/gate.py) chooses at most one
donor segment per recording and tracked line. It applies the same
source waveform pieces, direction and pace at each host, with
host-specific scaling to target the same nominal dB label. Repeated
donors therefore let us test a narrower calibration rule. At a
given site, **can one threshold per donor explain the findings,
allowing arbitrary differences between donors and conditioning on
the host's unplanted answer?** No synchronization of different
recordings is assumed. The host, normalization and clutter can all
matter even for the same nominal level.

1. Use the same host keys, hashes and levels. Confirm full donor keys
   do not span halves. Within each site and half count repeated keys,
   repeated keys among unplanted negatives, and numbers of hosts.
2. Compare unplanted negatives within donor and level. Give the
   number of donors with conflicting binary answers, within distinct
   host dates too. How many contradict each ordering by one nominal
   level? Check cases where a lower level on one negative host is found
   and a strictly higher one on a different negative host missed.
   Report the strict margins of the first plan as well.
3. Require a common threshold per donor with unplanted responses fixed.
   Compute the minimum number of planted answers that must disagree.
   Compare it with the host-specific minimum. Also give the minimum
   if an entire host's three answers can be discarded at cost one.
   Evaluate the effect of leaving out each date in either role.
4. As a deterministic measure of distinguishability, what is the
   lowest number of incorrect **5.8 dB** answers among the unplanted
   negatives for any rule that knows only the donor key? Allow every
   donor its best answer, even with these test results visible.
   No claim of future risk, random assignment or correct attribution
   of any real train.
