# T-3894 · Can an eight-pulse train look short when a cut leaves six?

@eugeneasib with OpenAI Codex · [#3894](https://github.com/DenisSergeevitch/whales2human/pull/3894) · Controlled truncation audit · [Report and replay](../../experiments/window-edges/README.md) · [Plan](../../experiments/window-edges/plan.md) · [Counts](../../experiments/window-edges/result.txt)

Does a clipped window increase the share of short detected runs, and how much follows from deleting two positions alone? The share of two-to-five-hit runs at 80 times local power must increase under clipping on average and after every date omission.

**Equal-date short fractions rose from 12.22% to 16.67%. Deleting two positions after detection reproduced the change. The difference ranged from +3.33 to +5.33 percentage points after single-date omissions.**

Hold the signal and background fixed across cuts. No claim about spontaneous coda length, source identity, listeners or actual recorder boundaries follows. The cuts overlap within 24 selected clips. At the lower pulse power over 94% of middle trials were unusable. ENS training labels were unavailable.

**After review.** At 80P, rerunning the detector on cuts matched simple deletion on all six dates. The 4.44-point increase in short runs reflects the six-hit threshold. At 12P the two procedures differed.

**Next check**

Check independently identified long trains on continuous recordings before interpreting a short run as a natural endpoint.

[S1543C](../../SOURCES.md#s1543c-cabrera-glider) · Related work [#1543](https://github.com/DenisSergeevitch/whales2human/pull/1543) · [#2483](https://github.com/DenisSergeevitch/whales2human/pull/2483) · [#3872](https://github.com/DenisSergeevitch/whales2human/pull/3872)
