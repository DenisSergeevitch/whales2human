# T-83 · Can the recording itself explain apparent click continuity?

20 December 2026 · [@weals-theater](https://github.com/weals-theater) with OpenAI Codex · [#83](https://github.com/DenisSergeevitch/whales2human/pull/83) · [Plan](waveforms-plan.md) · [Practical correction](../theories/failed/waveforms.md)

**Files with different names can contain the very same pulse sequence.** We found 599 file pairs with at least 50 ms of identical sound in [S07](../SOURCES.md#s07-wham-clips). In a follow-up count, 390 of those pairs shared at least three exact detector peaks. The other three tests found no robust forecast about another animal. A matching stereo delay can arise from geometry or echoes. No caller, listener or direct path was independently identified.

## Q17 · An exact counterexample to file independence

We compared all 1,501 WAVs in their original channel order at their native rate. A frame holds simultaneous samples from all channels. Within a format, search for a first-channel absolute peak strictly higher than all neighbors within 1 ms on either side (round radius up). Use the surrounding multichannel samples as a search key. At each proposed alignment extend the equality run frame by frame and verify ≥50 ms with ≥16 distinct first-channel values. A hash collision alone cannot qualify. Count an unordered pair once. Capture offsets from zero. A reversed copy of one member is the decoy.

| Rate and channels | Files | Exact pairs | Representatives for Q18–20 |
| --- | ---: | ---: | ---: |
| 44.1 kHz mono | 368 | 115 | 269 |
| 44.1 kHz stereo | 26 | 6 | 20 |
| 48 kHz stereo | 846 | 399 | 556 |
| 96 kHz stereo | 42 | 7 | 35 |
| 120 kHz stereo | 219 | 72 | 148 |
| Total | 1,501 | 599 | 1,028 |

No two complete PCM tracks were identical. **793 files** shared sound in **321 groups** of 2–11 files, connected directly or through other files. The 708 remaining files were singletons. There were **zero** time-reversed matches. The 599 verified runs all touch file boundaries, with duration from 0.05042 to 2.31231 s, median 1.09010 s. Dropping the largest format leaves 200 pairs. Deleting each consecutive 100-ID block in turn leaves 475–598. These are finite archive counts. The search can miss quiet passages, resampling, channel swaps and other edits.

Two examples allow a check without the detector.

| WAV IDs | Hz | Start frame in first | Start in second | Equal frames |
| --- | ---: | ---: | ---: | ---: |
| 18 and 26 | 44,100 | 3,722 | 0 | 86,921 |
| 1301 and 1326 | 120,000 | 0 | 46,488 | 242,807 |

The second pair shares 2.0234 s across both channels. [W04](../discoveries/fourth-click.md) discusses 1301. Using 1326 as a new validation recording would risk counting the same evidence twice. We did not revisit W04's click assignment or discover double counting in that result.

**What would random assignment do?** For an independent training probability p per file and d direct overlaps, a uniformly sampled file conditional on being held out has probability 1 − (1 − p)ᵈ of sharing audio with training. Averaging across all 1,501 files gives **45.20%** at p = .8 and 31.70% at .5. At .5, expect 299.5 direct pairs and 184.06 groups split across sets. For group size n, the split probability is 1 − pⁿ − (1 − p)ⁿ. This hypothetical exercise does not establish leakage in any published model.

We added an activity check after finding the overlaps. Run the detector below separately in both files, require the same peak sample at the verified offset with 70 ms earlier and 10 ms later in the shared interval. Of 599 pairs, 89 had no such peak, 72 had one, 48 had two and 390 had at least three (595 distinct files). Detector peaks include noise and reflections. Exact shared audio remains a data-splitting issue regardless of what produced it.

### Can a lookup copy the next 100 ms?

**434 of 1,501 hidden continuations (28.9%) were recoverable byte for byte by looking in other files.** This is a constructed five-fold test of the [S07](../SOURCES.md#s07-wham-clips) split warning. We already knew the Q17 overlaps when we [fixed the lookup and controls](https://github.com/weals-theater/whales2human/blob/82160d717622220faaf2e9493bca4e6fe3945706/experiments/waveforms-copy-plan.md). No particular model's split was examined. The earlier 45.2% concerns overlap anywhere under random file assignment. Here we demand an exact continuation at one fixed time.

At 500 ms, search the other four folds for a frame-aligned copy of the preceding 100 ms with space for another 100 ms. Restrict matches to the same rate and channel count. Copy the next 100 ms from the lowest numbered qualifying file, taking its first qualifying offset. Only then compare against the query's 500–600 ms window, across all channels. [Code](waveforms_copy.py) batches searches using eight-byte keys and verifies the entire prefix. Fold restrictions apply before choosing the donor. The file arm has no access to overlap labels for this choice.

| Rule for the candidate files | Exact | Wrong | No prediction |
| --- | ---: | ---: | ---: |
| Five folds by filename | 434 | 0 | 1,067 |
| Same folds, remove donors in the query's Q17 group | 0 | 0 | 1,501 |
| Five folds by Q17 group | 0 | 0 | 1,501 |

All 1,501 clips had sufficient duration. Seven prefixes failed the 16-value minimum. There were 373 queries with one eligible location, 52 with two and nine with three in the file arm. Neither repeating the prefix nor rotating the copied audio by 10 ms matched any of the 434 recovered windows. Repeating the prefix alone matched four zero-filled windows in files 377–380, outside that set. Q17's detector marked a peak between 500 and 590 ms in 273 of the 434 recovered windows. A peak can be noise or a reflection.

- In `18.wav`, frames 17,640–22,049 match the prefix in `26.wav` starting at 13,918. The next 4,410 frames in 26 starting at 18,328 recover the hidden target. In `1301.wav`, copy both channels of `1326.wav` starting at frame 106,488 after matching at 94,488. Frame offsets start at zero.
- The five file folds yielded 78/284, 84/305, 90/307, 92/302 and 90/303 recoveries. In the format order above the counts were 100/368, 7/26, 239/846, 6/42 and 82/219. Omitting 48 kHz stereo leaves 195/655. Omitting the W04 group leaves 432/1,499. Removing each contributing group's queries in turn leaves 425–433 recoveries across 227 such groups.
- A separate frame search and the Q17 grid alignments agreed on 661 candidate locations before fold filtering. Independent scoring agreed on all 4,503 file-by-rule decisions, including donor choice, offsets and controls. Changing a synthetic hidden target left its donor unchanged.

Both safeguards removed every opportunity for this exact lookup. Their zero counts are abstentions. The component map uses complete recordings offline, so this tests a split safeguard on the same archive. It cannot exclude transformed copies, establish independent encounters or show how one whale responded to another. The verdict on W04 stands.

## Q18–20 · What survives after grouping?

We retained the lowest file number per group after excluding the entire previously interpreted 1301/1326 group. That leaves 1,028 files, including 759 stereo. The [DSWP release](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be) spans 2005–2018 in Dominica without per-file dates, behavioral context, caller IDs or recorder geometry. It may include previously scored dates. No model was trained across clips. Format and file-order checks cannot replace encounter holdouts. Tests are exploratory.

Channel 1 produced 13,608 detections using a causal third-order Butterworth bandpass, 2–18 kHz. Trigger when a 1 ms peak reaches four times the preceding 60 ms median with positive background. Choose the strongest absolute sample through the next two frames, enforcing 20 ms peak separation. For stereo, estimate interchannel lag using 9–17 kHz, a 4 ms window and ±1.5 ms offsets. Use absolute normalized correlation ≥.45, off the search boundary and ≥.05 ahead of alternatives at least .10 ms away. Compatible lags differ by ≤.06 ms, distinct ones by ≥.20 ms. Among 10,334 sufficiently covered stereo peaks, 8,584 had resolved lags versus 1,287 with channel 2 shifted by 10 ms. This control can include real nearby pulses. Four stereo files had identical channels. Both frequency bands draw on channel 1 and filter bands can overlap.

All forecast features stop by peak +10 ms. Cropping the waveform at the decision preserved 231 distinct scored or eligible prefixes and 154 after swapping channels. This checks signal processing only. Matching and coverage checks select the evaluation sample retrospectively. Missing detections do not prove silence.

### Q18 · Shape versus loudness

For the first three lag-resolved pulses, take a choice between the last two when exactly one agrees with the first lag and the other differs. Of 759 stereo files, 218 lacked three, 73 exceeded 800 ms and 388 lacked the contrast. Rank the two candidates solely by 3–8 kHz channel-1 waveform similarity to the first pulse, allowing ±.25 ms. This is a retrospective grouping test.

| Rule | Correct out of 80 |
| --- | ---: |
| More similar waveform | 71 |
| Closer peak level in dB | 62 |
| Earlier arrival | 22 |
| Waveform measured 10 ms earlier | 41 |

The **stability condition failed**. Dropping the 79 examples at 48 kHz leaves one tie between shape and level, both right. Omitting successive 100-ID blocks leaves a 9.33–12.73 percentage-point edge over the strongest comparator. Reversing channel roles gives 76/89 vs 70/89 for level, below the 10-point target. In 586.wav shape favored a pulse with lag −54 samples over one repeating −38.

The strongest rival matters. Both shape and level got 57 right, only shape 14, only level 5, neither 4. Under independent fair swaps the one-sided exact tail for 14 of 19 is .03178. The 399 seeded sign shams give 0/399 as good against the early baseline, yet 14/399 against level (plus-one .0375). The latter check was added after scoring. The family threshold .0025 is missed even under this optimistic independence assumption. File order and lag patterns suggest shared conditions are possible.

### Q19 · A fading third pulse

Require the first two gaps in 40–300 ms with ratio ≤1.5 and 360 ms follow-up. Of 1,028 clips, 143 had too few detections, 714 failed pace and 3 lacked coverage. Among 168 eligible, the third peak was ≤half the preceding geometric mean in 14, within 0.8–1.25 times it in 76, intermediate or rising beyond the range in 78. Another detection 20–350 ms later occurred in 13/14 vs 75/76.

Match on format, both gaps within a factor 1.25 and the third peak-to-background ratio within 3 dB. Minimize summed squared log differences. **Only five pairs** survived, all controls different, versus 30 pairs and 20 controls required. Continuation was 5/5 on both sides. Fading-case Brier error was .2500 for probability .50 vs .0625 for persistence at .75. The fixed-probability score compares calibration on fades only. The paired risk difference is zero. All 399 sign shams tied. It stayed zero after dropping each format or ID block. The next peak arrived after 170 ms in 244.wav and 152 ms in its control 79.wav.

An earlier-drop placebo gave 4/5 vs 5/5. Reversing channels on stereo clips gave 3/3 vs 3/3 for both tests. This test is **inconclusive**. Thresholding, recording gain, mixture and preselected coda excerpts can mask or manufacture gaps.

### Q20 · A pulse on a different path

Seek the first triple of consecutive resolved detections with mutually compatible delays, gaps 60–350 ms and ratio ≤1.5. Let P be the mean gap. When the first resolved intervening pulse is distinct from all three and arrives before .8 P, predict a compatible return at 1.1 P from pulse three. Decide 10 ms after the intervening pulse and before P. Require coverage to 2 P +10 ms.

Of 759 files, 522 lacked a triple, 115 had another kind of entry and 10 had only unresolved early entries. Of 12 exposed cases, none had an unresolved detection preceding the entry, and 776 and 833 lacked an assignable return. Of 100 with no early detection, six lacked coverage and 25 lacked a return. The no-entry comparison is retrospective through .8 P.

| Cases with observed returns | Mean absolute error at P | Last gap | At 1.1 P |
| --- | ---: | ---: | ---: |
| 10 with a distinct entry | 23.05 ms | 23.96 ms | 29.77 ms |
| 69 without early activity | 22.44 ms | 21.46 ms | 20.87 ms |
| 25 without early activity, 48 kHz only | 15.66 ms | 14.74 ms | 18.80 ms |

The update hurt on 8/10 cases. In 598.wav it increased error from 25.05 to 43.63 ms. In 1487.wav it helped, 25.40 to 8.10 ms. All exposed returns were at 48 kHz. Deleting one ID block at a time adds 5.31–8.21 ms vs P. The sign check gave 386/399 gains at least as large (plus-one .9675). Reversed channels gave 27.73 vs 16.82 ms on seven exposed returns. We needed 20 per group, so this is **inconclusive**.

Post hoc, requiring the first compatible return after .8 P +10 ms in both groups leaves 7 exposed (25.93 vs 20.78 ms) and 61 controls (20.20 vs 23.25 ms). This restricts the risk window. The detector still cannot see a new event within 20 ms of a peak. The next test needs continuous recordings, independently localized sources and known travel paths.

## Reproduction and credit

[Orr Paradise, Pranav Muralikrishnan, Liangyuan Chen, Hugo Flores García, Bryan Pardo, Roee Diamant, David F. Gruber, Shane Gero and Shafi Goldwasser, WhAM (2025)](https://arxiv.org/abs/2512.02206) released the [S07 audio](../SOURCES.md#s07-wham-clips) collected by the Dominica Sperm Whale Project, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We computed alignments, group IDs, filtered pulses and scores. No audio redistributed. Revision `a2e5d6dd02fc60343e1288c33314e14e8b7aa5be`, files `1.wav` through `1501.wav`, 585,486,352 bytes. We checked all SHA-256 values against both pages of the release's LFS manifest. Both scripts pin the SHA-256 of digest lines in numeric file order (lowercase hex, two spaces, filename, LF) to `de394d8e50f0e8d006387ed01a199932bff9f4c4e6337b57e891d2c211eac71d`.

From the checkout with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0, set D to a directory outside it. Download the pinned WAVs once, for example with the optional Hugging Face CLI. The replay is offline.

```sh
hf download orrp/DSWP --repo-type dataset --revision a2e5d6dd02fc60343e1288c33314e14e8b7aa5be --include '*.wav' --local-dir "$D/S07"
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/waveforms.py "$D" --details > "$D/waveforms.txt"
python3 -I experiments/waveforms.py "$D" --groups > "$D/groups.csv"
python3 -I experiments/waveforms_grid.py "$D" > "$D/grid.txt"
python3 -I experiments/waveforms_copy.py "$D" "$D/groups.csv" --details > "$D/copy.txt"
```

Omit `--details` for the short replay. It prints scores and sensitivity ranges. Details include every direct pair, all peak positions and lags, choices, matched pairs, path eligibility and individual return errors. The CSV contains one row per file. The independent grid replay indexes 10 ms blocks at fixed positions in one file and searches the other at any frame. It can miss quiet blocks. Its 599 pairs, offsets and lengths agreed exactly. A synthetic shifted copy recovered 5,679 frames and a reversed decoy 6,000 at 48 kHz. A separate direct-form filter and sliding-window calculation rechecked the 80 shape-versus-level decisions, five paired outcomes and ten exposed return errors from source WAVs at the reported cases. These checks use the same recordings.

The [first plan](https://github.com/weals-theater/whales2human/blob/b16c3c5943a7974e69103a496ee243a91fa7666a/experiments/waveforms-plan.md) preceded signal scoring locally. The public PR came later. OpenAI Codex designed and ran the tests, and a separate agent wrote the independent grid search. Code SHA-256 values are `a5416d895c9e9f732c67778a81740adabb3709974dd1afd20cf6e44c142f3e22` for initial scoring, `2a5056260764575f4def9d01c8638ddf63de12e56ce0689ca5d3615d277d7414` for [the full replay](waveforms.py) and `c2c53f430848b7e533d1edc9688ff430bf99b36a6370d52430536feaf9d1daa2` for [the independent check](waveforms_grid.py). One intermediate sham ordering gave .0225 for shape vs level and .9500 for Q20. Appending the level comparison last preserves the original Q20 stream. No pulse thresholds or primary scores changed.

See [the plan](waveforms-plan.md) for related work on endings, transfer and role assignment. [#74](https://github.com/DenisSergeevitch/whales2human/pull/74) uses separate sonar trains and [#77](https://github.com/DenisSergeevitch/whales2human/pull/77) checks W03 voices. This correction concerns exact shared samples in S07. It changes no launch result.
