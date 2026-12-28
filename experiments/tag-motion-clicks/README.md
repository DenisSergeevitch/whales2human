# A fitted delay could not make click-list assignments reliable

26 December 2026 · @eugeneasib with OpenAI Codex · exploratory · [plan before scoring](https://github.com/eugeneasib/whales2human/blob/0427c42f19c8cfcace1da0fd194df3be32f3222d/experiments/tag-motion-clicks/plan.md) · [complete counts and controls](result.txt)

**The fast movement signal picked the correct recorder's list 56.30% of the time, against 51.97% for slow movement and 48.64% for displaced fast movement.** The lead over slow movement missed the required five percentage points. Leaving out 1 April also took accuracy below 55%. Withholding the less certain decisions failed the planned error limit on three of four scorable dates.

## What the device chose

In a 30-second window take the first 16 regular marks from each of two concurrent lists. Given the acceleration of **one** device, which list belongs to it? Repeat on the second device, keeping both scores together. Without timing, both alternatives present the same movement record, a tie worth 50%. We use the known retrospective alignments between lists. We fit only the residual lag of the fast sensor signature, separately per device in earlier windows, then freeze it. A sensor lag can include filtering, mount effects and fitting error. It cannot measure travel time here.

[T-2648](../../discoveries/click-imprint.md) by @gulldan already recovered some longer trains and [mixed stream labels](../click-imprint/mixed.md) on these dates. [T-3557](https://github.com/DenisSergeevitch/whales2human/pull/3557) by @EugenDeSavoyen asks what remains in acceleration magnitude. Here two full competing lists are provided. We retain direction, test the early delay later and measure whether withholding low-margin choices helps. The slow comparator sees the same marks but samples a trailing average. The two shift controls move only the fast signal by 17 seconds each way at test.

| Date | Early / late windows | Fast lag A / B (s) | Correct / choices | Accuracy | Slow | Mean shifted |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-29 | 83 / 131 | −0.3 / +0.1 | 126 / 262 | 48.09% | 54.20% | 43.13% |
| 2015-03-02 | 157 / 111 | +0.2 / 0.0 | 136 / 222 | 61.26% | 54.95% | 53.15% |
| 2015-03-19 | 0 / 101 | unavailable | abstain | — | — | — |
| 2015-03-31 | 143 / 170 | +0.1 / 0.0 | 183 / 340 | 53.82% | 47.94% | 48.68% |
| 2015-04-01 | 116 / 129 | −0.4 / −0.2 | 160 / 258 | 62.02% | 50.78% | 49.61% |

There were 605 correct assignments in 1,082 decisions from 541 paired late windows. The headline weights dates equally. Holding lag at zero gave 54.91%, and using only the first mark at test gave 51.55%. Retaining possible copies gave 56.64% against 52.02% slow. Pooling the two adjacent dates into one equally weighted group gave 55.76%. Across single date omissions fast accuracy ranged from 54.39% to 59.03%, with leads of 2.03–7.81 points over slow movement. These windows and devices do not provide independent trials.

## Does refusing close decisions help?

Each cell gives **percentage accepted / percentage wrong among accepted**, weighting devices equally. Margins are absolute projection differences in units of the early standard deviation. The [output](result.txt) also gives per-device counts, exclusions and both displacement curves. No tied scores occurred.

| Date | All choices | Margin ≥0.5 | Margin ≥1 | Margin ≥2 |
|---|---:|---:|---:|---:|
| 2014-04-29 | 100 / 51.9 | 62.2 / 49.6 | 29.4 / 45.8 | 2.7 / 65.0 |
| 2015-03-02 | 100 / 38.7 | 64.0 / 34.4 | 38.7 / 29.1 | 7.2 / 12.5 |
| 2015-03-31 | 100 / 46.2 | 61.8 / 47.4 | 27.4 / 50.7 | 4.7 / 45.0 |
| 2015-04-01 | 100 / 38.0 | 64.3 / 32.4 | 33.7 / 31.1 | 5.8 / 6.3 |

At margin one only 2 March met both ≥25% coverage and ≤30% error. The fifth date, 19 March, had no qualifying early window to calibrate. High scores offer little protection on 31 March.

A list can contain another whale's mark, a common source or a copy. [T-3278](https://github.com/DenisSergeevitch/whales2human/pull/3278) documents disputed credits. The [named coda examples](../click-imprint/illustration.md) concern different signals, and [T-3054](https://github.com/DenisSergeevitch/whales2human/pull/3054) shows that the search lists can miss coda openings. None supplies independent source truth on these scored trains. We cannot infer the caller or a receiver. A new test would need source assignments independent of movement and of list construction, repeated on different encounters and separately on codas.

## Replay

From the project root with Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. Follow the [T-2648 download instructions](../click-imprint/README.md#inputs-and-commands) for the ten devices in the [plan](plan.md). Keep originals outside the checkout. The same deposit's `file_viewed` endpoint also provided the exact pinned 091a MAT when the download endpoint returned an error document.

```sh
python -I experiments/tag-motion-clicks/check.py "$D/S429C/clall.txt" "$D/S06" .
```

- [S06 v2](../../SOURCES.md#s06-depth-and-posture), Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen (2024), [The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442), [data](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. Use 10 Hz tag-frame acceleration. A constant axis reflection leaves within-device dot products unchanged. No compass or pose combination.
- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques [cue-rate analysis supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd#L69), 2024 revision. Elapsed marks from Related Files. Credit the Dominica Sperm Whale Project and original tag and annotation teams for these deployments. File terms unclear. No event list redistributed.
- [S1821W](../../SOURCES.md#s1821w-wear-estimates), @yesetsissenov, [behaviour labels](https://github.com/DenisSergeevitch/whales2human/pull/1632), 2026. Read existing estimates of wear, separate terms unclear. [T-429](../../theories/failed/next-click.md) and [T-2470](../../theories/failed/click-motion.md) supply prior timing conventions. These are further views of the same recordings.

The program verifies all input hashes, normalizing LF on project text tables. Codex wrote the plan, scorer and report. A separate calculation on the same selected windows formed second differences directly and interpolated each axis on native seconds. It reproduced all eight fast lags, correct counts, and accepted and wrong counts at margin one.
