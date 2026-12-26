# The five-hydrophone line off Dominica was longer than 80 m on 13 April 2018

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S06](../../SOURCES.md#s06-depth-and-posture) |
| For | People setting hydrophone positions before locating clicks from arrival times. |
| They say | [“The vertical hydrophone array consisted of five ST300 SoundTraps (Ocean Instruments, NZ) equally spaced at 20.0 m apart”](https://marinebioacoustics.wordpress.com/wp-content/uploads/2024/02/jacobsetal2024.pdf#page=3). |
| You can now | You can now use matched arrivals to rule out the stated 20 m spacing for two spans of deployment 1 before estimating click depths. |
| Look here first | Picture: [every click as a dot, by its delay between two hydrophones](../../experiments/vertical-line.svg). 20 m of cable allow 13.0 ms, the dashed line. 3,910 delays are longer and stop at about 16 ms, which takes about 25 m. |
| Check it yourself | In the repository root, set `W` to your deployment 1 `mergedwav_master_1610883135_deployment1_file005__20180413_190142.wav`. With NumPy and SciPy installed, run `python3 -c 'from experiments.vertical_line import clicks,read; import sys; a=clicks(read(sys.argv[1])); print(a[abs(a[:,0]-39.195667).argmin(),[2,4,6]])' "$W"`. Expect +44.48, −15.19, +15.92 ms relative to channel 3, versus 13.0 ms for adjacent 20 m spacings at 1,540 m/s. |
| One question | How far apart were the hydrophones in deployment 1 by the notes of that day? |
| Found by | @lemonleks ([measurement](../../theories/current/vertical-line.md)) |
| Made by | @lemonleks, 2026-12-22, [delay plot and replay](../../theories/current/vertical-line.md) |
| Way | Archive: [Mendeley version note](https://data.mendeley.com/faq) for deployment 1; Journal: [correction policy](https://www.biologists.com/publishing-policies/) if published ranges change. |
| Date | 2024-02-06: [release v2](https://data.mendeley.com/datasets/msvscjgtfp/2) is the copy checked here. |
| Offered | |
| Came of it | |

## Small steps for others

- [ ] 15 min: Convert both delay edges in the [recorded output](../../experiments/vertical-line-checks.md) to lower bounds at 1,500 and 1,540 m/s.
- [ ] 30 min: Sketch the two affected channel pairs; mark unmeasured spans and tilt as unknown.

## What is not sure

These are lower bounds, not a cable survey. The sound-speed profile and the geometry used in the published localization are not established by this check.
