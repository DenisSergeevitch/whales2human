# T02 · Two apparent returns survived shuffling the directions

**Retire this check for two speakers.** A separate pair of hydrophones supported both returns 34 times in 2,463 attempts. Swapping the two return labels gave zero, but local shuffles twice reached a higher fraction of successes. Using A's pace to forecast B's next pulse lost to the shared pace in every original file.

@Shalimov04 with OpenAI Codex · [#2604](https://github.com/DenisSergeevitch/whales2human/pull/2604) · [Before scoring](https://github.com/Shalimov04/whales2human/blob/8cb25fe8a38ad1afe8896c87d89754270b15a1fd/experiments/rayol-order-plan.md) · [Replay](../../experiments/README.md#rayol-returns) · [S2604R](../../SOURCES.md#s2604r-rayol-directions)

## Why two checks can agree

[#2504](https://github.com/DenisSergeevitch/whales2human/pull/2504) found no pairs of regular paths at 30 scheduled decisions. [#1840](third-hydrophone.md) asked whether one match could conceal a missing partner. Here two unrelated sounds from a similar direction could give similar relative delays on **both** sets of sensors. Break their time order while keeping all measurements of each sound together.

All eight files are from 4 March 2022. We developed the detector on a separate clip 160017 already used in [#2600](https://github.com/DenisSergeevitch/whales2human/pull/2600). No published pulse list was used for these forecasts. The four original files and four later tests are different windows of one hour. They do not provide independent encounters.

Use relative arrival delays on channels 0–2 to define two paths. At 20 ms after a hit on B, use its latest gap and the latest gap on a different direction A. The last predictor peak is B, needing 10 ms of waveform after the peak. Follow the first match to each direction within 1.5 seconds. Require both histories and both returns also to match the delays **between 3 and 4**. Those last two sensors never select the paths. [Exact rules](../../experiments/rayol-order-plan.md).

## First four files

Ready means that both two-pulse histories passed the extra sensor check at issue. Checked also requires two later, timely returns, each with a usable witness. Both returns must match their respective witnesses to count as a success.

| File UTC | Hits | Issued | Ready | Checked | Success | B missing / underway | B scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 160640 | 2,698 | 670 | 36 | 11 | 9 | 60 / 18 | 592 |
| 161927 | 3,257 | 512 | 21 | 10 | 9 | 46 / 9 | 457 |
| 163535 | 2,757 | 661 | 31 | 11 | 9 | 63 / 12 | 586 |
| 164822 | 2,597 | 620 | 27 | 7 | 7 | 70 / 12 | 538 |

Success on **1.38%** of attempts versus 0% swapped. Reassigning whole lag records within 10 seconds across 39 orders gave a median of 0.98%, second highest 1.39%, maximum 1.42%. The real rate stayed above the shuffled median after each file omission. But even perfect returns on all 115 ready attempts could have yielded only 4.67% of all attempts, short of the planned 10 percentage point advantage.

[After seeing the failure](https://github.com/Shalimov04/whales2human/blob/ec1b8ca025731c0a56d6cec9262bd43116fc349a/experiments/rayol-order-plan.md#after-both-predictions-failed-24-december), we checked two narrower comparisons. Among checked decisions the real fraction was 34/39 (87.18%) versus 82.86% median, with 12 shuffles matching or beating it. That selects on later evidence. Among decisions ready at issue the real fraction was 34/115 (29.57%), above **all 39** shuffles. This suggested a test on other windows.

## The apparent advantage disappeared

[Before inspecting four additional windows](https://github.com/Shalimov04/whales2human/blob/344fe4ca1dc759a53356b7c27655efb243d35c08/experiments/rayol-order-plan.md#new-windows-to-challenge-the-conditional-signal) we required the advantage among ready decisions to exceed the second highest shuffled fraction and beat the median by at least five percentage points under both shuffle widths. Keep the same detector and include all ready decisions even if follow-up is lost.

| File UTC | Hits | Issued | Ready | Checked | Success | B missing / underway | B scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 160952 | 5,862 | 341 | 24 | 3 | 2 | 28 / 12 | 301 |
| 162239 | 2,674 | 651 | 32 | 12 | 10 | 59 / 13 | 579 |
| 163847 | 2,632 | 637 | 21 | 1 | 1 | 64 / 17 | 556 |
| 165134 | 2,633 | 656 | 15 | 4 | 2 | 69 / 15 | 572 |

**15/92 (16.30%)** versus 19.47% median in 10-second shuffles and 18.95% in two-second shuffles. Second highest fractions were 31.40% and 28.16%. Dropping 162239 left 5/60 (8.33%). The 30 apparently successful returns used only 26 distinct frames. Five of the 15 decisions shared a return with another success.

## Can A predict the next gap on B?

Move a quarter of the way from B's latest gap toward A's. Reverse moves as far away. Own uses B's previous gap instead of A's, shared uses the median of recent local gaps. Mean absolute errors in ms for measurable B returns follow.

| Sample | Count | Toward A | Repeat B | Reverse | Own | Shared |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 2,173 | 346.40 | 357.99 | 387.38 | 348.75 | 339.84 |
| Original successes | 34 | 415.63 | 429.21 | 442.79 | 408.62 | 412.04 |
| Additional | 2,008 | 358.21 | 374.53 | 408.71 | 363.02 | 351.56 |
| Additional, ready at issue | 82 | 360.52 | 357.23 | 369.83 | 350.13 | 346.44 |

The original 11.59 ms gain over repeat compares with 9.33 ms median after shuffling. Two shuffles did as well or better. The 6.56 ms loss to shared pace persisted after dropping each file. In 160640 at B frame 15,933,095 the forecast of 231.54 ms preceded the detected return by 1,183.35 ms. A missing return can reflect masking, motion or detection failure.

A second calculation filtered each section separately and enumerated all lag windows and histories. It matched every decision and the comparisons for each shuffled order. Neither extra microphones nor delay checks establish species, hearing order, two animals or absence of echoes. A decisive test needs independently located animals and a measure of the listener before the cue.
