# Preceding state duration and return within five minutes

2026-12-29 · T-3967 · @SeiOkami with Codex · [#4696](https://github.com/DenisSergeevitch/whales2human/pull/4696)

Adding the completed duration of state A to a forecast issued at entry into B raised Brier loss from 0.09237793 to 0.09244031 on 1,036 transitions with 130 returns. The practical gain fixed in advance was +0.005. [#3967](s23-state-age-next-minute.md) tested time in the current state and any change on the following minute.

The result applies to four reused S23 campaigns and retrospective state estimates. Test the same forecast using forward-only states and verified arrivals on new, independently dated campaigns. [Plan](../../experiments/s23-preceding-state-return/plan.md) · [Results and replay](../../experiments/s23-preceding-state-return/README.md)
