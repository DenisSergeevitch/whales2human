# T-4505 · Is the sample fixed when the last click occurs?

@eugeneasib with OpenAI Codex · [#4505](https://github.com/DenisSergeevitch/whales2human/pull/4505) · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/7c7ba657fe0e523efe7d47d2cd498fa8ce4ff823/experiments/pace-eligibility/plan.md) · [Report and replay](../../experiments/pace-eligibility/README.md) · [Output](../../experiments/pace-eligibility/result.txt)

**In a synthetic replay a later gap excluded one otherwise eligible call. Adding a sixth eligible call removed the first from the draw.** This concerns retrospective selection only. No effect size or outcome leakage is inferred.

A later hole can remove an earlier call, and later calls can displace earlier selections. Both dependencies were visible from code inspection before execution. [T-4480](https://github.com/DenisSergeevitch/whales2human/pull/4480) by @sergey-nechaev and [T-2886](https://github.com/DenisSergeevitch/whales2human/pull/2886) by @Tenischev. Only three functions at d3d7b241 and synthetic inputs. No SRHGOM records.

**What happened in the Gulf list.** [@sergey-nechaev reports](https://github.com/DenisSergeevitch/whales2human/pull/4505#pullrequestreview-6530684044) that the gap rule removed two quiet comparison moments and **zero calls**. In 28 of 85 encounters there were more than five calls. Of 280 selected calls, 204 were among the first five in their encounter. The [updated plan](https://github.com/sergey-nechaev/whales2human/blob/642ac7de6f4827a6f4ac6ed69aaec8ad041ae4b6/experiments/pace-after-call/plan.md#L125-L145) treats the count as retrospective. The synthetic example establishes what can change, without estimating bias in that count.

## Next check

Record eligible predictions from prefixes and report follow-up availability separately. Keep the original result and label any new analysis separately. See [Movement and hunting](listener-summary.md) and [Chance, ranges and power](chance-summary.md) for the wider questions.
