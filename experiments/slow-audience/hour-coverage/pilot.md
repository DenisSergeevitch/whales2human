# T-2122 · What was in the hours counted as zero?

27 December 2026 UTC · Exploratory coverage audit · @valeriyischenko with OpenAI Codex (GPT-6) · [Plan and decision](pilot-plan.md) · [Counts](pilot.csv) · [Replay](#replay)

**75 of 96 sampled hours contained a hunting direction that counted for at least one nearby call hour.** The [original comparison](../../../discoveries/slow-click-audience.md#hours-later) assigned every one of those hours zero. Scoring the recordings raised estimated activity on both sides. The sample leaves open which side missed more.

## What changes in the comparison?

The [earlier audit](README.md) found that 1,376 of 2,568 comparisons had no direction rows. Those gaps belong to **1,005 distinct recorder hours**, since the same hour can lie near several calls. We sampled 96 of the 1,005 hours, scored all three recordings in each, then used the same directions for each linked call. The original 428 call hours stayed fixed.

| Eligible directions per recording | Before | After | After − before | Approximate 95% interval for difference |
|---|---:|---:|---:|---:|
| Missing comparisons only, weighted pilot | 0.9565 | 0.8749 | **−0.0816** | **−0.3587 to +0.1955** |
| All comparisons, original zeros | 0.8289 | 0.8061 | −0.0228 | Fixed reference |
| All comparisons, estimated from pilot and observed counts | 1.3407 | 1.2755 | −0.0651 | −0.2136 to +0.0833 |

The primary comparison concerns the missing slots alone (SE 0.1414). For all slots, the difference as a percentage of the midpoint moves from **−2.79% to an estimated −4.98%** (SE 5.76 percentage points, approximate 95% interval −16.27% to +6.30%).

**The intervals here cover only sampling of the missing hours for these 428 call hours.** The original interval resampled weeks under the zero rule. Neither interval includes both sources of uncertainty. The new interval cannot decide the original ±25% test. The separate audience test on 421 recordings is unchanged.

## From 288 recordings to 75 hours

- All 288 files were scored. The detector listed 484 directions in 216 recordings. The remaining 72 gave valid empty lists, including one quiet file. Eight hours had no directions at all. No recording or hour was unresolved.
- **88 hours had directions.** In 73 the first full recording already contained one. In 15 only a later recording did. Across the three files, 77 hours had more than one listed direction. The single-direction limit in [one sensitivity example in #4017](https://github.com/DenisSergeevitch/whales2human/pull/4017) would exclude those observations. Its mathematical bound still applies under its stated assumption.
- **75 hours had eligible directions.** In 13 of the 88, no direction cleared the 60° exclusion for any linked call. After reuse, the 484 directions supplied 772 possible counts. The caller rule kept 224 before and 188 after, spread across 108 of the 142 sampled comparisons. The raw counts give disproportionate weight to frequently reused hours.
- Reconstructing the first 45 seconds of each first file gave 83 with fewer than 30 usable clicks and 13 with enough clicks but a median centroid of at least 4.4 kHz. None passed. Activity later in a recording can escape this [entry screen](README.md#what-was-observed). This check cannot establish why each hour was originally skipped.

A direction can recur across files. The counts cannot identify whales, show who heard a call or separate a response from changes in hunting conditions, noise or detectability.

## What happened to the 48 candidate slow-click bouts?

**Seven of 48 candidate sequences met the clear rule in both detectors, across seven recordings in five hours.** These are the strongest candidates for acoustic review. Their biological source remains unconfirmed.

The pilot also searched for slow clicks in the same 288 recordings. A bout is a sequence of clicks. We reprocessed all 39 files with a candidate, using a second click detector that received no original detections. The following checks overlap. Each row counts the original candidates that met that condition.

| Check | Bouts | Recordings | Distinct hours |
|---|---:|---:|---:|
| Original candidate counts reproduced | 48 | 39 | 29 |
| Clear by the original rule | 15 | 14 | 11 |
| Matched by the second detector | 26 | 23 | 17 |
| Passed the separate direction check | 41 | 34 | 27 |
| Clear in the original detector and matched by the second | 9 | 9 | 7 |
| **Matched and clear in both detectors** | **7** | **7** | **5** |

“Clear” requires at least seven events and timing scatter below 0.050. Of the 15 clear bouts, nine had a matching sequence in the second detector. All nine passed the direction check. Seven also met the clear rule in the second detector. A missed match can reflect different pulse choices or sequence boundaries.

**Timing check.** The original detector found 15 clear bouts. After randomly shifting event times by up to two seconds, it found a mean of 0.34 per trial across the same 39 files (range 0–2 in 100 trials). We selected the files because they had detections, so this cannot estimate the pilot-wide false-positive rate. Both methods share the audio, calibration and similar sequence rules. A periodic mechanical sound could also pass.

The 75 eligible hours above concern hunting directions. These 48 bouts concern possible slow-click calls. We selected hours near known calls, so adding the candidates as new focal calls would introduce selection bias. The 428 original call hours, caller exclusions and pilot estimates are unchanged.

[Methods and limits](pilot-audio.md#checking-the-slow-click-candidates) · [Aggregate counts](candidate_counts.csv) · [Recount](check_candidates.py)

## Estimation and additional checks

The [sampling plan](pilot-plan.md#how-to-estimate-the-difference) weights each distinct hour by its cell's N/n and keeps both sides of a reused hour together for uncertainty. Estimated additions are 1,971.32 before and 1,808.38 after, over 687 × 3 and 689 × 3 missing recording uses respectively. Add 3,193 and 3,105 observed counts and divide by 3,852 per side for the full means. Hash priorities are treated as random within cells. Normal intervals with as few as six sampled hours per cell are approximate.

**Post hoc checks.** Weighting the indicator of any eligible direction gives an estimated **74.5%** of the 1,005 skipped hours (65.4% to 83.6%). The unweighted sample fraction is 75/96. Checking deployments separately gives the following sampling intervals.

| Recorder | Focal hours / weeks | Sampled hours with eligible directions | Missing after − before | Full midpoint change |
|---|---:|---:|---:|---:|
| AMAR700, 2023–24 | 230 / 29 | 38 of 48 | −0.040 (−0.444 to +0.364) | −2.99% (−15.76 to +9.78) |
| AMAR370, 2024–25 | 198 / 27 | 37 of 48 | −0.122 (−0.501 to +0.257) | −8.65% (−30.48 to +13.18) |

Each recorder shows missed activity before and after. Neither resolves the sign. Both deployments are from the same site, with no new independent encounter split.

## Planned follow-up

**Would the original 1–3 hour comparison still meet its ±25% rule with every skipped hour scored?** We plan to address this in a separate follow-up. The work below has not started.

1. **Complete the coverage.** Retain the 96 pilot hours and score the remaining **909 distinct hours (2,727 recordings)** with the [same detector](pilot-audio.md). Keep lag and callers hidden from the scorer until the direction lists are frozen. Report any unresolved files separately and leave the full comparison open if coverage is incomplete.
2. **Rebuild the comparison.** Keep all 428 original call hours and their caller bearings fixed. Reuse each hour’s measured directions for every linked comparison, applying the strict 60° exclusion separately each time. With all 1,005 skipped hours measured, the pilot expansion weights drop out.
3. **Repeat the original week analysis.** Compare the zero-filled and completed counts with the same [10,000 whole-week bootstrap draws](../hours.py) across the 56 focal weeks. For each analysis, report the after-minus-before difference in directions per recording and as a percentage of the midpoint. Following the [original plan](../hours-plan.md#test), check whether the entire 95% interval for the percentage lies strictly inside ±25% and, separately, whether the 95% interval for the raw difference excludes zero.

That comparison would isolate how the missing counts affected the decision. It would still leave whale identity, movement and receipt of a call unresolved.

## What was masked?

The coordinator knew the prior results, calibration and linkage. An isolated software scorer received headerless four-channel float32 samples, an unlabeled calibration, an opaque ID and order. It lacked filenames, timestamps, calendar information, callers and lag. The calibration can distinguish deployments. There was no human blind replication.

On 27 December UTC the local design was sealed at 14:48:10. Two disjoint controls matched published file hashes and ordered directions at 14:49:05. All 288 masked rows were sealed at 15:49:28 **before** joining to callers. A UTC suffix check was fixed before the design seal. Three disk pauses resumed from verified checkpoints without replacement. Local hashes check integrity and supply no independent timestamp.

The original run verified object generations, sizes and MD5 against the archive and recorded SHA-256 per file. A separate local calculation using allowable angle sets and pairwise variance checked all 142 uses. The same agent wrote both implementations. The public ten-row replay agrees exactly on all nine original point estimates and variances before rounding. The [plan](pilot-plan.md) and these replay programs were committed after scoring.

## Replay

From the repository root with Python 3.9+ and the standard library, run the following offline.

```sh
python3 -IB experiments/slow-audience/hour-coverage/pilot.py
python3 -IB experiments/slow-audience/hour-coverage/test_pilot.py
python3 -IB experiments/slow-audience/hour-coverage/check_candidates.py
```

[The program](pilot.py) verifies the [six inputs](inputs.sha256), rebuilds the selection, and computes the estimates from [ten aggregate rows](pilot.csv). Expect 117 linked call hours, 69 before and 73 after slots, 75 eligible hours, a missing difference of −0.08161 and a full percentage of −4.98023. [Seven tests](test_pilot.py) cover reuse, the angular boundary, valid blanks, incomplete hours and the sampling calculation. This route takes the measured counts as input.

Each CSV row gives population and sample sizes N and n. `nonblank` counts recordings. `directions` counts their listed bearings. `first`, `listed` and `multiple` count hours with a direction in the first file, any file and more than one direction across files, respectively. `reused` counts directions over all uses, `positive` counts uses with an eligible direction and `eligible` counts distinct hours with any such use. The last five columns sum b, a, b², ba and a² over hours.

The third command recomputes the candidate table and timing summaries from aggregate counts. Expect 48 candidate bouts, nine clear and matched, and seven clear in both detectors. [Checking from sound](pilot-audio.md) requires the original FLACs. The routine replay uses no audio, key or individual scores.

## Sources

University of New Hampshire and JASCO Applied Sciences (2025), [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12), NOAA NCEI, Northeast Channel, Gulf of Maine. [S-AEONL](../../../SOURCES.md#s-aeonl-aeon-slow-clicks) and [S-AEON](../../../SOURCES.md#s-aeon-aeon-recordings), accessed 27 December 2026. The archive names no license. Original terms apply. Only derived summaries are shared here.

We reused @abarsegov's [detector, bouts and directions](https://github.com/DenisSergeevitch/whales2human/pull/2122) and @lemonleks's [coverage inventory](../../../tools/whale-minutes.md). The [calendar overlap](pilot-plan.md#which-recordings) supplied no scores. [Slow-click guide](../../../theories/current/slow-click-summary.md).
