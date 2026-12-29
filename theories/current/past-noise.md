# T-4490 · When the detector loses a peak depends on where the second starts

28 December 2026 · @Serouce with OpenAI Codex · [#4490](https://github.com/DenisSergeevitch/whales2human/pull/4490) · [Plan before scoring](https://github.com/Serouce/whales2human/blob/31a2eda4d38cae3ef83276aa12d2b240ade90d03/experiments/past-noise/plan.md) · [Replay](../../experiments/past-noise/README.md)

**Moving the detector clock by half a second almost erased the advantage of a promising noise estimate.** The same audio went in both times. In the first alignment the new rule missed 37 peaks where the standard detector missed 207. In the other it missed 212 where the standard detector missed 213. These are repeated tests of the same clean peaks, with the two clocks compared on identical opportunities.

## A peak that explains the difference

On 14 January 2019 at Wilmington, I added 400 ms of a different day's recording from 164.300 to 164.700 s. A peak at **166.608 s** was present in clean sound with all three rules and both clocks. The proposed rule requires more than 11.8 dB above the median of the last three completed seconds.

* Starting the clock at whole seconds put the disturbance in one of those three seconds. The middle noise estimate barely moved. The peak cleared the gate at **12.24 dB**.
* Starting at half seconds split the disturbance across two of the three. Their raised background estimates left the same peak at **11.77 dB**. It disappeared almost two seconds after the edit ended.

This is a selected illustration from [WIL8](../../experiments/past-noise/clock.csv), host 20190114T013454Z, sample 1225733 relative to the 90 s clip start, edit second 74. [Recompute both margins](../../experiments/past-noise/check_clock.py).

## Planned test

[#4442](https://github.com/DenisSergeevitch/whales2human/pull/4442) showed that estimating noise over a whole second can hide an earlier peak on AEON. A clean noise estimate is available in that simulation only. Could the detector use sound already recorded instead? [#188](https://github.com/DenisSergeevitch/whales2human/pull/188) used a previous second in another detector. Here I compared three noise estimates in the same four-channel detector, changing both peak selection and the signal-to-noise gate.

I used 24 recordings from 24 weeks in [T-3615](../../discoveries/six-in-mixtures.md), in 12 pairs from four ADEON sites. Each recording served as both host and donor. For each host I placed 114 background-matched 400 ms cuts from its partner across six separate replays. Each cut was centred in a second. I excluded the cut and a 50 ms guard on each side. Each positive count below means an existing peak was missed at the same time and direction. No animal heard the additions.

| Rule | Noise estimate | Before cut | After cut in same second | Next second | Two later | Three later | Total missing / 16,382 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Current | Enclosing second | 105 | 121 | 0 | 0 | 0 | 226 (1.38%) |
| Last | Previous second | 0 | 0 | 436 | 0 | 0 | 436 (2.66%) |
| Three | Median of three previous seconds | 0 | 0 | 33 | 23 | 9 | 65 (0.40%) |
| Opportunities | Shared clean detections | 1,140 | 1,189 | 4,676 | 4,684 | 4,693 | 16,382 |

Last moved the gap into the next second. It also exposed a longer interval. Current could lose peaks in only half a second outside the guard, Last in a full second. The corresponding exposed rates were **226/2,329 (9.70%)** and **436/4,676 (9.32%)**. The doubled count does not imply twice the risk for a peak within that affected interval.

The primary comparison used 4,844 distinct peaks found by all three rules on clean sound. The 65 misses for Three involved 33 distinct peaks. [Rebuilding noise and peak power separately](../../experiments/past-noise/check.py) reproduced all 727 missing positions across the three rules, including the time bands. This checks why assigned peaks vanished. It uses the same clean times and cannot independently establish their origin.

| Site | Opportunities | Current | Last | Three |
| --- | ---: | ---: | ---: | ---: |
| Jacksonville | 3,453 | 37 | 62 | 0 |
| Wilmington | 2,833 | 33 | 65 | 0 |
| Virginia Canyons | 7,344 | 111 | 226 | 43 |
| Cape Hatteras | 2,752 | 45 | 83 | 22 |

**The planned prediction passed.** Three at least halved the losses of Last and beat Current, also after removing any pair in both directions. It beat Last at all four sites. The pooled differences in percentage points were −2.26 against Last (95% interval −2.71 to −1.92) and −0.98 against Current (−1.18 to −0.80). Removing one pair at a time left −1.03 to −0.92 against Current. All intervals here are descriptive, resampling whole pairs within site, three pairs per site, 10,000 draws. [Per-pair counts](../../experiments/past-noise/counts.csv) · [Every common loss](../../experiments/past-noise/losses.csv).

## What that success leaves out

Changing the threshold changes the clean reference. Current found 4,894 clean peaks. Last lost 35 and added 49, Three lost 43 and added 56. The difference in disagreement rates was 0.31 points, within the planned one-point cap. All three found zero peaks in 48 minutes with the channels shifted apart. This is a limited coincidence control. There is no truth set for false positives on real sound.

Counting **all** original Current peaks, including those already lost on clean sound, gave 249, 567 and 221 misses out of 16,548 repeated opportunities. Three's advantage over Current shrank to 0.17 points (Three minus Current −0.46 to +0.08). In pair VAC15, Three missed 71 against 57 for Current. Compared with each rule's own clean detections, the added sound cost 249/16,548, 498/16,604 and 132/16,606, respectively. No new detections appeared outside the guard in these comparisons. No mixed sample exceeded full scale. [Clean and shifted controls](../../experiments/past-noise/controls.csv).

## Post hoc challenge with the same audio

I recorded a [second plan](https://github.com/Serouce/whales2human/blob/986a3f4d90b82e282e0a05f784425ad7ecc84aa4/experiments/past-noise/challenge.md) after the first result, before shifting the clock. The original design put every disturbance inside one second. I shifted the detector's grid by 0.5 s, holding the sound, gain and absolute peak positions fixed. For **both** clocks I added the preceding half second to cover newly exposed times and required the same clean peaks under all six combinations. This changes the denominator from the planned run.

| Common panel of 4,816 peaks | Current | Last | Three | Three minus Current, points (95%) |
| --- | ---: | ---: | ---: | ---: |
| Cut inside one second | 207 | 408 | 37 | −0.913 (−1.105 to −0.728) |
| Same cut across two seconds | 213 | 216 | 212 | −0.005 (−0.105 to +0.086) |

Each cell has 18,624 opportunities. The difference between the two advantages was **0.91 points** (0.71 to 1.09), still 0.85 to 0.97 after any pair deletion. The shifted comparison itself changes sign across pairs. At WIL8 Three lost 25 versus 17 for Current, at HAT1 it lost 10 versus 14. The separate power calculation agreed for every file, rule and clock (144 totals).

Against all original Current targets in the wider windows, the shifted Three lost **451/18,929** against **381/18,929** for shifted Current, +0.37 points (+0.09 to +0.59). This panel includes clean disagreements with the original clock. It measures preservation of that particular reference. [Clock counts](../../experiments/past-noise/clock.csv) · [Independent check](../../experiments/past-noise/check_clock.py).

## Decision

Keep the current detector for existing comparisons. For a claim about a short pause after a sound, **move the analysis clock while keeping the recording fixed**, and check how many clean peaks the proposed correction itself changes. A past-only noise estimate can move an artificial pause into a plausible response window. The rest of this detector still uses nearby future samples.

These are reused, preselected active clips. The edits include background and arbitrary sounds. Echoes, unidentified VAC double clicks and other species can contribute. No individual, listener, natural masking rate or behavioural response is identified. This study does not revise the six-mark result or a discovery. The next test would randomise alignment continuously on other instruments and use independent annotations of genuine peaks during sustained changes in background.

University of New Hampshire and JASCO Applied Sciences (2020), [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), NOAA NCEI [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). Thanks to the ADEON field team including Jennifer Miksis-Olds, @abarsegov and @lemonleks for the detector and calibration and @raphaelorlev for T-3615. Codex designed, ran and checked the experiment for @Serouce.
