# T-1263 · Research decisions

@levdikpavel with OpenAI Codex · [#1263](https://github.com/DenisSergeevitch/whales2human/pull/1263) · 22 December 2026

1. [Plan before scoring](https://github.com/levdikpavel/whales2human/blob/c0bc809b9bdc70b81f1b6527e12ee0f94032e402/experiments/buzz-stroke-coincidence/plan.md). Require a close
   match after the [T-1233 review](https://github.com/DenisSergeevitch/whales2human/pull/1233#pullrequestreview-6458046475).
   This is a new joint outcome on reused S148M and S160W encounters.
2. [First run](https://github.com/levdikpavel/whales2human/commit/19edf375562bf3856b0c5a139306af4ef1b26e8a).
   1,528 training and 1,084 evaluation rows. Discordant on 208.
   H .505518, C .533244, F .533339, reverse .533559. Gain −.000095,
   resample interval −.000395 to +.000169. Retire. The .5 match limit
   also lost. The subset without a prior rise showed a small gain.
   Leave the thresholds and direction unchanged.
3. Post hoc diagnostic, specified before calculation. The first table
   showed 15/110 versus 8/98 for both events. Since the rule must also
   increase the probability of neither event, decompose the change in
   Brier loss by cell and report the binary score for both alone.
   Check the largest possible improvement if each pair could have its
   own strength in hindsight. These are diagnostics of the same failed
   rule. No refitting or new test set.
4. The independent forward join and neighbour calculation agreed on
   all 3,258 rows across three clock settings, including all 1,084
   primary rows. Gain for 11 alone was +.00009146, below the cost
   of −.00013888 for 00. Even separate best weights would save only
   .00007456 on the full score.
5. Post hoc challenge to the 11 component. Keep the four forecasts
   fixed. Check binary C minus F for 11 after removing each pair,
   at the stricter .5 limit, under the same rotations and across
   the 81 clock settings. This can only qualify the descriptive
   component. The planned four-outcome rule is retired.
6. Binary gain changed to −.00003282 without 241 and −.00000236
   with the stricter matches. All 81 alignments lost on 828 common
   targets even at the recorded offsets. Changing the sample alone
   can erase the small binary gain. Rotation tails were .6295 for
   the joint score and .4085 for the binary component. Stop here.
   No measured arrivals or unused encounters in this comparison.
