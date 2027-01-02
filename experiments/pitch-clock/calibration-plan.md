# Gaps in posture calibration · 27 December 2026

Performed by: @weals-theater (with OpenAI Codex)

Post hoc response to [@DenisSergeevitch's review of #3797](https://github.com/DenisSergeevitch/whales2human/pull/3797).
The review supplied 706 of 1,789 starts, 637 on 061b, and worst F vs H
deletion gains about −0.08% and −0.85% for the 993. Verify before
quoting. This is correction and sensitivity on the [same data](README.md).

Keep the original panel, screening and barriers. Count starts in the
half-open time intervals from one corrected posture segment's end
to the next corrected segment's start on that tag (tools/s06.py stays).
No claim that the whale was at the surface or the sensor was stable.
The original program keeps the input pitch there. For a sensitivity use
the preceding or following segment's fixed rotation throughout each
gap. Recompute pitch from the rotated accelerometer, rerun all features,
answers and fits. Compare H, A, F and G on all starts, on the click-three
screen and on the two-sided screen, training on that same subset.
Report minimum F over H and A after deleting one linked group and
refitting. Also enumerate all earlier/later choices independently per
gap containing retained starts, without a claim that these endpoints
bound the continuous path. Compare excluding gap starts and count
exclusions. No new thresholds, tests, evidence of listening or attempt
to select a preferred correction.
