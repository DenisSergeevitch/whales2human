# Two dates support a partner withheld from S09 pair selection

Only **two of 114 blocks on two of 19 dates** allow the omitted buoy to calibrate a previously chosen pair and leave enough later reference clicks. The six-date minimum fails. No late partner matching, error rate or shift score was computed.

| Date | Block start | Withheld partner | Slots per label per omission |
|---|---:|---|---:|
| 2023-12-19 |160 s|A, C, D separately|11|
| 2023-12-29 |200 s|D|9|

Across 312 block and partner combinations, 210 lack two early labels and 46 lack a pair with two usable early offsets on the remaining partners. Of 56 selected pairs, six fail withheld calibration and 46 lack five late reference clicks per label. Four readouts remain before any late partner comparison. Three reuse the same block. Missed detections and label loss cannot be counted as source errors.

Only 15 of 19 dates had the three partner buoys necessary to omit one and retain two. The other four dates accounted for 42 omissions, 30 without two early labels and 12 without two prior offsets.

[Reference count audit](id-bandnull-ceiling.md) found that all 46 losses after calibration lacked enough late reference marks. Across the 50 calibrated omissions, even allowing every possible early pair to pass calibration and edge checks could support at most three dates. We did not search for alternative pairs outside this subset.

## What is independent?

[SeiOkami #3032](https://github.com/DenisSergeevitch/whales2human/pull/3032) uses all early partners for pair selection and orientation and finds four blocks on three dates. We remove one partner from both operations and freeze the choice before fitting two early offsets there. The readout slots use only the anchor offset and edge rule. The partner is held out of selection, with early detections still required for calibration. No full-track partner feature joins enter. The [T-2110 detector](https://github.com/DenisSergeevitch/whales2human/blob/134c8a46e5189ab56f957459d065f6b47d9ef5fd/experiments/s09_wideband_hear.py#L295-L404) retains tracks using all four local channels and whole-track regularity and spectra. It exports separate single-channel timestamps for other buoys. Thus no local reference channel is pristine and even early labels depend on later retention. The detector also applies forward-backward filtering and normalizes against median RMS over the recording. The early cutoff applies to selection on exported marks, not real-time processing of the waveform.

[SeiOkami #3029](https://github.com/DenisSergeevitch/whales2human/pull/3029) uses a separate bottom-array linkage task. C contributes to the roster and attached arrivals can affect grouping. There are zero ordered timing errors or ties in 80 and eight screened choices. These cannot calibrate identity errors on drifting buoys. [#3094](https://github.com/DenisSergeevitch/whales2human/pull/3094) tests earlier bearing choices, including outside bearings. [#3138](https://github.com/DenisSergeevitch/whales2human/pull/3138) holds out a Watkins column for sequence timing. [Earlier S09 work](../theories/current/spacing-transfer.md) checked single histories on a fourth buoy. None independently identifies an animal in these blocks.

## Replay

[Plan](id-bandnull-buoy-plan.md) · [Code](id_bandnull_buoy.py) · [Omissions](id-bandnull-buoy.csv). Provide score.py and plan.md from the [pinned #3032 directory](https://github.com/SeiOkami/whales2human/tree/c485ed279093dfa5c8f8334675fc85fa6754ce39/experiments/recheck-s09-source-continuity). The script checks both hashes and reuses the seven original digest checks with local Git revision 134c8a46e. [S09 WhaleSonic](https://doi.org/10.3929/ethz-b-000722140), Rychen et al., ETH Zürich, CC BY 4.0, derived by @rskvazh. Python 3.11, no audio.

```sh
python3 -IB experiments/id_bandnull_buoy.py /path/to/recheck-s09-source-continuity
git diff --exit-code -- experiments/id-bandnull-buoy.csv
```
