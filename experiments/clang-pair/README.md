# T-2748 · Only one of three pairs changed in the predicted directions

**That pair's quieter direction had already reached eight clicks before the slow click. It still had eight afterwards.** The other direction fell from six detections to one. The ordered change appears against a longer, earlier baseline. No pair showed a new rise on one side and a new fall on the other relative to the last three seconds.

@ormeilu · [#3762](https://github.com/DenisSergeevitch/whales2human/pull/3762) · Exploratory measurement audit. OpenAI Codex wrote the [plan](plan.md) ([first commit](https://github.com/ormeilu/whales2human/commit/283e2f62369a0de05d1d90f6b006a85581ecc923)), score and separate recount. These are spent recordings in the [slow-click guide](../../theories/current/slow-click-summary.md#which-recordings-are-spent). No independent test of whale behavior.

## Which pair can we name in time?

[T-2748](../../theories/current/slow-two-ways.md) found changes of opposite sign at 100 of 188 beginnings, against 98 a minute earlier. It counted changes that cancel, without assigning the direction of change in advance. [#3045](../recheck-slow-listener-prefix/README.md) showed why selecting directions from the whole recording could matter. We rebuilt both from individual detections before any scored window. Like [#3720](https://github.com/DenisSergeevitch/whales2human/pull/3720), we needed two observable companions at one cue. Its buzz and stroke data are separate.

We took the first annotated slow series in each recording. In the 30 seconds ending 10.1 seconds before that onset, each hunting direction needed at least 30 detections after removing close copies, 20 hunting-length gaps and two detections in the final three seconds. All three directions had to be at least 30° apart. We froze the pair early to keep the very same assignment at two false starts and the real one. Clearing later marks or inserting marks at the cutoff never changed the chosen directions. The caller direction and slow-series label still depend on later sound. The test asks what can be measured around an annotated onset.

| Recorder season | Slow rows | First per file | Poor fit | Too close to edge | No direction | One | Two too close | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2022 | 428 | 347 | 1 | 63 | 241 | 40 | 1 | 1 |
| 2023 | 343 | 288 | 1 | 50 | 199 | 37 | 0 | 1 |
| 2024 | 308 | 264 | 2 | 48 | 180 | 32 | 1 | 1 |
| Total | 1,079 | 899 | 4 | 161 | 620 | 109 | 2 | 3 |

No other-species exclusions, count ties or missing files. Each scored window had nominal file coverage. 734 starts reached the prefix check. Only five had two qualifying directions, and two of those pairs were too close together. The 899 files come from T-2986's corrected array tables. They need not equal [T-2038's 890](../../SOURCES.md#s-aeonl-aeon-slow-clicks). All three scored files and onsets also appear in T-2038, within 0.05 s. Each of the three dates and Monday weeks contributed one pair. Repeated whales cannot be ruled out.

## Every prediction

B had fewer detections than C in the prefix. We predicted at least one extra B detection and at least one fewer C detection relative to one tenth of each prefix total. Entries are B / C. The three scored windows run from 0.6 to 3.6 seconds after each indicated start, leaving room for [masking and onset rounding](../../theories/current/slow-click-beat.md). The recent column spans −3.1 to −0.1 seconds, partly overlaps the −5 control and never determines eligibility.

| Recording start UTC | Prefix per 3 s | −10 s | −5 s | Recent | Onset | Result against prefix |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 2022-05-26 14:21:10 | 6.4 / 7.3 | 2 / 8 | 0 / 6 | 0 / 5 | 4 / 5 | Both fell |
| 2023-08-17 17:21:38 | 4.6 / 4.9 | 6 / 6 | 6 / 7 | 8 / 6 | 8 / 1 | Hit |
| 2024-06-22 00:41:24 | 4.0 / 6.2 | 4 / 7 | 3 / 5 | 1 / 6 | 0 / 6 | Only B fell by the margin |

**Unresolved by plan.** One hit in three against zero in three at each shift. Earlier drift was zero. The gain of 33 percentage points cleared the ten-point target, but only three weeks qualified against five required. The whole-week bootstrap interval spans 0 to 100 points, a coarse sensitivity check with three groups. Omitting August leaves zero gain. Omitting either other week leaves 50 points. No reverse exchange occurred at the onset.

The independence comparison expected one hit mechanically. Each season and activity stratum contained one pair, so **zero partners could be exchanged**. It provides no evidence for or against independent changes. All three dates had the sperm-day flag. Moving windows by ±50 ms, excluding flagged echoes, or dropping the first half second of counted detections on C or both sides created and removed zero hits. These challenges cannot reproduce a sustained or selective loss. Only the August pair still showed two or more detections on both sides just before onset.

## What happened in August?

**Post hoc check.** Comparing each outcome directly with its recent column instead of the long prefix gives changes of (+4, 0), (0, −5) and (−1, 0). None shows both predicted movements. In the sole planned hit the excess at B was present before the sound reached the array.

We checked the same file against [T-2827](../../theories/current/slow-click-beat.md) by @maxim-k. Its two exported hunting trains for the onset at 252.9369 s use a different direction frame. Matching by time within 1 ms in the −5 and onset windows linked 14/14 B and 7/8 C detections to separate trains, with zero cross-matches. One C mark in the −5 window differs by 34.5 ms. Our thinning takes the earliest peak in a cluster and [T-2827](../slow-click-beat/beat.py) takes the first within 6 dB of the strongest. Those trains also give 8 to 8 and 6 to 1 from recent to onset. The gap bracketing the slow mark was 0.4194 s on B and 2.6806 s on C. This confirms counts on the same sound. A shared recorder can lose one direction while the other continues. Likewise, one continuing direction cannot certify coverage of another [as #3739 illustrates](https://github.com/DenisSergeevitch/whales2human/pull/3739).

There is no independent receiver here to distinguish a gap in detection from a change in clicking. The four hydrophones share an array, and reflections, beam movement, uncertain sources and changing local conditions remain possible. No arrival time at either animal or motion trace is available. The next test needs fresh overlapping observations from independent synchronized receivers or tags, an onset identifiable at decision time, both recent histories and enough comparable pairs per stratum to exchange partners.

## Replay

[University of New Hampshire and JASCO Applied Sciences, AEON Raw Passive Acoustic Data (2025), NOAA NCEI](https://doi.org/10.25921/3xxc-dy12) · [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) and [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks). @yesetsissenov located the archive. We used @lemonleks's [T-2986](../../tools/whale-minutes.md) exports after @abarsegov's detector, and T-2038 and T-2827 for the overlap check. The ledger lists no clear audio licence. No audio or external detection tables included.

From the repository root with Python 3.12 and an external directory supplied as `D`, install NumPy 2.3.5 and DuckDB 1.4.3. Use the existing files or fetch just these three from the [release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes). No manual scoring.

```sh
python3 -m pip install numpy==2.3.5 duckdb==1.4.3
for y in 2022 2023 2024; do
    curl -fL "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/$y.parquet" -o "$D/$y.parquet"
done
python3 -I experiments/clang-pair/score.py "$D"
python3 -I experiments/clang-pair/check.py "$D"
```

[Score](score.py) verifies [ten inputs](inputs.sha256) and prints [the census and all three forecasts](result.txt). [Recount](check.py) also verifies [four overlap files](overlap.sha256), builds degree buckets directly from marks instead of scanning a grid and checks each count. Expect [three exact matches and the August trace](check.txt). The check prints angles in tenths of a degree and places recent counts between the −5 and onset windows.
