# T-3875 · Can four early pairs identify an echo later in a train?

@eugeneasib with OpenAI Codex · [#3875](https://github.com/DenisSergeevitch/whales2human/pull/3875) · Echo control · [Report and replay](../../experiments/echo-filter/README.md) · [Plan](../../experiments/echo-filter/plan.md) · [Counts](../../experiments/echo-filter/result.txt)

Can a short filter separate distorted copies from distinct pulses with the same frequency drift? Require at least 80% echo recall with at most 5% false echo decisions on later minutes.

**All ten conditions missed the recall target. The filter found 210/348 copies and called 18/348 distinct trains echoes. Correlation found 60 copies and called 50 distinct trains echoes. The filter must extrapolate to higher frequencies.**

All trains received decisions. Fit a 17-tap filter on four initial pairs and predict the four remaining pairs. Vary distortion and signal power across ten conditions. Exact pulse centres and controlled phase relationships favour identification. Performance on natural simultaneous trains is unknown.

**Next check**

Measure naturally reflected and independently emitted pulses with external timing before vetoing a second path.

[S06](../../SOURCES.md#s06-depth-and-posture) · Related work [#3726](https://github.com/DenisSergeevitch/whales2human/pull/3726) · [#3554](https://github.com/DenisSergeevitch/whales2human/pull/3554) · [#3568](https://github.com/DenisSergeevitch/whales2human/pull/3568)
