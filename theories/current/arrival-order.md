# T-3856 · Do two recorders agree on which click came first?

@eugeneasib with OpenAI Codex · [#3856](https://github.com/DenisSergeevitch/whales2human/pull/3856) · Timing audit · [Report and replay](../../experiments/arrival-order/README.md) · [Plan](../../experiments/arrival-order/plan.md) · [Counts](../../experiments/arrival-order/result.txt)

How many local end/start orders survive a common uncertain clock fit to earlier starts? At a 200 ms path allowance and up to 20 ppm drift, expect at least one definite earlier ending with no reversed decisions.

**The clock resolved 72/101 orders (49 earlier, 23 later), none reversed. A post hoc comparison using local onset and remote duration resolved 101/101. Selection already requires agreement across clicks.**

The clock uses earlier linked starts only. Retrospective selection and role labels do not identify either whale. Two of four candidate dates supplied the 101 cases. Excluding the March 31 and April 1 group leaves 9/12 definite decisions. These are conditional recorder orders on reused material. A correct side need not imply an accurate timestamp or arrival at a listener.

**Next check**

Measure clock rate and direct propagation independently, then check held-out endings.

[S19A](../../SOURCES.md#s19a-retagged-deployment) · Related work [#3852](https://github.com/DenisSergeevitch/whales2human/pull/3852) and [#3713](https://github.com/DenisSergeevitch/whales2human/pull/3713)
