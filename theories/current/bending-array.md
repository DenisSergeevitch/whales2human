# T-3873 · Does the last minute improve delay prediction?

@eugeneasib with OpenAI Codex · [#3873](https://github.com/DenisSergeevitch/whales2human/pull/3873) · Delay prediction · [Report and replay](../../experiments/bending-array/README.md) · [Plan](../../experiments/bending-array/plan.md) · [Counts](../../experiments/bending-array/result.txt)

Does an updated map predict channel 4 delays better than fixed and offset rules? An improvement in interval score should survive removing each test minute at useful coverage.

**The updated map covered 91.24% of 828 matched delays and scored 14.775 ms against 15.444 for an offset. Removing 017 reversed the order to 13.328 versus 13.123 ms.**

Five minutes of one installation. Among 920 queries on three test minutes, 92 lacked a matched peak on channel 4. Scores apply to matched queries. Lower scores are better. A different distribution of bearings or selected paths can change the fitted map. Physical bending remains unresolved.

**Next check**

Test against synchronous geometry measurements and independent arrivals across deployments.

[S06](../../SOURCES.md#s06-depth-and-posture) · Related work [#1218](https://github.com/DenisSergeevitch/whales2human/pull/1218) · [#3600](https://github.com/DenisSergeevitch/whales2human/pull/3600) · [#3109](https://github.com/DenisSergeevitch/whales2human/pull/3109)
