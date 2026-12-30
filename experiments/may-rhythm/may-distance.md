# A contrast reversal without evidence of a twofold range reversal

29 December 2026 UTC · [S04 recording credits and access](sources.md) · [original decision](plan.md) · [timing argument](separation.md)

## Two actual receiver files

In [Gubnitsky et al.](https://doi.org/10.1038/s41598-025-97009-z) material from 20 May 2018, two openings about 83 s apart match on `sw140a_Coda_15` (R) and `sw140b_Coda_19` (S). Both devices label both openings external. This is Sheet1 rows 2 and 6, header counted, on each file. R and S identify recordings. The correspondence does not identify a common third animal. There is no verified third recording, uninterrupted time base, proof of joint wear or measure of subsequent action here.

Across all seven file pairs there were 22 linked rows, two external on both. The matching rule already requires agreement in size, ≤2 ms per corresponding gap and an onset lag within 15 ms of the other links' median in a clip pair. It can select small changes in relative timing. All the tests below reuse these selected rows. The [distance](may-distance-plan.md), [waveform](may-components-plan.md), [earlier copy](may-earlier-plan.md) and [energy](may-energy-plan.md) plans are successive local diagnostics written after the original contrast test. No population inference or independent validation on fresh encounters.

| Digital level difference R − S, dB | First opening | Second opening |
| --- | ---: | ---: |
| Median power at first three clicks | −5.469 | −11.854 |
| Median power before opening | −8.164 | −3.691 |
| Difference in signal over background | **+2.695** | **−8.164** |
| Same contrast in 2.8–5.7 kHz only | −1.719 | −8.791 |

The first result is especially instructive. The digital signal on R is **weaker at both openings**. At the first opening its local background is lower by even more, giving it a positive contrast advantage. Using the second background for both gives −1.779 and −8.164 dB. The broadband sign change survives the five original window choices. The first opening misses the required +6 dB. This blocks the planned comparison regardless of any timing result. Device gain, orientation, propagation and what the whale can hear remain uncertain.

An alternative scoring rule can give the desired outcome. Substituting the **maximum** 3 ms noise power in the earlier [−339,−180) ms background instead of the original median gives **+7.787 and −11.720 dB**. With the window ending at −339 ms it gives +7.722 and −11.498 dB. Eight of 16 dependent broadband maximum-background settings pass, including leave-one-click cases. Across the 16 broadband median settings the first advantage is only +1.580 to +4.184 dB, with none passing. These [later sensitivities](bands-plan.md) cannot replace the original choice.

The patterns are easy to retrieve given the marked intervals. On each of the four recorded openings the aligned three-click pattern outranks all 986 earlier candidate shifts. Even the weakest individual click wins its comparison with earlier positions by 23.47 dB. This checks local conspicuousness conditional on a supplied pattern. A difference in this score does not establish that one animal could not make out the signal.

## A test independent of clock origins

Take the time from the third click of one opening to the third click of the next on each receiver. Use the same emission at the two receivers within an opening. It need not be the same emitter across openings for this inequality. The instruments must run through both events with correct units, no missing time and no clock step. Assume straight direct paths, speed of sound 1,450–1,550 m/s, receiver speeds ≤5 m/s, initial slant range to each receiver ≥10 m, rates within 20 parts per million independently and mark errors within 0.5 ms each. These are assumptions, not estimated equipment specifications.

| Third position | Interval on R, s | Interval on S, s | R − S, ms | Largest R − S allowed, ms | Largest S − R allowed, ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Worksheet | 82.7000833 | 82.7016667 | −1.583333 | 3.724702 | 6.891368 |
| Local peak | 82.6999667 | 82.7015000 | **−1.533333** | 3.774696 | **6.841363** |

The local peak is the earliest greatest absolute deviation from the local mean over the 180 samples around the mark (60 kHz). The −92 sample difference persists at all five search widths. No rail or boundary winner. Both channels are mono. The weakest of the twelve original 3 ms blocks was 41.585 dB over the measured local background.

If R was at most half as far as S, and later S was at most half as far as R, the first delay favors R and the next favors S. The physical interval on R must then exceed that on S by **at least 20 × (2/1555 − 1/1445) seconds**, about **11.882642 ms**. Reverse the sign for the reverse order. For reported intervals x and y, mark bound e in seconds and fractional rate bound r, the largest physical difference is `(x+2e)/(1−r) − (y−2e)/(1+r)`. See the [derivation](separation.md).

Both orders fall short. For the third peaks alone the inequality permits a common factor up to 1.608 at the 10 m floor. The twofold exclusion needs a range floor above about 5.75744 m at the stated budgets. Holding the other assumptions fixed it disappears at about 1.76032 ms mark error. Allow **any** sample in each ±1.5 ms annotation window, then add 0.5 ms extra uncertainty on each, and S nearer first survives. With ±1 ms instead, neither order survives. Misidentifying a pressure component matters.

## Could those peaks be echoes?

A matching waveform does little here. In 43-sample snippets, allowing shifts of ±30 samples, nominal third correlations were +0.944 and −0.820. All three have the same sign within an opening. Yet **zero of six** nominal pairs were reciprocal winners over the five other marks, also zero at all 15 combinations of template and search width. The nominal assignment ranks 46th of 720 by mean bidirectional absolute correlation, first of eight if click position must be preserved. In the second opening the third comparison from S to R can even favor +0.860 at a 96-sample displacement when searching ±2 ms. Similarity and sign do not determine the path.

Shifting just one of the four third peaks earlier by 5.050 ms (R2 or S1) or 8.117 ms (R1 or S2) would suffice for one order to survive. No qualifying inverted repeat across all three clicks in an opening passed the primary energy requirements at a common 2–120 ms delay within the stated tolerance. With a narrower template and no relative level floor, one weak 6.1 ms candidate on S1 reached a score of 0.764. These checks do not exclude a direct component of different shape or delay.

The control adds scaled templates into copies of the real earlier sound. With a 0.1 relative RMS floor the negative matcher found 0, 4, 20 and 20 of 20 inverted examples at their exact positions at amplitudes 0.05, 0.10, 0.25 and 0.50 respectively. Of 20 **same-sign** copies at 0.25, zero were classified as inverted at the true delay but **15** passed as inverted within ±0.5 ms. The detector can switch lobes. This is a stress test on these backgrounds, not a field error rate.

## Drop waveform matching entirely

Vary all four third centers independently, one native sample at a time. No sign, shape, spacing across clicks or common delay is required. Start 120 ms before each local peak. End either at that peak or at the last full window before annotation +3 ms. Include any unrailed 43-sample window at least 6 dB above local background and at least 10% of the RMS of the window centered on the selected peak. **The 6 dB here is a local detection requirement. The original contrast gate compares receivers.**

| End of search | Counts at R1, R2, S1, S2 | Combinations | Largest R − S, ms | Largest S − R, ms | Minimum shortfall, ms |
| --- | --- | ---: | ---: | ---: | ---: |
| Peak | 32, 29, 32, 34 | 1,009,664 | 4.841 | 7.825 | 4.058 |
| Including late centers | 90, 87, 99, 77 | 59,688,090 | 6.925 | 9.508 | 2.375 |

These counts describe highly overlapping windows, **not independent trials**. The most favorable R-first assignment takes earliest R1 and S2, latest R2 and S1, with the opposite choices for S first. Exact endpoints bound the whole product. [The code](mayenergy.py) uses integer variance numerators, the exact 6 dB inequality and rational timing comparisons.

The result depends on the minimum level. At the primary width the greatest common RMS cutoffs still permitting R first and S first are respectively **1.435% and 1.134%** through the peak, or **1.435% and 4.084%** including later centers. Adjacent observed thresholds were checked. At zero relative floor both orders survive. These quantities describe recorded neighborhoods, not the amplitude of an isolated latent ray. Weak or canceled direct paths, larger time shifts, different emissions or a discontinuity in a file can defeat this test. Smaller changes of range, motion, noise and directionality can all coexist with these numbers. No identification of the caller, a listener, a response or meaning follows.

## Reproduce

Obtain the seven S04 worksheet and mono FLAC pairs in [the input ledger](inputs.sha256) through [the sources](sources.md). Keep them in one flat directory. From here with [the pinned packages](requirements.txt) and a fresh output directory run

```sh
python -IB replay.py result-may --may ./may
```

Inspect `may.txt` and `bands.txt` for the failed original contrast, `may-distance.tsv`, `may-distance-window.tsv` and `may-distance-grid.tsv` for timing, `may-components-summary.tsv` for alternative alignments, `may-earlier.tsv` and `may-planted.tsv` for the copy search, `may-energy.tsv` for the 810 settings and `may-energy-cuts.tsv` for the discrete boundaries. In the energy table `R_first` and `S_first` mean permitted by this necessary inequality. Blank means no complete set of centers. The signed differences subtract the required value, so negative means exclusion. No S04 audio or native source-time lists are redistributed.
