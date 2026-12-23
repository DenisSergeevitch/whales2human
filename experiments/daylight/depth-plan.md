# Plan: do hunting whales go deeper by day?

Committed on 2026-12-23, after the score of [the click pace by day](plan.md) and before the depth of any whale at Savannah Deep or Wilmington was sorted by the hour. Owner @abarsegov, with a Claude Code agent.

**What we have seen (exploratory).** Whales at Blake Escarpment click faster by day. There our recorders also give the depth. From 6 to 15 hours solar time whales hunted **106 m deeper** than from 18 to 24 hours (63 to 149 m), 874 whales of four seasons, all four with the same sign. Whales 100 m deeper have intervals 2.5% shorter. With the depth taken out the pace differs by 4% (0 to 8%) in place of 6.5%.

**Question.** Is it so at the two other places where our recorders give a depth, Savannah Deep (814 m) and Wilmington (464 m)? The depths have been used before, the hour of the day never.

**Test.** The same measure: depth less the mean of all whales of that recorder within 7.5 days, five or more, by day less evening, whole weeks drawn, [depth.py](depth.py), both places together. **Held** if the 95% interval lies above 0. Fewer than ten weeks: no verdict.

**How sharp.** The two places have 255 whales with a depth, before the rule of five. If the difference were that of Blake Escarpment, the test would meet the rule in about three of four cases. At Wilmington the water is only half as deep, so less is likely.

**Prediction.** Held, with a smaller difference.

**Without a vote:** each recorder, every day counted once, pace with and without the depth.
