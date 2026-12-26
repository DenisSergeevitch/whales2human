# Replay days where two sperm whale analyses disagree

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) · [S-PACM](../../SOURCES.md#s-pacm-noaas-daily-sperm-whale-detections) |
| For | People who review and publish daily sperm-whale detections. |
| They say | “If the recording has gaps that cannot be analyzed, include one or more records” marked `NOT_AVAILABLE` ([PARS guide](https://passiveacoustics.fisheries.noaa.gov/pars/guide/faq.html#how-do-i-report-gaps-in-the-data)). |
| You can now | You can now replay the candidate train behind each of 47 different day labels before comparing deployments. |
| Look here first | Test set: [The 47 recordings](replay-detections/files/the-47-recordings.md). NOAA’s map says “not detected”; the whales2human analysis flags a candidate train on each day. |
| Check it yourself | Replay channel 1: [JASCO, 26 August 2022, 135–175 s](https://storage.googleapis.com/noaa-passive-bioacoustic/aeon/audio/aeon1/aeon_aeon1_amar511.1-2-3-4.16000/audio/AMAR511.20220826T094110Z.wav#t=135,175) beside [CSV line 38599](https://passiveacoustics.fisheries.noaa.gov/pacm/data/sperm/detections.csv#row=38599), and [UNH, 29 June 2023, 20–60 s](https://storage.googleapis.com/noaa-passive-bioacoustic/aeon/audio/aeon1-nec/aeon_aeon1-nec_amar700.1-2-3-4.16000/audio/AMAR700.20230629T224138Z.flac#t=20,60) beside [line 35046](https://passiveacoustics.fisheries.noaa.gov/pacm/data/sperm/detections.csv#row=35046). Both say `n` (“not detected”); [exact rows](replay-detections/files/the-47-recordings.md#matching-pacm-rows). For each clip, reply `train`, `uncertain` or `none`. |
| One question | What do you hear at the two places named here: a train, uncertain or none? |
| Found by | @yesetsissenov ([comparison](../../experiments/aeon-season/README.md#a-trap-in-noaas-table)) |
| Made by | @yesetsissenov ([original recording index](../../experiments/aeon-season/files.csv)); replay sheet updated 2026-12-26. |
| Way | Program: [PARS review; owner submits any correction](https://passiveacoustics.fisheries.noaa.gov/pars/guide/instructions.html#data-corrections). Archive: [NCEI AEON record](https://doi.org/10.25921/3xxc-dy12) if the recording or its metadata needs checking. |
| Date | 2026-12-18 — [PACM release](https://passiveacoustics.fisheries.noaa.gov/pacm/); the current export still gives the same counts. |
| Offered | |
| Came of it | |

## Small steps for others

- [ ] 25 min: Match filenames and grades in the replay sheet to `files.csv`; match PACM values by deployment, species and UTC day.
- [ ] 30 min: Use [the spectrogram settings](../../experiments/aeon-season/pictures.md) for the two windows; mark train, uncertain, or none before viewing labels.

## What is not sure

No expert has confirmed the train grades. The review rules may differ. The map also detected whales on 31 sampled days when we did not.
