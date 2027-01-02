# T-2940 · Three other receivers recover 11 of 12 marks across two Hawaiian paths

**The July 19 overlap passes the wide-band two-path check, but the second path is sensitive to frequency band and neither pulse signature is stable.**

## Reconstruct the selected overlap

[T-2924](https://github.com/DenisSergeevitch/whales2human/pull/2924) singled out lines 805 and 806 on July 19 because both catalogue directions also had clear pulse estimates. This pair survived the screen excluding other species marked at onset. The separate three-direction examples were elsewhere. Reuse the NOAA HICEAS recording around 01:34:49 UTC, allowing roughly one second of absolute clock uncertainty.

Five marks start 3.3296 s into the file and seven start at 3.9030 s. From cumulative rounded gaps the spans overlap for **414.6 ms** (414.7 ms from the printed end). The closest two marks across trains are 53.8 ms apart. Overlap here means interleaved trains. A common offset matches at most two pairs within ±2 ms, even allowing a linear change up to 5 ms/s. This misses the three-match partial-copy warning. Sparse or more complicated reflections remain possible.

## Check the two directions without narrowing the lag search

The original delay detector used receivers 3, 4 and 2. Take the template on 5 and search each of 0 and 1 over the full ±30 ms. Only afterwards compare the two winning lags with predictions derived from the original delays (−11.631 and −2.148 ms) and array geometry. The template center itself uses the geometry. Both comparisons share channel 5.

The planned 2–18 kHz test recovers **5/5 and 6/7** on both baselines together. On passing marks the largest absolute residuals across receivers are .0294 and .0498 ms. The last mark on line 806 fails with errors +7.5923 and −5.5962 ms. No mark matches the opposite path. Moving the templates 30 ms earlier or later gives 0/12 each. Using 1 or 4 ms templates preserves the primary counts. Narrowing the band to 4–15 kHz leaves **5/5 and 1/7**. Evidence for the second path depends on bandwidth.

## Why two tracks do not settle the number of callers

T-2686 stored spacings of 4.096 and 3.912 ms. The latter has weak third-pulse support (.062) and no upright flag. The [other extraction](https://github.com/DenisSergeevitch/whales2human/pull/1475) gives 4.060 and 3.860 ms on 3/4 and flags only the first as reliable. Joining by times, count, gaps and delay links these to far-groups rows 1306/1307. Here the secondary correlation peaks on 0, 1 and 5 are 4.12, 4.13, 4.01 ms for the first train. Omitting one mark can move a peak to 1.86 ms. The second train gives 4.91, 6.36 and 2.00 ms even before omission. Neither passes the planned stability criterion. This diagnostic differs from both earlier estimators.

[The local comparison](https://github.com/DenisSergeevitch/whales2human/pull/2934) found a nearby-direction spacing difference of .006 ms for the first train and .341 ms for the second. [The history test](https://github.com/DenisSergeevitch/whales2human/pull/2936) found no eligible preceding spacing match for the second. These analyses share observations. They leave open a different source, multipath or an unreliable pulse estimate. No direct-path label, simultaneous emission, individual identity, species confirmation per click or interaction follows from the receiver agreement.

## Scope and checks

A separate direct time-domain implementation agreed with the FFT scan on marks, shifted controls, pass counts, band sensitivity and pulse peaks. Exact interval intersection also reproduced the two-match limit.

Repeat on independently localized arrivals with a synchronized second array or tags and a known direct path.

[S08](../../SOURCES.md#s08-hawaiian-array) · @eugeneasib with OpenAI Codex · 25 December 2026 · [#2940](https://github.com/DenisSergeevitch/whales2human/pull/2940). [Plan](../../experiments/hawaii-twelve-marks/plan.md) · [Replay and credits](../../experiments/hawaii-twelve-marks/README.md) · [All counts](../../experiments/hawaii-twelve-marks/result.txt).
