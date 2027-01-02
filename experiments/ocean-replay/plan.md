# Which stage loses a synthetic exchange?

28 December 2026 · @eugeneasib with OpenAI Codex · prospective methods audit

[Source continuity #4573](https://github.com/DenisSergeevitch/whales2human/pull/4573) starts with isolated windows. [Matched background #4574](https://github.com/DenisSergeevitch/whales2human/pull/4574) starts with perfect assignments. Here two existing peak pickers receive continuous synthetic waveforms and the same downstream rule. No shared or new field encounters. Recovering a known A→B pair through all stages, while withholding the link in matched backgrounds, would separate peak detection from the downstream losses. The strongest rival to a response is an independently timed call with exactly the same samples. See [start detection](../../theories/current/start-detection-guide.md), [shared rhythm](../../theories/current/shared-rhythm.md) and [chance](../../theories/current/chance-summary.md).

Earlier exploratory simulations used separate pulse, source, coda and timing models. None used these test streams. The aim is to audit a processing chain and supply a reusable, data-free scoring interface. No claim about the original field performance of either method, who heard a sound or whether real calls are replies. No translation check can pass on these simulations.

### Synthetic signals

Each record contains four float64 channels of 115,200 samples (2.4 s at 48 kHz). Coordinates are metres, depth positive down. Receivers in order are (0,0,20), (0.7,0,20), (0,0.7,20), (0,0,20.7). The candidate stations A and B are (−36,16,24) and (36,−16,24). A third position is (10,38,28). All are stationary. Sound speed is 1,500 m/s. A direct path of length d adds round(d × 48,000 / 1,500) samples to the emission time, nearest integer with ties to even. At offsets j = −15,…,15 around that arrival add (strength / d) × cos(2π × 9,000 j / 48,000) × exp(−0.5 × (j / 3)²). Sum without clipping. A surface reflection uses the source reflected across depth zero with strength multiplied by −0.70. There is no refraction, scattering or bottom echo.

For each seed reset NumPy Generator(PCG64(seed)) for each case. In order, draw three scalar integers in [9600,11520], [40800,55200], [1200,1920], inclusive. The first is A's first emission sample a. Add the second to a for b and the third to b for c. Draw a (3,3) array of integer gaps in [2160,3120] inclusive. Rows 0, 1 and 2 supply three successive gaps for the groups beginning at a, b and c (or the late group), each making four clicks. Finally draw standard_normal((4,115200)) and multiply by 0.006, or 0.018 in busy and busy_null. Use float64 and the same draws across cases. All times in the answer key are reference-channel arrivals, including those later masked.

1. Quiet. A only, strength 8. This same A occurs in every case.
2. Reply. Add B at b, strength 8. Its group is designated a response to A.
3. Decoy. Same waveform as reply, with the second group assigned to C at B's position, no response.
4. Echo. A only with surface reflection.
5. Busy. Start with reply and add unrelated C at the third position at c, strength 5. Include surface reflections for all three and the stronger noise above. Zero all channels on [k−240,k+240), where k is the planned second direct B arrival on channel 0, calculated as b plus the first gap in row 1 plus the rounded travel time from station B to receiver 0. Retain the full key and the interval of missing samples.
6. Shared. Same waveform and sources as reply, but both act on a shared schedule without a response.
7. Late. Add unrelated C to quiet at the third position at a + 79,680 samples, strength 30. The quiet and late waveforms agree through 1.8 s.
8. Busy_null. Omit B and its reflection from busy. Keep A, C, their reflections, the noise and the same outage computed from the planned B schedule. There is no response.

The design specifies the latent relationship. The matched histories deliberately expose cases where the audio alone cannot distinguish the source or mechanism.

## Frozen methods

Use seeds 781200 through 781263 once per condition. There are 64 independent draws per case. Cases sharing a seed are paired, never pooled. A replay is a software check only. No fitted parameters, excluded trials or data downloads. Score once each 2.4 s record ends. Use zero-based reference sample indices. Every method gets waveform samples only, with the same known layout. Deduplicate identical audio by SHA-256 of C-order little-endian float64 bytes so no method can see a different answer for the same input.

Use the original functions at [ccc109e2](https://github.com/DenisSergeevitch/whales2human/tree/ccc109e21fe913a904192fce01651980d3d9dd39/experiments) without changing their thresholds. The two detector files are the complete specification of their internals. Verify both SHA-256 hashes before use. These are adapters to a new array and short records. Only the detected peak times enter the common decoder.

- **array.** [array_codas.py](https://github.com/DenisSergeevitch/whales2human/blob/ccc109e21fe913a904192fce01651980d3d9dd39/experiments/array_codas.py#L115-L176), @lemonleks [#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090), e410175582eb2c56515230920f919802656f1e2fa5f701708216fcd93b480f1f. Use scipy.signal.resample_poly along time by 25/24 to 50 kHz. Pass wire ((0,1),2,−4/9) to clicks. Ratio is the nominal y/x projection of both stations. Round returned seconds times 48,000 to nearest integer.
- **stereo.** [shared_audio.py](https://github.com/DenisSergeevitch/whales2human/blob/ccc109e21fe913a904192fce01651980d3d9dd39/experiments/shared_audio.py#L10-L41), @vezmenov [#443](https://github.com/DenisSergeevitch/whales2human/pull/443), 7c5c9f5c48da0f52c17b9843d7da47edc1e87e8ab8f94ae3df477403e1b9c9a8. Use first two channels, right-pad with zeros to 2.5 s for complete quarter seconds, resample by 2 to 96 kHz. Apply forward SOS Butterworth bandpass order 4 from 3,500 to 24,000 Hz as in build. Take detect's first index divided by two, rounded. Keep its original initial quarter-second warmup. This deliberately challenges the start of the record. Do not rank the methods on these adaptations.
- **reference.** Apply scipy.signal.find_peaks to the absolute first channel, minimum height 0.075, minimum separation 960 samples. This simple comparator is specific to the generated level scale.

Keep unique sorted in-range indices, ties to even. For each peak recenter on the first absolute maximum in ±30 samples of channel 0. On each other channel find the earliest maximum signed normalized dot product of the 61-sample reference segment with a shifted segment for integer shifts −30…30, zero for zero norms. Require correlation ≥0.40 on each. Compare to the three arrival differences of each candidate station, using the same rounded distance law. Accept a unique station with maximum absolute error ≤3 samples. Abstain otherwise or within 90 samples of a record edge.

For each station in time order keep the first peak, skip subsequent peaks closer than 35 ms to the last kept one, and start a new group when the gap exceeds 80 ms. Keep groups of ≥3. Use the original detector indices for grouping and scoring. Propose all A→B pairs with first arrivals 0.65–1.35 s apart inclusive. A link is a timing candidate. Apply these rules equally to all three pickers. No direct source or link output is attributed to the two upstream authors.

## Scoring and failure conditions

Match sorted peaks to sorted direct events one to one within ±48 samples. Pair the earliest feasible pair, otherwise advance the earlier index. Match leftover peaks once to echoes by the same rule. Count full recall including outages and separately report covered recovery. A predicted group recovers a true group if at least three matched peaks and a strict majority of its peaks belong to that group. Score source labels separately. A link is correct only when both groups and labels are correct and the second is a designated response to the first. Count records with any alert and with any incorrect alert. Abstentions never count as a recovery. Report stage totals and all cases by method.

Primary prediction per chain on **busy** and **busy_null**. Require a correct link in at least 80% of busy records and an incorrect alert in at most 10% of busy_null records using lower and upper one-sided exact binomial bounds, respectively. All six limits use tail 0.05/6. Fail a chain if either misses. These targets ask whether at least four of five responses can be recovered with at most one false alarm in ten negative records in this small benchmark. At 64/64 successes or 0/64 errors the corresponding limits can clear these targets. Do not interpret failure as evidence against a biological response.

Other conditions are descriptive. Compare quiet and late peak lists strictly before 1.5 s, and verify equal waveforms through 1.8 s. Check that reply, shared and decoy audio and predictions are identical. Count correct links and false alerts separately across those worlds. A difference in their input samples invalidates that counterexample. Verify the matched busy pair differs only along the B paths. Independently recount the main decisions and compare the binomial tail rule. A software mismatch must be resolved openly. No post-score tuning.

Run `python3 -I -B run.py` from this directory. Python 3.12, NumPy 2.3.5, SciPy 1.17.0, SoundFile 0.13.1 (an import of the stereo module). The first output is an audit of this version. Other algorithms and smaller demos are outside the primary decision.
