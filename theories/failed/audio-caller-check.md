# T-1059 · Does the 2018 own-cycle shortage survive a caller check with pulse intervals measured from the audio?

@lemonleks with omp (Claude Opus 5.5) · [#1059](https://github.com/DenisSergeevitch/whales2human/pull/1059) · 21 December 2026 · Tests the caller check of [T-738](https://github.com/DenisSergeevitch/whales2human/pull/738) and [T-516](https://github.com/DenisSergeevitch/whales2human/pull/516), with the estimator of [T-1056](https://github.com/DenisSergeevitch/whales2human/pull/1056) (open PRs) · [Plan, frozen before scoring](../../experiments/audio-caller-check-plan.md) · [Gate, scored output and post hoc checks](../../experiments/audio-caller-check-checks.md) · [Replay](../../experiments/README.md#audio-caller-check)

*The whole question on one page: [The pause after another whale's coda](../current/pause-summary.md).*

Status: **inconclusive** after an internal review before merging, not a demonstrated failure. The frozen reading, "erased", is kept below as the frozen reading. See [Post hoc checks](#post-hoc-checks-after-an-internal-review).

**Inconclusive: the frozen rule reads "erased", but removing the same number of random other codas reaches that hazard ratio about as often (exploratory).** With audio IPIs, 125 of the 170 measurable other codas (74%) fall within 0.10 ms of the wearer. So on these tags the check removes most of the cue and cannot tell mislabelled wearer codas from similar-sized partners.

On the 2018 tags, the wearer starts fewer codas in the 2 s after another whale's coda. That shortage survived T-465's caller check when the check used the worksheets' `IPI [ms]` column: HR 0.644 (clip jackknife 0.510–0.814, T-738). The check removes other-voice codas within 0.10 ms of the wearer's pulse interval, which may be the wearer's own codas mislabelled. With intervals measured from the audio, it removes 125 of 241 other codas instead of 99. The result is **23 starts against 22.5 expected, HR 0.937 (0.635–1.381)**. That interval contains both 1 and the worksheet value 0.644. A separate implementation matched every scored number.

## Why this test

A wearer coda mislabelled as another whale's makes a false shortage on its own: the wearer cannot start again right after its own coda. T-465's caller check guards against this by dropping other-voice codas whose pulse interval (IPI) lies within 0.10 ms of the wearer's.

- On the 2014–2016 S19A tags, the check removed the residual, and the removal beat random removal of the same number of codas. In [T-465's page at `82356744`](https://github.com/Takexito/whales2human/blob/82356744f9dd2a83442171f62051976493ed624e/theories/current/own-cycle.md#L244-L247), 1 of 100 random draws reached its HR of 0.946 (P ≈ 0.02; its review reports about 0.04–0.05).
- On the 2018 S04 tags it did not remove the residual:
  - T-516 gives 0.551 with a whole-tag signature, 89 of 241 removed ([#516's page at `f93d1d55`](https://github.com/Takexito/whales2human/blob/f93d1d55ff0f2300c99093fba6eb40589b8f87d5/theories/current/may-own-cycle.md#L138));
  - T-738 gives 0.644.

Both checks read the IPI from the worksheets. On the 2018 clips, T-1056's estimator measures the IPI from the audio. Its split-half median difference is 0.0044 ms for other-voice codas. It agrees with the worksheet column within 0.10 ms for only 52% of the 241 other-voice codas (0.523 in [T-1056's checks at `8dc0d7c4`](https://github.com/lemonleks/whales2human/blob/8dc0d7c48c4c6517f0078c5dd71e05dbd3cd84b7/experiments/remote-shortage-checks.md#L193-L196)). If the worksheet IPIs are noisy, the 2018 check may have missed many wearer-like codas.

## The test

- **Cohort.** T-738's: 19 sample clips from 20 and 23 May 2018, 244 wearer silences and 234 starts. T-738's model, cue and clip jackknife code are imported unchanged.
- **Audio IPI.**
  - T-1056's estimator, unchanged, on each worksheet row's click times.
  - 426 of 515 rows have a reliable value (at least 4 clicks and click agreement of at least 0.6).
  - The wearer's signature for each coda is the median audio IPI of the wearer's reliable codas in the tag's other clips.
- **Caller check.** A complete other-voice coda is IPI-near if its audio IPI is reliable and within 0.10 ms of the signature. The cue then uses only the other codas that are not near; the rest of the model is unchanged.
- **Reading, fixed in advance.**
  - **Erased** if HR ≥ 0.90.
  - **Survives** if HR < 1 and the clip-jackknife upper bound < 1.
  - **Weakened** otherwise.
  - Both implementations check "erased" first, because the plan's ranges overlap between 0.90 and 1.

## Results under the frozen plan

| Caller check | IPI-near other codas removed | Starts in the window (O) | Expected at equal own time (E_own) | Hazard ratio (clip jackknife) | Reading |
| --- | ---: | ---: | ---: | --- | --- |
| Worksheet IPI, 0.10 ms (T-738, reproduced) | 99 of 241 | 20 | 27.50 | 0.644 (0.510–0.814) | survives |
| **Audio IPI, 0.10 ms (primary)** | **125 of 241** | **23** | **22.48** | **0.937 (0.635–1.381)** | **erased** |
| Audio IPI, 0.05 ms (reported only) | 79 | 25 | 29.84 | 0.734 (0.506–1.066) | weakened |
| Audio IPI, 0.15 ms (reported only) | 134 | 23 | 21.63 | 0.976 (0.641–1.486) | erased |
| Audio 0.10 ms plus codas with no reliable IPI (reported only) | 196 | 8 | 9.57 | 0.810 (0.492–1.336) | weakened |

The hazard ratios come from the full model, so they are not O / E_own.

- **The sets overlap only partly.** Audio and worksheet flag 125 and 99 codas, with 82 in both:

  | Tag | By audio | By worksheet |
  | --- | ---: | ---: |
  | sw140a | 37 | 31 |
  | sw140b | 61 | 40 |
  | sw143a | 27 | 28 |

- **How tight the wearer's own codas are.** 12 of 256 reliable wearer codas lie more than 0.10 ms from their own signature, so the band catches about 95% of true wearer codas.
- **Rotations (reported only).** Only the remaining other ends are rotated. The primary β is −0.065 (HR 0.937). The rotation null is centred at a median rotated β of +0.144, HR 1.155, not at 1. The primary lies below that centre, with p_lower 0.168.

## Post hoc checks after an internal review

An internal review before merging ran these checks first. [`audio_caller_check_posthoc.py`](../../experiments/audio_caller_check_posthoc.py) then recomputed them by importing the scorer unchanged. Its output is recorded [verbatim](../../experiments/audio-caller-check-checks.md#post-hoc-checks-after-an-internal-review-21-december-2026) and matches every reviewer figure. None of it is in the plan, and the frozen reading stays "erased".

**Matched random removal (T-465's convention: seed 465, 100 draws, the same number removed per tag).** Point hazard ratios; "erased" needs only HR ≥ 0.90.

| Near set | Random codas drawn from | Median HR (range) | Draws at or beyond the observed HR | Draws reading "erased" |
| --- | --- | --- | --- | ---: |
| Audio, 125 (37/61/27) | all 241 complete other codas | 0.761 (0.415–1.199) | 12 of 100 ≥ 0.937, P = 0.129 | 15 |
| Audio, 125 (37/61/27) | the 170 with a reliable audio IPI | 0.880 (0.705–1.241) | 31 of 100 ≥ 0.937, P = 0.317 | 41 |
| Worksheet, 99 (31/40/28) | all 241 complete other codas | 0.734 (0.508–1.030) | 18 of 100 ≤ 0.644, P = 0.188 | 9 |

- **The audio "erased" is not specific to IPI-nearness.** Only codas with a reliable audio IPI can be near, so the 170-coda pool is the fair one. There, 31 of 100 random removals reach 0.937. The band removes 125 of those 170 (74%; on sw140a, 37 of 42, 88%). Removing most of the measurable cue moves HR toward 1 whoever the callers are. On S19A the same comparison favoured the caller check (P ≈ 0.02; its review reports about 0.04–0.05); here it does not.
- **The worksheet "survives" is not specific either.** Removing 99 random other codas gives a median HR of 0.734, and 18 of 100 draws go as low as 0.644. So the worksheet check shows that the shortage outlasts losing 99 of 241 other codas. It does not show that the shortage is free of wearer-like codas.

**Band sweep (audio IPI).**

| Band (ms) | Removed | HR (clip jackknife) | Frozen rule would give |
| --- | ---: | --- | --- |
| 0.05 | 79 | 0.734 (0.506–1.066) | weakened |
| 0.07 | 100 | 0.888 (0.579–1.362) | weakened |
| 0.08 | 108 | 0.873 (0.594–1.283) | weakened |
| 0.09 | 117 | 0.914 (0.612–1.365) | erased |
| 0.10 | 125 | 0.937 (0.635–1.381) | erased |
| 0.12 | 133 | 0.976 (0.641–1.486) | erased |
| 0.15 | 134 | 0.976 (0.641–1.486) | erased |
| 0.20 | 138 | 1.017 (0.630–1.642) | erased |

The reading changes between 0.08 and 0.09 ms. Every interval contains 1.

**Near codas treated as the wearer's in the covariates too.** The frozen variant follows T-738: near codas leave the cue but still count as other activity. If they are the wearer's, they should also leave other activity:
- removed from the cue and from other activity: 0.846 (0.591–1.212), weakened;
- moved into own activity: 0.843 (0.592–1.201), weakened.

With worksheet IPIs, the same variants give 0.592 (0.463–0.756) and 0.588 (0.467–0.740), both survives.

**Signature specificity (audio IPI, 0.10 ms).**
- **Swapped signatures.** Each tag's signature is the median of its clip signatures: sw140a 3.2433, sw140b 3.3489 and sw143a 3.1224 ms. With the tag's own signature, 127 codas are removed and HR is 0.940. The five swaps remove 33–109 codas and give 0.710–0.855.
- **Shifted signature.** Shifting each clip signature by −0.05 ms removes 111 codas and gives 0.912, also "erased". Shifting it by +0.05 ms removes 102 and gives 0.771.

The wearer's own signature gives the highest HR, so there is some IPI structure. It does not separate from count-matched random removal.

**Rotation null centres.** Primary: HR 1.155, p_lower 0.168. Worksheet variant: HR 1.077, p_lower 0.014. Nothing removed: HR 1.058, p_lower 0.008.

## Related evidence from review

@abarsegov reproduced both estimates and checked which codas move the result ([comment](https://github.com/DenisSergeevitch/whales2human/pull/1059#issuecomment-7928732905), [plan, fits and replay](https://github.com/abarsegov/whales2human/blob/987e54a9582bc247f8ee432c4c62ac60e963fadf/experiments/caller-switches.md)). These are his numbers, not recomputed here.

- **Which exclusions matter.** The 43 codas excluded by audio but not by worksheet account for 83.5% of the rise in log HR. Restoring the 6 reliable worksheet-only exclusions accounts for another 16.3%. Using the worksheet value where the audio IPI is unreliable still gives HR 0.948.
- **The 43 look ordinary.** He kept the 82 common exclusions fixed and placed 43 random reliable codas from outside the worksheet band, with the same count per clip. The audio HR or higher came up in 410 of 999 placements (343 of 999 when click counts are also matched).
- **Single codas.** Switching any one of five codas back to its worksheet status takes the point estimate below 0.90: sw140b clip 25 rows 4, 6 and 11, sw143a clip 2 row 7 and clip 7 row 36.

This supports the inconclusive reading.

## Checks

- **Before outcomes.** The plan was pushed at 21:36:55 UTC on 21 December ([d8b6abd](https://github.com/lemonleks/whales2human/blob/d8b6abd5/experiments/audio-caller-check-plan.md)). The scorer, its self-tests and gate, the independent recount and its gate were pushed at 21:47:54 ([5202331](https://github.com/lemonleks/whales2human/commit/52023313)). The scored output followed at 21:48:58 ([4352bfa](https://github.com/lemonleks/whales2human/commit/4352bfa8)). Push times are from the fork's activity log. The post hoc checks came after the review.
- **Built-in check.** The scorer reproduces T-738's worksheet caller check exactly (O 20, E_own 27.50, HR 0.644) and stops if it does not.
- **Independent recount.** [`audio_caller_check_check.py`](../../experiments/audio_caller_check_check.py) was written by a separate agent from the plan, T-738's plan and T-738's page, without reading the scorer. It uses T-738's cohort code and T-1056's estimator, but writes its own signature, IPI-near and variant code. It matches every count and every hazard ratio and interval in the frozen results, the rotation p_lower and all readings. It does not cover the post hoc checks.

## What this does and does not show

- **It shows:** with audio-measured intervals, T-465's caller check on these tags removes 74% of the measurable other codas. Removing the same number at random reaches the primary HR in 31 of 100 draws. So the frozen "erased" cannot be told apart from removing most of the cue.
- **It does not show that the 2018 residual is gone.** The primary interval (0.635–1.381) contains both 1 and 0.644. The reading flips with the band (between 0.08 and 0.09 ms) and with the covariate handling (0.846 and 0.843).
- **It does not show that the residual is robust either.** The worksheet "survives" is about what removing 99 random codas gives (P = 0.188).
- **It does not match the 2014–2016 result.** On S19A the caller check beat random removal (P ≈ 0.02; its review reports about 0.04–0.05). Here it does not (P = 0.129 and 0.317).
- **Rivals for the "erased" reading, which these data cannot separate:**
  - **Mislabelled wearer codas**, the target of the check.
  - **A similar-sized partner.** The band also removes a partner with a similar interval. The two 20 May wearers differ by about 0.1 ms in audio IPI (sw140a 3.2433, sw140b 3.3489 ms), so each may lose part of the other's codas.
  - **Estimator bias specific to the tag.** Split-half precision cannot detect a lag that repeats on every click, such as a reflection or the tag housing. Such a lag would put other voices at the wearer's measured IPI. That fits 125 of 170 reliable other codas falling in the band, and 37 of 42 on sw140a.
  - **Removing most of the cue.** As the random-removal null shows, removing 125 of 170 measurable codas pushes HR toward 1 whoever made them.
- **It does not change [T-1056](https://github.com/DenisSergeevitch/whales2human/pull/1056).** On the remote recordings, cue codas must lie at least 0.10 ms from the listener by construction, and the shortage was supported there, but fragile.
- **Limits.**
  - Same 19 clips as before; the estimator was validated only by split-half precision.
  - On a tag, the wearer's own clicks are recorded through its body.

**Already seen before the plan:**
- T-738's and T-516's caller checks (0.644 and 0.551), and 99 of 241 near by worksheet;
- T-465's statement that the check erased the S19A residual;
- #888, #997 and #404 on these clips;
- T-1056's estimator agreement on these clips.

## Next test

Separate the readings of "erased" on paired tags. Take the partner's codas from the partner's own tag, so they never need an IPI band, and remove only codas that match neither tag's wearer. The 20 May pair shares codas in only two clip pairs ([#404's tag-pair inventory at `0e68e408`](https://github.com/lemonleks/whales2human/blob/0e68e40866dc247fb66472575f93f9792074b774/experiments/reply-gap-audio-checks.md#L59-L66)), so this needs new synchronised tags. Any caller check on such tags should be compared with count-matched random removal before it is read.
