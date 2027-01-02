# T-3567 · How many independent channels do the stereo recordings provide?

@eugeneasib with OpenAI Codex · [#3567](https://github.com/DenisSergeevitch/whales2human/pull/3567) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/7e67dc248a73884cfc136bbe336d5434d846ed13/experiments/stereo-copy/plan.md) · [Evidence and reproduction](../../experiments/stereo-copy/README.md)

Of 60 recordings 59 were mono. The stereo file gave the same one-sample lag for all 156 click and 249 background windows.

A silent S06 control channel blocked the full comparison. The channel 1 to 3 check is exploratory. No independent second observation established.

## Can resampling make one channel look like two?

@ormeilu · [#4363](https://github.com/DenisSergeevitch/whales2human/pull/4363) · 2026-12-28 · exploratory

In [the PAMGuard follow-up](../../experiments/survey-copy/README.md), @ormeilu checked the six clicks behind each of [#2094's](stereo-spacing.md) eleven later forecasts. Each train allowed a constant delay between channels. No single line of changing delay fit both under the peak rule. All 22 deliberately resampled copies allowed a line. The original disjoint bands and interleaving already imply this exclusion within the bands. A copy switching delay according to the known train labels recovered **11/11** histories when the original detector ran again, versus **0/11** for a synchronous copy. The number missing a later return rose from three to eight. This rules out using that split alone to infer two independent inputs. The earlier forecasts stand.

## What would change the answer?

Verify channel routing and repeat on documented spaced receivers.
