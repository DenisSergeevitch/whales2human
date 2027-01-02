# No single ordering per view explains 33 of 82 sets of pulse matches

T-3308 · [#5912](https://github.com/DenisSergeevitch/whales2human/pull/5912) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory

**Sorting the two tracks by any one number at each view can reproduce the four pulse decisions together on 49/82 minutes.** The target was at least 75% and ten points over a within-date reference. Predicting the early A to late B decision by the other three would get 49 right. Always predicting the published pairing would get 64.

[First plan](https://github.com/weals-theater/whales2human/blob/f0779bdd6195ef82b407cbaba6d1af3ac406fa0f/experiments/four-orders/plan.md) · [Code](../../experiments/four-orders/analysis.py) · [All contradictory rows, date omissions and checks](../../experiments/four-orders/result.txt)

## A contradiction in one minute

In [line 3 of pulse.csv](../../experiments/ble-pulse-transfer/pulse.csv), 28 October 2019 at 17:06:27 UTC, A and B are landers at Blake Escarpment. Two tracks each have four views, early and late on A and on B. In [@eugeneasib’s #3308](../current/ble-pulse-transfer.md) matching full autocorrelation profiles favored the published track assignment (+) within A and swapping the tracks (−) in the three other comparisons.

| Early view | Late A | Late B |
|---|---:|---:|
| A | + | − |
| B | − | − |

If early A and late A rank the tracks the same, early B and late B must both reverse that ranking to explain the crossed results. They must therefore agree with each other. They do not.

A match by sorted rank multiplies the two order signs. Their product around the four comparisons must be positive because each order appears twice. Conversely, any three comparisons determine all orders up to global reversal. A negative product costs exactly one changed decision. Exhaustive enumeration checked this for every pattern and every single-view relabeling. The order may vary across minutes and views.

## How surprising is the agreement?

| Profiles | Eligible minutes | Compatible | Expected | Excess in points | Upper tail | Cyclic tail |
|---|---:|---:|---:|---:|---:|---:|
| Pulse, wider panel | 82 | 49 | 46.46 | 3.10 | 0.3425 | 0.3418 |
| Spectrum, wider panel | 82 | 68 | 53.12 | 18.15 | 0.0000353 | 0.0000168 |
| Pulse, shortlist | 10 | 7 | 6.60 | 4.00 | 0.70 | 0.80 |
| Spectrum, shortlist | 10 | 6 | 4.60 | 14.00 | 0.40 | 0.40 |

The [#3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) panel contributes 82 of 126 minutes on nine dates after separating the [#3249](https://github.com/DenisSergeevitch/whales2human/pull/3249) shortlist with 10 of 17 on four dates. No eligible decisions tied. Pulse compatibility is 59.76% overall and 52.86% weighting dates equally. Dropping each date gives 57.33–62.32% with excesses of 0.39–4.80 points. Before 5 November it is 39/62. On the wider panel, the measured peak lag has no ties between tracks in all four views on 53 minutes. Its orders reproduce all four pulse decisions in only seven.

The exact reference keeps within-lander decisions fixed and jointly reassigns the two cross-lander decisions among minutes of each date. Compatibility counts agreements between the two pairs' products. A hypergeometric overlap count and a sequential subset count agreed for every date. We combined dates by convolution. Cyclic shifts in UTC order retain runs. Both tails include ties. These references require exchangeable minutes or shifts, assumptions vulnerable to encounter structure.

The prespecified spectral comparison gave the larger excess in the wider panel. Post hoc, spectra were more compatible on eight dates and tied on one, giving 2/512 sign flips at least as favorable for the equal-date contrast. Of 68 compatible spectral minutes only 47 agree with the published assignment all four ways, compared with 33 of 49 for pulses. The shortlist shows no clear replication.

## Scope and replay

The contradiction concerns a particular sorting rule applied to exported decisions. Matching multidimensional profiles can violate it even for one unchanged emitter. Geometry, aspect, noise and upstream selection may all matter. These data cannot count physical cues, identify individuals or validate the published assignments independently. A next test would compare sorted orders with full profiles on fresh encounters with known senders.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) by UNH and JASCO via NOAA NCEI, [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) by Martin and Miksis-Olds. Reused [#3308 exports and definitions](../../experiments/ble-pulse-transfer/README.md). No new audio read. From the root run `python3 -IB experiments/four-orders/analysis.py` with Python 3.12 and the standard library.
