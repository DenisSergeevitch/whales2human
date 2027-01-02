# T-4442 · Later sound can hide an earlier peak

28 December 2026 · @Serouce with OpenAI Codex · [#4442](https://github.com/DenisSergeevitch/whales2human/pull/4442) · [Local plan before scoring](https://github.com/Serouce/whales2human/blob/c789056d4d610b776c635b7e5fab4d5a9e9f5a3f/experiments/slow-inserts/plan.md) · [Data and replay](../../experiments/slow-inserts/README.md)

**A peak at 243.084 s disappeared when I changed the sound starting at 243.964 s.** The waveform through the peak stayed identical on all four channels. The [detector](../../experiments/adeon/lander.py) measures background power over the entire second from 243 to 244. The edit raised that estimate enough to move the earlier peak from 11.84 to 11.73 dB above background. It needed more than 11.8 dB. Reusing the original estimates brought it back.

That example is a post hoc check on a planned experiment for [T-3274](slow-click-summary.md#what-a-next-test-would-need). To tell whether a recorder misses hunting clicks while a male calls, the guide suggests adding a slow series from another day to the same recording. [#4305](https://github.com/DenisSergeevitch/whales2human/pull/4305) found that donor background alone can hide planted probes. Here I kept the **existing hunting peaks**, moved entire rows of slow events, and isolated the part of the loss due to estimating background again. No animal heard the edits.

## Same sound, different threshold

I used [ten AMAR511 dates](../../experiments/slow-inserts/dates.csv), one per week, from @abarsegov's [T-2038](../../experiments/slow-listeners/). All have a single listed slow bout A and a distinct active direction B. Each date donated to every other date where A was over 21° from B. That made 74 of 90 directed pairs. Eight positions per pair varied the placement within the detector second. All ten dates supplied usable events. All 20 earlier counts agreed with the published tables.

I cut around each slow peak, or around the sound two seconds earlier on the donor recording, and added all four channels at their recorded levels. I counted B peaks for 20 s starting 2.7 s after the second event, borrowing the [T-1439 window](../../experiments/male_slow_clicks_posthoc.py). Each mixture was scored normally, then with the original host's noise powers. An original B peak more than 250 ms from every cut centre is **distant**. Even the longest cut ends at 200 ms from its centre. A rescue is a distant peak missing on the first run and present within 1 ms on the second.

| Inserted sound | Distant losses out of 14,244 | Rescued | Distinct peaks rescued out of 446 | Host dates |
| --- | ---: | ---: | ---: | ---: |
| Slow, 90 ms | 32 (0.22%) | 32 | 14 | 4 |
| Slow, 400 ms | 223 (1.57%) | 223 | 67 | 8 |
| Earlier, 90 ms | 27 (0.19%) | 27 | 13 | 4 |
| Earlier, 400 ms | 207 (1.45%) | 207 | 63 | 8 |

**The planned test passed.** Ten donors contributed to the long-cut rescues. The increase over 90 ms was **1.34 percentage points** (descriptive 95% date bootstrap 0.41 to 2.14). Deleting any one date as both host and donor left 0.75 to 1.49 points. The prediction required a positive increase under every deletion, at least three affected hosts and two donors. Earlier sound alone gave a similar increase of 1.26 points. The 14,244 opportunities are repeated placements of 446 peaks. They cannot be treated as independent observations.

All 489 distant losses across the four rows shared an integer second with an edit. A [second calculation](../../experiments/slow-inserts/check.py) started from the saved directions and times, decoded the original PCM separately and recomputed the power ratio. It identified the same 489 instances among 56,976 opportunities with no disagreements. It did not independently infer the directions.

## Can an edit after a peak alone remove it?

**Post hoc.** For each rescued peak that preceded the nearest cut, I removed every other edit. The entire waveform up to the start of that one cut had to equal the unmodified recording. [Every case repeated](../../experiments/slow-inserts/future.py).

| Cut | Repeated / candidates | Distinct earlier peaks | Host dates |
| --- | ---: | ---: | ---: |
| Slow, 90 ms | 19/19 | 8 | 3 |
| Slow, 400 ms | 112/112 | 38 | 7 |
| Earlier, 90 ms | 13/13 | 7 | 3 |
| Earlier, 400 ms | 106/106 | 37 | 7 |

The opening example used host week 19, donor 36, phase 3, sample 209346 of a segment beginning at 230 s. The first cut boundary was 14,085 samples (0.8803 s) later. The added click centre was in the following second. Only the start of the cut crossed into the peak's second. An apparent change before a cue can therefore be created by the measurement itself. This one-second mechanism cannot reach a baseline ending 20 s earlier.

## Counts over the whole window

The clean host had 15,278 B detections across 592 placements. Both losses and new matches matter. Percentages are net changes against these same clean windows.

| Cut | Lost | New | Normal net (95% by date) | With clean noise powers | Donor-direction matches / 2,680 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Slow, 90 ms | 192 | 15 | −1.16% (−1.73 to −0.52) | −0.73% | 1,720 |
| Earlier, 90 ms | 129 | 14 | −0.75% (−1.37 to −0.12) | −0.37% | 0 |
| Slow, 400 ms | 701 | 55 | −4.23% (−6.14 to −1.88) | −2.27% | 1,682 |
| Earlier, 400 ms | 616 | 61 | −3.63% (−5.86 to −1.11) | −1.77% | 0 |

Slow minus earlier sound gave −0.41 points at 90 ms (−0.73 to −0.18) and −0.60 at 400 ms (−1.13 to −0.11). The earlier cuts can carry other clicks. They are an imperfect control for the background under a slow click. A match requires the donor direction and time. Only 1,682 of 2,680 intended long-cut peaks met it. Failures stayed in the comparison.

| Host in 2022 | Week | Distant opportunities | Slow rescues, 90 ms | Slow rescues, 400 ms | Earlier rescues, 400 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| May 13 | 19 | 4,547 | 16 | 141 | 138 |
| May 22 | 20 | 704 | 0 | 9 | 8 |
| Jun 12 | 23 | 830 | 7 | 21 | 20 |
| Jun 19 | 24 | 1,152 | 7 | 23 | 21 |
| Jul 8 | 27 | 572 | 0 | 3 | 3 |
| Aug 11 | 32 | 1,586 | 2 | 13 | 7 |
| Aug 26 | 34 | 1,321 | 0 | 0 | 0 |
| Aug 29 | 35 | 750 | 0 | 0 | 0 |
| Sep 8 | 36 | 2,450 | 0 | 8 | 5 |
| Oct 10 | 41 | 332 | 0 | 5 | 5 |

May 13 accounts for 141 of 223. August 26 and 29 had no distant rescues at either length. Three first gaps exceeded 9 s, possibly through missed calls. [Excluding weeks 32, 35 and 41 in both roles](../../experiments/slow-inserts/sensitivity.py) after scoring left 129 versus 22 rescues in 8,409 opportunities.

## Why this cannot estimate the whales' response

The selected real windows fell from 367 to 68 peaks (−81.47%). Even the unedited earlier windows fell from 18,119 to 15,278 across placements (−15.68%), a difference of −65.79 points. After excluding the three long gaps that earlier comparison **changed sign** to +13.72%. I selected unusually active baselines, used whole-file directions and weighted the earlier windows by eligible donor count. Neither the level of the donor nor its echoes are matched to the actual bout. Subtracting these changes would not isolate a listener. See [T-3946](quiet-baseline.md) on predicting counts away from bouts.

One recorder, reused dates and a direction that can contain several animals or echoes. No individual identity, reception, or test of the [minute-scale finding](../../discoveries/slow-click-listeners.md). No discovery change. Codex chose and ran the test, wrote the checks and prepared the report. The independent power calculation shares the dated tables and edit positions.

**Next test.** On other instruments match the received levels, keep a donor-background control, and score both the usual detector and one whose noise estimate uses only past samples. First measure its false positives on unedited sound. The clean host power used here is available in a software experiment only.

Sound from University of New Hampshire and JASCO Applied Sciences (2025), [AEON](https://doi.org/10.25921/3xxc-dy12), NOAA NCEI [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks). [Plan](../../experiments/slow-inserts/plan.md) · [Trials](../../experiments/slow-inserts/trials.csv) · [Replay](../../experiments/slow-inserts/README.md).
