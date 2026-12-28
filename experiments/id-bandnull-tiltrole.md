# Stereo tilt did not improve held-recording Focal ranking

Adding the interchannel tilt from [#3208](https://github.com/SeiOkami/whales2human/blob/7b75f3e6b6454c0e3569332c0231093fc83e0c2e/experiments/recheck-s07-interchannel-spectral-tilt-locality/plan.md) reduced AUC in each of the three held-out mixed recordings. Level alone ranked the archived flag best on average. This outcome concerns one previously studied sw061b deployment on March 2, 2015. The flag may itself reflect received level. These results cannot identify emitters or validate annotations.

| Held REC suffix | Focal 0 / 1 | Tilt | Level | Signed lag | Absolute lag | Level + both lags | Also tilt |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3872 | 13 / 9 | .521 | 1 | .701 | .812 | .923 | .889 |
| 7071 | 16 / 5 | .238 | .888 | .938 | .906 | .925 | .913 |
| 7223 | 17 / 6 | .186 | 1 | .926 | .108 | .941 | .775 |
| Equal REC | 46 / 20 | .315 | .963 | .855 | .609 | .930 | .859 |

[Plan](id-bandnull-tiltrole-plan.md) · [Code](id-bandnull-tiltrole.py) · [Scores, support and omissions](id-bandnull-tiltrole.csv)

## Support and controls

The [#3161 inventory](id-bandnull-wearer.md) at the 5 s margin gives 99 openings. Remove the four openings with sub-millisecond initial intervals or another row's mark within 1 ms of an opening click. Link any S07 crops sharing 1,200 consecutive stereo frames anywhere and conservatively merge nominal overlaps with 5 ms padding. Search by aligned half-block sums against all sliding sums, checking matching samples directly and extending both ways. Discard cross-REC components and keep the earliest eligible coda per remaining component. All 66 retained codas supplied a usable mark. No retained files shared a 240-frame stereo window. The 299 positive-negative comparisons reuse those codas. Omitting each REC from the average after scoring still gives a decrease of .023 to .100 with tilt.

Excluding all multi-file components leaves 35 codas across three RECs. Tilt scores .276, while level and both joint models score 1.000, leaving no room to improve. The 305 s margin gives 63 openings, 60 after annotation exclusions and 44 in two mixed RECs after component selection. Refitting on one REC at a time gives .212 for tilt and .944 for level, with the combined comparison .953 to .505. Its 28 singletons give .114 for tilt and 1.000 for level, with the combined comparison .591 to .540. These nested checks show instability with little training support.

## Measurement

[#914](https://github.com/DenisSergeevitch/whales2human/pull/914) compared local stereo delays, [#2000](https://github.com/DenisSergeevitch/whales2human/pull/2000) tested ending delays across bands, and #3208 compared successive clicks inside a coda. [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) already linked level to Focal. [#787](https://github.com/DenisSergeevitch/whales2human/pull/787) used a within-channel band ratio. Here each complete REC is withheld from fitting the direction and size of the stereo contrast.

Use the first four marks, excluding competitors within 3 ms of signal or background across the tag. On 240-frame windows centred at the mark and 10 ms earlier, reject clipping and require fourfold signal power in both bands on each channel. Apply the #3208 demeaned Hann power contrast, 16–30 versus 4–12 kHz in channel two relative to channel one, in dB. Level uses summed signal power in the same bands. Lag maximizes normalized cross-correlation with at least half the signal window overlapping. Aggregate by median over surviving marks. Fit standardized ridge scores with penalty one using other mixed RECs only. Within each held REC count the fraction of differently flagged pairs ranked correctly, ties worth half. Keep the training direction even below chance. No independent date, companion recording or physical source check is available.

## Replay

Python 3 and NumPy, Git object 134c8a46e for the hash manifest, [S07](../SOURCES.md#s07-wham-clips) WhAM from Paradise et al. and DSWP (CC BY 4.0), [S19A](../SOURCES.md#s19a-retagged-deployment) from Assayag et al. The inferred join leaves 1390 unmapped but retains it for PCM checks. Use 1204.wav through 1422.wav in S07 and retagged.csv in S19A. No input rows or audio are exported.

```sh
python3 -IB experiments/id-bandnull-tiltrole.py ../inputs
git diff --exit-code -- experiments/id-bandnull-tiltrole.csv
```
