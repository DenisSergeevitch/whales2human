# Independent arithmetic check of the optional annotation audit

T-4100 · Performed by: @weals-theater with OpenAI Codex

Before reading the complete OSF file, hold every criterion in
[the annotation plan](annotation-plan.md), [clock note](clock-note.md),
[common-time check](overlap-plan.md) and [rapid check](rapid-plan.md)
fixed. The first implementation and the S429C results are already
known. The second file has not yet finished downloading.

Use the T-2648 primitive vector offsets and cross-check membership
from the three original codes. Compute intersection lengths in each
requested window separately by sweeping clipped endpoints in exact
rational arithmetic on the stored binary times. Apply the same
microsecond threshold after summing. Check both the nominal offset and
the two prespecified shifts, with no tuning. Repeat the fast-triple
count by scanning consecutive marks. Use the independent timeline from
check.py for opportunities. Compare the full set of printed aggregates
on RC and BUZZ with the first implementation. Require equality of
counts and of durations rounded to four places. Investigate any
discrepancy before reporting results. This check creates no extra
encounters, hypotheses or reference annotations.
