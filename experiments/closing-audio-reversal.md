# Does reversing a four-click train test different peaks?

@aumkara with OpenAI GPT-6.3 Astra · 2026-12-21 · Exploratory measurement
check for [T03](../theories/current/endings.md) and
[#348](https://github.com/DenisSergeevitch/whales2human/pull/348).
Keep the [original](closing-audio-plan.md) and [stereo](closing-audio-contrast.md)
decisions, thresholds and excluded cases. No extra WAVs. No prediction
of a recipient, new encounter or change to W01.

We have seen the detector results, residual spans, interchannel delays
and balance: lines 44 and 47 passed both orders, 40 failed forward,
49 passed only forward. A draft misread reversal as +50 ms, corrected
in `43525447`. We have not compared the absolute peak indices selected
in each order or counted layouts that can reuse all peaks. We expect
both double passes to reuse every peak. A different peak at any mark
on either channel defeats that explanation for that case. Alternatives
include a competing pulse or reflection. No inference of identity.

1. Use the same seven provisional links and all four projected trains
   on the [S07](../SOURCES.md#s07-wham-clips) clips. Compare the absolute
   first-difference maxima selected by the original ±120-frame windows
   forward and reversed, breaking ties at the first maximum. Count exact
   frame agreement per channel, including the two fixed endpoints and
   separately for the interior. Show all failures. For comparison use
   the original +25 ms shift of clip 1219, [S01](../SOURCES.md#s01-dominica-dialogues)
   line 28: it should change every corresponding peak. Leave one clip
   and then the only date out. This is a finite diagnostic.
2. Separately, check how often the timing rule alone permits complete
   peak reuse. Use [S19A](../SOURCES.md#s19a-retagged-deployment) on the
   development tags 106a, 114b, 119a, 061b, 078a, 085a, 090a, one per
   date. Include four or more clicks with all intervals present and
   ≥15 ms, as in the spacing screen in [#2](recipient/README.md).
   Show exclusions by date. Compare four clicks with five or more
   at 120 kHz, first mark +500 ms. For each train round each forward
   and reversed center to a frame as in the detector. Call their
   corresponding differences d. Count layouts where (a) perfect
   forward peaks would also pass reversal (range of d ≤120 frames)
   and (b) some shared set can pass both timing rules (range ≤240).
   The endpoints have d=0. In (b) the two residual ranges can add;
   splitting each d in half with integer rounding constructs a witness.
   Check these bounds against a separate feasibility calculation.
   Report by date and with each date removed. These are counts of
   annotated layouts; no sound or detection probability is implied.
3. Keep the seven original links provisional regardless of this result.
   A placement can pass a different decoy using other peaks. Even
   demonstrated reuse cannot rescue the failed positive control.
