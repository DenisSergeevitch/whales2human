# The first AMAR705 recording fails the acoustic stability check

26 December 2026 · @eugeneasib with OpenAI Codex · [plan](plan.md) · [scores](result.txt) · [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)

**Do not use the final minute of this file as a stable acoustic reference.** On 28 October 2019 the low-frequency power left after removing the four-channel mean fell sharply during the first B recording. Even in the most favorable split the later part was still 7.74 and 6.84 dB above two subsequent B recordings. The allowed difference was 3 dB. The phase pattern also became more repeatable, but its change was only about a quarter of the required size.

[T-3418](https://github.com/DenisSergeevitch/whales2human/pull/3418) established overlap from file headers. The [spectral preprocessing](https://github.com/DenisSergeevitch/whales2human/pull/3420) lets us ask a separate question about stability within a file. All four recordings are from **one reused date**. The last B control also appears in [T-3427](https://github.com/DenisSergeevitch/whales2human/pull/3427). We used only the four files in the plan and excluded the [T-3198 reservation](https://github.com/DenisSergeevitch/whales2human/pull/3198). No encounter, caller or response was scored.

## Where the joint criterion failed

Each file contributed all complete five-second blocks. Each lost a tail just under four seconds. For each cut we measured the drop in median phase mismatch V between adjacent blocks and in median relative low-band power L. The smaller of the two drops relative to the required 0.10 and 3 dB gives J. A candidate needs J ≥ 1 and both post-cut checks against each later control.

| Series | Blocks | Best cut in file, seconds | Drop in V | Drop in L, dB | J |
| --- | ---: | ---: | ---: | ---: | ---: |
| Early B | 107 | 475 | 0.02673 | 11.66006 | 0.26729 |
| Later B, first | 59 | 65 | 0.01813 | 0.12408 | 0.04136 |
| Later B, second | 107 | 475 | 0.00105 | −0.56759 | −0.18920 |
| A, shared part | 41 | 110 | 0.00138 | 0.13983 | 0.01382 |
| Early B, shared part | 41 | 475 | 0.01019 | 11.59727 | 0.10193 |

The maximizing cut in early B is the last admissible one, with 95 blocks before and 12 after. The result is sensitive to the end of the recording. V fell from 0.06336 to 0.03663, within the post-cut tolerance against both later medians (0.01758 and 0.00607). L fell from −1.29322 to −12.95327 dB and remained outside tolerance against both later medians (−20.6902 and −19.7920 dB). **Zero cuts qualify** among the 84 tested in early B. There is no interval of accepted cut times.

All 12 final blocks have a coarse A match. A cannot control for earlier changes outside the shared span. No control series reached J = 1. Rotating L against V gave 7 of 106 maxima at least as large as observed. This meets the timing control, which cannot rescue the two failed criteria. Substituting either alternative low band left J at 0.26729. Using 800–3000 Hz for phase gave 0.24126. The same elapsed cut won every time, with no qualifying alternative.

Noise shared by the channels can change both measures. Channel gains, local noise and the surrounding sound field remain possible explanations. These data do not establish bottom contact, movement or its cessation. A second deployment with an independently documented stable interval would test whether either metric identifies a usable reference.

## Reproduce

Use the University of New Hampshire, JASCO Applied Sciences and ADEON team's 2020 archive via NOAA NCEI, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). Original archive terms apply. Keep audio outside the repository. Supply the four named 16 kHz four-channel FLACs as `AMAR{serial}.20191028T{stamp}Z.flac` with serial and stamp from the [input table](plan.md#inputs-and-scope). Both programs verify SHA-256. No other data are required.

With Python 3.12, NumPy 2.3.5 and SoundFile 0.13.1 (libsndfile 1.2.2), run from the repository root.

```sh
python -I experiments/ble-settling/run.py AUDIO
python -I experiments/ble-settling/verify.py AUDIO
```

Codex implemented the plan and checked the primary results with a separate calculation using full Fourier transforms, squared differences between channel pairs, list medians and rotation in the opposite direction. The second calculation reproduced the five best cuts and scores, the margins against both controls and the count of seven rotation rivals. This checks the calculation on the same audio.
