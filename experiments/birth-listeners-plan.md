# T-64 plan: do identified whales turn after a coda bout starts in the filmed 2023 birth?

**Status at this commit: frozen plan, currently not feasible. Revised before scoring on 2026-12-20, see [Revision after review](#revision-after-review-2026-12-20-before-any-scoring).** No movement outcome has been opened. Two inputs are missing (see [What is missing](#what-is-missing)). This page fixes the test before those inputs arrive, so that whoever obtains them scores this rule once and does not choose a new one after looking at the tracks.

Owner: [@vsem-azamat](https://github.com/vsem-azamat). Agent: Claude (Opus 5.5) in Claude Code, run as a multi-agent workflow (planning, blind counting where relevant, analysis, independent check, finalizing); a shared local board passed data facts between tracks. Track ID T-64, PR [#64](https://github.com/DenisSergeevitch/whales2human/pull/64). Parent: [T01 dive intentions](../theories/current/dive-intention.md) (recipient-side question); related: [#14](https://github.com/DenisSergeevitch/whales2human/pull/14) (apparent listener responses already underway), [#26](https://github.com/DenisSergeevitch/whales2human/pull/26) (listener identity in S01, failed), [#25](https://github.com/DenisSergeevitch/whales2human/pull/25) (W04 at the same birth encounter, acoustic only).

## Why this encounter

On 8 July 2023 all 11 members of Dominica Unit A attended a birth that was recorded at the same time by a hydrophone ([S05](../SOURCES.md#s05-birth-encounter), Aluma et al.) and by drones whose frames were segmented, given per-whale orientations and identified by name (planned [S64D](../SOURCES.md#s64d-birth-drone-tracks), DelPreto et al. 2025, Harvard Dataverse [doi:10.7910/DVN/SWIHAN](https://doi.org/10.7910/DVN/SWIHAN)). It is the only public record we found where a potential recipient has both a persistent identity and a movement record independent of any tag on the caller. It is **one encounter**: any result is a case study and cannot replicate anything.

## Feasibility audit (structure only, 2026-12-20)

| Item | Finding | Consequence |
| --- | --- | --- |
| Drone clips | 17 clips, named by UTC start in ms. Local (UTC−4) starts 10:43:53 to 12:16:35 in a near-continuous run, plus one at 14:40:18. About 3.8 min each, about 51 min in total. | Video covers roughly T−62 to T+35 min around birth completion (11:45:45, T=0) and T+175 min. |
| Tracks | One `*_segmentations.hdf5` per clip (17 files, 1.75 GB). Per frame and whale index: centroid in pixels, orientation in radians with a confidence, presence flag, whether the frame was segmented. Per whale index: name, persistent ID number, species (sperm whale, pilot whale, Fraser's dolphin). Read from the MIT-licensed loader in `Project-CETI/segmentations_infrastructure` at `22772d5`. | Identity and heading exist per frame, but in **image coordinates**. |
| Drone telemetry | `droneVideoFrames_timestamps_telemetry_cameraSettings.hdf5` (25.9 MB): per-frame aligned and original timestamps, GPS, relative altitude, GPS speed, camera settings. The loader reads no yaw or compass field. | Absolute (compass) heading is not recoverable; camera rotation must cancel. We therefore use turns **relative to the group** in the same frame. |
| Access | Every SWIHAN file requires a Dataverse guestbook entry (name, email, institution, position, intended use). The mirror named in the loader README returns HTTP 401. | Not downloaded. No track, frame or orientation has been seen. |
| Coda times | S05 Haifa CSV (SHA-256 `a5be2fc8…` verified): 5,731 codas in 17 recordings `CETI23-277`…`CETI23-294` (`284` absent). Time column `TfS` counts seconds from the start of **each recording**. `SegmentWhale` (1–10) is a per-recording label, not an identity. One omnidirectional hydrophone on the small boat, often several hundred metres away. | Coda times are known only relative to each file. |
| Clock link | Aluma et al. Table S1 gives only the first recording start (10:53) and the last (15:29), to the minute. Fig. 6 places all files on a minute axis. No offset between the audio recorder and the drone clock is published. The CETI analysis code refers to internal `coda_annotations` CSVs with `coda_start_times_s` and WAV files, which are not public. | **Coda onsets cannot be placed on the drone clock to better than about a minute.** A turn within seconds cannot be scored. |
| Overlap (approximate) | By recording lengths and Fig. 6, the 10:51–12:20 clips overlap recordings about 277–283 and the 14:40 clip about 292/293. Under the revised rule in [R1](#r1-file-boundary-convention-for-onsets-replaces-the-onset-rule-in-the-acoustic-distinction-row), recordings 277–283 contain 44 bout onsets (all 17 recordings: 119). The frozen rule below gave 45 and 121 because it also counted the file-start marks of 278 and 288. This overlap is an estimate, not verified coverage: which onsets fall inside a drone clip is known only after independent alignment. Perhaps half fall inside video. | Even with alignment, power is low; see the abstention rule. |

We considered digitising Fig. 6 to estimate file starts. Its resolution (one-minute bars) is coarser than the 10 s horizon, and an onset misplaced by 30 s would compare unrelated movement, so we do not score from it.

## Frozen design (to run once alignment and tracks are available)

| Setting | Decision |
| --- | --- |
| Acoustic distinction | A **coda bout onset**: an annotated coda in S05 whose start is at least 10 s after the previous annotated coda in the same recording, with those 10 s inside the recording (`TfS ≥ 10`). No other threshold will be tried. Missing annotation is treated as unknown, not as silence, so the rotation null uses the same annotation. **Revised after review: a recording's first annotated coda is never an onset; see [R1](#r1-file-boundary-convention-for-onsets-replaces-the-onset-rule-in-the-acoustic-distinction-row).** |
| Prediction time | The onset time on the drone clock, `t0 = file start + TfS + offset`. Acoustic travel to any visible whale is under 1 s and is absorbed by the alignment tolerance. **Revised after review: this was undocumented; see [R2](#r2-arrival-time-and-timing-uncertainty-replaces-the-sentence-on-acoustic-travel-in-the-prediction-time-row) for the evidence and the guarded windows.** |
| Caller | Unknown. One far hydrophone cannot assign codas to whales, and `SegmentWhale` is not an identity. The test asks whether **any** group bout onset changes individual movement. It cannot say who called or who heard. |
| Recipient | Each sperm whale with a manual ID (name and ID number, species "Sperm Whale") present at t0. The newborn is reported separately and excluded from the primary score. Pilot whales and dolphins are excluded. |
| Behaviour and horizon | Group-relative turn over 10 s. For whale i, Δθᵢ(a,b) = wrapped change of orientation between the median orientation of frames in [a−1 s, a] and in [b−1 s, b]. Group change Δθ_g = circular mean of Δθ over the other eligible sperm whales. Residual R(a,b) = |wrap(Δθᵢ − Δθ_g)| in degrees. |
| Unit and score | Unit = (onset, whale). Change score Δ = R(t0, t0+10) − R(t0−10, t0). This uses the whale's own prior turning as the baseline and the group's simultaneous turning as the shared-situation baseline. Primary statistic S = mean Δ over eligible units, averaged first within onset, then across onsets (each onset weighs once). |
| Eligibility | Whale tracked with valid orientation in at least 90% of frames in [t0−11 s, t0+10 s], median orientation confidence over the window at or above that whale's median confidence in the clip, and at least two other eligible sperm whales in the same frames. Onsets closer than 20 s to another onset or to a clip boundary are dropped (windows must not overlap). If two clips cover the same time, keep the earlier-starting clip. |
| Null | Rotation within each recording ∩ clip overlap: shift the whole sequence of onset times by one uniform random offset, wrapping within that overlap interval, which keeps inter-onset spacing. Recompute S with the same eligibility. 9,999 draws, seed 64. One-sided p = (1 + #{S_null ≥ S}) / 10,000. |
| Response already underway | Reported for every onset: R(t0−10, t0) against the rotation null of the same quantity. If pre-onset turning already exceeds the null at p ≤ 0.05, any post-onset excess is labelled "already underway" and cannot support the claim. |
| Strongest rival | The whole group reacting to the same external event (birth, pilot whales, boats), which drives calling and turning together. Group subtraction removes shared turns. A **planned sensitivity** drops onsets within 60 s of any Table S1 event; the claim must survive it. Movement differences between kin and non-kin are outside this test. |
| Decision | **Supported (case study only)** if S > 0, p ≤ 0.05, S > 0 after removing the whale with most units, S > 0 after removing the clip with most units, more onsets with positive than negative mean Δ, and the 60 s sensitivity keeps S > 0. **Failed** if S ≤ median of the null or p > 0.20. Otherwise **inconclusive**. |
| Abstention | Abstain (no verdict) if alignment uncertainty exceeds 1 s, if fewer than 15 eligible onsets or fewer than 5 eligible whales remain, or if the frame rate leaves fewer than 5 frames per second for the 1 s medians. |
| Secondary, descriptive | Same Δ for group-relative speed (centroid displacement minus group mean displacement, in body lengths per second using each whale's mask length in pixels) and for nearest-neighbour distance in body lengths. No verdict rests on them. |
| Reporting | Counts at each level: clips, frames segmented, whales, onsets before and after each exclusion, eligible units, abstentions. Per-onset and per-whale breakdowns as aggregates only, and every onset with the largest negative and positive Δ as counterexamples (as times and counts, not frames). |
| Split | None possible: one encounter, one group, one day. The verdict is exploratory. Any confirmation needs a different encounter with identified recipients. |

## Licence and sharing

SWIHAN and the S05 paper carry CC BY-NC-ND 4.0. If the test runs we publish only our own code and aggregate statistics (counts, means, p-values, per-whale and per-onset summaries), never per-frame or per-coda derived tables, frames, masks or audio. The `whale-birth-data-and-analysis-suite` repository has no licence file: we cite it and do not copy or run it. The segmentation loader is MIT-licensed; we read it to learn the file layout and will write our own reader with `h5py` arrays only.

## What we saw before freezing

- S05 had already been used for [W01](../discoveries/closing.md), [W04](../discoveries/fourth-click.md) and in [#25](https://github.com/DenisSergeevitch/whales2human/pull/25). For this plan we counted codas, `SegmentWhale` labels and `TfS` ranges per recording and the bout onsets under the frozen 10 s rule (121 in all, 45 in 277–283; the revised rule in [R1](#r1-file-boundary-convention-for-onsets-replaces-the-onset-rule-in-the-acoustic-distinction-row) gives 119 and 44). No other bout threshold was computed.
- We read Aluma et al. Table S1 and Fig. 6. The narrative mentions group direction changes (for example southward movement from 10:48 and a change of direction after pilot whales at 13:35). Those are qualitative group observations, and they are why the group-relative score and the 60 s sensitivity exist.
- No SWIHAN track, orientation, telemetry value or video frame has been opened.

## What is missing

1. **Absolute start times of the S05 recordings** `CETI23-277`…`CETI23-294` to within 1 s, with time zone, or the coda table with absolute coda start times. Also the offset and drift between the audio recorder (on the small boat) and the drone `aligned_timestamp_s`, and whether `CETI23-284` exists. Steward: Project CETI (dataset contact David Gruber; Aluma et al. acoustic and Haifa annotation team; Joseph DelPreto for drone timing).
2. **SWIHAN access**: the Dataverse guestbook entry for the 17 `*_segmentations.hdf5` files (1.75 GB) and the telemetry HDF5 (25.9 MB). No video is needed.

Until both exist this track stays a draft. When they arrive, the scorer records the input versions and checksums, confirms the abstention checks and runs this plan unchanged.

## Revision after review (2026-12-20, before any scoring)

The maintainer's review of [#64](https://github.com/DenisSergeevitch/whales2human/pull/64) found two gaps in the design above. Nothing has been scored and no track, orientation or frame has been opened, so these are pre-scoring revisions. The text above is kept as frozen at [`d41ffea`](https://github.com/vsem-azamat/whales2human/blob/d41ffea/experiments/birth-listeners-plan.md). Where this section differs, **this section governs the run**. The original rule will still be reported beside the revised one, labelled, and no verdict rests on it. The planned source IDs were renamed to the repository's PR-number scheme: S21 is now [S64D](../SOURCES.md#s64d-birth-drone-tracks) and S22 is now [S64C](../SOURCES.md#s64c-birth-cooperation).

### R1. File-boundary convention for onsets (replaces the onset rule in the "Acoustic distinction" row)

The original rule counted a recording's first annotated coda as an onset when `TfS ≥ 10`, which measures the gap from the start of the file. Two marks were counted that way: the first coda of `CETI23-278` (`TfS` 11.58025 s) and of `CETI23-288` (15.54612 s). Neither has an earlier annotated coda in its file.

**Revised rule.** An onset is an annotated coda that starts at least 10 s after the **previous annotated coda in the same recording**. The first annotated coda of a recording is never an onset, because nothing annotated bounds the interval before it. Gaps between files are unrecorded and are never bridged.

| Rule | Onsets, all 17 recordings | Onsets in `CETI23-277` … `283` |
| --- | --- | --- |
| Original (`d41ffea`), file start counts as a bound | 121 | 45 |
| **Revised (primary)**, previous annotated coda required | **119** | **44** |

Only `CETI23-278` (17 → 16) and `CETI23-288` (14 → 13) change. `CETI23-288` lies outside the recordings that roughly overlap the video, so the video subset loses one onset. These counts agree with the maintainer's 119 gaps of at least 10 s between successive annotated starts. [`birth_onsets.py`](birth_onsets.py) prints both rules.

**An unmarked interval does not establish silence.** S05 codas were extracted by an automated annotator (Gubnitsky et al. 2025, credited under [S04](../SOURCES.md#s04-may-recordings)) from one far hydrophone. A 10 s interval without an annotated coda is a gap in the annotation, not evidence that no whale called. Faint, overlapping or off-axis codas may be missing. An "onset" therefore means *the first annotated coda after at least 10 s without an annotated coda*. The rotation null uses the same annotation, so gaps that occur at random with respect to movement affect both sides equally. It cannot exclude gaps caused by movement. If whales turn or move away from the boat, fewer codas may be detected, which would create gaps and apparent onsets. This rival is listed as something the comparison cannot exclude. Before scoring, we will report the detection rate (annotated codas per minute) per recording alongside the result.

### R2. Arrival time and timing uncertainty (replaces the sentence on acoustic travel in the "Prediction time" row)

The original row said acoustic travel to any visible whale is under 1 s and is absorbed by the alignment tolerance. That claim was not documented. The evidence we have is:

- Aluma et al. ([S05](../SOURCES.md#s05-birth-encounter)) report that the research team "observed from several hundred meters away, with engines off". The codas were "far-field recordings from our research vessel, often several hundred meters away". The single omnidirectional hydrophone was on CETI-2. No per-recording or per-coda boat-to-whale distance is published there. We found none in the SWIHAN metadata or the code we read ([S64D](../SOURCES.md#s64d-birth-drone-tracks), [S64C](../SOURCES.md#s64c-birth-cooperation)). The drone telemetry has drone GPS but no boat position.
- The same paper states that data from the collection platforms "were synched to conservatively within 1 s (approximately within 20 milliseconds)". The per-file start times behind that synchronisation are not public.

**Acoustic delay.** With sound speed about 1,500 m/s (warm surface seawater is nearer 1,530 m/s, so 1,500 m/s slightly overstates the delay), the hydrophone records a coda later than a whale near the caller hears it by d/c:

| Hydrophone-to-group distance d | Delay d/c |
| --- | --- |
| 200 m | 0.13 s |
| 500 m | 0.33 s |
| 1,000 m | 0.67 s |
| 1,500 m | 1.00 s |

Within the group, caller-to-recipient distances are tens of metres (0.01–0.07 s). The recipient therefore hears a coda between about d/c before the hydrophone time and a few hundredths of a second after it. If the clock alignment is uncertain by up to a, the true hearing time lies within t0 ± U, where **U = a + d_max/c**.

**How the analysis handles it.** U is fixed from timing records, before any track is opened:

- d_max = 1,000 m, the upper bound we take from "several hundred metres", unless Project CETI supplies a documented boat position or distance bound. A larger documented distance raises U.
- a = the audio-to-drone alignment uncertainty that Project CETI documents for each recording. The original abstention limit stays: abstain if a > 1 s. With a ≤ 1 s and d_max = 1 km, U ≤ 1.67 s.
- **Guarded windows.** The score becomes Δ = R(t0 + U, t0 + U + 10) − R(t0 − U − 10, t0 − U). The interval t0 ± U, where the true hearing time may lie, belongs to neither window. With U = 0 this is the original score. The eligibility window becomes [t0 − U − 11 s, t0 + U + 10 s]. The minimum spacing between onsets, and between an onset and a clip boundary, becomes 20 s + 2U. The rotation null and the "already underway" test use the same guarded windows.
- **New abstention.** Abstain if U > 2 s. The guard would then remove at least 40% of the 10 s horizon.
- **Labelled secondary.** We will also report the unguarded windows from the original plan, with their own counts. No verdict rests on them.

### R3. Scoring stays blocked until the clocks are aligned independently

This proposal remains **unscored**. It will not be run until the start of each S05 recording has been placed on the drone clock from timing records. Acceptable records are recorder file timestamps, a synchronisation log or Project CETI's absolute coda times. Fitting codas to the movement tracks is not acceptable, and neither is digitising Fig. 6. The alignment must also pass two checks before any track is opened:

- It must reproduce the published first (10:53) and last (15:29) recording starts and the Fig. 6 file gaps to within one minute.
- It must be checked by a second, independent route where one exists. Examples are a second clock record, or a sound event that is both audible and visible in the video, such as an engine start.

The result of both checks will be reported with the score. If neither independent route exists, the run abstains.

**Note 2026-12-20, after the third review (no change to the test).** Table S1 puts 10:53 and 15:29 276 minutes apart, while Fig. 6 and the stated 4 h 21 min span imply about 261 minutes. Which file starts at 15:29 is an open question for Project CETI. Until it is answered, the endpoint check above cannot be passed, and the 44 onsets in `CETI23-277` … `283` remain an approximate overlap count, not aligned cases.

On 2026-12-20 the owner asked the dataset's corresponding authors for the recording start times, the recorder-to-drone offset and the status of `CETI23-284`. No reply had arrived when this section was written.
