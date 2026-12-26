# Replay days where two sperm whale analyses disagree

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) · [S-PACM](../../SOURCES.md#s-pacm-noaas-daily-sperm-whale-detections) |
| For | People who review and publish daily sperm-whale detections. |
| They say | “If the recording has gaps that cannot be analyzed, include one or more records” marked `NOT_AVAILABLE` ([PARS guide](https://passiveacoustics.fisheries.noaa.gov/pars/guide/faq.html#how-do-i-report-gaps-in-the-data)). |
| You can now | You can now replay the candidate train behind each of 47 different day labels before comparing deployments. |
| Look here first | Test set: [Recordings to replay](#recordings-to-replay), one UTC filename per day. |
| Check it yourself | Find 26 August 2022 and 29 June 2023 in the deployment tables. Inspect channel 1 at 135–175 s and 20–60 s respectively; compare the original review log. |
| Found by | @yesetsissenov ([comparison](../../experiments/aeon-season/README.md#a-trap-in-noaas-table)) |
| Made by | @yesetsissenov, 2026-12-22 ([recording index](../../experiments/aeon-season/files.csv)) |
| Way | Program: [PARS review; owner submits any correction](https://passiveacoustics.fisheries.noaa.gov/pars/guide/instructions.html#data-corrections). Archive: [NCEI AEON record](https://doi.org/10.25921/3xxc-dy12) if the recording or its metadata needs checking. |
| Date | 2026-12-18 — [PACM release](https://passiveacoustics.fisheries.noaa.gov/pacm/); the current export still gives the same counts. |
| Offered | |
| Came of it | |

## Recordings to replay

47/78 early candidate days disagree; 0/49 later. `*` means clear; otherwise likely. Join prefix, UTC stamp without `*`, and suffix. These are recording locators, not replacement rows.

**`UNH_GOM_202201_HF_AEON1`** — `AMAR511.` + UTC stamp + `.wav`:

```text
20220130T174110Z* 20220505T044110Z* 20220506T234110Z  20220512T114110Z*
20220513T124110Z  20220516T154110Z* 20220517T044110Z* 20220518T234110Z*
20220521T204110Z  20220522T034110Z* 20220826T094110Z* 20220828T234110Z
20220901T094110Z  20220902T224110Z* 20220903T234110Z  20220904T124110Z*
20220906T024110Z* 20220907T034110Z  20220909T234110Z* 20220912T084110Z*
20221020T104110Z  20221022T004110Z* 20221023T014110Z  20221024T204110Z*
20221025T094110Z  20221026T224110Z* 20221027T054110Z  20221029T194110Z
20221103T064110Z  20221106T094110Z* 20221109T064110Z*
```

**`UNH_Gulf-of-Maine_2022-12_AEON1-NEC-HF`** — `AMAR700.` + UTC stamp + `.flac`:

```text
20230215T084138Z* 20230629T224138Z* 20230630T234138Z* 20230701T004138Z*
20230704T094138Z  20230706T114138Z* 20230707T004138Z* 20230714T014138Z
20230716T094138Z  20230717T164138Z  20230718T054138Z  20231021T104138Z
20231024T194138Z* 20231025T024138Z* 20231102T224138Z  20231106T204138Z
```

## Small steps for others

- [ ] 25 min: Match the stamps to `files.csv`; report missing files or grade differences.
- [ ] 30 min: Use [the spectrogram settings](../../experiments/aeon-season/pictures.md) for the two windows; mark train, uncertain, or none before viewing labels.

## What is not sure

No expert has confirmed the train grades. The review rules may differ. The map also detected whales on 31 sampled days when we did not.
