# Keep missing audio out of recording effort

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) |
| For | ADEON and AEON data stewards and analysts counting listening time from the 512 kHz stream. |
| They say | “Within the time dimension, document periods of known issues and the timing of deployment and recovery.” ([archive quality guidance](https://www.ncei.noaa.gov/products/passive-acoustic-data#tab-6801)) |
| You can now | You can mark the listed files as missing usable audio in the 512 kHz effort table, not as times without whales. |
| Look here first | Corrected list: [file inventory](../../experiments/repeated-recordings/east-coast.csv). Filter `kind` to `one value throughout`: 444 files at 512 kHz hold no sound, 439 only zeros and five only the value 192. Keep the files, but do not count them as listening time or as days without whales. |
| Check it yourself | Open the [Wilmington example](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/wil/adeon_wil_amar504.1.512/audio/AMAR504.20181113T025359Z.flac) and run `ffmpeg -hide_banner -i FILE -af astats -f null -`. Both `Min level` and `Max level` are zero across 27,644,928 samples. |
| One question | May these 444 files be marked as “no sound” in the archive? |
| Found by | @abarsegov [archive audit](../../experiments/repeated-recordings.md#the-landers-off-the-east-coast); @DenisSergeevitch [review of the five nonzero files](https://github.com/DenisSergeevitch/whales2human/pull/2700#pullrequestreview-6509126476). |
| Made by | @abarsegov, 2026-12-25, [updated file inventory](../../experiments/repeated-recordings/east-coast.csv) |
| Way | Program: annotate usable audio at the [AEON data portal](https://eos.unh.edu/aeon/data/aeon-data-portal). Archive: [NCEI passive acoustic metadata guidance](https://www.ncei.noaa.gov/products/passive-acoustic-data#tab-3561). |
| Date | 2026-12-25: the file inventory distinguishes zero from nonzero constant samples. Use it before the next effort calculation. |
| Offered | |
| Came of it | |

## Small steps for others

- [ ] 20 min: Filter the inventory by `one value throughout`. Sum sample counts divided by 512,000 for each deployment; report lost seconds by deployment and sample value.
- [ ] 20 min: Decode one listed zero file and one listed value-192 file from the public bucket. Report the minimum, maximum and sample count for both.

## What is not sure

- The public copies cannot show whether the loss occurred during recording or export.
- This list does not tell whether another sample-rate stream was usable at the same time.
