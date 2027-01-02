# T-5687 · Does a whale's minute-to-minute click-pace shift predict a neighbor's next-minute pace shift beyond own trend and an unheard-future control?

**Verdict:** `NOT_SUPPORTED` · **Stage:** Stage 4 · Listener (reused 4-channel Atlantic seafloor tables; zero discovery or progress-bar change) · **Frozen plan commit:** `49bb54bbd9` · **PR:** [#5687](https://github.com/DenisSergeevitch/whales2human/pull/5687)

## Plain-Language Summary
Earlier studies on the Atlantic seafloor landers ([shared pace](../../discoveries/shared-pace.md), [pace of the hour](../../discoveries/pace-of-the-hour.md)) showed that hunting sperm whales heard at the same time click at a similar overall pace, leaving open whether whales actively follow each other's pace changes from minute to minute. Across **16,531 directed 4-minute transitions** of simultaneously tracked whale pairs (`>= 15°` apart) spanning **303 `(recorder, day)` clusters** and **8 Atlantic sites** (`experiments/whale-minutes/`, [T-2986](../../tools/whale-minutes.md)), adding Whale `A`'s prior minute-to-minute pace shift `dA(t)` slightly **worsens** out-of-sample prediction of Whale `B`'s next-minute pace shift `dB(t+1)` relative to `B`'s own prior shift `dB(t)` (`-0.0145%` pooled MSE gain; cluster mean `delta_causal = -1.74e-6`, `p = 0.8763`) and shows **no causal advantage over an unheard-future negative control** `dA(t+2)` (`delta_net = +6.53e-6`, `p = 0.5579`). Every sensitivity check (`G1`–`G4`) agrees.

## Results (Leave-One-Cluster-Out Cross-Validation)
| Spec | Clusters | Directed quads | Pooled causal MSE gain | Cluster `delta_causal` (`p`, pos) | Cluster `delta_future` (`p`) | Net `causal - future` (`p`, pos) |
| :--- | ---: | ---: | ---: | :--- | :--- | :--- |
| `P1` (All paced quads (`angle >= 15°`, `(recorder, day)` LOCO)) | 303 | 16,531 | -0.0145% | `-1.74e-06` (`p=0.8763`, 157/303) | `-8.26e-06` (`p=0.0351`) | `+6.53e-06` (`p=0.5579`, 172/303) |
| `G1` (Confirmed sperm-whale days (`kind == 'sperm'`)) | 262 | 11,977 | -0.0204% | `-6.89e-06` (`p=0.0001`, 119/262) | `-2.09e-05` (`p=0.0747`) | `+1.40e-05` (`p=0.2696`, 145/262) |
| `G2` (Distinct body sizes (`|pulses_A - pulses_B| >= 0.5 ms`)) | 150 | 1,659 | -0.0915% | `-1.07e-04` (`p=0.3158`, 73/150) | `+1.20e-04` (`p=0.2828`) | `-2.27e-04` (`p=0.1714`, 64/150) |
| `G3` (Wide angular separation (`angle >= 45°`)) | 196 | 7,503 | -0.0308% | `-1.27e-05` (`p=0.0001`, 68/196) | `-2.76e-05` (`p=0.0040`) | `+1.49e-05` (`p=0.1165`, 87/196) |
| `G4` (Leave-one-site-out across all 8 Atlantic sites) | 8 | 16,531 | -0.0107% | `+1.22e-05` (`p=0.2326`, 5/8) | `-1.23e-05` (`p=0.0969`) | `+2.45e-05` (`p=0.1547`, 4/8) |

*Concurrent diagnostic (`dA(t+1)` predicting `dB(t+1) | dB(t)`):* `P1` pooled gain `-0.0380%` (`delta_conc = -1.30e-5`, `p = 0.2047`), confirming no linear minute-to-minute pace-change coupling even within the same minute.

## Interpretation & Scope
- Input integrity: `days.csv` SHA-256 `9f1f97a08cf1c7fa24d7ef6005dd4498e98439e92cf1169a066c951343f3bb80` and combined 96-file `.csv.gz` manifest SHA-256 `bac440e42da7cd78d51773b994506754055241944315ca511c6d08dde5ed6896`.
- Adding a neighbor's prior minute-scale pace shift adds only estimation noise out of sample (`-0.014%` to `-0.091%` pooled MSE across `P1` and `G1`–`G4`), and on `G1` (`kind == 'sperm'`) and `G3` (`angle >= 45°`) the causal model is significantly *worse* than `B`'s own trend alone (`p = 0.0001`).
- No discovery or translation check changed.

## Strongest Limitation & Next Decisive Test
- **Strongest limitation:** One-minute medians smooth over sub-minute interactions (e.g., rapid click-to-click adjustments, brief pauses, or buzz onsets occurring within 5–30 s), and `experiments/whale-minutes/` does not include social codas or fine-scale click-level timestamps.
- **Next decisive test:** Test whether discrete, rapid acoustic state transitions (e.g., buzz onset, pause onset, or slow-click emission) predict a localized neighbor's sub-minute behavioral shift on click-level multi-hydrophone or newly collected synchronized multi-tag recordings, using the same own-history + unheard-future control design.

## Reproduction
Both `score.py` and `check.py` are pure Python 3.11+ standard library (`CHECK_PASS max_diff=4.055e-17`). No external downloads are required.
```bash
D=$(mktemp -d)
python3 experiments/sadeon-causal-vs-future-pace-shift/score.py --self-test
python3 experiments/sadeon-causal-vs-future-pace-shift/score.py --json-out "$D/sadeon-causal-vs-future-pace-shift.json"
python3 experiments/sadeon-causal-vs-future-pace-shift/check.py --json-in "$D/sadeon-causal-vs-future-pace-shift.json"
```
