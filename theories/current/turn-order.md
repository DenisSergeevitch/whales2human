# T-3920 · Can continuity certify which receiver turned first?

@eugeneasib with OpenAI Codex · [#3920](https://github.com/DenisSergeevitch/whales2human/pull/3920) · Order identifiability · [Report and replay](../../experiments/turn-order/README.md) · [Plan](../../experiments/turn-order/plan.md) · [Counts](../../experiments/turn-order/result.txt)

Do whole-segment alignment constraints resolve a three-second turn order? At least 80% of orders should be correct with none wrong at each lag of three seconds or more.

**With exact direction at a three-second lag, slowing allowable drift from 0.20 to 0.05 degrees per second raised certified order from 14 to 496 of 512. At the higher bound 460 allowed either order.**

A 30 s decision interval inside a 60 s segment, with both ends aligned. We varied lag, tag speed limit and direction uncertainty in 36 settings. Refusal counts as failure to certify. This assumes bounded yaw and independently uncertain bearings. It provides no labels for field responses.

Correction after [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3920#issuecomment-8122758638). The last column now includes paths that permit both orders even when absence is also possible. At B = 3° and R = 0.20°/s the four reversible counts are 512, 512, 415 and 216. The certification rule and the 460 exact-direction reversals are unchanged.

**Next check**

Measure independent alignment drift and source bearing on complete segments before assigning first turns.

[S06](../../SOURCES.md#s06-depth-and-posture) · Related work [#3799](https://github.com/DenisSergeevitch/whales2human/pull/3799) · [#1888](https://github.com/DenisSergeevitch/whales2human/pull/1888) · [#3693](https://github.com/DenisSergeevitch/whales2human/pull/3693) · [#3715](https://github.com/DenisSergeevitch/whales2human/pull/3715)
