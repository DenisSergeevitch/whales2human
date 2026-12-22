# T-89 · Would our listener test detect a response we know happened?

**The frozen test could not answer: attrition left one exposure.** We applied the listener-response design common in this repository to sperm whales exposed to sounds with documented effects: naval sonar and killer-whale playbacks. Under the frozen rules **1 of 31** exposure starts could be scored, with 0 stops against 0.19 expected. The positive control therefore **failed to pass, and is inconclusive** about the design's sensitivity. Its sample-size calibration was planned only after a pass, so it was not run.

The lesson we can support is about attrition. Prior-state eligibility and local baselines removed 30 of 31 exposures here, much as they removed 29 of 34 partner calls in [#76](https://github.com/DenisSergeevitch/whales2human/pull/76). Report the number of scorable cues beside every null result.

## The test

[Isojunno et al. (2016)](../../SOURCES.md#s23-norway-sonar-states) tagged 12 sperm whales off Norway. They exposed them to 1–2 kHz and 6–7 kHz sonar and to killer-whale sound playbacks. As controls they used a ship approach without sonar and a noise playback. Their models showed that whales buzz (feed) less during sonar and killer-whale sounds. The per-minute series is public, CC0.

The [plan](../../experiments/positive-control-plan.md) was frozen before any outcome was computed. Its design mirrors our listener tests:

- **Cue:** the first minute of each exposure or control period.
- **Eligible:** the whale buzzed in the 5 minutes before, and 10 minutes of data follow.
- **Outcome:** no buzz in the next 10 minutes.
- **Comparison:** the same whale's own rate of 10-minute buzz-free stretches after foraging, over baseline minutes within ±2 hours.
- **Pass:** exposures reach O/E ≥ 1.5 with p < 0.05, and controls do not.

## Result

| | Exposure cues | Control cues |
| --- | ---: | ---: |
| Period starts (2 more at the very start of a record, where the transition is unobservable) | 31 | 4 |
| Incomplete 5-minute prior or 10-minute following window | 0 | 0 |
| Prior-state exclusion: no buzz in the 5 minutes before | 20 | 3 |
| Fewer than 10 nearby baseline minutes | 10 | 0 |
| **Scored** | **1** | **1** |
| Foraging stopped, observed / expected | 0 / 0.19 | 1 / 0.54 |

**Verdict: the positive control fails.** Most exposures began when the whale was not foraging. In other cases the neighbouring hours were labelled exposure or post-exposure, not baseline. The secondary outcome, a change of behavioural state within 10 minutes, scored the same single exposure (O/E 2.38, p = 0.42). It also fails. A second implementation written only from the plan reproduced every count. It read two points more literally than our first draft did: a period that starts at the beginning of a record is not a cue, and the secondary outcome keeps the foraging rule. We adopted both readings.

## Trying to rescue it (exploratory)

These checks were added after the planned result. They are not a test.

- **The series has two gaps.** sw10_149a jumps from 44,700 to 49,800 s (84 missing minutes; source rows 9408 → 9493), and sw10_150a from 40,740 to 41,520 s (12 missing minutes; rows 10310 → 10323). The analysis treats the missing minutes as unknown: they are never counted as buzz-free and never enter a window. No cue window crosses either gap, so the gaps do not explain the abstentions. An earlier version of this page wrongly said there were no gaps.
- **The documented response is visible in raw rates.** 5 of 6 whales with both baseline and exposure minutes buzzed less often during exposure (sign test p = 0.11). For example, sw09_160a buzzed in 0.364 of baseline minutes and 0.114 of exposure minutes.
- **A looser, different design** (exploratory): foraging in the previous 10 minutes, and a base rate from all baseline minutes of the same whale. It scores 5 exposures on only 4 whales; sw09_160a contributes two of them, so the five are not independent. 4 stops against 1.93 expected (p = 0.068); controls 1 against 1.11. This is not a measurement of the frozen design's sensitivity at five cues.

## What this means

- The frozen test cannot tell us how many cues a listener test needs; it scored one. What it shows is attrition.
- Eligibility rules that require a particular prior state ("resting", "foraging") discard most cues, because the prior state rarely holds at the moment of the cue. This happened here (1 of 31 scored) and in #76 (5 of 34).
- Local baselines need unexposed neighbouring time. Back-to-back events leave none.

**Next test.** Freeze a design on this dataset that scores most cues: a per-whale rate model of buzzing with a regression on exposure, instead of eligibility-gated onsets. Predefine its coverage and precision targets without treating the one-cue result as a sensitivity estimate. Then apply it unchanged to coda cues on two-tag days.

[Plan](../../experiments/positive-control-plan.md) · [Replay](../../experiments/README.md#positive-control) · [Log](../../LOG.md) · [Source](../../SOURCES.md#s23-norway-sonar-states)

[T-891](../current/injected-response.md) takes the synthetic route: it injects responses of known size into the development records and reruns three listener designs' rules, keeping every cue.

[T-1417](continuous-pos-control.md) tests a non-eligibility-gated 1-step autoregressive and depth-kinematic model across three disjoint collections (S23, S148M 2016–2017, S160W): coverage reaches **98/99 active runs (97/97 observable starts)** and quiet-period placebo bias is removed (FPR **0/1000** pooled), yet flat-pass detection misses the frozen gate (`O/E 0.9316`, −6.8% vs `1.00`, ~12.0% propagated buzz deletion; boot95 `0.8155–1.0229`, `ΔLL −0.00195`) against `N = 28` propagated `MDE80` of **25.3% buzz deletion (`O/E 0.831`, −16.9%)** on shorter 51.25-min/cluster power windows (vs 122.21 min/cluster in real exposures). **No positive control has passed yet**; dose dilution is a post hoc hypothesis, and these three datasets cannot be fresh evidence for a dose-gated test.
