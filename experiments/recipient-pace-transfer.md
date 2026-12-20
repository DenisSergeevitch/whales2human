# T02 · Can the five-click result be checked on two tags or other dates?

**2026-12-20 · @aumkara · follow-up to [#6](https://github.com/DenisSergeevitch/whales2human/pull/6).**
The [original forecast](recipient-pace-plan.md) failed on 114 turns.
Its inputs and errors are known. I have seen aggregate cross-tag results in
[#14](https://github.com/DenisSergeevitch/whales2human/pull/14) and
[#21](https://github.com/DenisSergeevitch/whales2human/pull/21), including a
role conflict involving row 2288, and other outcomes on later dates in #2,
#3, #5 and #19. I inspected the tag inventory and annotation fields and
counts. I have not scored our forecast on these dates or counted supported
triples. Freeze both checks here. Neither changes the original verdict.

## Can we assign the two parts to different wearers?

Audit the 114 primary triples and, separately, any later S01 scored triples
retrospectively, keeping the previous and next wearer
openings and the incoming cue together. Work within each same-date tag pair
in the [S01 dialogues](../SOURCES.md#s01-dominica-dialogues). Match **the same
call across instruments** by four corresponding gaps each within 2 ms, before
reading roles. As in #14, require a unique modal nearest-second bin of onset
offsets with at least five matches, then mutual uniqueness in that bin.
Round halves toward the greater integer. Report counts in 20 displaced bins
(±1 through ±10 s). These check accidental
matches; the selected peak is not an independent test.

Count distinct turns successively: incoming cue linked; credited to the
other wearer with no competing wearer prefix on another tag that day; all
three linked on that same second tag; earlier and later openings there
attributed to one non-wearer role in that order around the cue in one `REC`;
no competing marks within 2 ms of any first-five click on either instrument;
valid prior movement on both tags. Test each pair separately throughout,
count a turn only once at each stage. Report locators and both depth and pitch
histories for survivors. The second instrument is never another trial.

For those survivors compare each call's first arrival on the prospective
recipient tag minus that on the sender tag. Subtract the linear interpolation
of the two wearer-call offsets at cue onset on the recipient clock. With direct paths and colocated
tags and emitters this should be positive: the cue travels toward the
recipient; the flanking calls travel the other way. Require >2 ms as a
resolution guard, also report raw margins. This removes a constant offset
and linear drift, not echoes, animal motion or label errors. Count as a
candidate only, never proof of hearing. If fewer than 30 supported returns
on four dates, evidence for a two-wearer comparison is insufficient. Report
all attrition, including zero cases, without widening the gates.

## Does the frozen prediction travel?

Fit the original history and history-plus-cue models **once** on the 114
development returns. No later rows for fitting or standardization. At another
voice's fifth arrival, test the same longer-opening prediction against both
history and repetition, with the same 16 s horizon, roles, abstentions, echo
screen and first eligible fifth per prior start. Use trailing sensor medians
at −1 and −6 s from cue onset; for 12.5 Hz take six samples ending at or
before each time. Use finite coverage where no release flag is available.

1. Reuse the six [spent dates](README.md#which-recordings-count) as a stress
   test, first tag alphabetically per date (091a, 097a, 100a, 115b, 133a,
   134a); use the other S01 views only for attribution. Show every miss,
   date MAEs, equal-date mean, deletion of each scoring date and sign flips.
   Keep the 30-return/four-date minimum and 5 ms saving vs history, positive
   slope and beating repetition. A failure to reach the minimum is inconclusive.
2. Separately test Assayag et al. [retagged dialogues](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
   `sw103a`, 2016-04-12, absent from S01 dialogues. Require `Focal` to agree
   with `Whale == 1`. Use raw intervals rounded to the same 0.1 µs grid as
   S01, never prepared histories or pairs.
   This is a one-tag, one-date challenge, descriptive even if the cue wins.

All motion comes from [S06 v2](../SOURCES.md#s06-depth-and-posture). Replay:
`python3.14 -I experiments/recipient_pace.py "$D" --transfer --details`.
Verify the matches and estimates separately. No new model if these tests fail.

## Clock check for 2016-05-12 · 2026-12-21

After scoring, we saw [@antonakulov's #295](https://github.com/DenisSergeevitch/whales2human/pull/295)
and the earlier [@HiGal comparison in #79](https://github.com/HiGal/whales2human/blob/c36f418bfc8612d98715cb04bcb6363dab47372c/theories/failed/coda-lead-lag.md).
They flag an S01 offset of +7,446.3355 seconds on `sw133a`. This
affects the clock used to look up posture for one scored return
(3620/3622/3624, original errors 10.31/52.93/56.67 ms). Neither
this date nor this device contributes to training.

Before recomputing, match all sw133a rows to the pinned S14 table
by REC, click count and gaps (maximum discrepancy 1 ms), checking
the proposed shift at the precision of the reported starts. Check
recording-name suffixes, the last depth above 20 m and both sensor
rates. If the time mapping is ambiguous, report the gap. If confirmed,
repeat the fixed transfer with only the sw133a motion lookup moved
to S14 time. Keep all S01 labels and relative click times, scores on
the original clock, the 30-return minimum and the date omission.
Show the changed motion, forecasts, errors and aggregate comparison.
Verify independently and check every other forecast and exclusion.
This tests clock sensitivity on a spent date. It adds no new evidence
about transfer and cannot establish absolute synchronization.
