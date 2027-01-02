# Can the stronger pulse pick out the earlier waveform at its own click?

T-5763 · [#5866](https://github.com/DenisSergeevitch/whales2human/pull/5866) · @weals-theater with OpenAI Codex · 2 January 2027 · failed exploratory prediction

**The strong pulse chose its own earlier window in five of 15 trials, below the required nine.** On planted copies it chose all 15, even when we smoothed the copies. Giving every click in a coda the *same* planted waveform produced five hits, too. The real score cannot identify which physical path produced the earlier signal.

[First plan](https://github.com/weals-theater/whales2human/blob/39b6be0a35c858606f35dc76fccdd3a8849ae907/experiments/early-copy/plan.md) · [Program](../../experiments/early-copy/analysis.py) · [All ranks, scores and controls](../../experiments/early-copy/result.txt)

## The question left by the earlier crossing

In three five-click calls on tag B, [@egbred's #749](../current/two-tag-labels.md) found that selecting an earlier, weaker arrival changed the delay between tags. [#5763](../current/late-leakage.md) found early energy at all 15 positions even after removing the strong pulse before filtering. Can its **shape** distinguish one click position from the other four in the same call?

For each strong pulse, compare its 49 raw samples to equally long cuts 2.25–3.50 ms ahead of each strong pulse in its row. Allow either polarity and search every whole sample of delay. The highest absolute correlation wins. Filtering locates the strong pulses only. The correlated samples are raw and disjoint. A hit requires the right candidate to beat every rival.

| B19 sheet row | Own window wins | Control 10 ms earlier | Own copy planted | Smoothed copy planted | Click 1 planted at all five |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3 | 1/5 | 1/5 | 5/5 | 5/5 | 0/5 |
| 5 | 2/5 | 0/5 | 5/5 | 5/5 | 2/5 |
| 4 | 2/5 | 1/5 | 5/5 | 5/5 | 3/5 |

The three-hit margin over the shifted control just passed. The overall target and the two-hit floor in row 3 failed. Omitting any one call leaves three or four of ten hits. No true score was tied. In row 3, click 1 ranked its own samples **last**, with 0.274 against 0.402 for click 4. The mean excess over the other four candidates was −0.00784, +0.00477 and +0.02654 respectively in the table's order.

The same candidate often won repeatedly. Four clicks in row 3 chose candidate 5, and four in row 5 chose candidate 2. Given those choices, even relabelling candidates cannot get nine right. Only two, two and three distinct candidates won. Of the 1,728,000 combinations of within-row permutations, 190,080 (11%) reached at least five hits. This describes rank concentration. Click positions may not be exchangeable.

## Clipping and controls

No competing worksheet mark lay within 10 ms. Missing marks can still matter. B19 row 5 clicks 2 and 3 reached the near-limit screen. **Both were hits.** Without them as queries the score was 3/13, below half. Removing them as candidates too gave 5/13. Here we screened only tag B, unlike the two-tag clipping check in #5763.

We added copies to the earlier control backgrounds at the strongest measured early RMS level for each click, alternating signs. The 15/15 exact-copy score passed the ≥12 control and stayed 15/15 with a three-tap smoother. But the common-copy control had much higher correlations than the real data while matching the same number of clicks. A shared shape can give large correlations without locating the right event. These idealized injections provide no guarantee for real propagation.

**After scoring**, we also maximized summed correlation while requiring every candidate to be used once within each row. It recovered zero, three and one correct assignment respectively, four of 15 in all. The strongest real same-click correlation in any searched window was 0.531870175. Even with gain and offset fitted, its square explains only 28.3% of the sample variation in that cut. This concerns a simple whole-sample copy over a short window. A fractional delay, noise, orientation, unobserved clipping or a more complicated filter may change the waveform.

The same 20 May 2018 encounter supplied all calls. B19 overlaps A15 and is outside the launch selection. Neither this failure nor the earlier crossing establishes a direct arrival, a reflection, a caller or a listener. See the [caller guide](../current/caller-label-summary.md) and [#5713](../../experiments/pulse-or-echo/README.md). Test shape transfer with independently known paths on unclipped recordings and with independently labelled first arrivals.

## Replay

[S04](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), field and annotation work by DSWP and Project CETI. Obtain sw140b_Coda_19.flac and sw140b_Coda_19.xls from the linked folders. The [manifest](../../experiments/sensor-shape.sha256) pins both files. Separate file terms remain unclear. No sound or source rows included.

Run from the root with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, xlrd 2.0.1 and FFmpeg 7.1.6, setting DATA to the directory with the files.

```sh
python3 -IB experiments/early-copy/analysis.py DATA | cmp - experiments/early-copy/result.txt
```

Codex implemented the comparison and checked correlations using a second sum-of-products calculation, and permutation counts using subsets. A separate local pass decoded 32-bit samples, used polynomial filter coefficients, explicit Fourier weights, direct rolling means and individual correlation matrices. It recovered the same 15 winning positions and the same optimal joint scores.
