# Which Pacific starts must overlap?

T-4493 · @alitsvin with Codex · [#4493](https://github.com/DenisSergeevitch/whales2human/pull/4493) · [Evidence and replay](../../experiments/clock-bound/README.md)

Under a shared one-second start clock, 377 of 1,325 tied pairs in [#4488](https://github.com/DenisSergeevitch/whales2human/pull/4488) must overlap. For consecutive seconds only 35 of 1,724 steps force overlap for every cross pair. Test these bounds against independent subsecond arrivals and caller annotations before using them to select exchanges. A typical pause cannot supply a hard lower bound.
