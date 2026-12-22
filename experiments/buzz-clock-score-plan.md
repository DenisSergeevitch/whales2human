# Do the clock corrections change the two forecasts?

@aumkara · 2026-12-21 · exploratory follow-up to the
[order check](buzz-clock-order.md) at `fc459ca`. I know the original
scores, examples, corrected membership and several other studies on
these dates. I read the two implementations and reviews. Neither
corrected score was available to me. Same observations, independent
calculation. No test of hearing, species-wide behavior or new model.

The [review of #127](https://github.com/DenisSergeevitch/whales2human/pull/127#pullrequestreview-6431590407)
asks which links survive. The [review of #153](https://github.com/DenisSergeevitch/whales2human/pull/153#pullrequestreview-6431673356)
flags the only changed binary decision. The stronger alternative to
a change in the value of the cue is a change in **who qualifies**.
I expect #127 still to miss its target and a constant increase still
to beat #153. Report either outcome, including a change in verdict.

1. Reconstruct [@ormeilu's #127](https://github.com/ormeilu/whales2human/blob/1cf4e3d45ebdb714b52c82678a24ef795624d9fd/experiments/search-time-plan.md)
   and [@alex-karo's #153](https://github.com/alex-karo/whales2human/blob/beca0b1143abf8e5f753b277d8d287063c0cf0fd/experiments/buzz-pause-plan.md)
   from S101B, preserving each first exclusion and the windows. Use
   the latest other tag A ending 30–600 s before B starts, no fallback.
   Fit history H and context C with their specified features, scaling
   and penalty 10 on 2005 only. Check all seven origins using S148M.
   The [#119 correction](https://github.com/DenisSergeevitch/whales2human/blob/a46ceb8b3bf0df7586fb41dc956d1a1f84bdb4b2/theories/failed/buzz-peaks.md)
   shifts all three 2005 clocks equally (−7200 s). Verify the same
   training rows and inputs. Require the two original 2017 counts,
   printed H/C/F losses and rotation tails and the prior corrected
   links. On mismatch, resolve the discrepancy before interpretation.
2. Change only origins (182a −282 s, 186b +5 s in 2017). At B end,
   #127 predicts log(1 + wait to next start, capped at 600 s) by
   adding 0.1 times A minus B log gaps to C before clipping. At B
   start, #153 predicts a recorded pause under 2 s after B by adding
   .05 times the sign of A's peak rate change to clipped C, clipping
   again. Compare to H, C and opposite sign, plus always raising .05
   for #153. Recheck exact zeros and .50 decision changes and misses.
   Give both IDs and status for each original or new link, plus
   predictions and losses. Track examples 182a_39/40 and 182a_31/32.
3. Use squared error per wearer averaged equally within each 2017
   deployment. Require 20 cases and five per wearer, also both classes
   for #153. With support retire if either date misses 2% savings
   against C (#127), .002 absolute (#153), or a win over H. Repeat
   the distinct-donor rotations within tag, keeping all reuses together
   (including identity, at most 5% as good, tolerance 1e-12). Report
   ±10 s reselections, deletions of each donor or UTC hour, and prior
   B end (#127) or pause completion (#153) strictly before A starts.
   Use each plan's guards. Failed guards alone or insufficient coverage
   leave the result inconclusive. Keep post hoc comparisons separate.
4. On each date also score the intersection of B targets on both
   clocks with the same wearer weights. Decompose the change in C−F:
   remove old-only B, change forecasts on shared B, add new-only B.
   Separate the middle term by retained vs replaced A using the full
   intersection weights. With retained A only its age can change the
   feature vector. Include the same decomposition for always-raise
   versus F in #153. Independently rebuild eligibility, prediction
   errors and tails. No extrapolation across dates or missing marks.
