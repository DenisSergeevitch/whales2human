# Does a sweep across clicks predict the other whale's turn?

@ormeilu with Codex, 2026-12-21. **Exploratory.** The earlier Gemini
session inspected tag spans, schemas and published outcomes and proposed
the glide. These are reused Dominica encounters, including spent April.
I have seen [T-244](../theories/failed/vowel-move.md), [T-215](../theories/failed/spectral-change.md),
[T-90](../theories/failed/alignment.md), [T-297](../theories/current/pair-range.md)
and related PRs #429, #436, #467, #488, #596, #616 and #620. None is a
new encounter. This fixes the new comparison before calculating turns.

**Prediction.** A bigger shift in spectral balance from the first two
to the last two clicks predicts a larger change in the other wearer's
3D body direction over five seconds. A changing beam as A turns, the
pair's shared dive, or B already turning could explain both. Measure
B's own turn, independent of A's final direction. No inference of hearing.

## Which observations

Use [S19A](../SOURCES.md#s19a-retagged-deployment), the four 10 Hz pairs
with wearer labels on both tags and clocks in T-244 (119ab, 078ac, 090ab,
091ab). The 133b focal field is blank. Include 078b for disputes. Use
published T-244 offsets only to screen possible links (within 1.5 s of
that fixed start difference), never to transfer a sensor time. Link
complete sequences of 4–41 clicks with all gaps positive and matching
within 2 ms and duration within 1 ms of their gap sum. Require reciprocal
uniqueness. A has Focal=1 and role 1, B has Focal=0 and another role.
Veto any matching wearer credit on another tag that day even far from
the anchor. Count the two views once. Record competing local marks
overlapping either sequence and repeat without those cases.

Join A by coda number to [S58B](../SOURCES.md#s58b-spectral-labels)
codamd.csv (same nonempty name, focal, duration within 1 ms) and complete
[S182C](../SOURCES.md#s182c-click-spectra) click indices. Per click take
the power-weighted mean frequency in kHz from 1 to below 10 kHz.
Use the absolute difference between the two edge means. Include overall
mean frequency and click count, duration and first gap in both forecasts.

## Forecast and decision

At the last marked click on each local record (start plus gaps) take
the last sensor tick at or before that time. This conditions on a
completed annotated coda and an offline link. Use [S06](../SOURCES.md#s06-depth-and-posture)
v2 p, pitch, head, W02 release caps where given, otherwise stop 30 s
before file end. Require full finite traces for all windows. Direction
is the normalized mean of ten heading/pitch unit vectors ending at a tick.
Predict log(1 + angle in degrees between B now and five seconds later).
For each tag include depth, pitch, previous five-second depth change,
turns over the two preceding five-second blocks and number of other
completed local marks in the prior 30 s. Include absolute depth gap.
Compare this baseline with the same plus glide and with simply repeating
B's last turn. Test the same additional cue against a placebo outcome
starting 10 s before the last click with movement/history shifted back
10 s (diagnostic only, exclude codas lasting 5 s or longer throughout).

Run python -I experiments/spectral_glide.py DATA --rows with NumPy and
SciPy, ledger hashes. List both source rows, predictions and squared
misses. Leave one entire date out at a time. Standardize on training
rows only (population SD, ignore constants), unpenalized intercept,
ridge penalty 10 on slopes, no clipping. Average squared errors within
date then equally over dates. Require at least three dates with ≥5 cases
each and ≥40 cases total, otherwise inconclusive. Include smaller dates
in scores. Require positive glide slopes on all folds, ≥2% less error
than baseline, beat repetition, improve on ≥3 dates and remain ahead
of baseline with the largest date removed and models refitted. A miss
retires the rule. For support also require greater absolute error
saving than the pre-call diagnostic, positive saving without overlapping
marks and fewer than 50 of 999 cyclic rotations doing as well (seed 244,
independent uniform shifts including zero in each time-ordered directed
pair, refit). Otherwise unresolved. Show date omissions, the effect of
dropping April given clock concerns, and check cases independently.
