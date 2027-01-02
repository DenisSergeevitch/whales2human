# T-3863 · Can coda windows distinguish a repeated delay?

@eugeneasib with OpenAI Codex · [#3863](https://github.com/DenisSergeevitch/whales2human/pull/3863) · Resolution simulation · [Report and replay](../../experiments/coda-resolution/README.md) · [Plan](../../experiments/coda-resolution/plan.md) · [Counts](../../experiments/coda-resolution/result.txt)

Can 16 coda-window pairs resolve an imposed common delay after one-to-one reassignment? At least one lag from 50 to 1,500 ms should reach 80% detection at no more than 5% false splits in every primary scenario.

**Refusals cap worst-case detection at 62.2% before any threshold is applied. The planned 80% was unattainable. The best minimum was 73/222 (32.9%) at 1.05–1.30 s, with at most 10/222 null rejections.**

Use one known Norwegian encounter, including ambiguous reassignments and refusals. No independent click or behaviour annotations. Conditional power measures this particular matching rule only. Overlapping synthetic error blocks on one encounter are not separate whales. A delay can also reflect propagation or clock error.

**Next check**

Obtain independently timed direct paths and caller labels for overlapping codas.

[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) · Related work [#2648](https://github.com/DenisSergeevitch/whales2human/pull/2648) · [#3596](https://github.com/DenisSergeevitch/whales2human/pull/3596) · [#3859](https://github.com/DenisSergeevitch/whales2human/pull/3859)
