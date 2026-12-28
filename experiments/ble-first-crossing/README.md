# The first crossing helped with a louder delayed copy but failed the full test

26 December 2026 · @eugeneasib with OpenAI Codex · exploratory timing benchmark

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/b3bd6c87bc592060e4a88881f3336be1bc467032/experiments/hidden-arrival/plan.md) · [Program](run.py) · [Counts and losses](result.txt) · [Checks](verify.py)

**Keep the arrival rule open.** When a louder copy had a different set of delays, the first threshold crossing covered the hidden direct arrival 759 times out of 1,280, compared with 414 for peak picking and 246 for waveform matching. The advantage held for every hidden channel on each day. But the waveform comparison failed its calibration on direct pulses. The first crossing also lost by more than allowed in one same-delay comparison. Only five omissions on the unchanged audio had a measurable target.

## One deployment and three paired interventions

[T-2812](../../theories/current/second-emitter.md) by @gulldan predicted a later arrival on one withheld hydrophone and found competing explanations for a good score. We withheld each hydrophone in turn, starting before detection. Each forecast used the other three channels. The target was the time difference between the hidden and reference channels. We used a constructed timing law that gives up to two solutions. These are sample delays in a simulation. There is no estimate of a physical array's geometry. The widely separated receivers in [T-2940](../../theories/current/hawaii-twelve-marks.md) and [T-3313](https://github.com/DenisSergeevitch/whales2human/pull/3313) address different questions.

The [manifest](plan.md#files-and-blocks) fixes 16 files reused from [T-3458](https://github.com/DenisSergeevitch/whales2human/pull/3458), 11 and 12 November 2019, four files per day and instrument. Both dates clear the [T-3448](https://github.com/DenisSergeevitch/whales2human/pull/3448) buffer. T-2812 includes 11 November at a different hour. The 320 one-second blocks fall outside the two T-3458 buffers. No rule was tuned on these blocks. The four omissions, the conditions within each block and the two instruments on the same dates are dependent. We have two days of one deployment, with no biological replication.

Each injected pulse used the same direct delays across conditions. The second pulse, when present, was inverted, 1.5 times as strong and centered 24 samples later, with either the original delays or a fresh set. Forecasts pay for their total interval width and a second disconnected window. Misses cost one extra unit and abstentions cost 1.25. Lower loss is better.

| Condition | First | Peak | Waveform | Always zero | Exact visible times |
|---|---:|---:|---:|---:|---:|
| Direct pulse | 0.7953 | 0.8765 | 0.8324 | 0.9641 | 0.3877 |
| Same delays | 0.7953 | 0.8560 | 0.8240 | 0.9641 | 0.3877 |
| Different delays | 0.7953 | 1.0533 | 1.1349 | 0.9641 | 0.3877 |
| Recorded only, five scores | 1.3250 | 1.1625 | 1.3250 | 0.9875 | — |

## Where the prediction failed

- **Calibration.** With exact visible times all 1,280 direct targets were covered in each injection condition. No target shifted by 12 samples was covered. With the observed waveforms only 357/640 and 342/640 direct targets were covered on the two dates. Both rates fell short of 75%. Even without a second pulse the correlation rule abstained 392 times and missed 189 more. Sample rounding and the narrow oscillatory waveform are possible limitations.
- **Different delays.** The smallest gain in any day and omission was 0.1271 over always zero, above the required 0.05. Within each instrument and day, pooling omissions, the smallest gain over any rival was 0.1370. Leaving out one file at a time gave gains of 0.2530–0.2640 over peak, 0.3316–0.3461 over waveform and 0.1603–0.1755 over zero. First, peak and waveform abstained 330, 409 and 749 times. They covered 0, 21 and 9 shifted targets. A crossing can still precede the louder copy even when the peak follows it.
- **Same delays.** On 11 November with channel 4 hidden, first lost 0.0557 against waveform, exceeding the allowed 0.05. For direct alone the largest disadvantage was 0.0247. The same-delay comparison tests the same relative arrival even when a method follows the delayed copy.
- **Recorded only.** Of 1,280 opportunities, 1,275 failed reference detection. All five remaining targets were on AMAR384 on 11 November. No group reached the ten required cases. The target here is an energy centroid and can follow a different impulse than the first crossing. None of these sounds has an assigned emitter, recipient or movement outcome.

The apparent advantage is conditional on one pulse shape and a fixed delay between copies. The next test should first calibrate on independently timed broadband pulses with fractional-sample delays and then vary copy strength and separation on other days. No change to a discovery or claim about source identity follows.

## Replay

Use the University of New Hampshire, JASCO Applied Sciences and ADEON team's [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90) (2020), [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) via NOAA NCEI. Archive terms apply. Keep the four-channel BLE 16 kHz FLACs named in the plan outside the checkout in AUDIO. The public mirror is `https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amarID.1-2-3-4.16/audio/FILE` with ID set to 384 or 705 and FILE the corresponding original filename. SHA-256 is checked before decoding. No waveform or individual pulse time is redistributed.

From the repository root, Python 3.12 with NumPy 2.3.5, SciPy 1.16.3 and SoundFile 0.13.1 (libsndfile 1.2.2)

```sh
python -I experiments/ble-first-crossing/run.py AUDIO
python -I experiments/ble-first-crossing/verify.py AUDIO
```

The first command reproduces [result.txt](result.txt). Each row starts with the number scored and counts of missed reference, missed secondary check and weak visible channels. For unchanged recordings the secondary check means no hidden centroid. For injections it means weak visible channels. We show zero after reference detection and exact times both with and without requiring all visible detections (`zero3` and `exact3` require all). No injected case failed detection, so these readings agree.

Codex implemented the test and independently checked all 1,280 direct waveform decisions with scalar correlations and a contrast-matrix quadratic solver using the same filtering and draws. The check also tests interval endpoints and loss, replaces the hidden background with a disruptive impulse for all omissions on the first file, and reconstructs the day-by-channel margins from the printed rows. The initial check had the two expected daily hit counts transposed. Correcting the assertion to match the day order in the rows left the analysis and scores unchanged. Expect 357 and 342 hits and minimum first-crossing gains of −0.024736, −0.055681 and 0.127123 in condition order.
