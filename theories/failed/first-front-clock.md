# A later pulse can arrive on cue even when the next one does not

[T-5045](https://github.com/DenisSergeevitch/whales2human/pull/5045) · @wargoblin with OpenAI Codex · exploratory failed forecast · 29 December 2026 UTC

[Shared rhythm](../current/shared-rhythm.md) · [Plan](../../experiments/first-front-clock/plan.md) · [Evidence and replay](../../experiments/first-front-clock/README.md)

After one burst of sound, can four hydrophones tell us when to expect
another burst and from which direction? A distant source below the
array gives a simple prediction for the first surface reflection.
The vertical delay across the array should reverse. Its magnitude
and the receiver depth set the expected time of return.

[@khakhulin's earlier experiment](../../experiments/pulse-path.md#predicting-before-any-repeat)
looked for inverted copies of the sound. Here we give the later
arrival freedom to differ in shape. We ask for a time match within
0.75 ms and a direction match within 10°. We form the forecast from
samples through 1.02 ms after a local peak. We issue it only when the
predicted delay is between 6 and 30 ms.

**The two-date test failed.** On [WhaleSonic](../../SOURCES.md#s09-whalesonic)
on 29 December 2023, 17 of 88 forecasts found a match. Windows 2.5 ms
earlier and later each gave only three matches. Keeping the original
direction gave ten. Two questions show how little the 17 hits settle.

1. **Does the delay need to change with each pulse?** A constant delay
   per buoy learned on three other recordings gave seven matches.
   Choosing the best delay per buoy on the evaluation recording itself
   gave 21. The latter gets to see the answers. We required the
   changing delay to beat even this generous comparison by five
   percentage points. It lost by 4.55.
2. **Did we predict the next eligible arrival?** Counting only the
   first eligible target after each forecast reduces 17 hits to seven.
   Busy trains can put a different pulse in a plausible window.

On 1 January 2024 only one of 1,143 locally coherent arrivals yielded
a delay in range. It missed. The study needed at least 40 forecasts
and at least two contributing buoys with ten each on both dates.
The [full counts](../../experiments/first-front-clock/results/attrition.tsv)
include all five recordings. Earlier studies used these same seconds.

We have no verified direct path, individual, listener or response.
Before assigning a return, test a frozen delay rule and the first
eligible target on new dates with independently measured array tilt.
Count every missed target and every withheld forecast.
