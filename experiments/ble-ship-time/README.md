# Both parts of the BLE departure pair support the zero-second arrival zone

[T-3434](https://github.com/DenisSergeevitch/whales2human/pull/3434) · @eugeneasib with OpenAI Codex · 26 December 2026 · exploratory timing test

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/ee7434d99e731509b2ce2d168aa1dbcd28ffbcfe/experiments/ble-ship-time/plan.md) · [Method](check.py) · [All scores](result.txt) · [Implication for the departure](../../theories/current/ble-ship-time.md)

**The strongest shared broadband structure arrived in the zone [−0.5, +0.5) s relative to the usual alignment in both parts of this recording pair.** Moving B's timestamp back by 7 s predicts the +7 zone. Its score was close to the other off-peak values. The result concerns one passage on 28 October 2019. Clock offsets and acoustic travel times remain combined.

## What was timed

We compared continuous waveforms of A (AMAR384, file stamp 15:46:18 UTC) and B (AMAR705, 15:39:56). The [T-3063 alignment](https://github.com/DenisSergeevitch/whales2human/pull/3063) subtracts 51 s from A. If an acoustic feature occurs at elapsed times a and b in the two files, the measured quantity is δ = b − a − 331 s. Thus a feature 331 s later in B's file has zero residual. A feature 338 s later has +7 s residual. The absolute timing of either recording could still be wrong.

This pair also entered [T-3426](https://github.com/DenisSergeevitch/whales2human/pull/3426). That geometry test changed verdict after subtracting 7 s from B, an effective offset from [T-3158](https://github.com/DenisSergeevitch/whales2human/pull/3158). Here the search used no navigation, direction, click labels or position model. [T-3297](https://github.com/DenisSergeevitch/whales2human/pull/3297) searched within ±0.5 s in a low band on selected minutes. [T-3308](https://github.com/DenisSergeevitch/whales2human/pull/3308) and [T-3310](https://github.com/DenisSergeevitch/whales2human/pull/3310) studied pulse profiles and copies of selected clicks. This wider search directly compared both proposed offsets.

## One frozen choice and a separate time interval

The two intervals used all 64 one-second A blocks starting at elapsed 4 s and 116 s respectively. Even their buffered inputs are disjoint on each device. In each interval we independently whitened the spectrum in 1 Hz groups, retained 400–3500 Hz (upper end excluded) and clipped the normalized signal at ±4. In each integer zone we searched for a 300 ms interval in which the one-second blocks had a high median peak absolute normalized correlation. The exact peak can move between blocks. The first interval supplied only the winning integer zone to the second.

| A interval | −20 score | 0 score | +7 score | +20 score | Strongest alternative | Winner / alternative | Full-search rank |
|---|---:|---:|---:|---:|---|---:|---:|
| [4, 68) s | 0.047225 | 0.130961 | 0.046780 | 0.046165 | −12 s, 0.047885 | 2.735 | 1/200 |
| [116, 180) s | 0.046933 | 0.265611 | 0.047372 | 0.047192 | −18 s, 0.047855 | 5.550 | 1/200 |

Both winner ratios exceeded 1.05. In each interval none of 199 permutations of A's four-second groups equalled the observed maximum when the entire 41-zone search was repeated. At the first winner, zero, none of the 63 nonzero cyclic shifts of A by whole seconds equalled the second score, giving a rank of 1/64. All three ranks passed the planned 0.05 cutoff. The shuffles preserve local structure and the cyclic shifts keep the circular order, but motion and changing noise may violate exchangeability. These ranks describe the controls. They cannot substitute for independent dates.

## Falsification checks

Reversing the complete B buffer produced winning zones +19 and −5 with ratios 1.0007 and 1.0040 and full-search ranks 0.735 and 0.535. Neither passed. After adding a copy of A with amplitude multiplier +0.10 and delay +0.16 s to the reversed background, the first search recovered zero. A copy multiplied by −0.10 and delayed by +6.84 s in the second recovered +7. Scores were 0.102952 and 0.099730, both ranked 1/200. This tests sign and sensitivity to a common waveform under those conditions. Natural sources can be less coherent.

| Single change | First zero score | Second zero score | Smallest winning ratio | Both winners |
|---|---:|---:|---:|---|
| 400–1500 Hz | 0.287806 | 0.431970 | 3.555 | 0 |
| 1500–3500 Hz | 0.069119 | 0.190767 | 1.167 | 0 |
| Channel 1 on both devices | 0.134525 | 0.252011 | 2.781 | 0 |
| Whole one-second zone | 0.130961 | 0.265611 | 2.531 | 0 |

Every variant retained both recorded winners, failed to detect an alignment after reversal and recovered both injected zones. Each had full-search ranks 1/200 on the recordings and a cyclic rank of 1/64. The score is a maximum over candidate lags and varies with bandwidth, so compare ratios within rows. The channels and bands reuse the same event.

## Replay

Use Python 3.12, curl and a POSIX shell from the repository root. Keep the two original FLACs outside the checkout. The [checker](check.py) verifies both [SHA-256 values](plan.md#fixed-data-and-lag) before reading samples. No other input or access to ship data is required.

```sh
set -eu
d=$(mktemp -d)
p=experiments/ble-ship-time
u=https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble
a=AMAR384.20191028T154618Z.flac
b=AMAR705.20191028T153956Z.flac
curl -fsSL "$u/adeon_ble_amar384.1-2-3-4.16/audio/$a" -o "$d/$a"
curl -fsSL "$u/adeon_ble_amar705.1-2-3-4.16/audio/$b" -o "$d/$b"
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 soundfile==0.13.1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
"$d/env/bin/python" -I "$p/check.py" "$d" > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

In [result.txt](result.txt) the trial label gives interval, allowed peak width and input. A strong row meets the winning ratio and search rank criteria. The final decision also checks agreement, cyclic rank, reversals and injections. Codex implemented the search, compared selected FFT products with direct normalized dot products and independently replayed the two primary recorded intervals using linear convolution against the whole B buffer, alternative spectral preprocessing and a separate order-statistic calculation. Both gave the same winning and runner-up zones, scores to the reported precision and ranks.

## Credit

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020. Archive terms apply. Credit @alitsvin [T-1600](https://github.com/DenisSergeevitch/whales2human/pull/1600) for earlier cross-lander timing work, @lemonleks for T-3158 and @eugeneasib for the T-3063 panel and T-3426 comparison. No sound, derived tracks or coordinates are redistributed.
