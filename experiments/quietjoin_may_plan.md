# T-789 · Do shorter pooled gaps carry over to paired Dominica coda marks?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory transfer

Use [Gubnitsky et al. S04](../SOURCES.md#s04-may-recordings),
Dominica, 20 and 23 May 2018. These dates are independent of the
Mauritius pair. They were used extensively in this repository. We
have seen the [Mauritius result](../theories/current/quietjoin.md),
prior May findings and preliminary availability (62 and 18 windows
with qualifying opposite labels before exclusions). No new pooled-gap
score seen yet. The target here is alignment among the recorded
marks of two short codas. A focal and one nonfocal row are two
local tracks. Neither continuous identity nor reception by a named
listener is established. This test cannot confirm sparring behavior.

## Freeze before scoring

Use the 27 checksummed first sheets and matching 60 kHz mono FLACs,
[worksheet list](inputs.sha256) and [audio list](may-audio.sha256).
Do not add the excluded views b19, b21 and b26. Exclude sheets
with missing roles and disputed sw140b_Coda_27 and sw143a_Coda_8,
following [T-11](overlap.py). Before those exclusions flag both
rows of each equal-length pair on different tags that day with
every corresponding full gap differing by less than 2 ms.

1. Start at sample zero of each clip. In each complete half-open
   two-second bin require exactly two rows with marks inside, Focal
   1 and 0, each contributing at least three marks inside. Round
   worksheet arrival times to the nearest sample. Show this broad
   comparison for all role-coded sheets and after exclusions.
2. Primary. Remove flagged duplicate rows and require strict overlap
   of the two spans from first to last in-bin mark. Every in-bin
   mark must have no other row's mark within 5 ms anywhere in the clip.
   Require an absolute peak within ±2 ms at least three times the
   positive background standard deviation from 20 to 5 ms before
   the mark, measuring peak relative to that background mean. Use
   complete windows only. Repeat with peak searches delayed by
   30 ms, including their background, as a signal-support diagnostic.
3. Compare the largest adjacent pooled gap with the mean across
   independent cyclic rotations of both in-bin gap lists including
   identity, fixing both endpoints of each track as in
   [T-789](quietjoin-plan.md). Average windows within clip, clips
   within date, dates equally. Show every primary case. Give the
   lower tail from 9,999 draws with one independent uniform rotation
   pair per window and a plus-one correction. This is conditional on
   the marked rhythms and selection. It cannot account for detection
   losses, echoes, assignment errors or common changes in pace.
4. Rebuild at offsets .25 through 1.75 s by .25. At zero offset
   also require absolute worksheet IPI separation ≥0.50 ms as a
   sensitivity check on assignment. Separately replace primary
   mark times by the peaks in step 2 with memberships held fixed.
   Omit one clip and one date at a time.

Require ≥12 primary windows with at least three on each date.
With this support retire the transfer if the mean is no shorter.
Advance only with ≥5% reduction, conditional tail below .05,
a shortening after every clip and date omission, on the seven
alternate grids, with the IPI guard and with peak times.
Require both dates for each sensitivity except date deletion.
Otherwise leave open. Two dates cannot support a population interval.
An independent implementation will check selection and primary scores.
