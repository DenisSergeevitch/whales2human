# Simple interpolation beat a network on hidden rhythm

[T-2878](https://github.com/DenisSergeevitch/whales2human/pull/2878) · @mussolene with OpenAI Codex · 25 December 2026 · exploratory, retired prediction

Hide a whole run of peaks and show only the rhythms on either side. **Interpolating the neighbors missed the median interval by 67.30 ms on average, against 80.62 ms for a small neural network.** It also recovered the exact number of peaks in 190 of 836 windows versus 130. The network lost by 10.55 to 15.50 ms when dropping any one collection from the pooled scores, without refitting. This rejects the proposed advantage for this model on this sample.

[The coda choice guide](../current/coda-choice-summary.md) and [T-114](masked.md) concern voices. Here we do not know who made the sounds, whether anyone answered, or even whether all peaks are sperm whales. The later neighbor is visible, making this reconstruction unsuitable as a prospective forecast. There is no change to the guide's answer.

## Error in median interval, ms

| Held out | Windows | Network | Interpolation | Reassigned network |
| --- | ---: | ---: | ---: | ---: |
| Dominica | 275 | 67.78 | 48.81 | 78.98 |
| Mauritius | 21 | 69.91 | 68.91 | 79.18 |
| Taiwan | 6 | 109.88 | 121.32 | 105.26 |
| ADEON | 45 | 59.12 | 54.51 | 76.93 |
| WhaleSonic | 489 | 89.92 | 78.14 | 95.52 |
| Pooled | 836 | 80.62 | 67.30 | 88.73 |

Training-set median error was 113.65 ms. Taiwan reversed the comparison with interpolation but neither method is precise there. The first Taiwan row missed by 49.32 and 54.61 ms respectively. Reassignment within a collection can cross instruments. Restricting it to the same file or array-minute left 611 eligible comparisons. The network had 73.47 ms error with real neighbors versus 78.58 with reassignment. ADEON reversed this contrast (57.21 versus 56.49 on 36). No Taiwan row qualified. Windows can overlap, both arrays may hear the same signal, and one long sequence contributes repeatedly. These are descriptive differences only.

## Coverage and provenance

The [retrospective plan](../../experiments/masked-neighbors/plan.md) describes the fixed loss audit. We screened 1,823 files or segments plus 151 WhaleSonic bottom-file detection tables. Supplier selection remains. No third-party timing or voice labels entered the model. Detector thresholds and front ends differ. Of the original inventory, 1,501 short WhAM WAVs by Paradise and colleagues [S07](../../SOURCES.md#s07-wham-clips) and 13 Pacific Sound excerpts from the MBARI Ocean Soundscape Team [S470M](../../SOURCES.md#s470m-monterey-recordings), CC BY 4.0, gave no triples and no model inputs. The following source codes identify our transformations. See the linked ledger for original teams, permissions and releases.

* Dominica. Gubnitsky, Mevorach, Gero, Gruber and Diamant with DSWP and CETI, [S04](../../SOURCES.md#s04-may-recordings), 30 tag clips from May 2018 (245 windows, tags), including potentially repeated views from 20 and 23 May. Jacobs and colleagues [S06](../../SOURCES.md#s06-depth-and-posture), v2, 30 vertical array segments from 13 April 2018 (21, DM). Project CETI, DSWP and Haifa [S62R](../../SOURCES.md#s62r-remote-codas), 13 remote files from March 2023 (9, CETI). All held together, including uncertain dates.
* Mauritius. Berkenbaum and colleagues [S130](../../SOURCES.md#s130-mauritius-sparring), three CIANSCAPE WAVs from 4 May 2023 (21, MU). One date.
* Taiwan. [S468T](../../SOURCES.md#s468t-taiwan-audio), ASACTER, Wen and Chang, Hualien Formosa Association and Turumoan Whale Watching. 112 files, six windows from Figshare 30336022 v3, 30334822 v3, 30335239 v3, 28463648 v2 and 30335431 v2 (TW).
* Miksis-Olds and the ADEON team [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), 121 recordings at BLE, SAV, HAT, VAC and WIL (45). Rychen and colleagues [S09](../../SOURCES.md#s09-whalesonic), Norwegian 2023/24 recordings (489, WS). One reference channel per array-minute, separate A and B views. Assume overlap with [T-2877](https://github.com/DenisSergeevitch/whales2human/pull/2877). The earlier single-array screen yielded 336 WS windows. The final screen included both arrays on a growing snapshot, so this is not a paired array comparison.

Local peak contrast at least 8 where recorded (tags, TW, ADEON), detector peaks for CETI, coincident arrivals for DM and MU, aligned train detections for WS. For each held collection we fit a 20 to 32 to 16 to 10 network with SiLU hidden layers on all other collections. AdamW, 100 full-batch passes at 0.008, seed 709. Absolute losses on scaled interval count, mean of eight log grid errors and log median, weighted 3, 1, 1. The median head was auxiliary. The score uses the median of decoded intervals.

## How much does the gap vary?

[Recording and date breakdown](../../experiments/masked-neighbors/spread.csv). Positive values favor interpolation. Average network minus interpolation error within a file or date, then give each file or date equal weight. Both arrays and all overlapping windows stay together within a bottom file. These estimates answer a different question from the window-weighted table.

| Collection | Files | Mean gap by file (ms) | Dates | Mean gap by date (ms) | Date bootstrap 95% (ms) |
| --- | ---: | ---: | ---: | ---: | --- |
| Dominica | 37 | 15.18 | 8 | 16.06 | 1.65 to 30.02 |
| Mauritius | 3 | 1.39 | 1 | 1.00 | undefined |
| Taiwan | 5 | -12.43 | 3 | -9.52 | -16.80 to -5.29 |
| ADEON | 12 | 12.13 | 3 | 0.77 | -13.23 to 15.00 |
| WhaleSonic | 66 | 13.14 | 22 | 12.29 | 1.33 to 23.60 |

Sample dates with replacement within collection, 10,000 draws of the observed date count, seed 2878, percentile ranks 250 and 9,750. This describes the observed date mixture with fixed predictions. Three dates give very coarse limits, one gives no interval, and adjacent dates may share animals or instruments. The 275 Dominica windows include 192 from 20 May 2018 alone. These intervals cannot establish independent replication.

## Recount

Run `python3 -I experiments/masked-neighbors/check.py` from the root with Python 3.11 or later. [Window losses](../../experiments/masked-neighbors/losses.csv) are absolute errors in ms, with binary exact-count flags. Blank within-file cells have no eligible alternative. Expect 836 windows, 611 matched controls and the means above. Separate arithmetic on the export verified both primary means and hit counts. The [reproduction guide](../../experiments/masked-neighbors/README.md) includes the detection scripts, input hashes, actual and decoded intervals, and the five refits from detected times. All 836 rows reproduced within 0.00001 ms. A new test should reserve encounters with verified separate callers and compare against interpolation within the same bout before attributing a gain to a partner.

Selection used the observed middle run to define eligibility before masking. Like the [overlap audit](../../experiments/masked-overlap.md), this makes membership informative. We only compare methods on the same eligible windows. We do not predict whether a call occurred.
