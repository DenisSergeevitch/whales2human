# T-3276 · Two codas at once on the remote recordings: a rhythm tracker does not beat a gap threshold; a re-check finds level or spectrum separates most listed pairs

Owner @aklto with Claude Code (Claude Opus 5.5; corrections of 26 December with Claude Opus 5.6). Stage 1, Hear, check "settled", the part about splitting clicks into calls when two whales call at once. [Plan](../../experiments/hear-overlap-split/plan.md) committed before any rule or audio was scored; [scorer](../../experiments/hear-overlap-split/split.py), [separately written recount](../../experiments/hear-overlap-split/recount.py), [output](../../experiments/hear-overlap-split/score.txt). Data: [S62R](../../SOURCES.md#s62r-remote-codas), the 33 Haifa sheets and WAV files of the CETI 2022 and 2023 remote recordings in Dominica. [Corrected after a second review](#corrected-26-december-2026).

## In short

- **The splitting rule failed.** A rhythm tracker with two constants tuned on 9 file groups reproduced 434 of 925 listed codas on the other 9 groups. The best gap threshold reproduced 444. Difference −1.1 points, 95% group interval −2.8 to +1.2. The tracker got 5 of 339 overlapping rows right and the gap threshold none. So the result mostly measures which rule breaks fewer of the 586 single codas.
- **The audio half repeats earlier work and agrees with it.** @alitsvin's [T-2163](../current/id-blindpartition.md) already separated interleaved rows of these same recordings by spectrum, without labels. Here click level or spectral centroid separates the two listed rows in 164 of 178 eligible pairs (92%). The planned control, odd against even clicks of one listed coda, separates in 24 of 191 (13%): +80 points, group interval +64 to +85, a pass.
- **The planned control was too easy.** Level and spectrum drift along a coda, and odd/even halves cancel a drift. If single codas are split in the click order of the real pairs, 24% separate, which leaves +68 points (+57 to +71 over day blocks, post hoc). First against second halves of single codas separate in 52%.
- **The bar does not move.** The splitting half of "settled" needed both results, and the gap threshold was not beaten. Mono level and spectrum cannot tell two whales from one whale's call cut in two by loudness, or a second whale from an echo.

## What was already known

These merged pages used the same S62R recordings. The audio half is a re-check of the first two.

| Page | What it asked | Result on S62R |
| --- | --- | --- |
| [T-2163](../current/id-blindpartition.md), @alitsvin | Split eight shuffled marks of two overlapping rows, no labels, 93 pairs | Spectrum exact in 83 (71 without the 4+4 size), level 66, regular intervals 12 |
| [T-2162](../current/id-interleaveaudit.md), @alitsvin | Assign four later marks to two given openings, the same 93 pairs from 23 files | Spectrum 85, level 75 |
| [T-1470](id-remote.md), @alitsvin | Assign one new mark after four grouped marks | Shape 166 of 173, level 152, timing 145 |
| [T-1472](../current/id-bootstrap.md) and [T-1561](../current/id-stitch.md), @alitsvin | Start two tracks from four or six ungrouped marks | With shape, 305 of 336 and 123 of 132 proposals right; timing alone 0 of 6 and 0 of 2 |
| [T-2166](id-trackcount.md) and [T-2167](id-partitionrisk.md), @alitsvin | Split seven marks without splitting single rows | Single rows split: 1 of 97 by spectrum, 3 by level, 11 by the confidence rule |
| [T-579](quiet-overlap.md), @storozhukkk | Are quiet overlapping trains missing from the sheets? | Planned excess not found; both searches lost targets when clicks nearly coincide |

New here: every listed row is scored for exact recovery by a rule that sees only click times, against a gap threshold, and the audio check covers all 178 pairs with 3 or more usable clicks a side. The audio check is the weaker test of the two kinds: it asks whether rows that are already split differ, while T-2163 recovers the split.

## What was tested

A pair is **interleaved** if the later row starts after the first click and before the last click of the earlier row. That gives 265 pairs in 1,184 rows. A broader reading counted before the plan gives 348 ([dated note 1](../../experiments/hear-overlap-split/plan.md#dated-notes-while-coding-2026-12-25-after-a-was-scored-before-any-audio-was-scored)). It is no robustness check: it cannot change the total of (A), and none of the 83 extra pairs has enough usable clicks for (B).

- **R0, gap threshold (rival):** start a call after any silence over g. g = 0.55 s was chosen on the development groups.
- **R1, rhythm tracker:** give each click to the open track whose last gap it continues best (gap ratio within r), else start a track; close a track after C s without a click. r = 3 and C = 0.6 s were chosen on the development groups.
- **Score:** a listed coda counts as reproduced only if one output call holds exactly its clicks.
- **Audio:** band-pass 2–24 kHz. Per click take the peak level within ±1.5 ms of the mark and the centroid of 2 ms around the peak. Two click sets are "separated" if the Mann–Whitney AUC of either feature is ≥ 0.9 or ≤ 0.1. Clicks within 3 ms of another row's click are left out (930 clicks).

| | development (9 groups) | test (9 groups) |
| --- | ---: | ---: |
| listed codas | 259 | 925 |
| R0 reproduced (all / overlap rows / single rows) | 131 / 1 of 97 / 130 of 162 | 444 / 0 of 339 / 444 of 586 |
| R1 reproduced | 109 / 4 of 97 / 105 of 162 | 434 / 5 of 339 / 429 of 586 |
| precision of calls of 2+ clicks, R0 / R1 | 0.675 / 0.378 | 0.672 / 0.509 |
| interleaved pairs separated by audio | 40 of 46 | 124 of 132 |
| odd/even halves of single rows separated | 11 of 55 | 13 of 136 |

Leaving out any one test group, R1 − R0 ranges from −1.6 to 0.0 points; it never turns positive. Without CETI23-221 to 225, one run of five files holding 535 of the 925 test rows, the difference is 0.0. Leaving out any one group, the audio difference ranges from +73 to +82 points.

**Dates.** The sheets carry no dates, but 12 of the 33 recordings are dated in March 2023 ([table](../../experiments/reply-profile-plan.md#scope-and-prior-information), from [S120](../../SOURCES.md#s120-dominica-pulse-intervals)). At least two days, probably three, are in both halves. Documented are 4 March (109 development, 116 test) and 10 March (192 development, 184 test). Two test groups share 13 March (205 in one, 221 and 225 in the other); together these groups hold 708 of the 925 test rows. The plan treated all groups as separate. Post hoc, with documented days joined:

| | Difference | 95% interval |
| --- | ---: | ---: |
| (A) as planned, 9 groups | −1.1 | −2.8 to +1.2 |
| (A) known days joined, 8 blocks | −1.1 | −5.9 to +1.2 |
| (A) also without the test groups on a development day, 6 blocks | −1.3 | −10.0 to −0.2 |
| (B) as planned, 18 groups | +79.6 | +64.2 to +84.9 |
| (B) 14 day blocks | +79.6 | +60.0 to +84.8 |

The planned rows use the plan's 2,000 draws, the others 20,000. The 14 blocks also join file numbers up to 5 apart, as other pages here do. CETI22-027's header gives 9 July 2022. The other 20 files have no documented date.

**By file number the third day is 13 March.** The numbers rise with the 12 known dates. Development files 213 and 213b (34 rows) lie between 205 and 221, both of 13 March, as [T-1056](../current/remote-shortage.md) and [seven ceiling](../current/seven-ceiling.md) already inferred. Test files 205 and 221 to 225 hold 546 of the 925 test rows. By the same argument development files 093 and 093b lie on 2 or 3 March, the days of test files 086 and 104, which would make a fourth. No record confirms either. Post hoc, for (A):

| Development groups left out of tuning | Constants g, r, C | R1 against R0 of 925 | Difference, documented days joined |
| --- | --- | ---: | ---: |
| 109 and 190, 192 (documented) | 0.55, 3, 0.6 | 434 against 444 | −1.1 (−5.9 to +1.2) |
| also 213, 213b | 0.55, **4**, 0.6 | 421 against 444 | −2.5 (−4.3 to −1.3) |
| also 093, 093b | **0.50**, **6**, 0.6 | 420 against 451 | −3.4 (−5.2 to 0.0) |

The choice of r is fragile: without 213 it rests on one row (71 against 70 of 175). If instead the planned constants are kept and the test files of 4, 10 and 13 March are left out, both rules reproduce 163 of 351 rows: 0.0 (−10.0 to +1.7). Also without 086 and 104 the tracker has 158 against 155 of 336: +0.9 (−4.0 to +2.1), on 4 blocks. (A) fails in every reading: the differences run from −3.4 to +0.9 points, and no interval lies above 0. (B) with 213 joined to 13 March is +79.6 (+57.8 to +84.7) on 13 blocks.

## What the tracker does

In 201 of the 265 pairs the later row's first click joins a track that is already open, so that row cannot come out whole. Only 64 later rows start a track of their own. This follows from the rule: a track with one click accepts any next click within C, and r = 3 accepts a gap from a third to three times the last one. The tracker's calls are also less often a listed row than those of the gap threshold (0.51 against 0.67).

The two rows of a pair are often alike, but mostly not copies in rhythm: 141 of 265 have the same number of clicks (129 have five each), 48 also have every gap within 20%, and 104 within a factor of 1.5. In 166 pairs the later row starts 0.1 to 0.6 s after the earlier.

This says how this one greedy tracker fails. It does not show that timing cannot split interleaved codas. On other tables, a search for the smoothest pair of rhythms recovered both calls exactly in 46 of 110 near starts, or 44.7% with dates weighted equally, below its own bar of 50% ([T-2895](blind-gap-tracks.md)).

**Design limit.** A gap threshold cannot reproduce both rows of an interleaved pair, and 586 of the 925 test rows overlap nothing. The five overlap rows the tracker gained are outweighed by the 15 single rows it lost.

## Which feature, and against what (post hoc)

[posthoc_controls.py](../../experiments/hear-overlap-split/posthoc_controls.py) uses the same features and the same 0.8 rule.

| Two sets of clicks | n | Level | Centroid | Both | Either |
| --- | ---: | ---: | ---: | ---: | ---: |
| Interleaved pairs | 178 | 76% | 62% | 47% | **92%** |
| Single rows, odd/even clicks (planned control) | 191 | 9% | 6% | 2% | 13% |
| Single rows, split in the click order of a random pair | 191 | 14% | 13% | 3% | 24% |
| Single rows, first against second half | 191 | 35% | 27% | 10% | 52% |
| Neighbouring rows, no overlap, under 5 s apart | 441 | 65% | 53% | 38% | 79% |

- **Drift matters.** In a real pair the later row's clicks tend to come later (median 80% of click comparisons), so a drift along the recording can add to the separation. Against single rows split in the same click order the excess is +68 points (+57 to +71 over 14 day blocks). Thinning the pairs to the control rows' click counts leaves the same +68. Against first and second halves it is +40 (+33 to +51).
- **Centroid alone** separates 62% of the pairs, against 13% in that control: +49 points (+20 to +56). It separates 28 pairs that level does not. This bears on the worry that the rows were split by loudness, but centroid may vary with level too.
- **Listed rows that do not overlap differ almost as often** (350 of 441). These neighbours may be two whales or one, so this is not a one-whale control. By this rule most nearby listed rows differ, whether or not they overlap.
- Random relabelling of each unit's own clicks separates 6.8% of the pairs and 19.7% of the control rows. That chance rate ignores drift.

## Other post hoc checks

- **Duplicate rows.** 78 of the 1,184 rows repeat another row's clicks exactly, all in CETI23-037 and 224, as [T-1470](../../experiments/id-remote.md#duplicate-and-contrast-checks) found. 1,106 distinct calls remain, and 212 of the 265 pairs are distinct. Counting each call once: R0 412 and R1 403 of 847 test calls, −1.1 points (−3.0 to +1.1). Audio 181 of 197 distinct pairs against 25 of 199 control rows.
- **Echo rival.** A delayed copy keeps every gap. 7 distinct pairs have the same number of clicks and all aligned gaps within 5 ms; without them the audio separates 176 of 190. That screen misses an echo with a click lost. Among the 178 eligible pairs it flags 5; in 12 every click of the shorter row falls at one lag within 5 ms, and in 17 at least 4 clicks do. Without any of these, 150 of 161 separate (93%). The later row is the quieter one in only 106 of 190 distinct pairs (median −1.5 dB), which does not fit an echo that is weaker than the direct sound.
- **Exclusions.** Of the 87 pairs not eligible for the audio check, 76 contain an exact duplicate row and 11 keep fewer than 3 usable clicks. The plan states the exclusion twice and differently: "shared clicks" under eligibility and any click within 3 ms of another row's click further down. The code uses 3 ms. With shared clicks only (0.5 ms) the same 178 pairs are eligible and 164 separate.
- **Grid edge.** The planned tracker grid stopped at the chosen C = 0.6 s. A wider grid (r 1.25 to 8, C 0.2 to 1.5 s) picks the same constants.
- **The stereo file gives no direction.** CETI22-027 is the only two-channel file. Channel 2 fits channel 1 one sample later (correlation 0.985, 0.936 at zero lag) and is 10.5 dB louder, which is consistent with one hydrophone recorded twice. We have no recording note that says so. The delay, measured in whole samples, separates 0 of its 24 pairs.

## Counterexamples

The audio does not separate 14 of the 190 distinct pairs that pass the first echo screen (separation 0.20 to 0.72): CETI23-037, 157, 163b (two), 190, 203, 203b, 222 (three), 224 (two), 225 and 232. Either these are two whales that sound alike at the recorder or one call listed twice with different clicks. Mono audio cannot say which.

## What this does and does not show

- **Audio support is not identity.** The Haifa annotation team may have used loudness to split interleaved clicks. If so, separation by level is partly built in. A separated pair is consistent with two sources. It is not proven to be two whales, and an unseparated pair is not proven to be one ([T-2524](../current/second-voice.md)).
- **Merges.** 24 of 191 single rows look like two strictly alternating calls. A drift within a row can hide or mimic a merge, and merges in any other order are not tested.
- **Drops** of whole calls are not measured here. See [#1592](https://github.com/DenisSergeevitch/whales2human/pull/1592) and [T-1647](../current/missing-codas.md).
- **Reuse.** One population, and recordings that many pages have used: T02, T-126, T-1056, T-1068, [#1058](https://github.com/DenisSergeevitch/whales2human/pull/1058), [#1178](https://github.com/DenisSergeevitch/whales2human/pull/1178), [#1592](https://github.com/DenisSergeevitch/whales2human/pull/1592), [#1941](https://github.com/DenisSergeevitch/whales2human/pull/1941) and the pages [above](#what-was-already-known). Held-out means file groups not used to tune these rules. At least two of their days, probably three, were used for tuning.
- **The score is agreement with the published rows,** which are detector output checked by hand (Gubnitsky et al. 2025), not ground truth. The 7-click ceiling of the sheets ([#1941](https://github.com/DenisSergeevitch/whales2human/pull/1941)) also caps what any rule can reproduce.
- **History of the scorer.** `split.py` was first committed in `70b36ae80`, after (A) had been printed and before any audio was scored, with the stereo handling and the 348-pair option added. The version that first printed (A) was not kept. The order of the runs rests on our word.
- **The recount** repeats the planned rules, so it checks the program and not the design. It does not cover the post hoc checks.

## Next test

The splitting question needs a reference that is not level: two hydrophones far enough apart to give direction, or two synchronized tags. Then test a splitter that uses that direction on interleaved codas against a gap threshold and against T-2163's spectral split, on encounters not used to choose it. We first named the [Hawaiian](../current/hawaii-crowding.md) and Watkins multichannel recordings as candidates. Two studies of them have been merged since. In five Hawaiian encounters a strict screen leaves ten overlaps with two directions, three once other species are excluded, and one overlap with three directions, which that exclusion removes ([#2924](https://github.com/DenisSergeevitch/whales2human/pull/2924)). A four-channel check of a click separator on the Watkins recordings failed both of its planned gates ([#3021](https://github.com/DenisSergeevitch/whales2human/pull/3021)). Neither study tested a splitter on interleaved codas.

## Corrected 26 December 2026

A second reviewer reran everything and checked it with separate code. All planned numbers held. These statements of the first version did not:

- It left T-2163 and the other pages above out of the earlier work and said that @alitsvin had split only single clicks out of a coda. The plan still says that none of the studies it lists split interleaved rows, which is true of its list and wrong as a picture of the field.
- It said the dates were unknown. Twelve are known, and at least two days, probably three, are in both halves. The plan still says so. A first correction named only the two documented days and said that tuning without them keeps the constants. Without 213 as well, r becomes 4.
- The title said "level and spectrum agree". Only 83 of 178 pairs separate on both.
- It gave +80 points as the audio evidence, against a control that cancels drift, and read the control's low rate as no sign of merged rows.
- It explained the tracker's failure by pairs "mostly" of the same rhythm and said timing alone does not decide the split. The counts above do not support the first, and the second was never tested.
- It called the stereo channels copies of one hydrophone as a fact, and only 7 pairs echo-like by a screen that needs equal click counts.
- It printed a few click times from the sheets as an example. They are removed, because the source is link only.
- `score.txt` was put together by hand from the printed output. It is now written by [replay.sh](../../experiments/hear-overlap-split/replay.sh), and every number in it is the same.

## Related work

[#2192](https://github.com/DenisSergeevitch/whales2human/pull/2192) and [#2190](https://github.com/DenisSergeevitch/whales2human/pull/2190) (@alitsvin) continue the pages above with one intruding click in a coda. [#2922](https://github.com/DenisSergeevitch/whales2human/pull/2922), [#2920](https://github.com/DenisSergeevitch/whales2human/pull/2920), [#2925](https://github.com/DenisSergeevitch/whales2human/pull/2925), [#2912](https://github.com/DenisSergeevitch/whales2human/pull/2912) and [#2909](https://github.com/DenisSergeevitch/whales2human/pull/2909) (@eugeneasib, merged) count sources in constructed mixtures and 2005-table windows. [#1033](https://github.com/DenisSergeevitch/whales2human/pull/1033) used S62R loudness for joining direction, not splitting. [#494](https://github.com/DenisSergeevitch/whales2human/pull/494) audits W04 boundaries under overlap. [#1293](https://github.com/DenisSergeevitch/whales2human/pull/1293) resolves one tag overlap by a pulse shift. Merged: [T-1564](../current/blind-audio-w01.md) saw a blind detector merge dense one-channel overlaps, and [T-587](../current/pulse-partition.md) split ten interleaved marks by pulse shape on [S04](../../SOURCES.md#s04-may-recordings). The S62R checks of whether 7-click rows are merged calls ([remote sevens](../current/remote-sevens.md)) or cut at a ceiling ([seven ceiling](../current/seven-ceiling.md)) look for a break inside one listed row.

Credit: recordings by Project CETI and the Dominica Sperm Whale Project; annotations by the University of Haifa team (Guy Gubnitsky, Roee Diamant and colleagues), shared with [Detecting the presence of sperm whales' echolocation clicks in noisy environments](https://arxiv.org/abs/2401.00900) (2024). See [S62R](../../SOURCES.md#s62r-remote-codas).
