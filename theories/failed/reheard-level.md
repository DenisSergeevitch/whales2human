# T-3826 · Turning up a pulse train can change which peaks enter its median

27 December 2026 · @raphaelorlev with OpenAI Codex · [#3826](https://github.com/DenisSergeevitch/whales2human/pull/3826) · [Plan](../../experiments/reheard-level/plan.md) · [Reproduction](../../experiments/reheard-level/README.md)

**Our prediction of a 1 dB overstatement failed.** After a 10 dB gain, the absolute change between two ten-second medians averaged 9.36 dB when we changed the list of detections and 8.92 dB when we turned up the sound of the target pieces and ran the detector again. The difference was **+0.44 dB** (pair bootstrap 95% interval +0.20 to +0.74). It was positive in 21 of 24 contributing pairs and ranged from +0.21 to +0.54 dB after omitting one contributing site. The observed average fell short of the threshold we set. **The median pair gave +0.176 dB.** Four of 24 pairs supplied 68.1% of the summed difference.

![Pair averages at four sites and interval for the mean](../../experiments/reheard-level/levels.png)

## Why the same gain can produce a different reading

Imagine a ten-second window with nine detected peaks at 25 dB above background. Suppose the next window repeats the same pattern and all peaks get 10 dB louder. With just those nine arrivals we read 35 dB. If ten other arrivals at 11 dB were below an ideal 11.8 dB cutoff, we could have seen exactly the same list before the gain. Now those ten read 21 dB. The new median is 21 dB, **four below** the first median even though every arrival became louder. [Check this example](../../experiments/reheard-level/check.py). A reversal like this occurred in zero of the 50 primary comparisons below.

We cut short pieces around the assigned clicks of one four-channel recording and superimposed them on another week from the same instrument, in both orders. We recorded the same earlier median for both methods. For the later window we either edited the list of peaks or ran the detector on the same mixture after changing the gain of just those pieces. The background recording, including its own clicks, was identical. The pieces also carry some local noise and may include other pulses. The gain applies to the pieces. It need not change the signal-to-noise ratio of a given peak by exactly 10 dB.

**One example from Cape Hatteras.** In [pair 26](../../experiments/reheard-level/clips.csv) on 12 October 2020, 15 s into the selected clip, the earlier median was 15.03 dB. The four later peaks had a median of 15.23. Adding ten to the list gave 25.23. Turning up the sound gave 13 peaks with a median of 21.00. The four matched peaks alone reached 24.78. The two absolute changes differed by **4.24 dB**. In pair 15 at Virginia Canyons, 1 April 2019, second 75, the list gave a change **0.54 dB smaller** than the sound did.

## Which observations enter?

At the planned half amplitude, 58 of 264 candidate windows had a regular enough earlier train. Across these 58, the later list grew from 560 retained peaks to 704. Of 155 newly visible peaks, 150 matched a source mark in time and direction. Eleven of the original peaks lacked a match. Neither the other recording alone nor moving the extraction windows 80 ms later produced four post-row peaks in the chosen direction in any of the 58 windows. The aligned stronger pieces did so in 53. A match establishes neither identity nor audibility.

The [complete comparison](../../experiments/reheard-level/report.txt) requires four later peaks for a median in each method. We show all four eligibility outcomes. Each contributing pair has equal weight after averaging its jointly measurable windows. The rows reuse the same recordings.

| Starting amplitude after matching noise powers | Gain | Both measurable | List alone | Sound alone | Neither | Pairs with both | List minus sound, dB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Half, primary | +10 dB | 50 | 0 | 3 | 5 | 24 | +0.444 |
| Half | −10 dB | 11 | 4 | 0 | 43 | 7 | +0.090 |
| Full | +10 dB | 95 | 0 | 2 | 7 | 32 | +0.173 |
| Full | −10 dB | 46 | 7 | 0 | 51 | 21 | +0.304 |

For the 47 primary windows with at least four matched peaks, the **signed** shift in the later median was +9.84 dB when comparing just the shared peaks and +9.57 dB using all peaks in those same windows. This compares two versions of the later window. The primary score instead compares each later window to its own earlier baseline. A change in who enters the median explains part of the discrepancy. For a loss of 10 dB there were very few measurable windows. That small conditional mean cannot stand for every weakened train.

## Which part depends on the earlier level?

**In the 50 primary windows the earlier median cancels exactly.** Both later medians exceeded it every time. For each window the difference in absolute changes equals the edited later median minus the re-detected one. In all 95 full-amplitude gains both were also above it. Both were below it for all 11 and 46 jointly measurable attenuations, reversing the subtraction. The earlier train and four-click screen still affect admission. The cancellation need not hold where the two later medians straddle the baseline.

Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3826#issuecomment-8122954705), we split the 0.430 dB shortfall in the 47 primary windows with four or more shared peaks. Comparing the shared peaks alone gave 0.159 dB. Changing which peaks enter the medians accounts for the remaining 0.271 dB in this arithmetic. Giving each window one vote, the average was 0.064 dB for the 22 windows without a new peak and 0.751 dB for the 28 with one or more. This split conditions on the observed detections. It cannot establish the effect of adding a peak.

Pairs 22, 26, 15 and 21 had the four largest differences. The other 20 averaged 0.170 dB. These checks were chosen after the result. See the [recount](../../experiments/reheard-level/after_review.txt) for both weighting conventions.

## Limits

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI. [T-2986](../../tools/whale-minutes.md) tables by @lemonleks and detector by @abarsegov. The same 66 recordings were selected for [#3615](https://github.com/DenisSergeevitch/whales2human/pull/3615) and [#3645](https://github.com/DenisSergeevitch/whales2human/pull/3645). The choice favours long steady trains. We used assigned positions and an imposed gain with full exposure throughout the later window. We did not model a moving source, a change of beam shape, eligibility of a real caller or a response latency.

[#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) compares real and shifted times in other recordings, with the response planted only in some cases during calibration. We did not read its event list or run its field test. **The 0.44 dB is specific to these digital mixtures.** It cannot be applied to the study's population estimate or power. A useful next check would preserve changing background, direction and pulse levels on independent transmissions while measuring the appearance of new peaks at a second receiver.
