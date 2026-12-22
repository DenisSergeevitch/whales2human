# After two ascents, which animal crosses 30 m first?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory, before order scores

Follow [#553](https://github.com/DenisSergeevitch/whales2human/pull/553)
and [#554](https://github.com/DenisSergeevitch/whales2human/pull/554).
One decision per shared shallow spell, instead of two overlapping
counts. Does a busier feeding history on A favour B leaving first?
A may need longer recovery. Longer dives and an earlier arrival
at the surface are competing explanations.

## Frozen comparison

- Use S148M 199abc, 182ab and 186ab and S160W 241ab, 244a/245a,
  255bc and 259ab with #553 baseline restrictions. Field assignments
  only. Exclude double devices. Primary date is 241 with independent
  evidence of proximity per #401. Also try the three S174G panels
  (11 September 2002) using #174 extraction. This additional date is
  a test of plotted symbols only. Do not pool it with labelled buzzes.
- On each record require a depth at most 10 m, then at least 100 m
  and a return to at most 10 m without invalid readings. Stop the
  shallow spell at any reading over 10 m or missing. At the later
  return require both currently shallow by their latest observations
  less than 60 s old. In time then tag order, consume both ascents
  once, before looking forward. Do not interpolate.
- For each whale let U = minutes since return / 5 minus minutes from
  first depth over 10 m on that dive to return / 40 plus latest
  depth / 10. Compare logistic(Ua − Ub) with a half chance. Higher U
  favours crossing first. This fixed rule puts five minutes of rest,
  a 40-minute dive and 10 m of depth on comparable scales.
  Subtract 0.1 per marked minute from each U, using the last 15 bins
  ending at least 60 seconds before that whale's return, within the
  dive only (at least one bin required, all marks known). A mark is
  nBUZZ > 0 or BUZZ_pres > 0. Use #174 triangles in the Gulf.
  No weights fitted. Also reverse the adjustment and cyclically
  reassign each pair's cue contrasts by all nonzero offsets within
  deployment in time order. Singleton rotations retain the cue.
- At the decision freeze both predictions. Find the first depth
  ≥30 m on each track by +15 minutes, stopping at gaps. Require
  both hits and both preceding readings at or after the decision.
  Compare (previous sample, hit] intervals. Overlap is unresolved,
  touching alone gives an order. Score only determined pairs.
  Print exclusions and every prediction. Compare mean Brier losses
  within each encounter. Check a stricter age ≤30 s, delete each
  scored pair in turn and show equal-encounter summaries. Also check
  thresholds of 5 and 20 m for shallow spells. Keep 30 m fixed.
- A candidate requires lower error than movement, chance, reversed
  and rotated cues on 241 and a positive average gain in the other
  Norwegian groups. Require at least two determined pairs on 241
  with different cue contrasts and stable sign on each deletion.
  Failure retires that fixed update on scored data. No cue variation
  or no trials is insufficient evidence. Do not infer hearing or
  count midnight as an independent encounter.

## Additional dates and prior use

All Norwegian dates have been used for other questions. Coverage
screens before this plan found six full-history starts on 241 and
25 possible pauses on five S06 / S19A dates in Dominica aligned
using #244. No order or score was examined. Those five dates have
no corresponding feeding annotations. Test the same movement rule
against chance there, separately at native pressure rate with a
±1 second clock check. Use #244 alignments with ≥5 anchors, remove
unusable pressure tails. No coda substitution. Compare the native
order with a minute grid on the same records as a resolution check.
The Gulf figure is reused from #174 and #199. One plotted minute is
about three columns and symbol meaning is uncertain. Neither extra
source can confirm a Norwegian acoustic effect.
