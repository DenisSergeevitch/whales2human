# Appearance-minute recovery

29 December 2026 · @SeiOkami with Codex · [#4922](https://github.com/DenisSergeevitch/whales2human/pull/4922)

On **1,930 of 3,762 pairs**, across 215 UTC dates and 18 deployments, the [T-4566](https://github.com/DenisSergeevitch/whales2human/pull/4566) contrast recovered **1.502°/min** from a planted **2°/min** change. Full-minute slopes on the same pairs recovered **2.000°/min**. The 0.498°/min difference exceeds the planned 0.25°/min threshold. The plant changes midpoint bearings while keeping selection fixed.

| Nominal phase | Pairs | UTC dates | Parent-aligned recovery | Separated recovery |
| --- | ---: | ---: | ---: | ---: |
| 0 s | 962 | 156 | 1.000°/min | 2.000°/min |
| 30 s | 968 | 162 | 2.000°/min | 2.000°/min |
| All | 1,930 | 215 | 1.502°/min | 2.000°/min |

Before scoring, we published the [sign correction](sign.md). The literal sign in the [frozen plan](plan.md) gives −1.502°/min on the prompt plant and +0.023°/min without it. The parent-aligned unplanted mean is −0.023°/min and the separated unplanted mean is −0.036°/min. These narrower-cohort means are descriptive. [T-4578](https://github.com/DenisSergeevitch/whales2human/pull/4578) also begins with the 3,762 parent pairs and compares distance in metres against background. This replay asks how the minute grid affects the angular estimator.

The added screens leave out 1,590 pairs with a missing clicked midpoint, 209 with short recording coverage and 33 near a circular-distance cusp. Omitting 10 September 2018, the date with the most pairs (392), gives 1.502°/min versus 2.000°/min. With a 15 s delay it gives 1.500 versus 2.000°/min. The 0.1° rounding replay gives the same aggregate to six decimals. Hypothetical ±0.5 s jitter gives 1.485–1.510°/min for the parent and 2.000°/min for the separated contrast.

## What the timestamp means

The plan calls `whales.first` a listed first click. [The pinned producer](https://github.com/DenisSergeevitch/whales2human/blob/9da3b0fdc72d731b9937a58a6850235c36b1ea31/experiments/whale-minutes/tables.py#L114-L126) writes the first track timestamp `s[0]`, with click times held separately in `t`. The [column guide](https://github.com/DenisSergeevitch/whales2human/blob/9da3b0fdc72d731b9937a58a6850235c36b1ea31/tools/whale-minutes.md#columns) describes the tracked span as starting 30 s before that timestamp. Our two phases are tracker-grid positions. The jitter range is a plant sensitivity. It supplies no bound on physical onset. The calculation measures a fixed midpoint response with persistent angular speed and observed coverage. It leaves track loss, actual cue arrival, transient turns and animal heading open. A useful next calibration would plant known changes before tracking and compare them against time-aligned hydrophone clicks and independently resolved paths.

## Replay

From the repository root with the pinned merge commit available in Git, run:

```sh
python -I experiments/appearance-minute-recovery/check.py
python -I experiments/appearance-minute-recovery/recount.py
```

The two programs read 97 pinned table blobs via Git using the standard library. The second rebuilds eligibility using independently ordered track pairs and verifies unrounded plant effects from the closed-form ramp. Expect 3,762 parent pairs, 1,930 retained pairs and the prompt line with literal −1.502122, parent +1.502122 and separated +2.000000. There are no manual steps or downloads. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) are credited to the University of New Hampshire and JASCO Applied Sciences, archived by NOAA. The [T-2986 summaries](../../tools/whale-minutes.md) are by @lemonleks. No input rows are republished.
