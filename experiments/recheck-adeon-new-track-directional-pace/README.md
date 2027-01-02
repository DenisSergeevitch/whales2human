# T-3234 · A matched control for the pace of a newly tracked source

The ADEON minute tables provided **3 matched encounters against the planned minimum of 15**. All three false sources predicted the same direction of change as the real source. This audit leaves the source-specific prediction undecided.

@SeiOkami with OpenAI Codex · 26 December 2026 · [#3234](https://github.com/DenisSergeevitch/whales2human/pull/3234) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/574bdbe17450afa5562ef34488a10706c63cde6e/experiments/recheck-adeon-new-track-directional-pace/plan.md) · [Open theory](../../theories/current/adeon-new-track-directional-pace.md).

## What the tables support

We joined 47,898 recording keys across 28 ADEON deployments with minute tables to the earlier [#2069](https://github.com/DenisSergeevitch/whales2human/pull/2069) inventory. The inventory included 1,224 unmatched recordings, all from a deployment absent from the minute tables. Of the intersection, 355 keys were on days marked as other species, 19,363 lacked adequate array fit, and 26,173 had fewer than two tracks. This left 2,007 recordings to screen for candidate landmarks under the same rules in both comparisons.

| Opportunity | Landmarks | Missing target pace | Scored | Scored with a matched false source |
| --- | ---: | ---: | ---: | ---: |
| Newly tracked A | 71 | 13 | 58, across 20 encounters | 3, across 3 encounters |
| Continuing A, larger calibration | 98 | 15 | 83, across 20 encounters | 7, across 3 encounters |

For the new-track cases, two of the three paired rows pass the additional whole-track quality screen and none have complete fitted depth and range for both tracks at issue. The continuing comparison has nine donors before target accounting, with seven scored. Cases with missing minute paces remain missing.

## Errors and direction

All errors below are encounter-equal mean absolute errors in log inter-click interval. The resident-history prediction uses B's latest pace and earlier trend. The newcomer prediction changes that forecast toward A. A false-source forecast uses the same adjustment rule with A swapped for a previous recording's candidate from the same deployment and date.

| Rows | Resident history | Real A | False source |
| --- | ---: | ---: | ---: |
| New A, all 58 scorable | 0.078054 | 0.075856 | — |
| New A, 3 paired | 0.089056 | 0.099237 | 0.113532 |
| Continuing A, all 83 scorable | 0.133646 | 0.125248 | — |
| Continuing A, 7 paired | 0.142102 | 0.118147 | 0.112191 |

On the three paired new-track rows, the real adjustment increased absolute error in two versus resident history. Its gain over history was −0.010181 (descriptive resampling interval −0.030672 to +0.012379). Against false-source magnitude it gained +0.014295 (+0.005289 to +0.023796). All three real and false forecasts point the same way. Consequently the true-minus-false directional lead and lag are both zero, and directional recovery after planting a 0.02 log-ICI shift was zero in all encounter resamples. The gains against the two magnitude comparators were positive in all planted resamples, illustrating how magnitude recovery can coexist with zero directional discrimination. The larger continuing-company panel also reduces error over resident history without aligning any prediction to a new start. New-track gain over history on all 58 rows was +0.002198, or +0.002299 omitting the largest encounter of 14 rows. Continuing-company gain on all 83 rows was +0.008398. The two all-row sets have different eligibility windows, and this comparison is descriptive.

The nominal appearance time in these tracks is determined by a directional tracker. It can move when a source becomes clearer, even if it was clicking earlier. Forecast features are computed through issue, and removing subsequent minute marks preserved the issue-time choices and features for all 169 landmarks. The whole tracks were reconstructed offline from the recording. The source and resident are local direction assignments. These tables do not establish an emission onset, whether another whale heard it, or the strength of a response.

## Replay

Python 3.11+, standard library. INPUT_ROOT is a full checkout with the byte-identical files in [inputs.sha256](inputs.sha256), or a folder to which those files were copied with their repository-relative paths. CASES is a private JSON path outside the public tree. The checker independently rebuilds the landmarks and donors and recalculates the group-equal errors directly from the same inputs. It verified all 169 landmarks and the gains shown above. The private case packet logs all selected rows, exclusions after issue, and misses against both comparators.

```sh
python -I experiments/recheck-adeon-new-track-directional-pace/score.py INPUT_ROOT --cases CASES
python -I experiments/recheck-adeon-new-track-directional-pace/check.py INPUT_ROOT --match-cases CASES
```

During replay the two implementations initially disagreed at a continuing-company bearing cutoff because the modular floating-point formula rounded a threshold case differently. Both now compare the recorded integer tenths of a degree. This correction left the scores and headline coverage unchanged. The registered comparison and cutoffs stayed fixed. No alternate threshold was scored.

Sources are previously analysed [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) recordings from the University of New Hampshire and JASCO Applied Sciences, archived by NOAA NCEI, and the derived tables of @lemonleks and @abarsegov. The archive requests citation and names no raw licence. The 86 input digests identify reused project tables from [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) and #2069. No audio or copied source rows accompany this replay.
