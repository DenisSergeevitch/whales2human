# Do the other receivers recover both paths of the July 19 overlap?

@eugeneasib with OpenAI Codex · 25 December 2026 · exploratory HEAR study

One selected [S08](../../SOURCES.md#s08-hawaiian-array) case from
[T-2924](https://github.com/DenisSergeevitch/whales2human/pull/2924),
CSV lines 805–806 (data 803–804). T-1539 used channels 3,4,2.
T-2686 has already used all six for pulse analysis, with a weak third
pulse on line 806. [#1475](https://github.com/DenisSergeevitch/whales2human/pull/1475)
has a reliability disagreement. No new or blinded biological sample.
Use original 1706_20170719_013446_862.flac, first 7 s, 500 kHz.
Integer detector clock 5686 s from midnight UTC, suffix ignored.
Rebuild all 5 and 7 marks from the printed starts and cumulative
gaps in ms. Receiver indices zero-based. No new click picking.

**Primary.** Following T-2686 geometry, for catalogue delay d and
step s = d/−37.96 take a 2 ms template on receiver 5 at mark + 2s.
Find the global maximum absolute normalized correlation on receiver
0 at lags −30 to +30 ms relative to this template, without using
direction to restrict the search. Test against d−4s. Repeat on
receiver 1 against d−3s. Fourth-order Butterworth 2–18 kHz, zero
phase at native rate, nearest sample. Require ≥.50 and within .300
ms of prediction on both receivers for ≥80% of marks **in each**
train, with zero such joint hits on the other train's predicted lag.
Also test controls with all template centers shifted +30 and −30 ms
(require ≤1 joint correct hit per shift across the 12 marks).
Otherwise unresolved. Print individual scores and errors. Repeat
with 1 and 4 ms templates and 4–15 kHz band separately.

**Pulse check.** On 0,1,5 take the same 2 ms template at predicted
arrival per mark. Scan later lags 1.6–7.48 ms in steps of .01 ms
on the same channel. Peak of the median absolute normalized
correlation curve across marks per channel. Report all peaks and
leave-one-mark-out ranges. Call the pulse stable only if all three
full peaks and every omission fall within .10 ms of the stored
spacing for that train. A later matching pulse can also be multipath.

**Timing check.** Quantify span overlap, nearest cross-train mark,
and maximum one-to-one cross-train matches after arbitrary constant
offset at ±2 ms, also allowing ±5 ms/s drift. Flag ≥3 matches as a
possible partial repeat. Fewer do not exclude a complex echo. State
how the local histories in [#2934](https://github.com/DenisSergeevitch/whales2human/pull/2934)
and [#2936](https://github.com/DenisSergeevitch/whales2human/pull/2936)
bear on this case. Distinguish measured paths, stationary pulse
signatures, biological sources and interaction. No geographic fix,
verified whale count, exchange of messages or independent replication
can be inferred from a single moving array here.

No listener, behaviour or causal forecast. No reserved recordings, new biological replication or progress change. Base revision `b0a7707034a45e5b70009126d512564daf532780`.
