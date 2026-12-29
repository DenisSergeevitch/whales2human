# T-2122 · Checking the pilot from sound

[Result](pilot.md) · [Plan](pilot-plan.md) · [Offline analysis](pilot.py) · [Optional verifier](pilot_audio.py)

The [routine replay](pilot.md#replay) needs no recordings. The steps below let another analyst check the ten measured rows from original sound. This is an **unmasked** verification written after scoring. It uses no private sheet or key.

## Inputs

Use the [AEON archive](https://doi.org/10.25921/3xxc-dy12) credited in [S-AEONL](../../../SOURCES.md#s-aeonl-aeon-slow-clicks) and [S-AEON](../../../SOURCES.md#s-aeon-aeon-recordings). University of New Hampshire and JASCO Applied Sciences, NOAA NCEI, 2025. Original terms apply. The 288 FLACs total 14,026,199,958 bytes (36.24 hours of intermittent coverage). Keep them outside the checkout.

1. Reconstruct the sample using [the ten quotas](pilot-plan.md#which-recordings). In [pilot.py](pilot.py), the second return value of `frame()` maps (season, role) to selected UTC epoch hours and their uses. The season key is the deployment start year, even for recordings in the following calendar year.
2. In the public `noaa-passive-bioacoustic` bucket use the folder `aeon/audio/aeon1-nec/aeon_aeon1-nec_DEVICE.1-2-3-4.16000/audio/` with DEVICE in lowercase. For each selected hour take the three `DEVICE.YYYYMMDDTHHMMSSZ.flac` starts in that UTC hour, here with DEVICE in uppercase. Use AMAR700 for season 2023 and AMAR370 for 2024. The coordinator used this naming rule from the [upstream loader](https://github.com/DenisSergeevitch/whales2human/blob/751b74b29f36d54f809c0e4d97a8556eec933e26/experiments/slow-listeners/slow.py#L302-L313). Downloading the matching files to one local directory with original basenames is a manual step.
3. The verifier checks the SHA-256 of the concatenation of the 288 binary SHA-256 digests in chronological order across both deployments. The expected digest comes from the original transfer receipts. It also checks the four scoring source files against the [pinned version](https://github.com/DenisSergeevitch/whales2human/tree/751b74b29f36d54f809c0e4d97a8556eec933e26/experiments). A mismatch stops the comparison.

From the repository root use a separate Python 3.12 environment. Set `AUDIO` to the directory containing the files. The program uses a single process, reads one recording at a time and makes no network requests.

```sh
python3 -m pip install numpy==2.2.6 scipy==1.15.3 numba==0.61.2 llvmlite==0.44.0 soundfile==0.13.1 cffi==2.1.1 pycparser==3.12
python3 -IB experiments/slow-audience/hour-coverage/pilot_audio.py "$AUDIO"
```

Expect agreement on all ten cells and the totals for the 96 first-file screens. The original masked run scored all 288 files and a local replay checked all saved outputs against their digests. This optional wrapper was checked on synthetic silence and a synthetic click train. A second run of all 288 FLACs through this wrapper remains open.

An analyst with their own frozen score sheet can instead run `python3 -IB experiments/slow-audience/hour-coverage/pilot.py --check-scores "$SCORES"`. Supply a local CSV with columns `season,epoch_hour,order,status,bearings`. Use orders 1–3 by UTC start, status `scored` and space-separated integer centers in degrees before caller exclusion. Only a successful blank gets an empty bearings field. Expect an exact match of the ten aggregates. Keep individual rows local.

## Acoustic rule used on 27 December

- Decode four channels at 16 kHz as float32. Apply [lander.quiet, detect and usable](https://github.com/DenisSergeevitch/whales2human/blob/751b74b29f36d54f809c0e4d97a8556eec933e26/experiments/adeon/lander.py#L138-L209) as in [slow.clicks](https://github.com/DenisSergeevitch/whales2human/blob/751b74b29f36d54f809c0e4d97a8556eec933e26/experiments/slow-listeners/slow.py#L302-L313). A quiet file has fewer than six 10 ms blocks over 16 times the estimated noise on channel one. Otherwise use the default 2–7.6 kHz detector (energy over 15 times the noise estimate, 8 ms minimum separation, 96 samples from −24 to +71 relative to the peak, maximum lag 9 samples). Keep delay residual below 0.5 samples, uncalibrated norm strictly between 0.4 and 1.6 and minimum correlation over 0.35. Store the click table as float32.
- [hours.recording](https://github.com/DenisSergeevitch/whales2human/blob/751b74b29f36d54f809c0e4d97a8556eec933e26/experiments/slow-audience/hours.py#L26-L40) requires 40 usable clicks. Apply the [season calibration](https://github.com/DenisSergeevitch/whales2human/blob/751b74b29f36d54f809c0e4d97a8556eec933e26/experiments/slow-listeners/array.json) and [direction filter](https://github.com/DenisSergeevitch/whales2human/blob/751b74b29f36d54f809c0e4d97a8556eec933e26/experiments/adeon/lander.py#L247-L258). Require calibrated norm within 0.12 of one, SNR above 11.8 dB and minimum correlation over 0.4. Fewer than 40 remaining clicks gives an empty list.
- Run [slow.listeners](https://github.com/DenisSergeevitch/whales2human/blob/751b74b29f36d54f809c0e4d97a8556eec933e26/experiments/slow-listeners/slow.py) with an empty caller list. Count clicks strictly within 6° of each integer center from −180° to 179°. Take the first maximum while it has at least 30 clicks. Keep it if 20 or more successive gaps lie strictly between 0.25 and 1.6 seconds. Suppress centers strictly within 13° of that maximum even if rejected. Repeat. Keep centers in order. Apply the [caller exclusion](pilot-plan.md#how-to-score) separately to each use after scoring.
- For diagnosis only, run the first step on the opening 45 seconds of each first file. Passing requires at least 30 usable clicks and median centroid below 4.4 kHz. No screen result removes a file. The optional verifier checks direction counts and first-file screen totals. The separate exploratory bout tally is outside this check.

The original run checked two masked positive controls, one per deployment, against the [published checksums](https://github.com/DenisSergeevitch/whales2human/blob/751b74b29f36d54f809c0e4d97a8556eec933e26/experiments/slow-listeners/sha256.csv) and original direction tables. It bypassed the loader after decoding, disabled disk caching and kept only anonymous calibration and sound in the scoring process. No individual judgments changed a direction.
