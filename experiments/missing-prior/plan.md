# Could one missing prior call separate ending shape from duration?

2026-12-28 · @ormeilu with OpenAI Codex · exploratory feasibility audit

On the same 20 May 2018 Dominica recording sw140b clip 25 as
[T-1822](../../theories/current/may-five.md), a *jointly issuable*
equal-duration pair or interpolation triple after inserting one missed
five-click B would support its proposed search around row 49 as sufficient
to reopen the comparison. A duration inversion alone would not.

[Coda choice](../../theories/current/coda-choice-summary.md) links
[T-1801](../../theories/current/keep-five.md) (15/158 versus 1/53
changes in the wrong direction) and the [graded test](../../theories/failed/five-brackets.md).
Those 2014–16 recordings are separate. We know the May totals, including
20 inversions sharing row 49, three issued C calls here and four peaks
on row 49. [Missing calls](../../theories/current/missing-codas.md)
motivate a new test of *how many* prior calls would have to be missing
and where. No new encounter, fitting, holdout or return lookup. Read
the public results and checked hashes only before this plan.

## Data and clock

Use only the original [S04](../../SOURCES.md#s04-may-recordings)
sw140b_Coda_25 [XLS](../inputs.sha256) and [FLAC](../may-audio.sha256)
from Gubnitsky et al., DSWP and CETI, checked by SHA-256. No separate
file terms found. Keep originals external. All views on 20 May including
140a belong together. Do not pool with 23 May (possibly shared animals).
These are the two spent dates of T-1822. Condition on its published
finding that no other primary clip even has a tie or inversion before
eligibility. Only this clip can bracket when A marks stay fixed. Exclude
all other clips including duplicates and sheets with missing roles.

Copy the [T-1822 rules](../may-five/plan.md) before copy masks.
Sheet1 header row 1, all remaining rows, columns 1 size, 2 role (0 A,
1 B), 5 onward all nonempty arrivals in seconds. Abort on any other
role, inconsistent size, fewer than two clicks or non-increasing times.
Use round(seconds × 1,000,000) ties even, no offset. Clip from 0 to
sample count / 60,000 seconds (mono). Take every B five P and choose
the unique earliest-ending A of any size starting strictly after P
starts and ending in (P end, P end +10 s]. Abstain if none, tied or
not five. Issue at A end +250 ms strictly before clip end. Block any
other B start in [P start, issue] or other A start in [A start, issue].
Allow P/A overlap. Check again hiding starts after issue and unfinished
ends. A B start exactly at issue must block. Never link the next B.
That target would be fewer changes from five within ten seconds after
a compressed A, beyond prior B pace and shared activity.

## Count the minimum repairs, including interference between decisions

A five is C if 5(t3−t1) ≥ 3(t5−t1), otherwise O. Duration t5−t1.
Enumerate every C/O tie and every strict C-O-C or O-C-O in duration
order among A fives, each row set once. A tie removes duration exactly.
A bracket only matches the middle duration in weighted mean (weight
on short = (long−middle)/(long−short)), leaving nonlinear risk open.
Report inversions separately. Compare the original schedule to one
insertion anywhere, specifically one making row 49 eligible, and
the minimum across all insertions. Zero ties or brackets even with
one insertion rejects sufficiency. Remove row 49 as a control.
Report all six ordinary rows' eligibility and the earliest available
evidence for a repair by row number. Count sets, not independent trials.

Keep all listed marks, including actual B history. Only add missing
B fives on the integer microsecond clock inside the clip. For each
set in start order require each P start strictly after the previous
selected issue. Distinct decisions cannot share P (one earliest A).
A later P starting inside the earlier decision blocks it, and reversing
their order would block the later one. Require no other B start through
issue, including unselected rows. Ignore cross-tag and gap-copy masks,
so a failure covers the masked subset too.

1. Optimistic bound. Permit any strictly increasing five times, even
   overlapping previously started calls. For each target keep its real P
   if feasible, else try start A start −1 µs and end A end −1 µs with
   three interior times at integer quarters rounded down. These latest
   possible endpoints minimize blockers and competing A endings.
   Check duration permits four gaps. Rebuild the whole schedule with
   the insertions present. An artificial witness is not a detection.
2. More restrictive comparison. For inserted calls require P to end
   strictly before A starts and begin strictly after every listed B
   starting before A has ended. Translate an entire earlier listed B
   five ending before A starts, preserving its gaps, to end 1 µs before
   A starts. Choose shortest then lowest row among feasible templates.
   Moving earlier cannot remove a blocker. Existing P rules unchanged.
3. Separately require all five A marks to pass the [peak check](../may-five/plan.md)
   for each set member. From original seconds round to nearest sample
   ties even. Absolute peak within ±60 samples inclusive must be positive
   and ≥5 times RMS at offsets [−1200,−300), windows in bounds. Count
   peaks ≥0.99 separately. Repeat 1800 samples later as decoy. Check
   whether even unlimited B repairs help. No filtering, alignment or
   inferred clock shift. No inference from loudness or IPI about
   identity, direct paths, clipping, attachment, echoes or hearing.

Recount independently via necessary time inequalities and duration
sorting. Report before/after counts, exclusions, example witnesses,
deletion of the only informative clip/date and discrepancies. One
date cannot test absence of a behavioral effect (one fair sign gives
1/2 even if independent). No movement, complete coverage or verified
pair here. This can change the reannotation target, no listener check.

Run with Python 3.11+, xlrd 2.0.2, numpy and soundfile from the root:

    python3 -I experiments/missing-prior/audit.py "$D/S04"

## 28 December · after the first screen, no returns

The 100 brackets failed even with arbitrary inserted B fives. On
inspection rows 47 and 48 start within 49. Check why this matters
under role errors. Use a second implementation counting strictly
shorter and longer opposite shapes around each middle duration and
list every other start from row 49 start through issue. Recompute the
peak totals by scalar arithmetic. Report distances to both ends of
the **call** and halve the smaller distance as a strict displacement
bound per timestamp to keep each start inside. Check the original
±1 ms challenge (twice that for a difference and four times for
a difference in durations, ten times for the classification margin).

As a separate upper bound allow any listed five, even a B, to stand
for A, ignoring history, masks and peaks. Keep only fives with no
other listed start from first click through issue inclusive and issue
before clip end. Drop no competing start for its role or size. Count
ties and brackets, list the number of originally B rows required
among the three or two selected calls. This bound can reject but
cannot validate a relabeling. As a positive control on the original
roles artificially remove row 47, 48, or both, and repeat the loose
insertion test. List the minimum number of insertions and one witness
if possible. No edit to the source sheet or inferred correction.
