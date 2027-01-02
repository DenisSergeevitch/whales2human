# Does a second channel recover the missing beat in slow-click gaps?

26 December 2026 · @eugeneasib with OpenAI Codex · exploratory missing-event test

[T-1681](../../theories/current/slow-groups.md) used a development day on which slow clicks sometimes arrived in groups of three. A gap near twice the pace can be real or can hide a missed click. Test the narrower consequence that a missed beat leaves a pulse on another channel close to the midpoint. [T-3338](https://github.com/DenisSergeevitch/whales2human/pull/3338) cautions that a sound on another receiver can be a copy. The [slow-click guide](https://github.com/DenisSergeevitch/whales2human/pull/3274) distinguishes such signals from short codas. No biological response, turn taking or clock transfer. This tests isolated apparent switches. Repeated missed alternate clicks would need the same recovery test on successive gaps.

## Inputs and known labels

Use the 22 local direction series in all 17 files from [@yesetsissenov's development table](../slow-groups-aeon.csv) at c8df707ac1229b0bf98614b11d9ed48c404cf089 (LF SHA-256 d48e94974a9f8200b283bb39f00dffaab4031509809ea2e2f63a36b90b6545db). Use only [S-AEON2](../../SOURCES.md#s-aeon2-aeon-14-july-2023) on 14 July 2023, AMAR700, 16 kHz, four channels. We have inspected row format, file names, original methods, aggregate grouping results and input hashes. No new energy or midpoint measurements. The published labels were extracted from multichannel audio. Hiding an event from the query cannot undo this selection. Never describe recovery on those marks as independent validation. Do not read any T-1681 held-out panel.

NOAA NCEI [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12), University of New Hampshire and JASCO Applied Sciences (2025), [AEON](../../SOURCES.md#s-aeonl-aeon-slow-clicks). Files under `https://storage.googleapis.com/noaa-passive-bioacoustic/aeon/audio/aeon1-nec/aeon_aeon1-nec_amar700.1-2-3-4.16000/audio/`, SHA-256 below.

```
AMAR700.20230714T012138Z.flac 222e22132617454c2d81d2e86ca6dd2c72df60eb6031dbf7dd10af6075ddf304
AMAR700.20230714T030138Z.flac 2a9e66ababda2d78d6f4983186036d996af6f2bc0f99f445caabbe60497133e7
AMAR700.20230714T034138Z.flac d1206aacd4e481442b057bb570d571979c1c9e69b9d29574fd8c1f1578b6e190
AMAR700.20230714T040138Z.flac 65c9761aad675ef4c054f1d53e7c28d52b00b3bf0ef2ff6ed1a36db303ef2167
AMAR700.20230714T042138Z.flac 41956dbee912e1006299af8ad705af915a4bef210ca212db0b9b74889c03d61c
AMAR700.20230714T050138Z.flac a1d93fca8daf67e0fa8f76f77e4940dc5014690eda4293fb260ff6b3b787a72a
AMAR700.20230714T052138Z.flac de197db539f65016686013ce58f402246c1da0c5014b1a9c8627cd0887ed834e
AMAR700.20230714T060138Z.flac a2b2f2da9b90530038d4599c5bde98fd8901dd7730fb26c7bce2a92edfbcdc2a
AMAR700.20230714T070138Z.flac f5c9f2df9c8ff66c8a029d58566dc6912d2db6ddc85bdc774b57db10c2e58411
AMAR700.20230714T082138Z.flac 7210fb1654131b861704af4a5a29100d173e34ae3a957265b92ef92d28b7dbb5
AMAR700.20230714T090138Z.flac 458e3bb6ca8d88427ccd9dd1227eafa8c8ec30741b13bcdcd2582d446346fdec
AMAR700.20230714T102138Z.flac daa3c574b86547b2dac235fbd46785c5893a231edff5935d606ac22bf513822e
AMAR700.20230714T110138Z.flac 39ece5952fe84af5e9d1a80d2db4d2a29aff6b3191d87a4166bfdf8bed19cec1
AMAR700.20230714T112138Z.flac 4e460a45e26d7fe7a7ee1afcb39b45dcd186f9251aeb67ec306913914191b018
AMAR700.20230714T114138Z.flac d5033b05aaf4613c0844d0256e9059d512f5517fc4620865d1b96ab772744bcb
AMAR700.20230714T164138Z.flac 2c23afcbfb7d85151be23e1fd487c9980e2077571f0c4df46350ac284e5de608
AMAR700.20230714T170138Z.flac fb9775f94c3d59999c8eb988063f5edc87c7ac3486f1249d54b8e891673d3387
```

## Build queries before looking at channel 4

Order by filename, integer bearing label, then table time. Keep all labels separate. Use T-1681's retrospective beat. Take gaps strictly between 2.5 and 8 s in ticks of 1/80000 s (round nearest, ties even), require at least five, then median of those strictly below 1.5 times the lower quartile (linear interpolation). For the following comparisons use seconds. A natural long gap is any consecutive gap of 1.8–2.2 beats. A planted omission takes every triple of consecutive marks with both gaps in 0.9–1.1 beats. Set aside the middle time and predict from endpoints. Count all, then the stricter subset immediately preceded by at least two consecutive single gaps in 0.9–1.1 beats. Also count adjacent pairs of natural long gaps within the same series. No claim that the earlier detector saw every sound.

Measure channel 1 strength in ±25 ms about each endpoint and hidden middle for the **planting** choice only. A weak deletion has lower channel 1 peak strength than both ends. Keep remaining triples for comparison. The mark is deleted from the query, without modifying the background. For a natural gap, call it verified on channel 1 if neither endpoint fails and no matching pulse appears there at the midpoint under the definitions below. Report this subset separately.

Filter each entire channel independently by third-order Butterworth 800–4500 Hz SOS forward and backward with SciPy default padding. Take centered 128-sample mean squared energy via uniform_filter1d (reflect), divide by local median (median_filter length 301, reflect, on every 160th sample from zero, repeated to blocks of 160, truncate final block). Floor the denominator at 1e−20. A peak is the largest relative energy in a closed window (nearest integer center, ties even, first on peak ties). Require peaks ≥4 at both endpoints in ±25 ms on **each** tested channel for acoustic coverage. Require complete probe windows. Report all excluded queries. A pulse must reach relative energy ≥4 and at least one eighth of the weaker endpoint peak on that channel.

## Scoring and failure

Use only the midpoint prediction and its matched decoy. Half-width is 0.06 times the beat. The decoy shifts the midpoint by +0.25 to +0.40 or −0.40 to −0.25 beat. Use one NumPy default_rng(13400) draw per query uniform on [0,1) in the order above, within a series natural first then planted in order, before exclusions. Draw u < 0.5 gives −(0.25+0.3u) and otherwise +(0.25+0.3(u−0.5)). Search the strongest peak in each window. Require endpoint coverage on channels 1 and 4. Score primary acoustic hits on channel 4. For planted gaps separately count coverage of the exact hidden time by the predicted window, and **recovery** only if the chosen channel 4 peak also lies within ±25 ms of the hidden mark. Repeat on channel 1 only as a sensitivity check in those same cases. A slower rhythm predicts no midpoint support above matched decoy background. A missing event predicts excess recovery.

Summarize eligible opportunities, coverage, hits and recoveries, including the weak plants separately, for each type with and without the two preceding gaps. Report pooled effects and ranges dropping each whole file. Calibration requires ≥20 covered weak deletions in ≥3 files, exact recovery ≥70% and decoy acoustic support ≤20% there. For missing events to remain a useful explanation require ≥20 covered natural gaps in ≥3 files, ≥50% midpoint acoustic support and ≥20 percentage points excess over the decoy, still positive on every file deletion. Require the same for channel-1-verified natural gaps. Otherwise neither an actual 2:1 switch nor systematic missing clicks can be assigned from these data. A passing result would still need directional confirmation, because other events, echoes, noise and simultaneous masking can affect both channels. This is one development day.

Reproduce under Python 3.12, NumPy 2.3.5, SciPy 1.16.3 and SoundFile 0.13.1 with `python -I experiments/missed-alternates/check.py AUDIO`. Recount timing with a separate implementation and check acoustic decisions without published peak times. No source audio, positions, identities or per-mark measurements may be released.
