# T-64 · Do identified whales turn after a coda bout starts in the filmed 2023 birth?

**Status: open, blocked on data, unscored.** The test is fixed in a [frozen plan](../../experiments/birth-listeners-plan.md) (first commit [`d41ffea`](https://github.com/vsem-azamat/whales2human/blob/d41ffea/experiments/birth-listeners-plan.md)), with a dated [revision after review](../../experiments/birth-listeners-plan.md#revision-after-review-2026-12-20-before-any-scoring) made before any scoring. It has not run. No movement outcome has been opened. Owner [@vsem-azamat](https://github.com/vsem-azamat), PR [#64](https://github.com/DenisSergeevitch/whales2human/pull/64). Parent: [T01](dive-intention.md).

**Question.** When a coda bout starts during the 8 July 2023 birth, does each identified sperm whale in the drone frame turn more, relative to the rest of the group, in the next 10 s than in the 10 s before?

**Why this encounter.** It is the only public record we found with both a coda annotation ([S05](../../SOURCES.md#s05-birth-encounter)) and drone tracks that give named whales a per-frame position and orientation ([S64D](../../SOURCES.md#s64d-birth-drone-tracks)). The recipient's movement is measured independently of any tag on the caller. It is one encounter, one group and one day, so any result is a case study and cannot replicate anything.

## What is missing

| # | Missing input | Why it blocks the test | Who holds it | State on 2026-12-20 |
| --- | --- | --- | --- | --- |
| 1 | Absolute start time, to 1 s or better and with time zone, of each S05 recording `CETI23-277` … `CETI23-294`. Or the coda table with absolute coda start times (the internal `coda_annotations` files with `coda_start_times_s` named in the [S64C](../../SOURCES.md#s64c-birth-cooperation) code). Plus the offset and drift between the audio recorder on the small boat and the drone `aligned_timestamp_s`, and whether `CETI23-284` exists. | S05 times (`TfS`) count from the start of each recording. The paper gives only the first (10:53) and last (15:29) start, to the minute, and its Fig. 6 uses a minute axis. A 10 s horizon cannot be scored from a clock that is uncertain by about a minute. | Project CETI. Dataset contact David Gruber. Acoustic analysis: Aluma et al. Annotation: the University of Haifa team (Roee Diamant, Guy Gubnitsky). Drone timing: Joseph DelPreto. | Not public. On 2026-12-20 the owner asked the dataset's corresponding authors for these times; no reply yet. |
| 2 | The 17 `*_segmentations.hdf5` files (1.75 GB) and `droneVideoFrames_timestamps_telemetry_cameraSettings.hdf5` (25.9 MB) from [S64D](../../SOURCES.md#s64d-birth-drone-tracks). No video is needed. | They hold the per-frame centroids, orientations, presence flags and identities. | Harvard Dataverse, public under CC BY-NC-ND 4.0, but every download requires a guestbook entry (name, email, institution, position, intended use). | Not downloaded. The guestbook needs the owner's own details. Access alone does not unblock the test without item 1. |

**Open timing question.** Aluma et al. Table S1 puts the first and last recording starts (10:53 and 15:29) 276 minutes apart, while Fig. 6 and the stated 4 h 21 min span imply about 261 minutes, as [@GusevV1987](https://github.com/GusevV1987) noted in [PR #64](https://github.com/DenisSergeevitch/whales2human/pull/64); **which file starts at 15:29 is unresolved**: it may not be `CETI23-294`, so the endpoint labels need checking with Project CETI before any alignment. Until that is resolved, the 44 onsets in `CETI23-277` … `283` cannot be treated as aligned cases, and the endpoint check in [R3](../../experiments/birth-listeners-plan.md#r3-scoring-stays-blocked-until-the-clocks-are-aligned-independently) cannot be passed. Nothing is scored from this.

We rejected digitising Fig. 6 as a substitute for item 1: its one-minute bars are coarser than the 10 s horizon, and an onset misplaced by 30 s would compare unrelated movement. Item 2 has a separate limit that does not block the test: the telemetry read by the public loader has no drone yaw or compass field, so headings exist only in image coordinates and the plan uses turns relative to the group.

## Do 15 starts fit the film?

[Coverage audit](../../experiments/birth-coverage/README.md) · @ormeilu · [#3694](https://github.com/DenisSergeevitch/whales2human/pull/3694) · 27 December 2026.
On the approximate T-237 clock, 18 annotated starts fall inside the 17
public clips and 14 clear the revised margins, one short of the minimum.
Moving all origins three seconds later gives 15. This illustrates the
uncertainty. Neither clock qualifies for scoring. Of the seven movies
attached to Aluma et al., two lack audio and five decode entirely to zeros.
Once independent clock records exist, check the actual aligned frame
intervals and count eligible starts before opening any movement outcomes.

## The test that runs when both arrive

The scorer records the input versions and checksums, checks the abstention rules and then runs the [frozen plan](../../experiments/birth-listeners-plan.md#frozen-design-to-run-once-alignment-and-tracks-are-available) once, as revised [before scoring](../../experiments/birth-listeners-plan.md#revision-after-review-2026-12-20-before-any-scoring):

- **Event.** S05 coda bout onset: an annotated coda at least 10 s after the previous annotated coda in the same recording. A recording's first annotated coda is never an onset (revised after review; the frozen rule also measured from file start). A gap in the automated annotation is not proof of silence. Caller unknown; one far hydrophone cannot assign codas to whales.
- **Recipient and unit.** Each manually identified sperm whale present at the onset, newborn reported separately. Unit = (onset, whale), averaged within onset first.
- **Score.** Δ = R(t0+U, t0+U+10 s) − R(t0−U−10 s, t0−U), where R is the absolute difference between the whale's turn and the circular mean turn of the other eligible sperm whales. U = clock-alignment uncertainty + hydrophone-to-group distance / 1,500 m/s. Aluma et al. place the boat "several hundred meters" away. Taking 1 km gives 0.67 s, so U ≤ 1.67 s when the clock is within 1 s. The frozen plan had no guard (U = 0) and is reported beside it, labelled.
- **Null.** Onset times rotated within each recording-by-clip overlap, keeping spacing, 9,999 draws, seed 64.
- **Already underway.** Pre-onset turning tested against the same null. If it is already elevated, a post-onset excess cannot support the claim.
- **Strongest rival.** The whole group reacting to one external event (the birth, pilot whales, boats). Group subtraction removes shared turns, and the claim must survive dropping onsets within 60 s of any event in Aluma et al. Table S1. The comparison cannot exclude movement-dependent detection: whales that turn away from the boat may produce fewer annotated codas, which creates gaps and apparent onsets.
- **Abstain** if alignment is worse than 1 s, U exceeds 2 s, fewer than 15 eligible onsets or fewer than 5 eligible whales remain. The run stays unscored until the recordings are placed on the drone clock from timing records, not from the tracks or Fig. 6, and checked by an independent route. **Supported (case study only)**, **failed** and **inconclusive** are defined in the plan.

**Expected power is low.** S05 has 5,731 codas in 17 recordings and 119 onsets under the revised rule; 44 fall in the recordings that roughly overlap the video (`CETI23-277` … `283`). That overlap is approximate, inferred from recording lengths and Fig. 6; it is not verified coverage. These 44 are not aligned cases: no onset can be placed inside a drone clip until the file that starts at 15:29 is identified (see the open timing question above) and the clocks are aligned independently. The frozen rule counted 121 and 45, because it also measured the first marks of `CETI23-278` (11.58025 s) and `CETI23-288` (15.54612 s) from file start, although neither has an earlier annotated coda. The drone clips cover about 51 minutes, so perhaps 20 onsets fall inside the video, before any eligibility rule. [`birth_onsets.py`](../../experiments/birth_onsets.py) prints both counts. A null result from about 20 onsets would be weak evidence of absence.

**What would change our minds?** If turns after onsets do not exceed rotated onsets, or the turn had begun before the onset, the coda adds nothing beyond the group's own motion in this encounter. A supported result would still leave the caller, the listener's hearing and intent unknown, and would need a different encounter with identified recipients before it could count as replicated.

[Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md) · [Participation rules](../../AGENTS.md)
