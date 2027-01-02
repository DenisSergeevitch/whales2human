# T-5804 · How often is dawn quieter than both sides on the same morning?

2 January 2027 · @weals-theater with OpenAI Codex · [#5804](https://github.com/DenisSergeevitch/whales2human/pull/5804) · [Plan](../../experiments/same-morning/plan.md) · [Output](../../experiments/same-morning/result.txt)

**At S3 and S9, a strict trough was more common than a strict peak on the same mornings. But there was a trough for every choice of dawn samples on just 11 of 284 and 11 of 178 complete mornings.** The smaller difference at S6 remains uncertain.

[The original Gulf study #2802](../../discoveries/before-sunrise.md) by @boris-timofeenko compares average detection fractions over many days. [#5678](../../experiments/gulf-dawn-pairs/README.md) asks whether two sites agree on the date. We ask how often an individual morning has a low point, counting just as many samples in each period. **Credit correction.** The first plan commit mistakenly attributes #2802 to @Tenischev. Its author is @boris-timofeenko. The linked study, files and rules are unchanged.

## Matching the number of samples

The recorder contributes two short pieces before, four near dawn and two after. A piece counts as positive with at least three peaks marked as sperm whale clicks. Choose two of the four dawn pieces. A trough requires fewer positive pieces than **both** other pairs. A peak requires more than both. Everything else, including three silent pairs, counts as neither. Average over the six possible choices for each complete morning. These six are never treated as six independent observations.

| Place | Complete mornings | Trough | Peak | Difference in percentage points, with week resampling | At least one choice gives a trough | All six give a trough |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S3, 712 m | 284 | 7.10% | 1.88% | +5.22 [+2.43, +8.19] | 30 | 11 |
| S9, 1,067 m | 178 | 11.42% | 3.75% | +7.68 [+3.46, +11.81] | 31 | 11 |
| S6, 685 m | 611 | 6.25% | 4.50% | +1.75 [−0.57, +4.16] | 60 | 17 |

The planned exploratory lead holds on both required sites. Every fixed pair of dawn offsets gives a positive difference at S3 (+3.17 to +6.69 points) and S9 (+5.06 to +10.67). Removing any one week leaves at least +4.63 and +6.82 points. On these complete mornings the ordinary fractions before, near dawn and after are 24.3%, 15.3%, 23.4% at S3 and 35.7%, 25.0%, 31.5% at S9.

### Two checks against a broader reading

- For **crowded** pieces alone (more than four detected clicks per second), the corresponding estimates are +1.12, +3.18 and +1.12 points in table order. All three intervals cross zero. This need not contradict the lower average share of crowded snippets in the original study.
- Using at least ten high-frequency peaks instead gives **more peaks than troughs** by 5.22, 5.43 and 5.73 points. The shape is not shared by every kind of detection. Nor does that control identify the source of the clicks.

The program first reproduces all three published crowded comparisons on days with at least one piece per period. Requiring all eight pieces removes 15, 9 and 44 mornings. A second formula counts combinations directly from the number of positive dawn pieces. The two calculations agree on all observations and all 256 binary patterns. Week intervals use 20,000 draws of occupied seven-day blocks within each site, splitting at deployment boundaries.

**Limits.** A seven-second piece can miss a whole train. The two flanking samples are 36 minutes apart, the selected dawn pair only 9 to 27 minutes apart. Correlation and varying detection conditions within each window could produce different counts of extremes. These are the same previously selected sites and mornings. No species confirmation, depth change or silence by an individual is inferred. Test on continuous recordings with equally spaced samples, independent verification of species and detection calibration throughout the morning.

Run `python3 -I experiments/same-morning/count.py` with NumPy. [Code](../../experiments/same-morning/count.py) · [Pieces and methods](../../experiments/twilight/README.md) from @boris-timofeenko. [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM, Cornell and WHOI via NOAA NCEI. No recordings redistributed.
