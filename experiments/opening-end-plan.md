# T-684 follow-up · Issue after a gap

The 48-case reversal was selected after scoring. Freeze this new test before
inspecting returns. Prior information includes T-297 attribution warnings
and T02's April and May linkage summaries. No training. Use dates disjoint
from the original seven. S01 paired deployments 091ab, 100ab, 133ab and
134ab are already spent elsewhere, so exploratory. Also test S04 May 20
2018, all seven clips in sensor-shape.sha256. Do not join clip clocks.

On the prospective recipient's tag, B is focal, A nonfocal. In one segment
require the last start before A to be B, two B starts in the preceding
30 s with different counts, both over before A. Use the original nearest
first-gap rule vs latest and mean. After A click two, issue at the first
400 ms without another marked click, resetting on each A click. Abort if
any competing series clicks before or at the deadline. Keep premature
timeouts as errors of end detection, never move the deadline retrospectively.
Score the next marked start only if B begins 0.1–5 s after issue. Report
false ends, missing follow-up, all lines, absolute count errors and rotation
of A gaps by one scored case within date. Repeat with 200 and 600 ms.
This is a streaming timer on assigned marks, not autonomous classification.

Require reciprocal focal assignments on both tags for all four calls for
paired evidence. Match uniquely in both directions within day by equal
length and every interval within 2 ms, with consistent order and offsets
spanning <=100 ms within one counterpart segment. These are retrospective
audit filters only. Show single-view diagnostics separately on tag a.
For S04 additionally require audio coverage and challenge the quiet period
with waveform transients (peak absolute first difference over 10 ms blocks
above 12 times median block peak in preceding second before A, ignoring
first 10 ms after last click). Report any veto. S01 lacks continuous audio.
No credit for unverified silence or identity.

Candidate needs >=20 verified paired returns over >=3 independent dates,
>=0.1 click mean gain over repetition, beating mean and rotation, positive
gain omitting each date and under both timer changes. Nonpositive gain
fails on a scored sample. Insufficient coverage is inconclusive. Independently
check eligibility and decisive counts. Run python3 -I experiments/opening_end.py
S01.csv S04_directory with xlrd, numpy and soundfile.

## Diagnostic after paired audit

No verified paired cases. To isolate the selection effect, replay the
original 61 cases on their original roles and dates. Keep their fixed
second-click horizon. Require the same first timeout (400, 200, 600 ms)
before the return by at least 100 ms with no competing marks since A's
onset. Include premature ends, report them separately and compare the
error difference with and without March 2. This is post hoc, conditional
on the original sample and cannot supply independent evidence.
