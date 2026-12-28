# Do continuous acoustic lags transfer across BLE files after the departure?

26 December 2026 · @eugeneasib with OpenAI Codex · exploratory timing audit

[T-3434](https://github.com/DenisSergeevitch/whales2human/pull/3434) found one coarse lag zone in two epochs of the October AR40 pair. The same correction need not hold later. Predict that a **constant total lag** trained on 11 November 2019 will predict the second epoch of each sampled file pair on 12 November within 0.25 s. A linear trend, jumps at file boundaries and changes in the prevailing sound field are rivals. Without independent calibration this can measure only total acoustic lag. No azimuth or position data, animal events, identities, click pairs, response or exposure estimates enter the test.

## Fixed sample

The [T-3448 audit](https://github.com/DenisSergeevitch/whales2human/pull/3448) leaves these two dates clear of the [T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) date buffer. Both are previously studied days on one deployment. Select directly from the [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) catalogue, independently of the T-3063 candidate list. For each day take A (AMAR384) at minute 46 and B (AMAR705) at minute 39 of hours 00, 06, 12 and 18 UTC. This sparse sample covers four time slots per date. It is neither the full overlap nor a random sample. Earlier project summaries, catalogue names, sizes, hashes, durations and reservation metadata were available. The following lags are unexamined.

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

Use A filename time minus 51 s and B filename time as in T-3434. For each file pair let D be this corrected A start minus B start in seconds (329 or 331). A positive residual means the corresponding sound arrives at B later than elapsed A plus D. A zero residual is a separate reference prediction.

## Fixed search

1. Verify SHA-256 and 16 kHz four-channel headers. For A starts a = 10 and 120 s use disjoint 64 s epochs. Read [a−10,a+74) in A and add D to both ends in B. Use channel 3 counting from one. Stop for missing samples, zero buffer or block norm or nonfinite results. No substitutions.
2. As in [T-3434](https://github.com/DenisSergeevitch/whales2human/pull/3434), real FFT each unwindowed float64 buffer independently. Keep [400,3500) Hz. Divide each retained coefficient by the RMS magnitude of its integer-Hz group, zeroing zero groups and all other bins. Invert on an 8000 Hz grid, normalize each buffer to unit RMS and clip to ±4.
3. Split the central 64 s of A into 16 consecutive 4 s blocks. Compare each to B blocks of the same duration starting at the corresponding buffer index plus lag in [−8,8) s on the 8000 Hz grid. Use absolute dot product divided by the two norms, without mean subtraction or wraparound. For every 250 ms interval starting at a multiple of 125 ms and fully inside the search (left included, right excluded), take the maximum in each block then the median over blocks. Choose the largest median S. The lag estimate is the median of the block maximizing lags inside that interval. Take the earliest interval and earliest sample on ties. Runner-up R is the best median from a disjoint interval.
4. As a negative control rerun with B from the opposite slot 12 hours away on the **same date**, using that slot's D and corresponding epoch. Call its best score C. Accept an acoustic estimate only if S ≥ 1.10 R and S ≥ 1.10 C. Also count decoys with C ≥ 1.10 times their own runner-up and C ≥ 1.10 S. The 10% margin is an engineering screen, with no nominal error probability. A file qualifies if both epochs pass. Report both dates including abstentions and descriptive lags of rejected estimates separately.

## Predictions and controls

Use only qualifying training files. Training time t = hours from the first sampled A epoch midpoint, using each epoch's A midpoint. Constant = median of all accepted epochs from qualifying files. For the line take the median pairwise slope between the four or fewer file centres (mean time and mean lag of each pair of epochs). Fit the intercept as the median epoch lag minus fitted trend, i.e. median of residuals. Also compare a file-specific reset predicting the second epoch from the first lag of that same test file. This last model gets extra local information. It does not date a jump or locate anything within a recording gap.

For the late epochs of qualifying test files give individual absolute errors, median, maximum and range of median errors under removal of one test file at a time. Report only descriptive errors if fewer than three files qualify on either date. No model fitting if fewer than two training files qualify. Require at least three qualifying files per date, maximum constant error ≤0.25 s, no rival reducing median error by ≥0.125 s and no accepted decoy on either day for the prediction to hold. Report agreement with zero separately. This resolution concerns transfer at subsecond scale only. No inference for unsampled hours or dates.

- For a positive control add a copy of the 64 s preprocessed central A epoch at 0.12 gain to its corresponding decoy B buffer. Let h be hours from the first sampled A epoch **start** to this epoch start. Map A seconds u in [0,64) to decoy buffer seconds 10 + u + d + 0.07 u/3600, where d = −1.27 + 0.07 h. Use inverse linear interpolation on the 8000 Hz grid, holding the last sample up to the endpoint, zero outside. Do not clip or normalize again. Repeat separately with an additional +0.75 s in slots 00 and 12 and −0.75 s in 06 and 18. Compare against the original decoy C and each injected signal's own R. Require all 16 estimates per injection to pass with absolute error ≤0.25 s against the shift at u = 32. Require the fitted line to beat the constant by ≥0.125 s in median held-out error for drift alone and reset to beat the line by ≥0.125 s for drift with jumps. Otherwise abstain for unverified sensitivity.
- Repeat the natural test including decoys separately in [400,1500) and [1500,3500) Hz. For a stability check in the original band split the 16 A blocks per epoch by the ratio of the largest to the smallest of their four one-second **raw** RMS values. Zero denominator gives infinity. Earliest block first on ties. Use the eight smallest ratios for relatively steady input and the eight largest for variable input. Use the same indices in each decoy comparison. Report agreement and any lost support. These are relative classes and do not identify sources. No variant rescues the primary result.
- Run `python -I experiments/ble-clock-noise/run.py AUDIO`. Independently check peak scoring and file-level comparisons. Keep audio external and publish only aggregate diagnostics. Credit University of New Hampshire, JASCO Applied Sciences, the ADEON team and NOAA NCEI, 2020. Original archive terms apply.
