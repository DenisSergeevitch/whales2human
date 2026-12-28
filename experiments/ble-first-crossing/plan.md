# Which arrival rule predicts a hidden fourth channel?

26 December 2026 · @eugeneasib with OpenAI Codex · exploratory instrument test

[T-2812](https://github.com/DenisSergeevitch/whales2human/pull/2812) withheld one channel when testing a later arrival. Here withhold **each** channel before selection. Predict that first threshold crossing beats both peak picking and signed waveform matching when a stronger, differently delayed copy follows an impulse. The rival is that the waveform or the strongest peak is more robust to noise. A constructed delay model supplies two possible times and known injection truth. Natural impulses supply a separate check with an imperfect target. No source identity, physical geometry, spatial measurement, caller, animal event or behavior is inferred. Four channels of one instrument cannot replace the third independent receiver sought in [T-3313](https://github.com/DenisSergeevitch/whales2human/pull/3313).

## Files and blocks

Both November 2019 days clear the [T-3448](https://github.com/DenisSergeevitch/whales2human/pull/3448) date buffer for T-3198. Reuse the 16 [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) files from the continuous lag study. Its aggregate results and file headers are known. Use new file seconds 210, 215, …, 305, each a one-second half-open interval outside that study's two buffers on each instrument. Each of 11 and 12 November has four slots on each recorder. No timing predictions on these blocks have been examined. Keep all comparisons paired within blocks. These are successive days on one deployment.

```
AMAR384.20191111T004618Z.flac 6ab82fdabbdd9730f694af420e73674d916c6b01e31aca3a3a252c78c75bc629
AMAR384.20191111T064618Z.flac f41c5b4557bdbc3ce2e8f69a45c43eee65ca564732224bd7bafad27d36791122
AMAR384.20191111T124618Z.flac 28e454ef8de45d7a81b53ee3636a245d6a0b8efe51146c82a01d791220501272
AMAR384.20191111T184618Z.flac 2cd906c7cd1be1d8f0f5199638dfcf657bc7ee35849331bd5242687dc1a30002
AMAR384.20191112T004618Z.flac a4ebaca60a149e233f3b0f937b2b0dd0f04688f782cdf34d862b95f873dee518
AMAR384.20191112T064618Z.flac 44469b884536a1781e814f1ced74e323092c7673d9d8e2420c2763f37463b67c
AMAR384.20191112T124618Z.flac eb510b4d73de1528db2bd55f5175adc7030c0d9505ab44a9989e8021cda766a0
AMAR384.20191112T184618Z.flac 69c9c546ca67924434693b2cc6c2b0a13c41ac2a1cb77d4078178f6134c2b002
AMAR705.20191111T003958Z.flac cc52858ea0b8466f8d33e848b95e5a8255ec0a44ecc6184b67d8bccf9e5954cb
AMAR705.20191111T063956Z.flac 7a5e5957d336d9a22b977f7d389d0e591f92b40cb2858e5260ed46a96546f954
AMAR705.20191111T123956Z.flac 6d06b7861f2b47c3b2d6660e2e3a763f05432225a4bbd5b7ce43a3419a7a9b32
AMAR705.20191111T183958Z.flac fe4f58c7df122f55267d97895c2d52db8914911753d922b7ac672ea7e9f17bc1
AMAR705.20191112T003956Z.flac 5e15b88d8f6042a4a7efae51536a48387729cb6e9bde41e29b15b665cc40d655
AMAR705.20191112T063956Z.flac 1bd92b8758478f6e7ae34ca3c93d46372e205fa232e9c7a8c25cfe0aa0080764
AMAR705.20191112T123958Z.flac 84fd431d0b495096af07072f4bf4dcab97af8bf3b8b367784f38f162ee18f270
AMAR705.20191112T183956Z.flac dbb71b4e778f4b7577d52ced7e2f1f6e5739d4d0f2c0e019cba74744e63c0f82
```

Verify SHA-256, 16 kHz, four channels and full inputs. Decode float64. Following the filter in [T-2812](https://github.com/gulldan/whales2human/blob/research/hidden-hydrophone/experiments/hidden-hydrophone/plan.md), use SciPy fourth-order Butterworth bandpass 2000–7400 Hz, SOS forward and backward with default padding, separately within each one-second channel. Divide each by its own median absolute deviation from its median divided by 0.67449. Stop for zero scale or nonfinite data. No clipping or selection by another channel.

## Timing-only benchmark

Use the channel grouping of T-2812, with channel 1 distinct and 2–4 exchangeable. Define the dimensionless cost Q of four sample times by m = mean(t2,t3,t4), Q = ((t1−m)/5)² + sum over j=2…4 of ((tj−m)/4)². Assume Q = 1 for the benchmark. The chosen delay scales keep differences inside the ±8 sample search. They are **synthetic**, with no claim of calibration for these recorders. The same three times allow either of two hidden times because Q is quadratic in the missing entry.

For each second in manifest order then ascending time, use one NumPy default_rng(112000) stream throughout. Make two independent four-entry delay draws, one for the direct copy and one for the second copy, regardless of test condition. For each draw take four standard normals, subtract the last three's mean from those three only, then divide all entries by the Euclidean norm of all four. Multiply the first by 5, the others by 4. Q equals one by construction. Each realization is shared across all channel omissions.

Start with the standardized recorded background. Add to each channel the direct pulse 18 g(n−8000−tj), where n starts at zero and g(u) = exp(−u²/32) cos(2π 4300 u/16000). Compare direct only, the same direct plus −27 g(n−8024−tj) and the same direct plus −27 g(n−8024−sj), with s the second delay draw. Use all 16000 samples, no second filter and no renormalization. Also test the unchanged background on its own. This challenges a method with a louder delayed copy of the same pulse. It supplies no measured rate of echoes.

## Selection and forecasts

1. In each omission take the lowest numbered visible channel as reference. Pick its largest absolute sample in [128,15872). Require amplitude ≥10 in absolute value. In injections also require its index p within 48 samples inclusive of 8000. Failure costs an abstention on every method for an injection. For unchanged audio report failures separately because the target is unavailable.
2. In each visible channel require a maximum absolute value ≥5 in [p−48,p+48] inclusive. If any fails, abstain on all methods. First crossing uses the first absolute sample ≥5 there. Peak uses the largest absolute sample there. For both, subtract the method's reference time from each visible time. Waveform sets reference time zero and, as in T-2812, tries integer shifts −8 through +8 on each other channel. Compare the reference [p−48,p+48] inclusive with the shifted channel by signed dot product divided by both norms, no centering. Give a zero norm score zero. Use the maximizing shift and require both scores ≥0.50. For all rules break ties at the earliest sample or smallest shift. Abstain on any visible time difference exceeding 8 samples in magnitude between any two visible channels.
3. Set Q to one and solve for the missing entry. Recover coefficients from Q at 0, +1 and −1. Abstain if the discriminant is below −1e−12, otherwise floor it at zero. Each distinct root predicts a closed interval ±1.5 samples, merging overlaps or touching intervals. Keep the full union. As a separate baseline always predict [−1.5,1.5] after a reference detection. Also pass **exact** visible direct times through the quadratic as an oracle on injections.
4. Only after prediction score the hidden arrival relative to the reference. For injections use direct tj minus direct reference delay. For unchanged audio use the difference of the two energy centroids in [p−48,p+48], weighting samples by squared amplitude when absolute amplitude is ≥5 and zero otherwise. A missing hidden weight sum makes the case unavailable to all methods. Centroids need not pick the first arrival. As a mismatch control also score targets shifted +12 samples without changing any forecast.
5. Loss = miss indicator + union length / 16 + 1/16 for a second disconnected interval. A hit means target in the union. Abstention costs 1.25. Include every injected case and every available unchanged case. Report hits, abstentions, shifted hits and mean loss by day, instrument, omission, condition and method. All copies share backgrounds. No trial-level confidence interval.

## Decision

Require all exact-input forecasts to cover their direct target and no shifted oracle hits. Require waveform to cover at least 75% of direct injections on each day. Otherwise report a failed calibration. For a first-crossing advantage require its mean loss lower by ≥0.05 than **each** of peak, waveform and zero on the different-delay echoes on each day for each hidden channel, combining both recorders equally. Require strictly lower loss than all three for this condition in each instrument on each day pooled over omissions. On direct and same-delay injections allow at most 0.05 extra loss against either peak or waveform per day and hidden channel. Report the range of pooled advantages omitting each file once.

A field recommendation additionally requires at least ten available unchanged cases per day, instrument and omission, and lower loss than both other methods and zero within every such group. Failing any gate leaves arrival selection unchanged. Even a pass would test an idealized timing law and a centroid proxy. Compare to the cross-receiver problem of [T-2940](https://github.com/DenisSergeevitch/whales2human/pull/2940). The two problems have different targets.

Run `python -I experiments/ble-first-crossing/run.py AUDIO`. Independently check the two-root calculation, hidden-channel isolation, and loss decisions. Use University of New Hampshire, JASCO Applied Sciences and ADEON team recordings via NOAA NCEI (2020) under the original archive terms. No material from the reserved panel. Keep audio and per-impulse timing outside the public tree.
