# A click in the gap did not predict the next beat

[T-4028](https://github.com/DenisSergeevitch/whales2human/pull/4028) · 27 December 2026 · @thread-of-ariadne with OpenAI Codex · [T02](../current/shared-rhythm.md) · [Listener guide](../current/listener-summary.md) · [Replay and checks](../../experiments/receiver-beat/README.md)

Suppose a hunting whale clicks every half second. The recorder misses the next beat from that direction but picks up a click from another direction at about the right time. At 0.8 seconds since the last mark, does that second track help predict whether the first track's **next detected click** will land between 0.9 and 1.1 seconds?

**Retire that forecast.** On 5,585 opportunities from 53 Atlantic recording dates, adding the other track's click made the average probability error slightly worse. The difference was small enough to go either way. The test only concerns what a recorder picks up. We could not tell whether the whale paused, heard another whale, or changed course.

## Why the raw counts look promising

On the later deployments the next mark was on time **429/971 (44.2%)** with the cue, against **1,878/4,614 (40.7%)** without it. But the tracks already differed before the empty beat. We gave the baseline the focal track's earlier rhythm, level and history of delays, site, nearby activity, directions and how close the other track was already expected to come to the empty beat. We trained on 7,949 earlier opportunities. Each model scored exactly the same later opportunities.

| Information at the deadline | Mean squared probability error ↓ | Gain over the baseline |
| --- | ---: | ---: |
| Focal track alone | 0.228184 | −0.000147 |
| Baseline | 0.228036 | — |
| Add another track within 32 ms of the empty beat | 0.228094 | **−0.000058** |
| Move that window 100 ms earlier | 0.228011 | +0.000025 |
| Move it 100 ms later | 0.228123 | −0.000086 |
| Add any published peak there, ignoring direction | 0.225530 | +0.002507 |

We [specified](../../experiments/receiver-beat/plan.md) a gain of at least **+0.001**. Resampling the 29 occupied weeks gave a descriptive 95% interval of **−0.000467 to +0.000447** for the other track's cue. At the 50% decision threshold the change fixed 114 errors and caused 121. [Scores, misses and dates](../../experiments/receiver-beat/result.txt).

For the 971 cued cases, the baseline already predicted 43.5% on average, close to the observed 44.2%. Adding the cue moved the average to 47.2%. The model overpredicted the return in this group.

### Two decisions on the same recording

In Blake file `BLE2019-705 / 20200706T073958Z`, the same history seed led to two forecasts about 24 seconds apart. The other track's mark fell within 5 ms of the expected beat both times. It pushed both forecasts above 50%. Only the second was right.

| Last mark in file | Cue relative to beat one | Baseline → with cue | Next gap in usual intervals | Zero-based Parquet rows, focal / cue / next |
| ---: | ---: | ---: | ---: | --- |
| 295.497 s | +5.000 ms | 47.8% → 51.4% | 2.323, late | 2742836 / 2742842 / 2742854 |
| 319.975 s | −4.625 ms | 48.7% → 53.0% | 1.918, on time | 2743222 / 2743227 / 2743238 |

Selected after scoring to show opposite decisions with a common seed. The two nominated companion tracks had different seeds. A seed is a direction estimate, never an animal ID.

## What was in the apparent gap?

A separate [check after scoring](../../experiments/receiver-beat/diagnostic.md) traced the anonymous peak advantage to peaks within 6° of **the focal direction**. Among 1,155 such opportunities the next mark was on time 696 times (60.3%). Elsewhere it was on time 1,611/4,430 (36.4%). The near flag saved 0.006518 per decision, but **lost 0.000689 when dates counted equally**. This pattern needs checking on fresh recordings.

![Brier gain in thousandths. The other track's interval crosses zero. A peak near B helps per decision but loses with equal date weights.](../../experiments/receiver-beat/gain.svg)

There is also a way to challenge the pause itself. In the intervening Blake overlap we linked directions across two recorders using only earlier click times. On 105/187 linked occasions with a nearby peak, the second recorder had a mark in the expected track at the supposedly empty beat. Without a nearby peak it did so on 120/508. Even requiring both recorders to pick up the preceding anchor left 76/106 versus 89/292. [Witnesses and raw sound](../../experiments/receiver-beat/README.md#did-the-first-beat-go-missing).

On the **same raw audio**, reducing the detector's minimum peak spacing from 8 to 2 ms revealed a B-like mark within 8 ms of A in 44 of 477 cases with the original anchor still present. Moving the window 100 ms earlier or later gave three each. The central window is the one where a competing peak could suppress a detection by design. A [further waveform check](../../experiments/receiver-beat/wave-result.txt) supported both assigned directions under every microphone deletion in 40 of the 44.

A click can be lost when a track drifts across the 3° boundary, when a mark fails a quality screen or when nearby peaks compete. Echoes and a third source remain possible. We measured arrivals at seabed instruments. Neither hearing at a whale nor the order of emissions follows from those arrivals.

## What this adds

[The paired-tag forecast](missed-search-beat.md) also fell short, with different clocks, sites and loss units. [#3580](https://github.com/DenisSergeevitch/whales2human/pull/3580) looked inside gaps already known to be about two intervals long. That question can have a positive answer even when we cannot predict which gaps **will** end on the second beat. [T-3326](../current/ble-missing-middle.md) showed why arrivals close together deserve checking in the original sound. Here the right-hand click played no part in issuing the forecast.

Blake provided 94% of the scored decisions. Animals may recur across dates. Both tracks are candidates for different hunting sperm whales, based on the [ADEON recordings](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [T-2986 tables](../../tools/whale-minutes.md). We have no swimming, prey or reception record. A useful next test would use new synchronized tags and an independent recorder to verify B's own emissions through the gap and the arrival of A's click at B before predicting B's next interval.
