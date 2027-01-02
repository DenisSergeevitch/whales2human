# Earlier bottom returns are rarely marked in the late windows

Could a bottom return from a previous click explain why the tagged whale clicked before the current return arrived? The [frozen plan](../../experiments/recheck-azores-prior-emission-bottom-arrival/plan.md) tested the marked arrival queue in the same windows as [#2279](https://github.com/DenisSergeevitch/whales2human/pull/2279).

The [replay](../../experiments/recheck-azores-prior-emission-bottom-arrival/README.md) found 13 of 197 late windows with an earlier return more than 10 ms inside both boundaries. Local delay rotations gave a median of 13. Across all 4,523 windows the count was 15 versus a median of 29. The registered majority gate failed on the archived marks. Of the 14 late windows with a unique mark on the immediately preceding click, 13 had a timely return.

The archive may omit physical arrivals. One reused tag and retrospective window labels cannot establish how the whale controlled its clicks. Independently mark arrivals and their emissions on synchronized waveforms to test that mechanism.
