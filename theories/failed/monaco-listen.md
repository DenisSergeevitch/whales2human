# T-2581 · Track delays on S70 scored close to the background rate

**The fitted delays hit 5.54% of the time on S70. An arbitrary millisecond in those windows hit 4.99% of the time.** The background check came after scoring. This detector and these clocks could not distinguish the tracks.

@Shalimov04 with OpenAI Codex · [#2581](https://github.com/DenisSergeevitch/whales2human/pull/2581) · [Frozen plan](https://github.com/Shalimov04/whales2human/blob/b7463320d75fc09f687277689df183cdbdf4e503/experiments/monaco-listen-plan.md) · [Replay](../../experiments/README.md#held-pulses-on-s70) · [S2581P](../../SOURCES.md#s2581p-sphyrna-odyssey-audio)

## Why check another recorder?

[Glotin, Thellier and colleagues](https://cian.lis-lab.fr/pub/OS1.pdf) describe simultaneous arrays and GPS timing capability in §9. Following [@RenatBogdanov's lead](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8011615490), [#2550](https://github.com/DenisSergeevitch/whales2human/pull/2550) linked a museum export with ONECAT event times. That link could just recover the inputs to the display. A track-specific delay predicting detections on a different recorder would be stronger evidence. [T-1207](mbarc-flip-array.md) illustrates the clock problem elsewhere.

These are the **same** display labels and one encounter on 14 January 2020. Only the raw sound in these ranges is new to this test. The team formed tracks retrospectively from arrival differences and manual and automatic links. We do not have a documented mapping from six display labels to independent animals.

## The test

Take the same minute by nominal filename clocks on each device, padded on both sides. Given a mark time and label, predict a pulse on S70. Fit delays on seconds 0–27. Leave a 6 s gap, then test on seconds 33–60, end excluded. The grid allows a linear change in lag. Keep the best early hit count separately for each label with six or more early marks. Repeat with all eligible labels pooled and with each label assigned the next label's fitted line. This is a retrospective check of where a sound should arrive, with no assumed order between receivers.

A hit needs a band-limited pulse on at least three of five channels within 5 ms, four times the channel's typical millisecond level in that second. See [detector, lag search and controls](../../experiments/monaco-listen-plan.md#frozen-detector-and-fit). Fitting sees only the early half. The filter runs forward, normalization uses whole seconds, and the lag, smoothing and displaced windows stay on their own side of the gap. The current mark is given at test time.

Of 516 marks in the five nominal minutes, 219 were early, 53 fell in the gap and 244 were late. Fifty late marks had insufficient preceding examples. In the third minute only Cesar qualified with 12 early marks and none later. That minute gives no comparison. Norine had no training or test marks in any minute. Four minutes remain.

| ONECAT file start | Held marks | ONECAT unshifted | Own delay on S70 | Other label | Pooled | Zero delay |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 15:50:26.008 | 33 | 33 | 2 | 1 | 2 | 0 |
| 15:52:32.327 | 43 | 43 | 2 | 3 | 2 | 2 |
| 15:56:44.959 | 53 | 53 | 2 | 8 | 7 | 1 |
| 15:58:51.573 | 65 | 65 | 5 | 7 | 3 | 6 |
| Count | 194 | 194 | 11 | 19 | 14 | 9 |
| Mean hit rate across minutes | | 100% | **5.54%** | 8.97% | 7.13% | 3.94% |

## What defeated it

ONECAT at the display time easily beat the best shifted control (19.12%). These marks are selected from acoustics, so that success checks file timing. S70 failed both the 30% target and the required 10 percentage point lead. Even shifting the prediction 400 ms earlier gave 9.84% (20 hits). Moving it just 2 ms earlier or later gave 5.93% and 5.82%. Leaving out any minute kept the difference against swapped labels negative, from −5.57 to −0.79 percentage points. Against pooled timing it ranged from −3.14 to +1.03 points.

In minute one, the Felix label had 4 early hits out of 21 with a fitted delay of −734 ms. For the mark at 47.437 s, the predicted 46.703 s missed. Borrowing Honore's −658 ms line hit. Even a hit may be an unrelated transient or an echo. The last window had 419,331 rail samples across ONECAT channels and 4,799 on S70. The second and third ONECAT windows had 421 and 1,003. All windows retained. No duplicate range hashes.

A separate local program filtered whole channels independently, maximized counts by accumulating votes per mark and checked all 19 binary scores per test mark. It reproduced every predicted time and count. Four windows are too few to estimate transfer across encounters. Unknown recorder separation, actual PPS alignment, changing paths, beam direction and noise could defeat this detector. A next check needs an independent timing reference or a validated raw pulse match across arrays before using these data for a listener claim.

## Background rate checked after scoring, 2 January 2027

[Independent review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2581#pullrequestreview-6497228679) reproduced all 194 decisions and pointed out the high background and the clocks' uncertain alignment. Following the maintainer's request I counted the already defined S70 detector at every millisecond in each scored test interval [33,60) s, before applying any lag. The four counts in file order are **599, 1,362, 1,679 and 1,745 of 27,000** (2.22%, 5.04%, 6.22% and 6.46%). Mean 4.99% against the fitted delays' 5.54%. A separate implementation filtering channels individually gave the same counts. Adjacent milliseconds share the ±5 ms search and true pulses may occur anywhere in this baseline. It measures how often an arbitrary time would hit. It cannot supply 108,000 independent trials.

Selecting the best of 17,017 lines per label can fit background hits. The difference from swapped labels is descriptive. The ONECAT clock offset was chosen using ONECAT, so 194/194 checks the clock conversion, byte selection and detector only. The difference between the two filename clocks at file start goes from 28.351 to 35.463 seconds. They give no common pulse calibration. If two paths' delays fall inside the same tolerance, even genuine pulses can give tied hits. The transfer failure tells us little about the labels.

The reviewer also tried normalizing on whole seconds from the start of each original WAV. That gave 11 own hits (5.63% averaged across minutes), 18 swapped and 15 pooled. Using the printed clock instead of elapsed seconds gave 10, 19 and 14. Both readings fail. The original lower leave-one-out difference against pooled timing, printed as −3.15 points, is −3.144654 before rounding.
