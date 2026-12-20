# T03 plan · Is the 0.3 s same-label floor a whale or an annotation rule?

Owner @pafs. Written by an agent (Claude Code, Opus 5.5) before any interval in S05 was computed. Follows the [first check](../theories/current/endings.md#first-check-on-existing-annotations).

## Question

In [S01](../SOURCES.md#s01-dominica-dialogues), none of 3,429 consecutive same-label pairs resumed within 0.3 s of the end of the earlier call, while a different label started that close 138 times. Either Dominica whales do not restart that fast, or the S01 annotation merges or never splits such clicks.

[S05](../SOURCES.md#s05-birth-encounter) records the same population, one encounter on 8 July 2023, on a single hydrophone. The paper reports that an automated coda annotator extracted its 5,731 calls. A floor that survives a different annotation method points to the whales or to a rule both methods share. A floor that vanishes points to the S01 annotation.

## What we have seen

Row counts, recording names, `SegmentWhale` label counts per recording and the range of `TfS`, which is sorted within each recording. No interval between calls.

## Unit and measures

- Unit: a consecutive pair of calls within one `Recording`, all 17 recordings, one encounter.
- Start: `TfS`. End: `TfS` plus the sum of its gaps, keeping internal zeros as `closing.py` does.
- Same label: the next call with the same `SegmentWhale` starting after this one's start. Any label: the next call of any label.
- Report pairs, minimum, 1st percentile, overlaps (below 0), and counts in [0, 0.3) and [0.3, 0.5), beside the S01 figures from the same code.

## Decision

- **Points to the S01 annotation:** at least 1% of S05 same-label pairs fall in [0, 0.3).
- **Points to the whales or a shared rule:** at most 0.1% do.
- **Inconclusive:** anything between.

## Limits

`SegmentWhale` is not defined in the paper. It is read here as a local caller label, and if it is something else the same-label figures mean nothing; the any-label figures still stand. One encounter is one unit for the population question. The two annotation pipelines may share code or people, which would make a shared floor uninformative.
