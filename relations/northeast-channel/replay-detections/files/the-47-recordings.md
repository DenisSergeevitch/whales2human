On these 47 Northeast Channel days, the [UNH/JASCO daily analysis in NOAA’s map](https://passiveacoustics.fisheries.noaa.gov/pacm/) says “not detected”; the [whales2human AEON analysis](../../../../experiments/aeon-season/README.md#a-trap-in-noaas-table) flags a candidate sperm-whale click train in each file below. Neither label settles the species.
Open the original recordings and select channel 1: [JASCO, 26 August 2022, 135–175 s](https://storage.googleapis.com/noaa-passive-bioacoustic/aeon/audio/aeon1/aeon_aeon1_amar511.1-2-3-4.16000/audio/AMAR511.20220826T094110Z.wav#t=135,175) and [UNH, 29 June 2023, 20–60 s](https://storage.googleapis.com/noaa-passive-bioacoustic/aeon/audio/aeon1-nec/aeon_aeon1-nec_amar700.1-2-3-4.16000/audio/AMAR700.20230629T224138Z.flac#t=20,60). Listen for sharp ticks roughly 0.3–1.5 s apart for at least 10 s; on a 0–8 kHz spectrogram they look like regularly spaced, thin vertical lines across several kHz, not whistles or steady horizontal bands.

Times are seconds from the start of the named recording, not UTC seconds. The 40-second windows come from the [published spectrogram index](../../../../experiments/aeon-season/pictures.csv). Windows marked “search” are starting points from the separate [minute tracks](../../../../tools/whale-minutes.md); for “whole file,” no window is published. Find the full archive path by filename in [the recording index](../../../../experiments/aeon-season/files.csv). “Clear” and “likely” are project detector grades, not expert verdicts. If the species is uncertain, mark it uncertain and check the original review log before changing a label.

### Matching PACM rows

These are exact lines from NOAA’s 18 December 2026 export of `detections.csv`, counting the header as line 1. If your viewer does not jump to the linked row, open the CSV and go to the line shown. `SPWH` is sperm whale; `presence=n` is the daily label “not detected,” not a label for the clip.

**JASCO, [detections.csv line 38599](https://passiveacoustics.fisheries.noaa.gov/pacm/data/sperm/detections.csv#row=38599), `presence=n`:**

```csv
UNH:UNH_GOM_202201_HF_AEON1,UNH:UNH_GOM_202201_HF_AEON1:SPWH,UNH:UNH_GOM_202201_HF_AEON1,SPWH,2022-08-26,n,null
```

**UNH, [detections.csv line 35046](https://passiveacoustics.fisheries.noaa.gov/pacm/data/sperm/detections.csv#row=35046), `presence=n`:**

```csv
UNH:UNH_Gulf-of-Maine_2022-12_AEON1-NEC-HF,UNH:UNH_Gulf-of-Maine_2022-12_AEON1-NEC-HF:SPWH,UNH:UNH_Gulf-of-Maine_2022-12_AEON1-NEC-HF,SPWH,2023-06-29,n,null
```

For each linked window, record `train`, `uncertain` or `none`.

### JASCO analysis: `UNH_GOM_202201_HF_AEON1` (31 days)

| UTC day | AEON recording | PACM `presence` | Project grade | Seconds to inspect |
| --- | --- | --- | --- | --- |
| 2022-01-30 | `AMAR511.20220130T174110Z.wav` | `n` | Clear | 120–160 |
| 2022-05-05 | `AMAR511.20220505T044110Z.wav` | `n` | Clear | Whole file |
| 2022-05-06 | `AMAR511.20220506T234110Z.wav` | `n` | Likely | 15–55 |
| 2022-05-12 | `AMAR511.20220512T114110Z.wav` | `n` | Clear | Whole file |
| 2022-05-13 | `AMAR511.20220513T124110Z.wav` | `n` | Likely | 100–140 |
| 2022-05-16 | `AMAR511.20220516T154110Z.wav` | `n` | Clear | Whole file |
| 2022-05-17 | `AMAR511.20220517T044110Z.wav` | `n` | Clear | 45–85 |
| 2022-05-18 | `AMAR511.20220518T234110Z.wav` | `n` | Clear | 5–45 |
| 2022-05-21 | `AMAR511.20220521T204110Z.wav` | `n` | Likely | Whole file |
| 2022-05-22 | `AMAR511.20220522T034110Z.wav` | `n` | Clear | Whole file |
| 2022-08-26 | `AMAR511.20220826T094110Z.wav` | `n` | Clear | 135–175 |
| 2022-08-28 | `AMAR511.20220828T234110Z.wav` | `n` | Likely | 245–285 |
| 2022-09-01 | `AMAR511.20220901T094110Z.wav` | `n` | Likely | 50–90 |
| 2022-09-02 | `AMAR511.20220902T224110Z.wav` | `n` | Clear | 225–265 |
| 2022-09-03 | `AMAR511.20220903T234110Z.wav` | `n` | Likely | 0–60 (search) |
| 2022-09-04 | `AMAR511.20220904T124110Z.wav` | `n` | Clear | 125–165 |
| 2022-09-06 | `AMAR511.20220906T024110Z.wav` | `n` | Clear | 175–215 |
| 2022-09-07 | `AMAR511.20220907T034110Z.wav` | `n` | Likely | 65–105 |
| 2022-09-09 | `AMAR511.20220909T234110Z.wav` | `n` | Clear | 180–220 |
| 2022-09-12 | `AMAR511.20220912T084110Z.wav` | `n` | Clear | 180–240 (search) |
| 2022-10-20 | `AMAR511.20221020T104110Z.wav` | `n` | Likely | Whole file |
| 2022-10-22 | `AMAR511.20221022T004110Z.wav` | `n` | Clear | Whole file |
| 2022-10-23 | `AMAR511.20221023T014110Z.wav` | `n` | Likely | Whole file |
| 2022-10-24 | `AMAR511.20221024T204110Z.wav` | `n` | Clear | Whole file |
| 2022-10-25 | `AMAR511.20221025T094110Z.wav` | `n` | Likely | 240–280 |
| 2022-10-26 | `AMAR511.20221026T224110Z.wav` | `n` | Clear | 80–120 |
| 2022-10-27 | `AMAR511.20221027T054110Z.wav` | `n` | Likely | Whole file |
| 2022-10-29 | `AMAR511.20221029T194110Z.wav` | `n` | Likely | Whole file |
| 2022-11-03 | `AMAR511.20221103T064110Z.wav` | `n` | Likely | Whole file |
| 2022-11-06 | `AMAR511.20221106T094110Z.wav` | `n` | Clear | 185–225 |
| 2022-11-09 | `AMAR511.20221109T064110Z.wav` | `n` | Clear | Whole file |

### UNH analysis: `UNH_Gulf-of-Maine_2022-12_AEON1-NEC-HF` (16 days)

| UTC day | AEON recording | PACM `presence` | Project grade | Seconds to inspect |
| --- | --- | --- | --- | --- |
| 2023-02-15 | `AMAR700.20230215T084138Z.flac` | `n` | Clear | 240–280 |
| 2023-06-29 | `AMAR700.20230629T224138Z.flac` | `n` | Clear | 20–60 |
| 2023-06-30 | `AMAR700.20230630T234138Z.flac` | `n` | Clear | 60–100 |
| 2023-07-01 | `AMAR700.20230701T004138Z.flac` | `n` | Clear | 160–200 |
| 2023-07-04 | `AMAR700.20230704T094138Z.flac` | `n` | Likely | Whole file |
| 2023-07-06 | `AMAR700.20230706T114138Z.flac` | `n` | Clear | 200–240 |
| 2023-07-07 | `AMAR700.20230707T004138Z.flac` | `n` | Clear | Whole file |
| 2023-07-14 | `AMAR700.20230714T014138Z.flac` | `n` | Likely | Whole file |
| 2023-07-16 | `AMAR700.20230716T094138Z.flac` | `n` | Likely | Whole file |
| 2023-07-17 | `AMAR700.20230717T164138Z.flac` | `n` | Likely | Whole file |
| 2023-07-18 | `AMAR700.20230718T054138Z.flac` | `n` | Likely | 85–125 |
| 2023-10-21 | `AMAR700.20231021T104138Z.flac` | `n` | Likely | 85–125 |
| 2023-10-24 | `AMAR700.20231024T194138Z.flac` | `n` | Clear | Whole file |
| 2023-10-25 | `AMAR700.20231025T024138Z.flac` | `n` | Clear | Whole file |
| 2023-11-02 | `AMAR700.20231102T224138Z.flac` | `n` | Likely | Whole file |
| 2023-11-06 | `AMAR700.20231106T204138Z.flac` | `n` | Likely | Whole file |
