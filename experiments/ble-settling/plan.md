# Does the first AMAR705 recording reach a stable acoustic regime?

26 December 2026 · @eugeneasib with OpenAI Codex · exploratory instrument audit

The earlier coverage audit T-3418 found simultaneous recording by A and B after deployment. T-3427 examined a later B file. Here the distinction is a sustained reduction in both low-band channel differences and the variability of phase across adjacent blocks, against the alternative of a common change in surrounding noise. This can flag when the acoustic input stabilizes. It cannot identify a physical cause, time of bottom contact or absence of movement. No spatial measurements, source localization, navigation or animal behavior are used. A previous proposal involving navigation was withdrawn before analysis. Only catalogue entries, audio headers, file hashes and published summaries have been examined for this task.

## Inputs and scope

Use only the following four-channel 16 kHz archive recordings from SADEON on 28 October 2019. SHA-256 and file metadata define the selection. All are one reused date. A is AMAR384, B is AMAR705. The first two files form the early pair identified from header overlap. The later B recordings serve as controls on the same instrument. Exclude every other recording, including the T-3198 reservation. This analysis needs only the four permitted local audio files. Never output sound, per-channel phases, event series or station metadata.

| Input | UTC stamp of file | SHA-256 |
| --- | --- | --- |
| A | 150618 | 28253f153a59d9be86a954c0b0e8b84261e64c089b9e407f9bd80a7d63f2e3de |
| B | 145956 | fe1eec8206a481f33faadc48f007a59c67119938db436ad62cdf811cdbf31c1a |
| B | 151956 | eecfd36f355730c34c118135b0f8c4e6916ca791cebfc255b37c1ab88f7565ad |
| B | 153956 | e1a776516e74677c9f566ebd0746944a4c6ed553e3d6282969e6875beb196724 |

## Frozen measures

1. Read float64 in consecutive complete five-second blocks from each file start. Discard incomplete tails. No quality screen. Use the T-3418 file convention A minus 51 seconds, no correction to B. Match each A block midpoint to the closest early B midpoint within 2.5 s inclusive, earlier on ties. These are only coarse corresponding periods. Neither clock enters the within-file statistics.
2. Following the spectral preprocessing of T-3420, use 1024-sample symmetric Hann frames, 512 hop with starts strictly below 80000 minus 1024 (155 frames). Take real FFT. For each of the six unordered channel pairs i < j, each bin from 400 to 3500 Hz inclusive and each block, let C be the frame mean of Fj times the complex conjugate of Fi. Let P = C / (abs(C) + 1e-20). For each adjacent block pair within a series, let V be one minus the mean real part of P times the conjugate of its preceding P over pairs and frequencies. A smaller V indicates a more reproducible pattern. It can also reflect a louder coherent sound. No steering, delay fitting or phase export.
3. In each block take a separate 80000-sample real FFT per channel after multiplying by np.hanning(80000). Over 20–100 Hz inclusive define L = 10 log10 of (power after subtracting the across-channel complex mean at each frequency, summed over channels and frequencies) divided by (total power over the same cells). Floor each power sum at 1e−30. Local mechanical or flow noise might increase this quantity. Environmental noise and channel gains could also affect it.

## Decision and controls

For each series scan cuts between blocks, requiring at least 12 blocks on each side. Compute drops in medians, before minus after, omitting the single V that crosses the cut. Select the earliest maximum of J = min(drop V / 0.10, drop L / 3 dB). These are engineering thresholds of a tenth on the phase similarity scale and roughly a halving of relative power. Require J ≥ 1, post-cut median V no more than 0.05 above the median V of **each** full later B file and median L within 3 dB of **each** later B median. The chosen cut must qualify. Report the number and outer bounds of all qualifying cuts, without assuming that intermediate cuts qualify.

The primary series is B 145956. Controls are the identical scan on B 151956 and B 153956 and on the matched part of A. Scan both matched subsets and report their metrics. For controls a competing change is J ≥ 1 irrespective of post-cut checks. Any such competing change on A or either later B file defeats specificity. A cannot exclude common changes before shared coverage. Hold V fixed and rotate L by each nonzero whole-block circular offset in early B, rerunning the scan. Require strictly fewer than 10% of these offsets to equal or exceed the observed maximum J. This is a descriptive timing control with edge discontinuities, not a p value.

Predict the chosen cut passes all requirements and leaves at least 12 matched B blocks at or after it. If a series has fewer than 24 blocks or a missing value, abstain. If any criterion fails, do not admit this recording as a stable acoustic reference. Even a pass only flags a candidate interval. Repeat changing one factor at a time, replacing the lower band with 30–80 Hz or 20–150 Hz, or the phase band with 800–3000 Hz. Report the cut in elapsed file seconds. Run python -I experiments/ble-settling/run.py AUDIO. Independently recount the selected cuts, margins and rotation count. A single deployment cannot give an encounter-level interval or date a physical change.

Source SADEON, University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, 2020. Original archive terms apply. Only code, digests and aggregate results are shared.
