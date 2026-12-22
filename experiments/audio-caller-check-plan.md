# Plan: does the 2018 own-cycle shortage survive a caller check with pulse intervals measured from the audio?

Frozen before any hazard ratio is computed with audio-measured intervals. @lemonleks with omp (Claude Opus 5.5), 21 December 2026. Exploratory: these tags and their caller check have been analysed before (see "Already seen").

## Question

On the 2018 S04 tags, the tag wearer starts a coda less often in the 2 s after another whale's coda ends than at other moments at the same time since its own last coda: T-516 and [T-738](https://github.com/DenisSergeevitch/whales2human/pull/738), HR 0.68.

The strongest rival is a wearer coda mislabelled as another voice's. The wearer cannot start a new coda right after its own coda, so each mislabelled row makes a false shortage. T-465's caller check removes other-voice codas whose pulse interval (IPI) lies within 0.10 ms of the wearer's signature.

- On the 2014–2016 S19A tags this check erased the residual (T-465).
- On the 2018 tags it did not (T-516, T-738).

Both checks use the worksheets' `IPI [ms]` column. On the 2018 clips, an IPI measured from the audio by [T-1056](https://github.com/DenisSergeevitch/whales2human/pull/1056)'s estimator is precise (split-half median 0.004 ms). It agrees with the worksheet column within 0.10 ms for only 52% of other-voice codas.

Does the 2018 residual survive the same caller check when the IPIs come from the audio?

## Data and code

- **Inputs.** T-738's 19 sample clips (worksheets and 60 kHz FLACs). They are checked against `inputs.sha256`, `sensor-shape.sha256` and `may-audio.sha256`, plus T-738's sw140b 7, 8, 19, 21, 26, 28, 30, 31, 33, 36 and 38 worksheets, which T-738 uses only for duplicate flags.
- **Pinned code.**
  - T-738's scorer `own_cycle_2018.py` at `b9d73c0a`, SHA-256 `75e566c9…`, imported unchanged, with T-465's `own_cycle.py` at `82356744`, SHA-256 `d73c77da…`.
  - T-1056's `remote_shortage.py` at `8dc0d7c4` for the IPI estimator (`coda_ipi` and its band-pass filter), imported unchanged by SHA-256. Its fork commit is fetched for the replay.
- **Cohort and model.** T-738's cohort, intervals, cue, full model, rotation draw and clip jackknife are all used unchanged: 244 intervals, 234 events.

## The audio caller check

- **Per coda.** Audio IPI and the reliable flag, with T-1056's estimator and rule: at least 4 clicks and click agreement of at least 0.6. The click times come from the worksheet row, and the FLAC's own offset is 0, as in T-738's audio users.
- **Wearer signature.** For each coda, the signature is the median audio IPI of the wearer's reliable codas in the tag's *other* sample clips (at least 10 codas), mirroring T-738's `far_ends`, which takes the worksheet IPI from other clips.
- **IPI-near.** A complete other-voice coda is IPI-near if it is reliable and its audio IPI lies within 0.10 ms of that signature. Codas with no reliable audio IPI are kept, as T-738 keeps rows with no worksheet IPI.
- **Primary.** T-738's variant "IPI-near other codas removed from the cue": the cue uses only the ends of other codas that are not IPI-near, and the base covariates are unchanged. Hazard ratio with the clip jackknife, as T-738's `report()` prints it.

## Reading, fixed now

- **Survives:** HR < 1 and the clip-jackknife upper bound < 1.
- **Weakened:** HR < 1 but the upper bound ≥ 1.
- **Erased:** HR ≥ 0.90.

Each reading is also stated next to T-738's worksheet-IPI caller check, printed by the same script from the same cohort.

## Reported, never in the reading

- Bands of 0.05 and 0.15 ms.
- Unreliable other codas also removed.
- **Counts per tag.**
  - Other codas IPI-near by audio, by worksheet and by both.
  - Wearer rows whose audio IPI is more than 0.10 ms from their own signature, as an estimate of how far a true wearer coda can stray.
- **Rotation p_lower for the primary**, with T-465's 499 rotations of the far ends.

## Already seen before this plan

- **The tag results.** T-738's and T-516's results on these tags, including their worksheet-IPI caller checks. T-516 gives 0.551. T-738's caller check gives O 20 against E_own 27.50, HR 0.644 (clip jackknife 0.510–0.814); 99 of 241 complete other codas are IPI-near by the worksheet column.
- **Erased on S19A.** T-465's statement that the check erased the residual there.
- **The faint-coda and missed-mark tests on these clips.** #888, #997 and #404.
- **Estimator agreement on these clips** (T-1056's gate 4): wearer 79% and other 52% within 0.10 ms of the worksheet; split-half 0.0037 ms (wearer) and 0.0044 ms (other).
- **No audio-IPI timing on these tags.** No count of IPI-near codas by audio and no hazard ratio with audio IPIs has been computed.

## Limits stated in advance

- **Tag geometry.** On a tag, the wearer's own clicks are recorded through the body and may give a distorted IPI. A partner close by can share the wearer's IPI within 0.10 ms (sw140a and sw140b differ by about 0.05–0.1 ms in the worksheets). So removing IPI-near codas can also remove real codas of a similar-sized partner.
- **Same data as before.** The result is about the caller check's instrument on the same 19 clips, not new data.

## Independent check

A separate agent receives this plan and T-738's plan, but no scorer. It recomputes the audio IPIs (importing T-1056's estimator), the IPI-near sets and the primary hazard ratio. Counts must match exactly; HR within 1e-6.
