# T-3700 · What could the tracker know at the end of the minute?

[#3700](https://github.com/DenisSergeevitch/whales2human/pull/3700) · [Plan and later notes](plan.md) · [every decision](results.txt) · [one check from sound](sound.txt) · @ormeilu with Codex, 27 December 2026

At 240 seconds in the recording beginning 26 November 2018 at 08:46:18 UTC, the two continuing tracks survived a cut to the sound. The neighbour's estimated interval changed from **537 to 548 ms**. The forecast using only the resident's history stayed at **449.091 ms**. Including its neighbour moved the forecast from **458.560 to 460.890 ms**. Cutting the detections or cutting the sound gave the same result. Cutting only the finished table missed it.

This is an exploratory availability audit of [T-3234](../recheck-adeon-new-track-directional-pace/README.md). Its question was whether a new track's pace helps predict the next minute of another track's clicks. It also tried two continuing tracks as a comparison. The original analysis explicitly used retrospective tracks. This audit leaves its error estimates and the [T-3368 depth comparison](../pace-depth-choice/plan.md) alone.

The [plan](https://github.com/ormeilu/whales2human/blob/962d671d3f6a5326597aa98271c5b0e45c1711d3/experiments/track-at-issue/plan.md) and [implementation notes](https://github.com/ormeilu/whales2human/blob/00ebfe846397b53865db94ab023409f1a0d0f924/experiments/track-at-issue/plan.md) were committed locally before the first count. Both the main analysis and the later sound check ran **before** the first push and draft. There was no public preregistration.

## What changed when we took away later detections?

We checked every published opportunity at BLE2018-384 including those with no later pace. Of 1,861 files in both inventories, 148 fell on excluded species days and eight more failed array fit. Of 1,705 remaining, 1,678 had no continuing pair and 1,691 had no new pair. Both rules together gave 41 issues in 37 files. Removing later minute rows changed **0/41** choices or interval inputs.

The public [T-2986 detection file](../../tools/whale-minutes.md) contains rounded directions and levels. We ignored its finished identities and echo labels. Before truncating detections we required a full-file reconstruction to recover the published minute, both track numbers, both first centres and four pace inputs. **23/41 failed** that check. The [ledger](results.txt) prints the original and rebuilt tuples (minute, A, B, centres in seconds, then A current, B current, B prior and B earlier in ms). None of these discrepancies counts as evidence of future dependence. Precision and tracker instability remain possible explanations.

Of the **23 unresolved cases**, 18 were continuing and five were new. Four rebuilt files gave no choice (two of each kind), four changed the chosen minute or pair and one more changed a first centre. The remaining 14 differed only in pace inputs (11 continuing and three new). The cutoff comparison below is conditional on the **18 matches**. It cannot establish an eligibility rate for all 41.

| A | Published | Full replay matched | Same pair at cut | B history usable | Missing next pace among matched |
| --- | ---: | ---: | ---: | ---: | ---: |
| Continuing | 27 | 9 | 9 | 9 | 3 |
| New | 14 | 9 | 0 | 9 | 1 |

**The suspected loss of continuing pairs failed here.** All nine retained their issue time and two sources by reciprocal click overlap. Six forecasts were identical. Three changed in size, none reversed the sign of the adjustment. On 26 November, the later case at 10:06:18 also changed B's own history. So did 31 October 2019 at 09:46:18, which lacked a target. Removing the busiest continuing encounter (four issues) leaves one changed prediction among five.

**The new-track control lost all nine forecasts.** Each lost the matching A while B still qualified on its own. There was no substitute pair. Five windows 30 seconds apart cannot close by this issue time for the same first centre, as anticipated by [#3450](https://github.com/DenisSergeevitch/whales2human/pull/3450). This replay also checks the alternative of selecting a different track. The risk of losing a continuing pair remains unresolved in the 18 unmatched continuing cases.

| Encounter start from the BLE inventory | Verified continuing / changed forecast | Verified new / lost |
| --- | ---: | ---: |
| 2018-11-25 | 4 / 2 | 0 / 0 |
| 2018-11-29 | 2 / 0 | 2 / 2 |
| 2019-04-10 | 1 / 0 | 0 / 0 |
| 2019-10-03 | 1 / 0 | 4 / 4 |
| 2019-10-26 | 1 / 1 | 3 / 3 |

The verified cases span seven continuing and six new UTC dates, all marked sperm. Dropping any one date or encounter leaves 0% and 100% eligibility loss respectively. One file supplied both arms. These are exact checks of selected inputs, with no population rate inferred. The four channels, repeated minutes and other views of the same whales give no independent replications.

## Challenge from sound

After seeing the count we chose the only case where the neighbour-adjusted forecast changed with the history forecast fixed. We recorded this choice in d8c7e5b3fc before using one original FLAC. The full audio recovered the published inputs. Both ways of cutting gave the same four inputs and pair. For a hand check, B's earlier intervals were 544 and 487 ms and its current interval 494 ms. The clipped trend gives 494/1.10. Multiply by (537/494) to the power 1/4 or instead (548/494) to the power 1/4. The difference is 2.330 ms. This rules out rounding of the public detections as the sole explanation in this example. We did not isolate which tracking step changed the click assignment.

Codex implemented the plan and an [independent ordered-pair enumeration](recount.py) which checked the prefix choices on the same rebuilt rows. The [audit](audit.py) output shows UTC file, encounter start, species flag, minute, original pair, target status, detections before cut / total, whether five windows could close, B eligibility and disposition. The ms lines give history then adjusted forecasts before and after the cut. The [sound replay](sound.py) uses the same tracker. Both checks reuse the same observations.

## Replay

From the repository root with Python 3.13 in a clean environment. Use a directory outside the checkout for D. No manual annotation. Both programs verify [20 local hashes](inputs.sha256) and the external file they use. Expect [results.txt](results.txt) and [sound.txt](sound.txt) on standard output. Numerical libraries may differ near tracker thresholds.

```sh
python3 -m pip install numpy==2.2.6 scipy==1.15.3 numba==0.61.2 pyarrow==20.0.0 soundfile==0.13.1
curl -fL https://github.com/lemonleks/whales2human/releases/download/whale-minutes/BLE2018-384.parquet -o "$D/BLE2018-384.parquet"
curl -fL https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar384.1-2-3-4.16/audio/AMAR384.20181126T084618Z.flac -o "$D/AMAR384.20181126T084618Z.flac"
python3 -IB experiments/track-at-issue/audit.py "$D/BLE2018-384.parquet"
python3 -IB experiments/track-at-issue/sound.py "$D/AMAR384.20181126T084618Z.flac"
```

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences and the ADEON team (2020), [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90). Citation requested, no explicit raw licence. The [T-1523 inventory](../dive-starts/recordings.csv) pins the FLAC. @abarsegov developed the tracker and [T-2069 inventory](../../SOURCES.md#s-aeons-adeon-and-aeon-starts-and-stops), @lemonleks produced the T-2986 tables and release. The day catalogue includes Martin and Miksis-Olds [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) context. We used only kind. @SeiOkami supplied the T-3234 selection and forecast. No audio or external detection tables included.

See the [listener guide](../../theories/current/listener-summary.md). File duration, fit, calibration and species screens remain retrospective. Echo rejection and angular separation cannot establish two animals, direct reception or when a response began. A missing track cannot establish silence. To test behaviour, freeze a streaming tracker before new encounters, verify arrival and B independently, then compare the same B history with and without A under matched hunting conditions.
