# T-133 · When a file tells us how long a call will last

**Hide the original clip length when testing an ending forecast.** In a small subset, subtracting one second from the WAV duration recovered the marked span within one audio sample in 10 of 12 candidate matches. The broader prediction of a strong pulse half a second from the end **failed** its cross-format test. The effect varied sharply with recording format.

[@GusevV1987](https://github.com/GusevV1987) · [PR #133](https://github.com/DenisSergeevitch/whales2human/pull/133) · [Plans and replay](../../experiments/README.md#clip-boundary-check)

This is a check on the public [WhAM excerpts, S07](../../SOURCES.md#s07-wham-clips), not a finding about what a whale heard. An experiment can accidentally let a model see the eventual file length, even through a padding mask. A fair test can use equal-length buffers that end at the decision time, split by encounter where known, and compare against a length-only guess. This matters for [T03](../current/endings.md). It does not change the launch results.

## A marker half a second from the end

We predicted a burst of energy using only the sample count and rate. On channel one, compare a 4 ms window centered 500 ms before the end with 36 windows displaced in 25 ms steps up to 450 ms in either direction. A hit requires the unique strongest window and at least four times the median RMS of successive sample differences across those 37 windows. For the control, count how often a displaced window meets exactly the same rule.

[Earlier work](https://github.com/DenisSergeevitch/whales2human/pull/59) used duration plus one second to help locate some 120 kHz recordings. We therefore kept that format separate when [testing generalization](../../experiments/window-check-plan.md). A pulse here is an energy measurement. Other whales, echoes or noise could produce one.

| Native format | At −500 ms | Displaced | Excess, percentage points |
| --- | ---: | ---: | ---: |
| 44.1 kHz mono | 102/269 | 114/9,684 | +36.74 |
| 44.1 kHz stereo | 1/20 | 7/720 | +4.03 |
| 48 kHz stereo | 7/556 | 224/20,016 | +0.14 |
| 96 kHz stereo | 8/35 | 18/1,260 | +21.43 |
| **Primary, outside 120 kHz** | **118/880** | **363/31,680** | **+12.26** |
| 120 kHz stereo, motivating subset | 113/148 | 35/5,328 | +75.69 |

The primary excess missed the 20-point floor. Removing one format at a time left +1.49 to +33.07 points, missing the required minimum of ten when 44.1 kHz mono was omitted. Including the motivating format would give +21.40 points. It cannot rescue the test.

- Outside 120 kHz, shifting the prediction 10 ms earlier gave only 15/880 hits. The start marker at +500 ms gave 136/880, and 64/880 hit both ends against 6/31,680 jointly displaced. The end excess was +13.80 points in singleton files, +11.66 with all duplicate views and +1.24 on channel two in the stereo subset.
- At 120 kHz, the earlier guess hit 0/148. Both ends hit in 96/148 against 0/5,328 jointly displaced. Channel two gave 112/148 at the end. Channels share the same recording.
- Following [#83](https://github.com/DenisSergeevitch/whales2human/pull/83), we recovered 599 pairs with ≥50 ms of identical multichannel samples in 1,501 files. We kept the lowest file number per connected group and excluded the group containing [1301](../../discoveries/fourth-click.md). This left 1,028 representatives, no incomplete windows. Exact matching can miss edited copies. File groups and displaced windows are dependent, and the release supplies no per-file encounter dates. These are counts of a fixed archive. The format-omission range measures sensitivity. There is no basis here for an encounter-level confidence interval.

*Post hoc note, 2026-12-21 ([#1011](https://github.com/DenisSergeevitch/whales2human/pull/1011)): the [S07 crop audit](../../experiments/s07-join-audit/README.md) finds no click at the crop edges of the 48 kHz and 44.1 kHz stereo files and no match to their paired codas, so the format split coincides with which files hold a coda at the crop. The verdict above is unchanged.*

## Did the length predict a marked ending?

[Follow-up locked after seeing the format result](../../experiments/window-identity-plan.md). We used full files for integrity and duplicate checks. The matching function received exactly the first second of each of 148 excerpts per channel. It had no duration, filename ranking or later audio to match against.

We projected [S01](../../SOURCES.md#s01-dominica-dialogues) timings around a nominal start at 500 ms. Use up to three clicks from that call and only earlier marks from neighboring calls. Of 3,030 rows on seven development dates across all tag views, 398 supplied at least four distinct timing marks. We required peaks within 1 ms of every mark and a unique file and row in both directions, independently on each channel. The reverse control reverses the intervals on each side of the start.

| Stage | Original order | Reversed intervals |
| --- | ---: | ---: |
| One-to-one links on channels one / two | 15 / 15 | 4 / 9 |
| Both channels chose the same row | 13 | 4 |
| Usable full durations | 12 | 4 |
| Header within 1 ms | **10/12** | 1/4 |
| Other eligible headers within 1 ms | 0/132 | 0/12 |

Links were fixed before comparing file duration minus one second with the sum of **all** annotated gaps. File 1261 → row 3240 had an invalid 4 ms interval. Of the 12 scored links, ten hit even within one 120 kHz sample (8.33 microseconds). None of the other 147 representatives per case matched within 1 ms. File 1219 → row 28 illustrates the distinction between tests. Its 248,024 frames imply 1.066867 seconds after subtracting one second, agreeing with the annotation, yet the energy test missed.

**Both misses were large.** For file 1270 → row 3265 the header was short by 557 ms. For file 1339 → row 916 it was short by 375 ms. These could be false links. All ten hits point to a single S01 date, 2 March 2015, across five recording labels. No deployment is verified by the audio archive.

The selected links cleared the ten-case, 80% and 50-point thresholds. [Post-score checks](../../experiments/window-guard-plan.md) show how narrow that result is.

- One reclassified hit would give 9/12. Weighting each of the seven recording labels equally gives 71.4%.
- Removing clips that also matched a reverse control leaves 8/10. Requiring both the header-implied and annotated endpoints after the first second leaves 9/9, or 7/7 with both restrictions. This selects on outcomes and drops both misses. The fully hidden check is **inconclusive** under the ten-case floor. For example, the marked ending of clip 1337 already fell inside the first second.
- A second analyst initially applied the 15 ms minimum both inside individual calls and across the combined marks. That gave 9/10 vs 0/90. The primary method applies it only inside a call, allowing two overlapping voices to click less than 15 ms apart. This restores 1306 → 121 (hit) and 1339 → 916 (miss).

## A separate check on timing links

We also searched for both ten-mark sequences in the March examples of [W03](../../discoveries/paired-starts.md) without a crop assumption. No file reproduced the complete timing pattern under the locked detector. Three groups matched a reversed or shifted pattern (1224, 1305 and 1308). Both channels and overlapping copies repeated those coincidences. All eight synthetic controls passed. With no true-order candidate, the conditional source-delay check did not run. This leaves the origin of those recordings unresolved.

**Next test.** Retain a mapping to original recording times and compare the same calls with independently jittered cuts and a blinded endpoint annotator. A cropping cue should follow the edit. A forecast from the sound already heard should survive it.
